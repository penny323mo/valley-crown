from pathlib import Path
import hashlib,json,os,shutil,sys
D=Path(__file__).resolve().parent;W=D.parent;B=W/'vc-r157-all-map-native-actual';P=B/'project';R0=W/'vc-r157-all-map-native-prep'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p,h=None):
 if h:assert sha(p)==h,p
 return json.loads(p.read_text())
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def scan(p):
 x={}
 for f in p.rglob('*'):
  assert not f.is_symlink(),f
  if f.is_file():x[str(f.relative_to(p))]=sha(f)
 return x
def raw(n):
 p=Path(n);return p.parts[0] in {'art','ui','audio','fonts'} and p.suffix.lower() in {'.glb','.bin','.png','.jpg','.jpeg','.webp','.ogg','.wav','.ttf','.otf','.woff','.woff2'}
r=read(D/'receipt.json','120ab67cea7fdfd5458712670c32a2776b8a2014edc659d045d89fb902f71581')
f=read(B/'actual-art-native-receipt.json',r['prior_actual_art_hold_sha256']);assert f['verdict']=='HOLD' and f['source_errors']
assert sha(B/'art-native.log')==r['prior_actual_raw_log_sha256']
base=read(R0/'expected-source-files.json','9959edabd25fa7627330a02644b8ebae4af74533cf629676b68bb840505fc177')
imports=read(R0/'expected-import-files.json','3ca7d6771121d1f2648501cab08d2ffae97645125927b78e39d01d6e1fad253b')
expected=read(D/'r157-corrected-source-files.json',r['variants']['r157']['source_sha256'])
assert expected==base|{n:x['after'] for n,x in r['new_overlay'].items()}
actual=scan(P)
assert {n:z for n,z in actual.items() if not n.startswith('.godot/')}==base
assert {n:z for n,z in actual.items() if n.startswith('.godot/imported/')}==imports
O=Path(sys.argv[1]).resolve();assert O.is_relative_to(W) and O.name.startswith('vc-r164-') and not O.exists()
for n,x in r['new_overlay'].items():assert sha(D/'overlay'/n)==x['after'] and base[n]==x['before']
files={n:z for n,z in actual.items() if not n.startswith('.godot/exported/')}
copy_bytes=sum((P/n).stat().st_size for n in files if n not in r['new_overlay'] and not raw(n))+sum((D/'overlay'/n).stat().st_size for n in r['new_overlay'])
assert shutil.disk_usage(W).free>copy_bytes+64*1024*1024
O.mkdir();Q=O/'project';Q.mkdir();links=[]
for n in files:
 if n in r['new_overlay']:continue
 src=P/n;dst=Q/n;dst.parent.mkdir(parents=True,exist_ok=True)
 if raw(n):os.link(src,dst);links.append(n)
 else:shutil.copy2(src,dst);assert not os.path.samefile(src,dst)
for n in r['new_overlay']:
 dst=Q/n;assert not dst.exists();shutil.copy2(D/'overlay'/n,dst)
assert scan(P)==actual
assert scan(Q)==files|{n:x['after'] for n,x in r['new_overlay'].items()}
for n in ['cache','config','data','home','tmp']:(O/n).mkdir()
fixture=D/'proof_r164_duel_native_art.gd';assert sha(fixture)==r['future_fixture_sha256'];shutil.copy2(fixture,O/fixture.name)
save(O/'base-full-files.json',actual)
save(O/'materialization.json',{'schema':'vc-r164-exact-R157-actual-source-corrected-materialization/1','source_recipe_sha256':sha(D/'receipt.json'),'source_sha256':r['variants']['r157']['source_sha256'],'import_sha256':sha(R0/'expected-import-files.json'),'prior_actual_art_hold_sha256':sha(B/'actual-art-native-receipt.json'),'base_full_sha256':sha(O/'base-full-files.json'),'source_count':len(expected),'import_count':len(imports),'immutable_raw_links':links,'all_imports_independently_copied':True,'independent_copy_bytes':copy_bytes,'actual_runtime':False,'public':False})
print('R164 distinct native materialized',len(expected),len(imports),copy_bytes)
