"""Future isolated R160 pre-import project only. Does not import/run Godot."""
from pathlib import Path
import hashlib,json,sys,os,tempfile,shutil
D=Path(__file__).resolve().parent;W=D.parent
B=W/'vc-r160-integrated-product-slate-source-prep';R=W/'vc-r157-all-map-native-prep';T=W/'vc-r158-native-direct-mode-title-prep'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p,h):assert sha(p)==h,p;return json.loads(p.read_text())
def scan(p):
 out={}
 for f in p.rglob('*'):
  assert not f.is_symlink(),f
  if f.is_file():out[str(f.relative_to(p))]=sha(f)
 return out
assert len(sys.argv)==2
Q=Path(sys.argv[1]).resolve();P=Q/'project';assert Q.is_relative_to(W) and Q!=W and P.is_dir()
assert Q.name.startswith('vc-r162-') and not (Q/'r162-source-applied.json').exists()
r=read(D/'receipt.json','3909ef0308430aac079d38f1be935f16802e5fa3bc1f164f89e69be6d712240d')
b=read(B/'receipt.json',r['base_R160_receipt_sha256']);read(R/'source-receipt.json',r['base_R157_receipt_sha256']);read(T/'source-receipt.json',r['base_R158_receipt_sha256'])
before=read(B/'expected-pre-import-full-files.json',b['expected_pre_import_full_files_sha256'])
after=read(D/'expected-pre-import-full-files.json',r['expected_pre_import_full_sha256'])
assert scan(P)==before,'R160 exact distinct pre-import project required'
assert after==before|{n:x['after'] for n,x in r['new_overlay'].items()}
for n,x in r['new_overlay'].items():
 p=D/'overlay'/n;assert sha(p)==x['after'] and p.stat().st_size==x['bytes'] and before.get(n)==x['before'],n
for n,x in r['new_overlay'].items():
 p=D/'overlay'/n;dst=P/n;dst.parent.mkdir(parents=True,exist_ok=True)
 fd,temp=tempfile.mkstemp(prefix='.r162-overlay-',dir=dst.parent)
 try:
  with os.fdopen(fd,'wb') as o,p.open('rb') as i:shutil.copyfileobj(i,o)
  assert sha(Path(temp))==x['after']
  os.replace(temp,dst) # do not overwrite shared inode
 finally:
  if os.path.exists(temp):os.unlink(temp)
assert scan(P)==after
out={'schema':'vc-r162-pre-import-overlay-applied/1','source_recipe_sha256':sha(D/'receipt.json'),'source_sha256':r['expected_source_sha256'],'full_sha256':r['expected_pre_import_full_sha256'],'actual_import':False,'actual_runtime':False,'actual_browser':False,'public':False}
(Q/'r162-source-applied.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
print('R162 applied exact source-only',r['expected_source_count'],r['expected_pre_import_full_count'])
