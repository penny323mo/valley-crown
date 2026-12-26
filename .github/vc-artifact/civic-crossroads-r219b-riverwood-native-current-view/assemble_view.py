from pathlib import Path
import hashlib,sys
q=Path(__file__).resolve().parent;p,out=map(Path,sys.argv[1:]);h=lambda b:hashlib.sha256(b).hexdigest()
prior=(p/'SHA256SUMS').read_bytes();assert h(prior)=='8753c1b77ae3c712662320420a9d6769e7ca41ad540adc62bcd480af246625a3'
old={n:s for s,n in (line.split('  ') for line in prior.decode().splitlines())}
for n,s in old.items():assert h((p/n).read_bytes())==s,n
model=['frontier_riverwood_geometry_2p_v1.gd', 'frontier_riverwood_geometry_4p_v1.gd', 'frontier_riverwood_geometry_6p_v1.gd', 'frontier_riverwood_geometry_v1.gd', 'frontier_v23_crossroads_riverwood_initial.gd', 'frontier_v23_crossroads_riverwood_match.gd']
manifest=(q/'assembled-SHA256SUMS').read_bytes();assert h(manifest)=='cb44b688b099c25d010284c48e74a63f7f97fa3012e03c34516b70a9de48d255';new={n:s for s,n in (line.split('  ') for line in manifest.decode().splitlines())}
assert all(old[n]==new[n] for n in model)
assert not out.exists();out.mkdir()
for n,s in new.items():
 b=((p if n in model else q)/n).read_bytes();assert h(b)==s,n;(out/n).write_bytes(b)
(out/'SHA256SUMS').write_bytes(manifest)
