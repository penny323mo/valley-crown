from pathlib import Path
import json,hashlib,shutil,os,sys
S=Path('/workspace/scratch/539b1a9434de');D=Path(__file__).resolve().parent
B=S/'vc-r128-current-R127-combined-native-actual';P=B/'project'
A=S/'vc-r127-four-native-quality-hud-private-source';R128=Path('/tmp/vc-r128-prep/combined-current-import-native')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,j):p.write_text(json.dumps(j,sort_keys=True,indent=2)+'\n')
assert len(sys.argv)==2
O=Path(sys.argv[1]).resolve();assert O.is_relative_to(S) and not O.exists()
assert sha(D/'source-receipt.json')=='72dbd573256235ef344927f5035c508e6657f0be346a6afb28699d65c81fad32'
R=json.loads((D/'source-receipt.json').read_text())
assert sha(B/'actual-native-receipt.json')==R['prior_native_receipt_sha256']
assert sha(R128/'expected-private-native-source-files.json')==R['prior_current_source_sha256']
assert sha(A/'actual-import-files.json')==R['prior_import_sha256']
assert sha(D/'expected-source-files.json')==R['expected_source_sha256']
base=json.loads((R128/'expected-private-native-source-files.json').read_text());imports=json.loads((A/'actual-import-files.json').read_text());expected=json.loads((D/'expected-source-files.json').read_text())
assert (len(base),len(imports),len(expected))==(2443,788,2448)
full={str(p.relative_to(P)):sha(p) for p in P.rglob('*') if p.is_file()}
assert {n:h for n,h in full.items() if not n.startswith('.godot/')}==base
assert all(full.get(n)==h for n,h in imports.items())
for role,row in R['receipts'].items():assert sha(S/row['folder']/'source-receipt.json')==row['sha256']
for n,r in R['overlay'].items():
 p=S/r['folder']/n
 assert sha(p)==r['after_sha256'] and p.stat().st_size==r['bytes'] and base.get(n)==r['before_sha256'] and expected[n]==r['after_sha256']
assert len(R['overlay'])==7 and {n for n in R['overlay'] if n in base}=={'frontier_r46_parallel_fronts_view.gd','frontier_r46_parallel_fronts_ai.gd'}
def immutable(n,p):return (n.startswith('art/') and p.suffix.lower() in {'.bin','.glb','.jpg','.jpeg','.png','.webp','.gltf','.otf','.ttf','.ogg','.wav'}) or (n.startswith('.godot/imported/') and p.suffix in {'.ctex','.scn','.res','.fontdata'})
files={n:P/n for n in full if not n.startswith('.godot/exported/')}
forecast=sum(p.stat().st_size for n,p in files.items() if n not in R['overlay'] and not immutable(n,p))+sum(r['bytes'] for r in R['overlay'].values())
assert forecast==R['estimated_independent_copy_bytes'] and forecast<55_000_000
O.mkdir();q=O/'project';q.mkdir();copied=0;links=[]
for n,p in files.items():
 if n in R['overlay']:continue
 dst=q/n;dst.parent.mkdir(parents=True,exist_ok=True)
 assert p.is_file() and not p.is_symlink()
 if immutable(n,p):os.link(p,dst);links.append(n)
 else:shutil.copy2(p,dst);copied+=p.stat().st_size
for n,r in R['overlay'].items():
 p=S/r['folder']/n;dst=q/n;assert not dst.exists();shutil.copy2(p,dst);copied+=p.stat().st_size
assert copied==forecast
for n,h in {**expected,**imports}.items():assert sha(q/n)==h,n
assert sha(q/'frontier_r121_native_match_router.gd')==R['prior_router_sha256']
router=(q/'frontier_r121_native_match_router.gd').read_text();assert 'const NATIVE_ADMITTED:Dictionary={2:true,4:true,6:true}' in router and 'const WEB_ADMITTED:Dictionary={4:true}' in router
for role,name in [('art','proof_r142_six_native_art.gd'),('ai','proof_r135_parallel_paid_growth.gd')]:
 p=S/R['receipts'][role]['folder']/name;assert sha(p)==R['receipts'][role]['fixture_sha256'];shutil.copy2(p,O/name)
for name in ['cache','config','data','tmp']:(O/name).mkdir()
save(O/'base-full-files.json',full)
save(O/'materialization.json',{'schema':'vc-r144-six-private-native-materialization/1','source_recipe_sha256':sha(D/'source-receipt.json'),'source_sha256':R['expected_source_sha256'],'base_full_sha256':sha(O/'base-full-files.json'),'actual_source_count':len(expected),'actual_import_count':len(imports),'copied_bytes':copied,'immutable_hardlinks':links,'private_native_admitted':[2,4,6],'web_admitted':[4],'actual_runtime':False,'public':False})
print('R144 exact private six native source materialized; source',len(expected),'imports',len(imports),'independent bytes',copied)
