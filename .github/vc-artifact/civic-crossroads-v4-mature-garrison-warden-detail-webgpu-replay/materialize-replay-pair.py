from pathlib import Path
from zipfile import ZipFile
import hashlib,json,shutil,sys
Q,M,A=map(Path,sys.argv[1:]);R=M/'transfer/runtime';P=M/'actual-native-close';assert not P.exists();P.mkdir()
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();row=lambda p:{'bytes':p.stat().st_size,'sha256':H(p)}
assert row(A)=={'bytes':429623,'sha256':'3477709a4431817ec7ddb212de43b498f01aa4dee6dc26b2ea71f4458a11ccf0'}
with ZipFile(A) as z:
 assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
 for target,member,n,h in [
 ('actual-v4-native-paid-barracks-close-packet.json','results/candidate/actual-v4-native-paid-barracks-close-packet.json',533149,'3233f7e45dd8a4638e5fb9a78d7f347cb4f20b93bb7d4005a37f8d979784844d'),
 ('independent-native-close-audit.json','results/independent-native-close-audit.json',2780,'e3ab0ad5bd68b9d08ac6e16b9e7142c00127d054d18a875a80a40997fe8327ec'),
 ('actual-native-receipt.json','results/candidate/receipt.json',856363,'cfbafb2e735f977fcac681be652fac5d466decb5425233834023ad917f395f23'),
 ('actual-native-close-before-pause.png','results/candidate/actual-native-current-paid-barracks-close-before-pause.png',387137,'606d505dc1b2e49c2f8edbe05a4b8e49ac869a3bce4632732095121c2444ed80'),
 ('actual-native.log','results/candidate/actual.log',5206,'f5311ee3bc1c53b5bd90e9b1fcf40f92d2f3247c9c7b0c15bcbe89b3781d6955')]:
  b=z.read(member);assert len(b)==n and hashlib.sha256(b).hexdigest()==h;(P/target).write_bytes(b)
 assert z.read('results/candidate/actual.exit')==b'0\n'
assert not any(x in (P/'actual-native.log').read_bytes() for x in [b'SCRIPT ERROR',b'ERROR:',b'Parse Error',b'HOLD '])
base={'riverwood-authority.mjs':'aa57c92714c5ce4b346e6a624eca234a3a2628e9b3f60942a4383dde70a3d833','bridge-client.mjs':'3353dec2ca2d34146e4ad2da0ba4d0deae2027834127cc3c569957e782cd64f3','dynamic-battle-scene.mjs':'57d5a7188ffa84d4c157a6d3651d77e9eee30da08befb578ea26152017c44fe8','tevy-pilot.mjs':'62aab2c1406c3ab2337b2a5d1d20d9d56df7eb78acd59eb2029827e2d7ebb0fb','current-barracks-pilot.mjs':'b79782ebe9cf2a51354aef9ecef51645fd094086317c814bc8d462d56c0b995f'}
assert all(H(R/k)==v for k,v in base.items())
over={'riverwood-authority.mjs': '8ffd837b8d28b176b074b97ce7dd36fbc047d618083df8272239974c85857c7c', 'bridge-client.mjs': 'cb4b0ef9ced270711a0277417cbee40234da2142116c16991858e6848061c530', 'dynamic-battle-scene.mjs': 'f69f411f988c9558a4cecb1e5b2bb5d0f60f099f67a4fb84beffa5203d2b2704', 'tevy-pilot.mjs': '0774e29f31c2aab4c2a0beaf8e6b59cb7a820bc307605db16a718c385d4df936', 'current-barracks-pilot.mjs': '2a37135e86e78cd3b5aa77be8d85a61a0be431137fee8742f927c34e513a7923', 'mature-house-frontage.mjs': '5f0c6ecfef0921d368b7fbc321f74617e7dd5873ba2bd847e5fd7bece1e9d730', 'mature-house-frontage-geometry.mjs': 'b175371e24a1ab0478826b1d09836b1c70996795bb7d6f5b29a2bc2bc187f405', 'mature-garrison-frontage.mjs': '6acd72c5ae6c670bab917aa79e8c5f8cc89fa4d05db4e6183471cdaece12e440', 'mature-garrison-geometry.mjs': 'a9efb8ce45b611f636391a3aa9c02346ff6be6cb57414447a11b25aafe67e8ba'}
assert all(H(Q/k)==v for k,v in over.items())
pin=json.loads((Q/'actual-native-replay-pins.json').read_bytes());assert pin['actual_native_full_packet_sha256']==H(P/'actual-v4-native-paid-barracks-close-packet.json') and pin['independent_native_audit_sha256']==H(P/'independent-native-close-audit.json')
assert (Q/'actual-native-replay-pin.mjs').read_text()=='export const ACTUAL_NATIVE_REPLAY_PIN=Object.freeze('+json.dumps(pin,sort_keys=True,separators=(',',':'))+');\n'
shutil.copyfile(Q/'actual-native-replay-pins.json',M/'actual-native-replay-pins.json')
manifest={}
for arm in ['old','new']:
 d=M/('replay-'+arm);assert not d.exists();d.mkdir()
 for f in sorted(R.glob('*.mjs')):shutil.copyfile(f,d/f.name)
 for k in list(over)+['actual-native-replay-pin.mjs']:shutil.copyfile(Q/k,d/k)
 if arm=='new':
  for n,h in [('mature-garrison-geometry.mjs','5f00d8ae689a2dd925d488959e90f97fb48dad11742bdb9726c4504c97a512b7'),('mature-garrison-frontage.mjs','3413f7d0608e315c87a935345682184306f01170c5d23db6cd67993fb7dac8f0')]:
   assert H(Q/('candidate-'+n))==h;shutil.copyfile(Q/('candidate-'+n),d/n)
 manifest[arm]={p.name:row(p) for p in sorted(d.glob('*.mjs'))}
a,b=manifest.values();assert set(a)==set(b) and {k for k in a if a[k]!=b[k]}=={'mature-garrison-geometry.mjs','mature-garrison-frontage.mjs'}
(M/'pair-runtime-manifest.json').write_text(json.dumps(manifest,sort_keys=True,indent=2)+'\n')
