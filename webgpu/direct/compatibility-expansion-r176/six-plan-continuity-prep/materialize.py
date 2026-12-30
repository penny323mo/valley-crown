"""Future independent source-only materialization; engine is not invoked here."""
from pathlib import Path
import hashlib,json,os,sys,shutil
D=Path(__file__).resolve().parent;W=D.parent;B=W/'vc-r165-six-ordinary-paid-growth-actual';P=B/'project';R=W/'vc-r165-six-native-economy-diagnosis'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p,h=None):
 if h:assert sha(p)==h,p
 return json.loads(p.read_text())
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def scan(p):
 out={}
 for f in p.rglob('*'):
  assert not f.is_symlink(),f
  if f.is_file():out[str(f.relative_to(p))]=sha(f)
 return out
def raw(n):
 p=Path(n);return p.parts[0] in {'art','ui','audio','fonts'} and p.suffix.lower() in {'.glb','.bin','.png','.jpg','.jpeg','.webp','.ogg','.wav','.ttf','.otf','.woff','.woff2'}
r=read(D/'source-receipt.json','2edfc86250bd02b87d3df18641da5abd59facc464c7e25ed38a3f902b6517076')
a=read(B/'actual-native-receipt.json','fde8759e5f4d9c85e8ee250fa681de7a5e5958a72ecb4123df750b12f520eee3')
assert a['verdict']=='PASS' and not a['source_errors'] and not a['source_diff'] and not a['import_diff'] and a['source_recipe_sha256']==r['prior_R165_source_receipt_sha256']
assert sha(B/'native.log')==a['native_log_sha256']
assert sha(B/'actual-native-receipt.json')==r['prior_actual_R165_native_pass_sha256']
assert sha(B/'native.log')==r['prior_actual_R165_native_log_sha256']
base=read(R/'r157_r164-R165-source-files.json','5270a4e7337e4f9f65627cfdb180b49ce42628efc780e1d4a2422d043e024d17')
imports=read(W/'vc-r157-all-map-native-prep/expected-import-files.json','3ca7d6771121d1f2648501cab08d2ffae97645125927b78e39d01d6e1fad253b')
expected=read(D/'r165_actual-R176-source-files.json',r['variants']['r165_actual']['source_sha256'])
assert expected==base|{n:x['sha256'] for n,x in r['overlay'].items()}
for n,z in r['base_pins'].items():assert base[n]==z and sha(P/n)==z,n
actual=scan(P)
assert {n:z for n,z in actual.items() if not n.startswith('.godot/')}==base
assert {n:z for n,z in actual.items() if n.startswith('.godot/imported/')}==imports
O=Path(sys.argv[1]).resolve();assert O.is_relative_to(W) and O.name.startswith('vc-r176-') and not O.exists()
for n,x in r['overlay'].items():assert sha(D/n)==x['sha256'] and base[n]==x['before_sha256']
files={n:z for n,z in actual.items() if not n.startswith('.godot/exported/')}
copy_bytes=sum((P/n).stat().st_size for n in files if n not in r['overlay'] and not raw(n))+sum((D/n).stat().st_size for n in r['overlay'])
assert shutil.disk_usage(W).free>copy_bytes+64*1024*1024,'insufficient independent mutable/import copy disk'
O.mkdir();Q=O/'project';Q.mkdir();links=[]
for n in files:
 if n in r['overlay']:continue
 src=P/n;dst=Q/n;dst.parent.mkdir(parents=True,exist_ok=True)
 if raw(n):os.link(src,dst);links.append(n)
 else:shutil.copy2(src,dst);assert not os.path.samefile(src,dst)
for n in r['overlay']:
 dst=Q/n;assert not dst.exists();shutil.copy2(D/n,dst)
assert scan(P)==actual
assert scan(Q)==files|{n:x['sha256'] for n,x in r['overlay'].items()}
for n in ['cache','config','data','home','tmp']:(O/n).mkdir()
fixture=D/'proof_r176_parallel_sustainable_plan.gd';assert sha(fixture)==r['fixture_sha256'];shutil.copy2(fixture,O/fixture.name)
save(O/'base-full-files.json',actual)
save(O/'materialization.json',{'schema':'vc-r176-exact-R165-actual-native-pass-based-materialization/1','source_recipe_sha256':sha(D/'source-receipt.json'),'source_sha256':r['variants']['r165_actual']['source_sha256'],'import_sha256':sha(W/'vc-r157-all-map-native-prep/expected-import-files.json'),'prior_actual_R165_native_pass_sha256':sha(B/'actual-native-receipt.json'),'base_full_sha256':sha(O/'base-full-files.json'),'source_count':len(expected),'import_count':len(imports),'immutable_raw_links':links,'all_imports_independently_copied':True,'independent_copy_bytes':copy_bytes,'actual_runtime':False,'public':False})
print('R176 distinct native materialized',len(expected),len(imports),copy_bytes)
