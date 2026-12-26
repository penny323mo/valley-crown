"""Hosted exact old materialized inputs to distinct new runtime, licensed assets and R220 private site."""
from pathlib import Path
import hashlib,json,shutil,subprocess,sys,os
D=Path(__file__).resolve().parent;old,new=map(Path,sys.argv[1:]);assert os.environ.get('GITHUB_ACTIONS')=='true' and not new.exists();new.mkdir()
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();J=lambda p:json.loads(p.read_bytes());row=lambda p:{'bytes':p.stat().st_size,'sha256':H(p)}
manifest=J(D/'r218c-source-manifest.json');assert H(D/'r218c-source-manifest.json')=='d3ac16606b9f2db3485802ee4ce4383e1fac47e034dbdc5170ce06e16e534c38'
for n,r in manifest['source_files'].items():assert row(D/n)==r
assert H(D/'run-live-whole-art.DIRECT.cjs')=='e6263e99a7c1b62c7b66ee41d3ba106eca4f66bf434895bf7c3831073da8b898'
assert H(old/'runtime/live-raw-input-proof.cjs')=='c9bc8bc08387825d724c847c242d45155aa7f8ed485eb780c9d7302c9caaf493'
# Exact castle-reviewed runtime preimages; no whole-source overwrite.
subprocess.run([sys.executable,str(D/'assemble_existing_runtime_overlay.py'),str(old/'runtime'),str(new/'runtime')],check=True)
for name in ('actual-official-pin.json','independent-actual-audit.json','actual-native-whole-art-admission.json','live-raw-input-proof.cjs'):shutil.copyfile(D/name,new/'runtime'/name)
shutil.copyfile(D/'run-live-whole-art.DIRECT.cjs',new/'runtime/run-actual-combined.cjs')
shutil.copytree(old/'assets',new/'assets')
subprocess.run([sys.executable,str(D/'materialize_apple_source.py'),str(new/'assets')],check=True)
proof=subprocess.check_output([sys.executable,str(D/'audit_materialized_whole_art.py'),str(new/'assets')]);(new/'whole-art-inputs.json').write_bytes(proof)
for f in ('package.json','package-lock.json','actual-windows-webgpu-gate.json'):shutil.copyfile(old/f,new/f)
subprocess.run([sys.executable,str(D/'materialize_exact_r220.py'),str(new/'site')],check=True)
assert H(new/'site/index.pck')=='6d491d5b2422890645323725954c2ab9085f8ec10892bcd2cdca4267d84a8a79'
oldassets={str(x.relative_to(old/'assets')):row(x) for x in (old/'assets').rglob('*') if x.is_file()};newassets={str(x.relative_to(new/'assets')):row(x) for x in (new/'assets').rglob('*') if x.is_file()}
assert all(newassets[x]==v for x,v in oldassets.items() if x!='verified-assets.json') and set(newassets)-set(oldassets)=={'nonwood/apple-tree-lod2.glb','nonwood/apple-tree.metadata.json'}
files={x.relative_to(new).as_posix():row(x) for x in sorted(new.rglob('*')) if x.is_file()}
q={'schema':'vc-r221-private-whole-webgpu-direct-exact-transfer-v1','files':files,'actual_pck_sha256':H(new/'site/index.pck'),'actual_official_pin_sha256':H(new/'runtime/actual-official-pin.json'),'actual_native_whole_art_admission_sha256':H(new/'runtime/actual-native-whole-art-admission.json'),'actual_namespace_web_isolation_pending':True,'direct_only':True,'public':False,'gameplay':False}
(new/'transfer-manifest.json').write_text(json.dumps(q,sort_keys=True,indent=2)+'\n')
print('EXACT WHOLE DIRECT TRANSFER',len(files),sum(x['bytes'] for x in files.values()),H(new/'transfer-manifest.json'))
