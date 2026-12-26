from pathlib import Path
import hashlib,sys
q=Path(__file__).resolve().parent;p,out=map(Path,sys.argv[1:]);h=lambda b:hashlib.sha256(b).hexdigest()
prior=(p/'SHA256SUMS').read_bytes();assert h(prior)=='cf18bad23b26b27ee2808b6da4dfb69bdc32219f59ca56fb9001f5b63ee461ac'
old={n:s for s,n in (line.split('  ') for line in prior.decode().splitlines())}
for n,s in old.items():assert h((p/n).read_bytes())==s,n
local={'frontier_v24_crossroads_paid_village_ai.gd', 'frontier_v24_crossroads_paid_village_session.gd', 'native-SHA256SUMS', 'source-pins.json', 'qa_paid_village_typed_actual.gd'}
manifest=(q/'assembled-SHA256SUMS').read_bytes();assert h(manifest)=='af5167e949c91715b4989dad22d1dae493bd447a55ba8fe7b709e6da0b8e996e';new={n:s for s,n in (line.split('  ') for line in manifest.decode().splitlines())}
assert old.keys()==new.keys() and all(old[n]==new[n] for n in old if n not in local)
assert not out.exists();out.mkdir()
for n,s in new.items():
 b=((q if n in local else p)/n).read_bytes();assert h(b)==s,n;(out/n).write_bytes(b)
(out/'SHA256SUMS').write_bytes(manifest)
