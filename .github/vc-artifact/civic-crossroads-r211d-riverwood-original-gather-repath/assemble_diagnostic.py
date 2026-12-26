from pathlib import Path
import hashlib,sys
q=Path(__file__).resolve().parent;p,out=map(Path,sys.argv[1:]);h=lambda b:hashlib.sha256(b).hexdigest()
prior=(p/'SHA256SUMS').read_bytes();assert h(prior)=='7157a257124d9f1f9acf786bf1c4961b53a7c7a47123014da979830395c232a8'
old={n:s for s,n in (line.split('  ') for line in prior.decode().splitlines())}
for n,s in old.items():assert h((p/n).read_bytes())==s,n
replacement={'frontier_v23_crossroads_riverwood_match.gd','frontier_v23_crossroads_riverwood_match_checkpoint.gd','source-pins.json','run-readonly-native.sh','native-SHA256SUMS','run-hosted.sh','qa_riverwood_typed_actual.gd'}
manifest=(q/'assembled-SHA256SUMS').read_bytes();assert h(manifest)=='8753c1b77ae3c712662320420a9d6769e7ca41ad540adc62bcd480af246625a3';new={n:s for s,n in (line.split('  ') for line in manifest.decode().splitlines())};assert old.keys()==new.keys() and all(old[n]==new[n] for n in old if n not in replacement)
assert not out.exists();out.mkdir()
for n,s in new.items():
 b=((q if n in replacement else p)/n).read_bytes();assert h(b)==s,n;(out/n).write_bytes(b)
(out/'SHA256SUMS').write_bytes(manifest)
