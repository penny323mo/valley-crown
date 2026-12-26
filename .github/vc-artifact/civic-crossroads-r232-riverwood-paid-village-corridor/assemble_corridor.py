from pathlib import Path
import hashlib,sys
q=Path(__file__).resolve().parent;p,out=map(Path,sys.argv[1:]);h=lambda b:hashlib.sha256(b).hexdigest()
prior=(p/'SHA256SUMS').read_bytes();assert h(prior)=='9b196442ea128db75e9c2d3a4ab215e8c2331467378922e2324085f306b96a71'
old={n:s for s,n in (line.split('  ') for line in prior.decode().splitlines())}
for n,s in old.items():assert h((p/n).read_bytes())==s,n
local={'source-pins.json', 'native-SHA256SUMS', 'qa_riverwood_native_current_visible.gd'}
manifest=(q/'assembled-SHA256SUMS').read_bytes();assert h(manifest)=='ccae2548bed620046ef67cc2f2c60ab7d91f9867f2b501ed31e2a2496b13b211';new={n:s for s,n in (line.split('  ') for line in manifest.decode().splitlines())}
assert new.keys()==old.keys() and all(old[n]==new[n] for n in old if n not in local)
assert not out.exists();out.mkdir()
for n,s in new.items():
 b=((q if n in local else p)/n).read_bytes();assert h(b)==s,n;(out/n).write_bytes(b)
(out/'SHA256SUMS').write_bytes(manifest)
