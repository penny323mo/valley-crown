"""Source recipe only; actual invocation belongs to root. Never starts Godot."""
from pathlib import Path
import hashlib,json,shutil,os,sys,re
D=Path(__file__).resolve().parent;W=D.parent
PIN='97fe0ba9f7735b28c4821aef6472d85344effa070b715535c68824d2f3bebd3d'
R='frontier_r121_native_match_router.gd'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p,h=None):
 if h:assert sha(p)==h,p
 return json.loads(p.read_text())
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def scan(p):
 out={}
 for f in p.rglob('*'):
  assert not f.is_symlink(),f
  if f.is_file():out[str(f.relative_to(p))]=sha(f)
 return out
def split(x):return {k:v for k,v in x.items() if not k.startswith('.godot/')},{k:v for k,v in x.items() if k.startswith('.godot/imported/')}
def raw(k):
 p=Path(k);return p.parts[0] in {'art','ui','audio','fonts'} and p.suffix.lower() in {'.glb','.bin','.png','.jpg','.jpeg','.webp','.ogg','.wav','.ttf','.otf','.woff','.woff2'}
def main():
 assert len(sys.argv)==3 and sys.argv[1] in ('prepare','post-import')
 mode=sys.argv[1];O=Path(sys.argv[2]).resolve();Q=O/'project'
 receipt=read(D/'source-receipt.json',PIN);P=Path(receipt['base'])
 assert O.is_relative_to(W) and O!=W and not O.is_relative_to(P.parent) and not P.is_relative_to(O)
 bi=read(P.parent/'actual-import-receipt.json',receipt['base_actual_import_receipt_sha256'])
 assert sha(P.parent/'source-receipt.json')==receipt['base_source_receipt_sha256']
 old=read(P.parent/'actual-full-files.json',receipt['base_full_sha256'])
 source=read(P.parent/'actual-source-files.json',receipt['base_source_sha256'])
 imports=read(P.parent/'actual-import-files.json',receipt['base_import_sha256'])
 target=read(D/'expected-pre-import-full-files.json',receipt['expected_pre_import_full_sha256'])
 ts=read(D/'expected-source-files.json',receipt['expected_source_sha256'])
 ti=read(D/'expected-import-files.json',receipt['expected_import_sha256'])
 row=receipt['changed_source'][R]
 assert split(old)==(source,imports) and split(target)==(ts,ti) and ti==imports and old[R]==row['before'] and sha(D/'overlay'/R)==row['after'] and target==old|{R:row['after']}
 assert scan(P)==old and all(sha(P/k)==h for k,h in receipt['unchanged_critical_paths'].items())
 for rel,h in receipt['prior_actual_receipt_pins'].items():read(W/rel,h)
 if mode=='prepare':
  assert not O.exists() and O.parent.is_dir() and P.stat().st_dev==O.parent.stat().st_dev
  need=sum((P/k).stat().st_size for k in old if not raw(k))+64*1024*1024
  assert shutil.disk_usage(O.parent).free>need,'HOLD disk headroom; preserve prior sources'
  O.mkdir();Q.mkdir()
  links=[]
  for k in old:
   src=P/k;dst=Q/k;dst.parent.mkdir(parents=True,exist_ok=True)
   if k==R:shutil.copyfile(D/'overlay'/R,dst)
   elif raw(k):os.link(src,dst);links.append(k)
   else:shutil.copy2(src,dst)
  assert scan(Q)==target and scan(P)==old
  assert all(not os.path.samefile(P/k,Q/k) for k in old if not raw(k))
  assert all(os.path.samefile(P/k,Q/k) for k in links)
  for name,ledger in [('full',target),('source',ts),('import',ti)]:dump(O/f'pre-import-{name}-files.json',ledger)
  dump(O/'source-receipt.json',{'schema':'vc-r209-private-duel-materialized/1','route_overlay_sha256':PIN,'actual_source_materialized':True,'actual_import':False,'actual_native':False,'actual_export':False,'actual_browser':False,'public':False,'web_admission':[2,4],'original_r204_unchanged':True,'independent_mutable':True,'linked_immutable_count':len(links),'source_files_sha256':sha(O/'pre-import-source-files.json'),'import_files_sha256':sha(O/'pre-import-import-files.json'),'full_files_sha256':sha(O/'pre-import-full-files.json')})
  print('R209_ACTUAL_SOURCE_MATERIALIZED',sha(O/'source-receipt.json'));return
 sr=read(O/'source-receipt.json');assert sr['route_overlay_sha256']==PIN and sr['actual_source_materialized'] and not sr['actual_import']
 log=O/'actual-import.log';exitp=O/'actual-import.exit'
 assert exitp.read_text().strip()=='0' and 'Godot Engine v4.6.3.stable.official.7d41c59c4' in log.read_text() and not re.search(r'(?m)^\s*(?:SCRIPT ERROR|SHADER ERROR|ERROR):',log.read_text()),'HOLD exact clean actual engine import'
 final=scan(Q);fs,fi=split(final);assert fs==ts and fi==ti,'HOLD new/mutated source or import bytes'
 assert scan(P)==old and all(not os.path.samefile(P/k,Q/k) for k in old if not raw(k)) and all(os.path.samefile(P/k,Q/k) for k in old if raw(k))
 for name,ledger in [('full',final),('source',fs),('import',fi)]:dump(O/f'actual-{name}-files.json',ledger)
 dump(O/'actual-import-receipt.json',{'schema':'vc-r209-native-private-duel-actual-import/1','route_overlay_sha256':PIN,'actual_source_receipt_sha256':sha(O/'source-receipt.json'),'actual_import_exit':0,'raw_log_sha256':sha(log),'source_files_sha256':sha(O/'actual-source-files.json'),'import_files_sha256':sha(O/'actual-import-files.json'),'full_files_sha256':sha(O/'actual-full-files.json'),'source_count':len(fs),'import_count':len(fi),'full_count':len(final),'actual_new_sidecars':[],'changed_imports':{},'web_admission':[2,4],'actual_native':False,'actual_export':False,'actual_browser':False,'public':False})
 print('R209_ACTUAL_IMPORT_FROZEN',sha(O/'actual-import-receipt.json'))
if __name__=='__main__':main()
