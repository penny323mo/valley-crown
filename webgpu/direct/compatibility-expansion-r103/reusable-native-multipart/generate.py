"""Reusable exact private native stage multipart generator. Source text only."""
from pathlib import Path
import argparse,hashlib,json,re,shutil
D=Path(__file__).parent
CHUNK=8*1024*1024
def need(ok,msg):
 if not ok:raise ValueError(msg)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def pin(p):return {'bytes':p.stat().st_size,'sha256':sha(p)}
def load(p):return json.loads(p.read_text())
def safe(n):return isinstance(n,str) and re.fullmatch(r'[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*',n) is not None and all(x not in ('.','..') for x in n.split('/'))
def exact_tree(root,files,exclude=()):
 need(isinstance(files,dict) and all(safe(n) for n in files),'exact safe file inventory')
 actual={p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()}
 need(actual==set(files)|set(exclude),'exact tree closure')
 for n,p in files.items():
  f=root/n;need(f.is_file() and not f.is_symlink() and f.resolve().is_relative_to(root.resolve()) and pin(f)=={'bytes':p['bytes'],'sha256':p['sha256']},'exact file '+n)
def stage_check(a):
 S=a.stage.resolve();E=a.export.resolve();N=a.native_receipt.resolve();F=a.source_receipt.resolve()
 need(sha(S/'stage-receipt.json')==a.stage_sha,'explicit exact stage receipt SHA')
 sr=load(S/'stage-receipt.json');er=load(E/'export-receipt.json');nr=load(N);fr=load(F)
 need(re.fullmatch(r'vc-r[0-9]+-native-only-stage-receipt/1',sr['schema']) and sr.get('private') is True and sr.get('public') is False and sr.get('browser') is False and sr.get('native_only_private') is True,'compatible actual private stage scope')
 need(sha(E/'export-receipt.json')==sr['actual_export_sha256'] and er.get('actual_export') is True and er.get('browser') is False and er.get('public') is False and er.get('native_only_private') is True and er['pack_sha256']==sr['pack_sha256'],'actual export receipt linked')
 need(sha(E/'export.log')==er['raw_sha256'] and (E/'export.exit').read_text().strip()=='0','actual export log/exit')
 need(sha(N)==sr['actual_native_art_proof_sha256'] and nr.get('actual_native_run') is True and nr.get('actual_native_exit')==0 and nr.get('actual_project_bytes_unchanged') is True and nr.get('actual_browser') is False and nr.get('public') is False and nr.get('actual',{}).get('pass') is True and nr.get('actual',{}).get('failures')==[],'actual native source receipt linked and passed; held/unknown schema not admitted')
 need(sha(a.native_log)==nr['raw_native_log_sha256'] and a.native_exit.read_text().strip()=='0','actual original native log/exit exact')
 need(sha(F)==er['source_receipt_sha256']==nr['source_receipt_sha256'],'exact common native source receipt link')
 exact_tree(S,sr['files'],('stage-receipt.json',));exact_tree(E/'output',er['files'])
 m=load(S/'native-only-manifest.json')
 release=re.fullmatch(r'vc-r([0-9]+)-private-native-only-stage/1',m['schema']);need(release and m.get('native_only_private') is True and m.get('private') is True and m.get('public') is False and sha(S/'native-only-manifest.json')==sr['manifest_sha256'],'exact source stage manifest')
 P=m['pack'];W=m['wasm'];stem=m['stem'];need(safe(stem) and P['path']==stem+'-'+P['sha256']+'.pck' and W['path']==stem+'.wasm' and P['sha256']==sr['pack_sha256'] and m['native_art_proof_sha256']==sha(N),'exact native manifest contract')
 need(pin(S/P['path'])=={k:P[k] for k in ('bytes','sha256')}==pin(E/'output'/(stem+'.pck')) and pin(S/W['path'])=={k:W[k] for k in ('bytes','sha256')}==pin(E/'output'/W['path']),'exact original pack/WASM in stage/export')
 need(pin(S/(stem+'.js'))==pin(E/'output'/(stem+'.js')) and safe(sr['entry']),'exact unchanged generated engine source')
 for n,v in m['files'].items():need(safe(n) and pin(S/n)==v,'exact manifest runtime '+n)
 return {'stage':str(S),'export':str(E),'native_receipt':str(N),'source_receipt':str(F),'stage_sha256':a.stage_sha,'export_sha256':sha(E/'export-receipt.json'),'native_sha256':sha(N),'source_sha256':sha(F),'native_log_sha256':sha(a.native_log),'release':int(release[1]),'stage_receipt':sr,'manifest':m,'native_scope':{k:v for k,v in sr.get('native_observation_pair',{}).items()},'source_tree_note':'actual stage/export file trees rehashed; original source tree link/native unchanged proof verified via exact receipt, not full original project tree reread'}
def split_dry(S,O,artifact,kind,source_stage_sha):
 p=S/artifact['path'];need(artifact['bytes']<=256*1024*1024,'bounded artifact; larger requires separate transport policy')
 total=hashlib.sha256();rows=[];offset=0
 with p.open('rb') as f:
  while (b:=f.read(CHUNK)):
   x=hashlib.sha256(b).hexdigest();i=len(rows)
   rows.append({'index':i,'offset':offset,'bytes':len(b),'sha256':x,'path':f'parts/{kind}/{artifact["sha256"]}/part-{i:04d}-{x}.bin'})
   offset+=len(b);total.update(b)
 need(total.hexdigest()==artifact['sha256'] and offset==artifact['bytes'],'actual dry original SHA')
 m={'schema':'vc-r103-immutable-native-multipart/1','kind':kind,'artifact':artifact,'chunk_bytes':CHUNK,'chunk_count':len(rows),'chunks':rows,'source_original_stage_receipt_sha256':source_stage_sha}
 path=O/f'multipart-{kind}-{artifact["sha256"]}.json';path.write_text(json.dumps(m,sort_keys=True,indent=2)+'\n')
 return path
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for n in ('stage','export','native-receipt','source-receipt','native-log','native-exit','out'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--stage-sha',required=True);p.add_argument('--release',type=int,required=True)
 a=p.parse_args();v=stage_check(a);need(a.release>v['release'],'distinct future transport revision')
 out=a.out.resolve();need(not out.exists() and out.parent.is_dir() and not out.is_relative_to(Path(v['stage'])),'fresh independent dry output')
 O=out/'overlay';(O/'runtime').mkdir(parents=True)
 shutil.copy2(D/'multipart-template.mjs',O/'runtime/r103-multipart-artifact.mjs')
 split_dry(Path(v['stage']),O,v['manifest']['pack'],'pck',v['stage_sha256'])
 from build_sources import build
 build(v,O,a.release)
if __name__=='__main__':main()
