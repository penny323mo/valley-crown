#!/usr/bin/env python3
"""Prepared recipe ONLY. No clone/engine until explicit root approval and space.
Unique isolated stage, one import, one native witness, one fresh-process continuation.
"""
import argparse,hashlib,json,os,re,shutil,stat,subprocess,sys
from pathlib import Path
D=Path(__file__).resolve().parent;W=D.parent
BASE=W/'vc-r321-integrated-private-source';P=BASE/'project'
OVER=W/'vc-r321-r218-save-dormant-codecs-prep'
STAGE=W/'vc-r321-r218-save-qualification-live'
BIN=Path('/tmp/vc-r32-work/pack/godot')
BASE_SHA='8836c69adcc54bb3a89d309d46a6b7767cff78edede7979d3eb96c81c10dfb2b'
IMPORT_SHA='9a217f9e6301b2b29dda262cfe365d0be2a526b932d2af23693a9a8e29b37a20'
OVER_SHA='907e214e6e0b1b4638933e72ecd1c145e533e831aef17c7814f1b142baf6546f'
BIN_SHA='f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3'
GODOT_VERSION='4.6.3.stable.official.7d41c59c4'
MIB=1024**2
def need(x,msg):
 if not x:raise RuntimeError('HOLD '+msg)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(p,h):
 need(sha(p)==h,'pin '+str(p));return json.loads(p.read_text())
def dump(p,o):p.write_text(json.dumps(o,sort_keys=True,indent=2)+'\n')
def full(p):
 out={}
 for q in p.rglob('*'):
  need(not q.is_symlink(),'symlink '+str(q))
  if q.is_file():out[q.relative_to(p).as_posix()]=sha(q)
 return out
def run_once(args,log,timeout):
 with log.open('xb') as f:
  p=subprocess.run(args,stdout=f,stderr=subprocess.STDOUT,timeout=timeout,check=False)
 need(p.returncode==0,'engine command exited '+str(p.returncode)+' '+log.name)
 text=log.read_text(errors='replace')
 # Godot may exit 0 despite a GDScript parse or runtime error.
 need(not re.search(r'(^|\n)\s*(?:SCRIPT ERROR|ERROR|Parse Error):',text),'Godot error text '+log.name)
 return text
def result(text):
 rows=[line[len('R218_DETACHED_NATIVE '):] for line in text.splitlines() if line.startswith('R218_DETACHED_NATIVE ')]
 need(len(rows)==1,'exact one structured witness row')
 data=json.loads(rows[0]);need(data.get('pass') is True,'witness failure '+str(data.get('reason')))
 return data
parser=argparse.ArgumentParser();parser.add_argument('--execute',action='store_true');parser.add_argument('--authorize');parser.add_argument('--fully-independent',action='store_true');o=parser.parse_args()
r=load(D/'qualification-recipe-receipt.json',o.authorize) if o.execute and o.authorize else None
if o.execute:
 need(r is not None and sha(Path(__file__).resolve())==r['runner_sha256'] and sha(D/'proof_r218_cold_capture_external.gd')==r['cold_witness_sha256'],'explicit exact reviewed approval required')
b=load(BASE/'actual-import-receipt.json',IMPORT_SHA);s=load(BASE/'source-receipt.json',BASE_SHA);over=load(OVER/'source-receipt.json',OVER_SHA)
need(b['source_receipt_sha256']==BASE_SHA and b['actual_import_exit']==0 and b['changed_imports']=={} and b['godot_version']==GODOT_VERSION and s['actual_materialization'],'exact actual base')
ledger=load(BASE/'actual-full-files.json',b['full_files_sha256']);src=load(BASE/'actual-source-files.json',b['source_files_sha256']);imports=load(BASE/'actual-import-files.json',b['import_files_sha256'])
need(len(ledger)==3545 and len(src)==2643 and len(imports)==810 and over['base_actual_import_receipt_sha256']==IMPORT_SHA and len(over['new_source'])==4,'exact overlay counts')
raw=load(BASE/'immutable-link-receipt.json','60d65590c845baf4c11aebc0283190298a409f2d03c2ffa9aac65d2c5ff1a62c')['links']
need(len(raw)==466,'reviewed exact raw immutable whitelist')
for k in raw:
 need(k in src and k in ledger and Path(k).suffix in ('.png','.jpg','.bin','.glb','.otf','.webp') and (k.startswith('art/') or k.startswith('ui/')),'no mutable/import/cache hardlink '+k)
# Only approved R321 raw allowlist may be linked; all remaining files copied.
links=set() if o.fully_independent else set(raw)
sizes=sum((P/k).stat().st_blocks*512 for k in ledger if k not in links)
threshold=600*MIB if o.fully_independent else 350*MIB
info={'mode':'fully_independent' if o.fully_independent else 'raw_ro_hardlinks','clone_allocated_estimate_bytes':sizes,'raw_links':len(links),'source_count':len(src),'import_count':len(imports),'full_count':len(ledger),'workspace_free':shutil.disk_usage(W).free,'workspace_minimum':threshold,'tmp_free':shutil.disk_usage('/tmp').free,'tmp_minimum':64*MIB,'would_execute':o.execute}
if not o.execute:
 print(json.dumps(info,sort_keys=True));sys.exit(0)
need(shutil.disk_usage(W).free>=threshold and shutil.disk_usage('/tmp').free>=64*MIB,'disk recovery not sufficient')
need(not STAGE.exists(),'stage already exists; no retry')
need(BIN.is_file() and sha(BIN)==BIN_SHA and shutil.which('bwrap'),'exact Godot/bwrap available')
need(full(P)==ledger,'base actual content exact before stage')
# Fail closed if the nested isolation is unavailable; no fallback or retry.
# bwrap does not modify or chmod any original or shared inode.
probe=subprocess.run(['bwrap','--die-with-parent','--unshare-net','--ro-bind','/','/','--proc','/proc','--dev','/dev','--','/bin/true'],capture_output=True,timeout=15)
need(probe.returncode==0,'read-only isolated process unavailable')
STAGE.mkdir(mode=0o700);Q=STAGE/'project';Q.mkdir(mode=0o700)
for k in ('home','tmp','data','cache','config','private','logs'):(STAGE/k).mkdir(mode=0o700)
logs=STAGE/'logs';capture=STAGE/'private/r218-session.capture'
old_stat={}
for k in sorted(ledger):
 a=P/k;z=Q/k;z.parent.mkdir(parents=True,exist_ok=True)
 need(not a.is_symlink() and sha(a)==ledger[k],'exact original file '+k)
 if k in links:
  os.link(a,z);old_stat[k]=(a.stat().st_dev,a.stat().st_ino,a.stat().st_mode)
 else:
  shutil.copy2(a,z);need(not os.path.samestat(a.stat(),z.stat()),'independent mutable copy '+k)
 need(sha(z)==ledger[k],'exact candidate file '+k)
need(full(Q)==ledger,'clone exact full ledger')
dump(STAGE/'clone-receipt.json',info|{'actual_clone':True,'all_non_raw_independent':True,'raw_hashes_exact':True,'shared_raw_read_only_mount_required':True})
# Recipe apply only on the exact independent clone, then import.
a=[sys.executable,str(OVER/'materialize.py'),'--target',str(Q),'--expect-receipt',OVER_SHA]
run_once(a+['--mode','preflight'],logs/'preflight.log',180)
run_once(a+['--mode','apply'],logs/'materialize.log',180)
# Mount all of host read-only; ONLY stage separately writeable. Per-file
# read-only binds prevent opening the shared mutable inode for write even
# though ordinary file mode is 0644. Unshare networking. Isolated profile.
sandbox=['bwrap','--die-with-parent','--new-session','--unshare-net','--ro-bind','/','/','--proc','/proc','--dev','/dev','--bind',str(STAGE),str(STAGE)]
for k in sorted(links):sandbox+=['--ro-bind',str(Q/k),str(Q/k)]
for key,val in {'HOME':STAGE/'home','XDG_DATA_HOME':STAGE/'data','XDG_CACHE_HOME':STAGE/'cache','XDG_CONFIG_HOME':STAGE/'config','TMPDIR':STAGE/'tmp','VC_R218_PRIVATE_CAPTURE':capture}.items():
 sandbox+=['--setenv',key,str(val)]
sandbox+=['--chdir',str(Q),'--',str(BIN)]
def base_unchanged():
 need(full(P)==ledger,'original R321 bytes unchanged')
 for k,st in old_stat.items():
  a=P/k;z=Q/k;need((a.stat().st_dev,a.stat().st_ino,a.stat().st_mode)==st and os.path.samestat(a.stat(),z.stat()),'original linked inode/mode unchanged '+k)
def audited():
 out=run_once(a+['--mode','post-import-audit'],logs/'post-import-audit.log',180)
 audit=json.loads(out);need(audit['post_import_audit_pass'] and audit['source_count']==2651 and audit['import_count']==810 and audit['full_count']==3553 and len(audit['actual_new_uid_hashes'])==4,'actual UID + prior import closure')
 return audit
try:
 version=run_once(sandbox+['--version'],logs/'version.log',20)
 need(GODOT_VERSION in version,'exact engine version')
 importlog=run_once(sandbox+['--headless','--path',str(Q),'--editor','--import'],logs/'import.log',360)
 need(GODOT_VERSION in importlog,'one exact engine import')
 audit=audited();base_unchanged()
 proof=D/'proof_r218_cold_capture_external.gd'
 common=sandbox+['--headless','--path',str(Q),'--script',str(proof),'--','--r218-save-witness','--r218-native-six-balanced-ore']
 first=result(run_once(common+['--r218-cold-output='+str(capture)],logs/'witness-capture.log',480))
 need(first.get('actual_private_cold_capture_written') and first.get('actual_native_fog_match') and first.get('actual_continued_ticks')==39 and first.get('actual_capture_tick')==120 and first['original_end']==first['restored_end'] and capture.is_file() and sha(capture)==first['actual_snapshot_sha256'],'actual canonical detached continuation and private snapshot')
 final=first['original_end']
 cold_args=['--r218-cold-input='+str(capture),'--r218-cold-sha='+sha(capture),'--r218-cold-end-model='+final['model_sha256'],'--r218-cold-end-ai='+final['ai_sha256'],'--r218-cold-end-cache='+final['cache_sha256'],'--r218-cold-end-dirty='+('1' if final['cache_dirty'] else '0')]
 second=result(run_once(common+cold_args,logs/'witness-cold-process.log',480))
 need(second.get('actual_cold_process') and second['final']==final and second['initial']==first['initial'],'separate new process canonical initial/final equivalence')
 # No actual isolated view mount or slot qualification; first process alone
 # compared true fog continuation, second process proves model/AI continuation.
 base_unchanged()
 after=full(Q);need({k:h for k,h in after.items() if not k.startswith('.godot/')}=={**load(OVER/'expected-source-files.json',over['expected_source_files_sha256']),**audit['actual_new_uid_hashes']} and {k:h for k,h in after.items() if k.startswith('.godot/imported/')}==imports,'source/import unchanged after both native runs')
 dump(STAGE/'qualification-receipt.json',{'pass':True,'actual_parser_import':True,'actual_native_detached_capture':first,'actual_cold_process':second,'actual_uid_audit':audit,'actual_durable_slot':False,'actual_restored_view':False,'web_or_phone':False,'original_unchanged':True,'snapshot_not_retained':True})
finally:
 # The private generated capture exists only during this test, never shared.
 if capture.exists():capture.unlink()
 base_unchanged()
