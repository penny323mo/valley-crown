from pathlib import Path
import os,sys,json,hashlib,shutil
S=Path('/workspace/scratch/539b1a9434de')
B=S/'vc-r127-four-native-quality-hud-private-source';P=B/'project'
D=Path(__file__).parent
assert len(sys.argv)==2
OUT=Path(sys.argv[1]).resolve();assert OUT.is_relative_to(S) and OUT!=B and not OUT.is_relative_to(B) and not OUT.exists()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(D/'source-receipt.json')=='2da1262b14d110c0f2f00fe8d6a3ee973efa896de4087c0133e7311863c489d6'
R=json.loads((D/'source-receipt.json').read_text())
for n,h in R['actual_base_pins'].items():assert sha(B/n)==h,n
full=json.loads((B/'actual-full-files.json').read_text());base=json.loads((B/'actual-source-files.json').read_text());imports=json.loads((B/'actual-import-files.json').read_text())
assert (len(full),len(base),len(imports))==(3280,2405,788)
for n,h in full.items():assert sha(P/n)==h,n
for n,h in {**base,**imports}.items():assert full[n]==h,n
files=R['overlay_files']
for n,r in files.items():
 assert sha(D/'overlay'/n)==r['after_sha256'],n
 assert base.get(n)==r['before_sha256'],n
# No copy until exact pins and forecast checked. Hardlink only immutable
# actual binary source/import data; independently copy all script/config/
# mutable metadata. No --editor, no imports, no source modifications.
def immutable(n,p):
 return (n.startswith('art/') and p.suffix.lower() in {'.bin','.glb','.jpg','.jpeg','.png','.webp','.gltf','.otf','.ttf','.ogg','.wav'}) or (n.startswith('.godot/imported/') and p.suffix in {'.ctex','.scn','.res','.fontdata'})
forecast=sum((P/n).stat().st_size for n in full if n not in files and not immutable(n,P/n))+sum(r['bytes'] for r in files.values())
assert forecast<=55_000_000,forecast
OUT.mkdir();project=OUT/'project';project.mkdir();links=[];copied=0
for n,h in full.items():
 if n in files:continue
 p=P/n;q=project/n;assert p.is_file() and not p.is_symlink(),n
 q.parent.mkdir(parents=True,exist_ok=True)
 if immutable(n,p):
  os.link(p,q);links.append(n)
 else:shutil.copyfile(p,q);copied+=p.stat().st_size
for n,r in files.items():
 q=project/n;q.parent.mkdir(parents=True,exist_ok=True)
 assert not q.exists(),n
 shutil.copyfile(D/'overlay'/n,q)
 assert sha(q)==r['after_sha256'],n
 copied+=q.stat().st_size
assert copied==forecast and copied<=55_000_000
router=project/'frontier_r121_native_match_router.gd'
assert sha(router)==R['default_router_sha256']
original=router.read_bytes();old=b'const NATIVE_ADMITTED:Dictionary={4:true}';private=b'const NATIVE_ADMITTED:Dictionary={2:true,4:true,6:true}'
assert original.count(old)==1 and original.count(b'const WEB_ADMITTED:Dictionary={4:true}')==1
router.write_bytes(original.replace(old,private,1))
assert router.read_bytes().replace(private,old,1)==original and sha(router)==R['private_native_router_sha256']
exp=json.loads((D/'expected-private-native-source-files.json').read_text())
assert sha(D/'expected-private-native-source-files.json')==R['expected_private_native_source_sha256']
actual={str(p.relative_to(project)):sha(p) for p in project.rglob('*') if p.is_file() and not str(p.relative_to(project)).startswith('.godot/')}
assert actual==exp,([n for n,h in exp.items() if actual.get(n)!=h][:10],list(set(actual)-set(exp))[:10])
for n,h in imports.items():assert sha(project/n)==h,n
fixture=D/'proof_r127_current_quality_native_routes.gd';assert sha(fixture)==R['fixture_sha256']
shutil.copyfile(fixture,OUT/fixture.name)
for sub in ['cache','config','data','tmp']:(OUT/sub).mkdir()
rec={'schema':'vc-r128-current-R127-combined-private-native-materialization/1','base_pins':R['actual_base_pins'],'source_recipe_sha256':sha(D/'source-receipt.json'),'expected_private_source_sha256':R['expected_private_native_source_sha256'],'actual_private_source_count':len(actual),'actual_import_count':len(imports),'actual_private_router_sha256':sha(router),'native_only_private_admission':[2,4,6],'web_admitted':[4],'exact_one_line_private_admission':True,'fixture_sha256':sha(OUT/fixture.name),'copied_bytes':copied,'immutable_hardlinks':links,'public':False,'actual_runtime':False,'export_allowed':False}
(OUT/'materialization.json').write_text(json.dumps(rec,indent=2,sort_keys=True)+'\n')
print('Exact actual current R127 private native candidate source ready:',len(actual),'source',len(imports),'imports',copied,'copied bytes, actual runtime not yet attempted')
