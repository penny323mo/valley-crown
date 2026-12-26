from pathlib import Path
import hashlib,sys
q=Path(__file__).resolve().parent;p,out=map(Path,sys.argv[1:]);h=lambda b:hashlib.sha256(b).hexdigest()
prior=(p/'SHA256SUMS').read_bytes();assert h(prior)=='8753c1b77ae3c712662320420a9d6769e7ca41ad540adc62bcd480af246625a3'
old={n:s for s,n in (line.split('  ') for line in prior.decode().splitlines())}
for n,s in old.items():assert h((p/n).read_bytes())==s,n
local={'run-readonly-native.sh', 'frontier_v23_crossroads_riverwood_ai.gd', 'actual-r211d-model-pins.json', 'frontier_v23_crossroads_riverwood_session.gd', 'run-hosted.sh', 'pack.gd', 'source-pins.json', 'bootstrap.gd', 'qa_riverwood_typed_session_actual.gd', 'native-SHA256SUMS'}
manifest=(q/'assembled-SHA256SUMS').read_bytes();assert h(manifest)=='926d57773c7d785ea0501afecd0f8e57200f5a9f175ba37b6f0bff6c6e6ca267';new={n:s for s,n in (line.split('  ') for line in manifest.decode().splitlines())}
assert new.keys()==(old.keys()-{'qa_riverwood_typed_actual.gd'})|set(local) and all(old[n]==new[n] for n in old.keys()&new.keys() if n not in local)
assert not out.exists();out.mkdir()
for n,s in new.items():
 b=((q if n in local else p)/n).read_bytes();assert h(b)==s,n;(out/n).write_bytes(b)
(out/'SHA256SUMS').write_bytes(manifest)
