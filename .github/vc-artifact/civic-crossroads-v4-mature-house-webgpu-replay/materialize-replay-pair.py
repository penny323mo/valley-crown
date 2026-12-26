from pathlib import Path
from zipfile import ZipFile
import hashlib,json,shutil,sys
Q,M,A=map(Path,sys.argv[1:]);R=M/'transfer/runtime';P=M/'actual-native-close';assert not P.exists();P.mkdir()
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();row=lambda p:{'bytes':p.stat().st_size,'sha256':H(p)}
assert row(A)=={'bytes':410772,'sha256':'f05f6017805881093c42616f0f524b86d4dda0e103c4072e795af001292d9210'}
with ZipFile(A) as z:
 assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
 for target,member,n,h in [
 ('actual-v4-native-paid-house-close-packet.json','results/candidate/actual-v4-native-paid-house-close-packet.json',533235,'a68a3bd8c1dfb2ea90b0fbe4c8be63845327f1c7b270360f0a2c3beb2ab35aca'),
 ('independent-native-close-audit.json','results/independent-native-close-audit.json',2263,'1e21eb1535fcfcdc43b8e6656ce5d17cecfdfb18fe064219afbb670f4d5ab18b'),
 ('actual-native-receipt.json','results/candidate/receipt.json',856007,'964fb6b308dc673fb6225c3d59bb6b1580c166eb466f41a62ba7c4e47822c290'),
 ('actual-native-close-before-pause.png','results/candidate/actual-native-current-paid-house-close-before-pause.png',370286,'3962ac50f79da293f6bebb3a449e3a552ced634bf8eb0a5a1d7698278052d38a'),
 ('actual-native.log','results/candidate/actual.log',5182,'9b2f71c29c0c1a443f22b663688803eb33f45a66d20fb8714e58ad6d1ab4d6d7')]:
  b=z.read(member);assert len(b)==n and hashlib.sha256(b).hexdigest()==h;(P/target).write_bytes(b)
 assert z.read('results/candidate/actual.exit')==b'0\n'
assert not any(x in (P/'actual-native.log').read_bytes() for x in [b'SCRIPT ERROR',b'ERROR:',b'Parse Error',b'HOLD '])
base={'riverwood-authority.mjs':'2bd329d0800fb20fc8df69a759da3f591bda6587e78537c9e6a69a7cbcbbeabd','bridge-client.mjs':'d5e9f84569008f06dec7d9a540c57274021505647f95325c4dd9fd333063a366','dynamic-battle-scene.mjs':'57d5a7188ffa84d4c157a6d3651d77e9eee30da08befb578ea26152017c44fe8','tevy-pilot.mjs':'62aab2c1406c3ab2337b2a5d1d20d9d56df7eb78acd59eb2029827e2d7ebb0fb'}
assert all(H(R/k)==v for k,v in base.items())
over={'riverwood-authority.mjs':'0c66a134c666112dd80281ba8c6d164d159b6bd083213c3e2873f56276551983','bridge-client.mjs':'1c04b7a082b98bc2ed0280b41b3826da4c987fc47474a881b1d6f7a11262c730','baseline-dynamic-battle-scene.mjs':'fcefa714035438ec8eb5169732b45701e774d58d8a93b3fb217b5ff1513c458e','candidate-dynamic-battle-scene.mjs':'1576105962aae16a67e1c1b30373115431490c3628560367a56dad619495337f','candidate-tevy-pilot.mjs':'5f397c14b7a3f7c6fe0f4e97a3fdd7a52cde236060981589f303ae785aee78ca','mature-house-frontage.mjs':'5f0c6ecfef0921d368b7fbc321f74617e7dd5873ba2bd847e5fd7bece1e9d730','mature-house-frontage-geometry.mjs':'b175371e24a1ab0478826b1d09836b1c70996795bb7d6f5b29a2bc2bc187f405'}
assert all(H(Q/k)==v for k,v in over.items())
pin=json.loads((Q/'actual-native-replay-pins.json').read_bytes());assert pin['actual_native_full_packet_sha256']==H(P/'actual-v4-native-paid-house-close-packet.json') and pin['independent_native_audit_sha256']==H(P/'independent-native-close-audit.json')
assert (Q/'actual-native-replay-pin.mjs').read_text()=='export const ACTUAL_NATIVE_REPLAY_PIN=Object.freeze('+json.dumps(pin,sort_keys=True,separators=(',',':'))+');\n'
shutil.copyfile(Q/'actual-native-replay-pins.json',M/'actual-native-replay-pins.json')
manifest={}
for arm in ['old','new']:
 d=M/('replay-'+arm);assert not d.exists();d.mkdir()
 for f in sorted(R.glob('*.mjs')):shutil.copyfile(f,d/f.name)
 for k in ['riverwood-authority.mjs','bridge-client.mjs','actual-native-replay-pin.mjs']:shutil.copyfile(Q/k,d/k)
 shutil.copyfile(Q/('baseline-dynamic-battle-scene.mjs' if arm=='old' else 'candidate-dynamic-battle-scene.mjs'),d/'dynamic-battle-scene.mjs')
 if arm=='new':
  shutil.copyfile(Q/'candidate-tevy-pilot.mjs',d/'tevy-pilot.mjs')
  for k in ['mature-house-frontage.mjs','mature-house-frontage-geometry.mjs']:shutil.copyfile(Q/k,d/k)
 manifest[arm]={p.name:row(p) for p in sorted(d.glob('*.mjs'))}
a,b=manifest.values();assert set(a)-set(b)==set() and set(b)-set(a)=={'mature-house-frontage.mjs','mature-house-frontage-geometry.mjs'} and {k for k in a if a[k]!=b[k]}=={'dynamic-battle-scene.mjs','tevy-pilot.mjs'}
(M/'pair-runtime-manifest.json').write_text(json.dumps(manifest,sort_keys=True,indent=2)+'\n')
