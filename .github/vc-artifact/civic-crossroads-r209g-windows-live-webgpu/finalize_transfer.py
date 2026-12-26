"""Pack only actual materialized runtime/reference/asset bytes for Windows CI."""
from pathlib import Path
import hashlib,json,shutil,sys
S,R,O,T=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest();J=lambda p:json.loads(p.read_bytes())
assert not T.exists();T.mkdir()
assert H((R/'run-actual-combined.cjs').read_bytes())=='33ab4e3d6ed426e550f566df74e1c24caef5d7b1f59886c5b3fd6da194b18c7e'
assert H((R/'dynamic-battle-scene.mjs').read_bytes())=='13b5bd1a95248fbd0010584eb4f50cc8a9c814fc8048db03556f0132cf978673'
for f in ('run-actual-combined.cjs','dynamic-battle-scene.mjs'):
 shutil.copyfile(S/f,R/f)
shutil.copytree(R,T/'runtime')
shutil.copytree(O/'reference/site',T/'site')
shutil.copytree(O/'actual-assets',T/'assets')
for f in ('package.json','package-lock.json'):shutil.copyfile(O/'browser-tools'/f,T/f)
for f in ('actual-windows-webgpu-gate.json',):shutil.copyfile(S/f,T/f)
pin=J(R/'actual-official-pin.json');asset=J(T/'assets/verified-assets.json');assert pin['pckSha256']==H((T/'site/index.pck').read_bytes()) and not asset['public']
rows={str(f.relative_to(T)).replace('\\','/'):{'bytes':f.stat().st_size,'sha256':H(f.read_bytes())}for f in sorted(T.rglob('*'))if f.is_file()}
assert all(f['bytes']>=0 for f in rows.values());assert rows['runtime/run-actual-combined.cjs']['sha256']==H((S/'run-actual-combined.cjs').read_bytes())
(T/'transfer-manifest.json').write_text(json.dumps({'schema':'vc-r209g-exact-private-live-transfer-v1','files':rows,'actual_pck_sha256':pin['pckSha256'],'public':False,'gameplay':False},indent=2,sort_keys=True)+'\n')
print('EXACT ACTUAL TRANSFER',len(rows),sum(f['bytes']for f in rows.values()),H((T/'transfer-manifest.json').read_bytes()))
