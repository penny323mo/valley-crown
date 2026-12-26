from pathlib import Path
import hashlib,sys
q=Path(__file__).resolve().parent;p,out=map(Path,sys.argv[1:]);h=lambda b:hashlib.sha256(b).hexdigest()
prior=(p/'SHA256SUMS').read_bytes();assert h(prior)=='a5f6139578ab462f0be1f22051c99120c4534a4d1393118c21219c50a50f5daf'
old={n:s for s,n in (line.split('  ') for line in prior.decode().splitlines())}
for n,s in old.items():assert h((p/n).read_bytes())==s,n
local={'bootstrap.gd', 'frontier_v19_civic_crossroads_product_geometry_scope.gd', 'source-pins.json', 'original-geometry-scope-private.gd', 'native-SHA256SUMS', 'run-hosted.sh', 'qa_riverwood_native_current_visible.gd', 'pack.gd'}
manifest=(q/'assembled-SHA256SUMS').read_bytes();assert h(manifest)=='04e0d5b30656edbcc42f90fe4a9f3013d9ad896556ab6fd9881ff92e4d791dae';new={n:s for s,n in (line.split('  ') for line in manifest.decode().splitlines())}
assert new.keys()==old.keys()|local and all(old[n]==new[n] for n in old if n not in local)
assert not out.exists();out.mkdir()
for n,s in new.items():
 b=((q if n in local else p)/n).read_bytes();assert h(b)==s,n;(out/n).write_bytes(b)
(out/'SHA256SUMS').write_bytes(manifest)
