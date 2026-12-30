"""Composable exact scene source patch only; parent owns new route/stage."""
from pathlib import Path
import hashlib
BASE='5f71de5a97185a7c4f34c21bf2608cc046d110fd5c43e3e7209e01153114e04a'
def transform_scene(s):
    replacements=[
      ("import {createSixContactGrade}","import {createR55WorkerLinen} from './compatibility-parallel-worker-linen-r55.mjs';\nimport {createSixContactGrade}"),
      ("let tevy=null,tevyPromise=null,keepFinish=null;","let tevy=null,tevyPromise=null,keepFinish=null;\n const r55WorkerLinen=createR55WorkerLinen({T,assetBase,pinned});"),
      ("artByKey.set(key,gradeSixSource(g.scene,key));return {source:g.scene,animations:g.animations,row:r,triangles};",
       "const workerLinen=await r55WorkerLinen.apply(g,r);artByKey.set(key,gradeSixSource(g.scene,key));return {source:g.scene,animations:g.animations,row:r,triangles,workerLinen};"),
      ("onIdle(){if(disposed)tevy?.dispose();}});","onIdle(){if(disposed){tevy?.dispose();r55WorkerLinen.dispose();}}});"),
      ("wanted.add(id);rend.push({id,key:k,assetSha,triangles,","const workerLinenProof=kind==='actors'?r55WorkerLinen.witness(t.workerLinen,q.node,q.mixer,r,pose,q.playing):null;\n    wanted.add(id);rend.push({id,key:k,assetSha,triangles,...(workerLinenProof?{actualR55WorkerLinen:workerLinenProof}:{}),...(t.workerLinen?.status?{workerLinenCandidateStatus:t.workerLinen.status}:{}),"),
      ("receipt={status:'R40_ACTUAL_SIX_READ_ONLY_PROJECTION',","receipt={actualR55WorkerLinen:r55WorkerLinen.read(),status:'R40_ACTUAL_SIX_READ_ONLY_PROJECTION',"),
    ]
    for old,new in replacements:
        if s.count(old)!=1:
            # Root R54 lighting adds its own field at same anchor; preserve it.
            if old=="receipt={status:'R40_ACTUAL_SIX_READ_ONLY_PROJECTION'," and s.count("receipt={actualR54HardwareLighting:r54Quality.readAfterDraw(),status:'R40_ACTUAL_SIX_READ_ONLY_PROJECTION',")==1:
                old="receipt={actualR54HardwareLighting:r54Quality.readAfterDraw(),status:'R40_ACTUAL_SIX_READ_ONLY_PROJECTION',"
                new="receipt={actualR55WorkerLinen:r55WorkerLinen.read(),actualR54HardwareLighting:r54Quality.readAfterDraw(),status:'R40_ACTUAL_SIX_READ_ONLY_PROJECTION',"
            else:raise ValueError('R55 exact single anchor '+old)
        s=s.replace(old,new)
    return s
if __name__=='__main__':
    p=Path('/tmp/vc-r48-parallel-private/runtime/compatibility-parallel-scene-r48-masonry.mjs');raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()==BASE
    out=Path(__file__).parent/'detached-scene-r55-linen.mjs';out.write_text(transform_scene(raw.decode()));print(hashlib.sha256(out.read_bytes()).hexdigest())
