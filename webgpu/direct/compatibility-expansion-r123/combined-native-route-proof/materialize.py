from pathlib import Path
import os,sys,hashlib,json,shutil
S=Path('/workspace/scratch/539b1a9434de')
BASE=S/'vc-r120-four-fixed-worker-native-scope-private-source'
R=Path('/tmp/vc-r122-prep/native-combined-route-source')
D=Path(__file__).parent
assert len(sys.argv)==2,'destination new isolated scratch directory required'
OUT=Path(sys.argv[1]).resolve(); assert OUT.is_relative_to(S) and OUT!=BASE and not OUT.exists()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(BASE/'actual-full-files.json')=='5c4c46c66a186b623577979758796d3e560612364a545cd6603877445f3075f9'
assert sha(BASE/'actual-import-files.json')=='4aa22f415c191051b2928e56bd60ed04e8c934f283640b661c185b256fc26628'
assert sha(BASE/'actual-native-receipt.json')=='b8d8559b66b3e746a8192a1fce89316ac7da867a25910319573d8eba73bf2558'
assert sha(R/'source-receipt.json')=='de324832435404bfd50908cdb56d2ce9bedf2b656d4334cbd31fd4bf82c6d3b4'
assert sha(R/'SHA256SUMS')=='cf06a7e7cb0c9b4df4bf715e4522867130e35f29a455daafa9db0e2b398654b9'
base=json.loads((BASE/'actual-full-files.json').read_text())
imports=json.loads((BASE/'actual-import-files.json').read_text())
o=json.loads((R/'source-receipt.json').read_text())['files']
for n,h in base.items(): assert sha(BASE/'project'/n)==h,n
for n,h in imports.items():assert base[n]==h,n
for n,r in o.items():
 assert sha(R/'overlay'/n)==r['new_sha256'],n
 assert (base.get(n) if n in base else None)==r['old_sha256'],n
# Only genuine immutable binary imported data or raw art files are hardlinked.
# All mutable script/config/cache metadata copied independently. No import run.
hardlinks=[];copied=0
OUT.mkdir(); project=OUT/'project';project.mkdir()
src=BASE/'project'
for n,h in base.items():
 p=src/n;q=project/n
 assert p.is_file() and not p.is_symlink(),n
 if n in o:continue
 q.parent.mkdir(parents=True,exist_ok=True)
 hard=(n.startswith('art/') and p.suffix.lower() in {'.bin','.glb','.jpg','.jpeg','.png','.webp','.gltf','.otf','.ttf','.ogg','.wav'}) or (n.startswith('.godot/imported/') and p.suffix in {'.ctex','.scn','.res','.fontdata'})
 if hard:
  os.link(p,q);hardlinks.append(n)
 else:
  copied+=p.stat().st_size;assert copied<=55_000_000,'copy cap'
  shutil.copyfile(p,q)
for n,r in o.items():
 q=project/n;q.parent.mkdir(parents=True,exist_ok=True)
 assert not q.exists(),n
 shutil.copyfile(R/'overlay'/n,q)
 copied+=q.stat().st_size;assert copied<=55_000_000,'copy cap'
 assert sha(q)==r['new_sha256'],n
router=project/'frontier_r121_native_match_router.gd'
original=router.read_bytes();assert sha(router)=='7f7a6f760d1980ffbfd2bcd5e07e601feef613e02400d8a3d6ae2c5f3ea64631'
old=b'const ADMITTED:Dictionary={4:true}'
new=b'const ADMITTED:Dictionary={2:true,4:true,6:true}'
assert original.count(old)==1
router.write_bytes(original.replace(old,new,1))
assert router.read_bytes().replace(new,old,1)==original
fixture=D/'proof_r123_combined_native_routes.gd'
shutil.copyfile(fixture,OUT/fixture.name)
for sub in ['cache','config','data','tmp']:(OUT/sub).mkdir()
after={str(p.relative_to(project)):sha(p) for p in project.rglob('*') if p.is_file()}
rec={'schema':'vc-r123-combined-native-proof-materialization/1','base_full_sha256':sha(BASE/'actual-full-files.json'),'base_import_sha256':sha(BASE/'actual-import-files.json'),'overlay_receipt_sha256':sha(R/'source-receipt.json'),'private_admission_original_sha256':'7f7a6f760d1980ffbfd2bcd5e07e601feef613e02400d8a3d6ae2c5f3ea64631','private_admission_fixture_sha256':sha(router),'fixture_sha256':sha(OUT/fixture.name),'exact_admission_single_reversible_change':True,'copied_bytes':copied,'immutable_hardlinks':hardlinks,'actual_source_files':after,'public':False,'export_allowed':False}
(OUT/'materialization.json').write_text(json.dumps(rec,indent=2,sort_keys=True)+'\n')
print('private source ready',len(after),'files',copied,'copied bytes; actual runtime not executed')
