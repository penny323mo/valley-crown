from pathlib import Path
import hashlib,sys
q=Path(__file__).resolve().parent;p,out=map(Path,sys.argv[1:]);h=lambda b:hashlib.sha256(b).hexdigest()
prior=(p/'SHA256SUMS').read_bytes();assert h(prior)=='04e0d5b30656edbcc42f90fe4a9f3013d9ad896556ab6fd9881ff92e4d791dae'
old={n:s for s,n in (line.split('  ') for line in prior.decode().splitlines())}
for n,s in old.items():assert h((p/n).read_bytes())==s,n
local={'native-SHA256SUMS', 'original-frontier_v19_timber_gate_forecourt.gd', 'pack.gd', 'frontier_v15_civic_crossroads_product_landscape_view.gd', 'qa_riverwood_native_current_visible.gd', 'bootstrap.gd', 'source-pins.json', 'frontier_v19_timber_gate_forecourt.gd', 'original-frontier_v15_civic_crossroads_product_landscape_view.gd', 'run-hosted.sh'}
manifest=(q/'assembled-SHA256SUMS').read_bytes();assert h(manifest)=='9b196442ea128db75e9c2d3a4ab215e8c2331467378922e2324085f306b96a71';new={n:s for s,n in (line.split('  ') for line in manifest.decode().splitlines())}
assert new.keys()==old.keys()|local and all(old[n]==new[n] for n in old if n not in local)
assert not out.exists();out.mkdir()
for n,s in new.items():
 b=((q if n in local else p)/n).read_bytes();assert h(b)==s,n;(out/n).write_bytes(b)
(out/'SHA256SUMS').write_bytes(manifest)
