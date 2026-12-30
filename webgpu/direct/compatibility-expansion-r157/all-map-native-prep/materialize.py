from pathlib import Path
import json,hashlib,os,shutil,sys
S=Path('/workspace/scratch/539b1a9434de');D=Path(__file__).resolve().parent;P=S/'vc-r144-six-hd-paid-growth-native-actual/project'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,j):p.write_text(json.dumps(j,sort_keys=True,indent=2)+'\n')
assert len(sys.argv)==2
O=Path(sys.argv[1]).resolve();assert O.is_relative_to(S) and not O.exists()
assert sha(D/'source-receipt.json')=='04787cd76f221d8b5b61c40654dc123b89acae90b38545c270ba3ea2704d5f53'
R=json.loads((D/'source-receipt.json').read_text())
for n,h in R['pins'].items():assert sha(S/n)==h,n
for n,k in [('base-full-files.json','base_full_sha256'),('expected-source-files.json','expected_source_sha256'),('expected-import-files.json','expected_import_sha256')]:assert sha(D/n)==R[k]
base=json.loads((D/'base-full-files.json').read_text());expected=json.loads((D/'expected-source-files.json').read_text());imports=json.loads((D/'expected-import-files.json').read_text())
actual={str(p.relative_to(P)):sha(p) for p in P.rglob('*') if p.is_file()}
assert base==actual
assert (len(expected),len(imports))==(2450,788)
for n,v in R['overlay'].items():
 p=S/v['folder']/n;assert sha(p)==v['sha256'] and p.stat().st_size==v['bytes'] and base.get(n)==v['before_sha256'] and expected[n]==v['sha256']
def immutable(n,p):return (n.startswith('art/') and p.suffix.lower() in {'.bin','.glb','.jpg','.jpeg','.png','.webp','.gltf','.otf','.ttf','.ogg','.wav'}) or (n.startswith('.godot/imported/') and p.suffix in {'.ctex','.scn','.res','.fontdata'})
O.mkdir();q=O/'project';q.mkdir();copied=0;links=[]
for n in base:
 if n in R['overlay'] or n.startswith('.godot/exported/'):continue
 p=P/n;assert p.is_file() and not p.is_symlink()
 dst=q/n;dst.parent.mkdir(parents=True,exist_ok=True)
 if immutable(n,p):os.link(p,dst);links.append(n)
 else:shutil.copy2(p,dst);copied+=p.stat().st_size
for n,v in R['overlay'].items():
 p=S/v['folder']/n;dst=q/n;assert not dst.exists();shutil.copy2(p,dst);copied+=p.stat().st_size
assert copied==R['estimated_independent_copy_bytes']
for n,h in {**expected,**imports}.items():assert sha(q/n)==h,n
assert sha(q/'frontier_r46_parallel_fronts_view.gd')==R['six_art_view_preserved_sha256']
assert sha(q/'frontier_r121_native_match_router.gd')==R['router_sha256']
router=(q/'frontier_r121_native_match_router.gd').read_text()
assert 'const NATIVE_ADMITTED:Dictionary={2:true,4:true,6:true}' in router and 'const WEB_ADMITTED:Dictionary={4:true}' in router
for v in R['fixtures'].values():
 p=S/v['folder']/v['name'];assert sha(p)==v['sha256'];shutil.copy2(p,O/v['name'])
for n in ['cache','config','data','tmp']:(O/n).mkdir()
save(O/'materialization.json',{'schema':'vc-r157-native-private-materialization/1','source_recipe_sha256':sha(D/'source-receipt.json'),'expected_source_sha256':R['expected_source_sha256'],'expected_import_sha256':R['expected_import_sha256'],'actual_source_count':len(expected),'actual_import_count':len(imports),'copied_bytes':copied,'immutable_hardlinks':links,'actual_runtime':False,'public':False,'private_native_admitted':[2,4,6],'web_admitted':[4]})
print('R157 exact private native materialized',len(expected),'sources',len(imports),'imports; independent bytes',copied)
