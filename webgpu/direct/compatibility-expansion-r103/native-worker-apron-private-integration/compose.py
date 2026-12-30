from pathlib import Path
import hashlib,json,sys,shutil
D=Path(__file__).resolve().parent
B=D.parent/'vc-r102-four-lush-continuous-private-source'
A=D.parent/'vc-r102-native-worker-silhouette'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def hashbytes(b):return hashlib.sha256(b).hexdigest()
EXPECTED={'source-receipt.json':'259f532b1698591a94eb099561e4c63309b3d9a8bff3809720e57d767f47c418','pre-import-source-files.json':'3333529420ad363360a065fd3213a5a47b637e8ceef56e5bf78be6fb7acd1e9d','pre-import-import-files.json':'e8c8133c0c90adec8920a1188743d92e9d358c7d25f5261de23ac1ad242a4c2e'}
for p,h in EXPECTED.items():assert sha(B/p)==h
assert sha(A/'receipt.json')=='cbe7ffb7d6780c413d3e0c9139ab7e7e02d98c8c41df289c5c03afd5c69fabf8'
assert sha(A/'retained-payload-check.json')=='04e31e4dd6e25dfedaff1cb7fd0b8ad4c590378856c7960f02fa1b385fe62a06'
BASE=json.loads((B/'pre-import-source-files.json').read_text()); IMPORT=json.loads((B/'pre-import-import-files.json').read_text())
def verify(project,rows):
 for p,h in rows.items():
  f=project/p;assert f.is_file() and not f.is_symlink() and sha(f)==h,('exact base mismatch',p)
def inventory(project):
 return {p.relative_to(project).as_posix():sha(p) for p in project.rglob('*') if p.is_file() and '.godot' not in p.relative_to(project).parts}
mode=sys.argv[1] if len(sys.argv)>1 else 'audit'
if mode=='audit':
 verify(B/'project',BASE);verify(B/'project',IMPORT);print('EXACT R102 SOURCE/IMPORT AUDIT',len(BASE),len(IMPORT));raise SystemExit
assert mode in ['palette','private-apron'] and len(sys.argv)==3
P=Path(sys.argv[2]).resolve()
assert P!=(B/'project').resolve() and P.is_dir()
verify(P,BASE);verify(P,IMPORT)
assert inventory(P)==BASE,'unexpected source files'
for name in ['frontier_r83_native_worker_detail.gd','export_presets.cfg']:
 assert (P/name).stat().st_nlink==1,'refuse write on hardlinked source'
receipt=json.loads((A/'receipt.json').read_text())
helper=A/('frontier_r83_native_worker_detail.palette.gd' if mode=='palette' else 'frontier_r83_native_worker_detail.apron-private-pilot.gd')
assert sha(helper)==receipt['palette_only_sha256' if mode=='palette' else 'private_apron_pilot_helper_sha256']
(P/'frontier_r83_native_worker_detail.gd').write_bytes(helper.read_bytes())
if mode=='private-apron':
 target=P/'art/native-r102-worker';assert not target.exists();target.mkdir()
 for path,key in [('r102-vinish-apron-rest-fit.glb','private_apron_asset_sha256'),('SOURCE-CREDITS.md','credit_sha256'),('apron-rest-fit-receipt.json','private_apron_rest_fit_receipt_sha256')]:
  assert sha(A/path)==receipt[key];shutil.copyfile(A/path,target/path)
 p=P/'export_presets.cfg';s=p.read_text();assert s.count('include_filter="')==1
 s=s.replace('include_filter="','include_filter="art/native-r102-worker/SOURCE-CREDITS.md,art/native-r102-worker/apron-rest-fit-receipt.json,')
 # External fixture is intentionally never inside project; defense in depth.
 assert s.count('exclude_filter="')==1;s=s.replace('exclude_filter="','exclude_filter="proof_r103_apron_motion_external.gd,proof_r103_apron_motion_external.gd.uid,')
 p.write_text(s)
actual=inventory(P);changes={k:[BASE.get(k),actual[k]] for k in actual if BASE.get(k)!=actual[k]};assert len(changes)==(1 if mode=='palette' else 5)
verify(P,IMPORT)
out=P.parent/'r103-apron-composition-receipt.json';out.write_text(json.dumps({'schema':'vc-r103-apron-composition/1','mode':mode,'base':EXPECTED,'changes':changes,'inherited_imports':len(IMPORT),'actual_import':False,'actual_runtime':False,'actual_raster':False,'private_apron_admitted':False},indent=2)+'\n')
print(out,sha(out))
