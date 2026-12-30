#!/usr/bin/env python3
"""Future one exact authorized isolated cold qualification. DEFAULT preflight.
No bwrap, no full scene, no user slot and no shared stage inode. No retry.
"""
import argparse,hashlib,json,os,re,shutil,stat,subprocess,sys,time,selectors
from pathlib import Path
D=Path(__file__).resolve().parent;W=D.parent;B=W/'vc-r342-integrated-private-source';P=B/'project'
STAGE=W/'vc-r343-minimal-cold-live';DENIAL=W/'vc-r343-minimal-cold-denial-sentinel';ENGINE=Path('/tmp/vc-r32-work/pack/godot')
ENGINE_SHA='f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3'
BASE_IMPORT='0758fdf09de10c49ebfabcff9428835259b313daf517cf8f1444880ac9a721b0'
BASE_SOURCE='a0d15853c8462dbbe7450061c177ed4602b501936b98bbacadd2dd3e1a4d80f7'
BASE_LEDGER='ad792d8815deb3afd86786923dfb49db901b467bfb28b3e9b9c1cc3839ae83d4'
MANIFEST_SHA='cf27ba8012384b13c7f613997c7e0681aeca008163a99d97645c5bfecbecd2ca'
MIB=1024**2; MIN_WORK=128*MIB; MIN_TMP=32*MIB; MAX_LOG=4*MIB
def need(x,m):
 if not x:raise RuntimeError('HOLD '+m)
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(p,h):
 need(sha(p)==h,'exact '+str(p));return json.loads(Path(p).read_text())
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def base_check(m):
 a=load(B/'actual-import-receipt.json',BASE_IMPORT);load(B/'source-receipt.json',BASE_SOURCE)
 source=load(B/'actual-source-files.json',BASE_LEDGER)
 need(a['actual_import_exit']==0 and a['changed_imports']=={},'exact actual base')
 for k,row in m['actual_exact_native_sources'].items():
  f=P/k;need(f.is_file() and not f.is_symlink() and f.stat().st_size==row['bytes'] and sha(f)==row['sha256']==source[k],'exact original authority '+k)
 for k,h in m['semantic_source_evidence'].items():need(sha(P/k)==h==source[k],'exact semantic original '+k)
 for k,row in m['candidate_dormant_codecs'].items():
  f=W/row['source'];need(k not in source and k+'.uid' not in source and f.is_file() and not f.is_symlink() and sha(f)==row['sha256'] and f.stat().st_size==row['bytes'],'exact dormant '+k)
 return True
def run_once(args,log,timeout,env):
 # Limit the log while streaming, no repeated parser/runtime attempt.
 command=[sys.executable,str(D/'sandbox_exec.py'),str(STAGE),str(ENGINE),*args]
 with log.open('xb') as out:
  proc=subprocess.Popen(command,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,cwd=STAGE/'project',env=env,close_fds=True,start_new_session=True)
  timer=time.monotonic();count=0
  s=selectors.DefaultSelector();s.register(proc.stdout,selectors.EVENT_READ)
  try:
   while True:
    need(time.monotonic()-timer<timeout,'native timeout '+log.name)
    events=s.select(.5)
    if not events:
     if proc.poll() is not None:break
     continue
    b=os.read(proc.stdout.fileno(),65536)
    if not b:break
    count+=len(b);need(count<=MAX_LOG,'bounded native log '+log.name);out.write(b)
   need(proc.wait(timeout=10)==0,'native exit '+log.name)
  finally:
   s.close()
   if proc.poll() is None:
    import signal
    try:os.killpg(proc.pid,signal.SIGKILL)
    except ProcessLookupError:pass
    proc.wait(timeout=10)
 text=log.read_text(errors='replace')
 need(sum(l.startswith('R343_ISOLATION_OK ') for l in text.splitlines())==1,'actual Landlock/seccomp and denied outside/socket challenge')
 need(not re.search(r'(^|\n)\s*(?:SCRIPT ERROR|ERROR|Parse Error|Traceback)',text),'native error text '+log.name)
 return text
def result(log):
 rows=[l.removeprefix('R343_NATIVE_COLD ') for l in log.splitlines() if l.startswith('R343_NATIVE_COLD ')]
 need(len(rows)==1,'exact witness row');d=json.loads(rows[0]);need(d.get('pass') is True,'native witness '+str(d.get('reason')));return d
def main():
 parser=argparse.ArgumentParser();parser.add_argument('--execute',action='store_true');parser.add_argument('--authorize')
 o=parser.parse_args();m=load(D/'minimal-authority-manifest.json',MANIFEST_SHA);base_check(m)
 need(sha(ENGINE)==ENGINE_SHA,'exact native engine')
 approx=m['authority_bytes']+m['codec_bytes']+(D/'proof_r343_detached_cold.gd').stat().st_size+(D/'project.godot.private-template').stat().st_size
 info={'source_only_preflight':not o.execute,'native_authority_files':m['authority_files'],'dormant_codecs':4,'independent_stage_source_bytes':approx,'project_autoload':False,'project_main_scene':False,'no_art_or_import_cache':True,'workspace_free':shutil.disk_usage(W).free,'tmp_free':shutil.disk_usage('/tmp').free,'workspace_guard':MIN_WORK,'tmp_guard':MIN_TMP,'isolation_policy':'mandatory distinct Landlock ABI3+ seccomp, no fallback','engine_run':False}
 if not o.execute:print(json.dumps(info,sort_keys=True));return
 need(o.authorize is not None,'exact separate approval required')
 r=load(D/'source-receipt.json',o.authorize)
 for n,h in r['approved_files'].items():need(sha(D/n)==h,'exact approved '+n)
 need(info['workspace_free']>=MIN_WORK and info['tmp_free']>=MIN_TMP,'fresh disk guard')
 need(not STAGE.exists() and not DENIAL.exists(),'unique stage already exists; no retry')
 STAGE.mkdir(mode=0o700);Q=STAGE/'project';Q.mkdir(mode=0o700)
 DENIAL.mkdir(mode=0o700);sentinel=DENIAL/'generated-write-denial-probe.txt';sentinel.write_text('R343 isolated generated sentinel only\n');sentinel_sha=sha(sentinel)
 for n in ('home','data','cache','config','run','tmp','private','logs'):(STAGE/n).mkdir(mode=0o700)
 log=STAGE/'logs';capture=STAGE/'private/r343-session.capture'
 copied={}
 def copy(src,target,digest):
  need(not src.is_symlink() and sha(src)==digest,'pinned source copy')
  dst=Q/target;dst.parent.mkdir(parents=True,exist_ok=True)
  # Actual independent bytes, not link/reflink and no mutable inode alias.
  with src.open('rb') as rf,dst.open('xb') as wf:shutil.copyfileobj(rf,wf,1<<20)
  need(sha(dst)==digest and not os.path.samestat(src.stat(),dst.stat()) and dst.stat().st_nlink==1,'independent copy '+target)
  copied[target]={'sha256':digest,'bytes':dst.stat().st_size}
 for k,row in sorted(m['actual_exact_native_sources'].items()):copy(P/k,k,row['sha256'])
 for k,row in sorted(m['candidate_dormant_codecs'].items()):copy(W/row['source'],k,row['sha256'])
 for n,k in [('project.godot.private-template','project.godot'),('proof_r343_detached_cold.gd','proof_r343_detached_cold.gd')]:copy(D/n,k,r['approved_files'][n])
 need(len(copied)==m['authority_files']+4+2 and all(not q.is_symlink() for q in Q.rglob('*')),'complete independent minimal project')
 dump(STAGE/'independent-copy-receipt.json',info|{'actual_independent_stage':True,'files':copied})
 env={'PATH':'/usr/bin:/bin','LANG':'C.UTF-8','HOME':str(STAGE/'home'),'XDG_DATA_HOME':str(STAGE/'data'),'XDG_CACHE_HOME':str(STAGE/'cache'),'XDG_CONFIG_HOME':str(STAGE/'config'),'XDG_RUNTIME_DIR':str(STAGE/'run'),'TMPDIR':str(STAGE/'tmp'),'VC_R343_PRIVATE_CAPTURE':str(capture),'VC_R343_ORIGINAL_READ_PIN':str(P/'frontier_r46_parallel_fronts_scope.gd'),'VC_R343_OUTSIDE_WRITE_PROBE':str(sentinel)}
 common=['--headless','--path',str(Q),'--script','res://proof_r343_detached_cold.gd']
 flags=['--','--r343-detached-witness','--r218-native-six-balanced-ore']
 try:
  # Single native GDScript parser pass. No editor/import cache is needed
  # or preclaimed for this pure GDScript + JSON project.
  ver=run_once(['--version'],log/'version.log',20,env)
  need('4.6.3.stable.official.7d41c59c4' in ver,'exact actual engine version')
  run_once(common+['--check-only']+flags,log/'parser.log',90,env)
  original=result(run_once(common+flags+['--r343-cold-output='+str(capture)],log/'capture.log',480,env))
  need(original['initial']['tick']==120 and original['final']['tick']==159 and original['final']==original['restored_final'] and original['actual_cold_process'] is False and capture.is_file() and sha(capture)==original['capture_sha'],'actual detached same-process and capture evidence')
  cold=result(run_once(common+flags+['--r343-cold-input='+str(capture),'--r343-capture-sha='+sha(capture)],log/'cold.log',480,env))
  need(cold['actual_cold_process'] is True and cold['initial']==original['initial'] and cold['final']==original['final'] and cold['capture_sha']==original['capture_sha'],'actual separate process initial/final exact equality')
  need(all(sha(Q/k)==row['sha256'] and (Q/k).stat().st_nlink==1 for k,row in copied.items()),'stage immutable source bytes')
  base_check(m);need(sha(sentinel)==sentinel_sha and sentinel.stat().st_nlink==1,'generated outside sentinel intact')
  dump(STAGE/'qualification-receipt.json',{'pass':True,'actual_parser':True,'actual_model_ai_fog_detached_capture':original,'actual_cold_process':cold,'actual_independent_source_stage':True,'actual_durable_slot':False,'actual_rendered_view':False,'actual_live_view_capture':False,'actual_view_mounted':False,'actual_full_project_import':False,'actual_phone':False,'actual_browser':False,'root_scope':'minimal detached qualification only; no save activation','capture_deleted_after_run':True})
 finally:
  # Delete only own private capture, not any prior/native/current file.
  if capture.exists():
   need(capture.is_file() and not capture.is_symlink() and capture.stat().st_nlink==1,'private capture cleanup scope')
   capture.unlink()
  base_check(m);need(sha(sentinel)==sentinel_sha and sentinel.stat().st_nlink==1,'generated outside sentinel intact')
if __name__=='__main__':main()
