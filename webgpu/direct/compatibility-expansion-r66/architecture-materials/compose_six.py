"""Apply to exact R63 source or composable R66 landscape variant; no stage/push."""
import hashlib,sys
from pathlib import Path
src=Path(sys.argv[1]);out=Path(sys.argv[2]);raw=src.read_bytes()
assert hashlib.sha256(raw).hexdigest() in {'d88182a9dd0b6142a0196bdf78a06c6fc8bf092f5c9a0da5fcaf54caf40f1786','5f8236797b1067d87ee750bf25668ad4eec7c598770b5e0e1b3c2ddf46868e8a'}
s=raw.decode()
def one(old,new):
 global s
 assert s.count(old)==1,(old[:90],s.count(old))
 s=s.replace(old,new)
one("import {createProgressiveAdmission,currentProgressiveScope} from './parallel-progressive-r63.mjs';","import {createProgressiveAdmission,currentProgressiveScope} from './parallel-progressive-r63.mjs';\nimport {loadArchitectureBand,disposeArchitectureBand,bindArchitectureBand,readArchitectureBands} from './architecture-pbr-r66.mjs';")
one("disposeValue(t,key){if(key==='stock:woodland-hq-r55')","disposeValue(t,key){if(key.startsWith('art:warden-r66:')){disposeArchitectureBand(t);return;}if(key==='stock:woodland-hq-r55')")
# Independently queue only after the actual hall fits. Optional lane cannot
# block a baseline or overwrite actual native state. At most one optional job.
one("hallFit=f;hallProof=t.hallProof;courtFit=null;","hallFit=f;hallProof=t.hallProof;for(const band of ['timber','roof']){const art=progressive.optional('art:warden-r66:'+band,()=>loadArchitectureBand({T,assetBase,pinned,band,preset:'balanced'}));if(art.state==='ready')bindArchitectureBand(t,art.value);}courtFit=null;")
one("if(hallFit&&hallProof)hallProof=readHDHall(q.node,t,hallProof);","if(hallFit&&hallProof)hallProof={...readHDHall(q.node,t,hallProof),actualR66Architecture:readArchitectureBands(t,q.node)};")
out.parent.mkdir(parents=True,exist_ok=True);out.write_text(s);print(hashlib.sha256(out.read_bytes()).hexdigest(),out)
