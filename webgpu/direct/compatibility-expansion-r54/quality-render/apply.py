"""Composable R54 lighting source patch; does not build or publish."""
from pathlib import Path
import hashlib
BASE='5f71de5a97185a7c4f34c21bf2608cc046d110fd5c43e3e7209e01153114e04a'
def transform_scene(s):
    replacements=[
      ("import {createSixContactGrade}", "import {createR54HardwareLighting} from './parallel-hardware-lighting-r54.mjs';\nimport {createSixContactGrade}"),
      ("const ground=new T.Mesh(new T.BufferGeometry(),materials);scene.add(ground);", "const ground=new T.Mesh(new T.BufferGeometry(),materials);scene.add(ground);\n const r54Quality=createR54HardwareLighting({T,renderer,gl:renderer.backend.gl??renderer.backend.context,sun,ground});"),
      ("function resetWorld(){clearNodes();", "function resetWorld(){r54Quality.clear();clearNodes();"),
      ("renderer.info.reset();renderer.render(scene,cam);", "r54Quality.update(a,rend,live);renderer.info.reset();renderer.render(scene,cam);"),
      ("receipt={status:'R40_ACTUAL_SIX_READ_ONLY_PROJECTION',", "receipt={actualR54HardwareLighting:r54Quality.readAfterDraw(),status:'R40_ACTUAL_SIX_READ_ONLY_PROJECTION',")]
    for old,new in replacements:
        if s.count(old)!=1: raise ValueError('R54 composable exact single anchor: '+old)
        s=s.replace(old,new)
    return s
if __name__=='__main__':
    p=Path('/tmp/vc-r48-parallel-private/runtime/compatibility-parallel-scene-r48-masonry.mjs'); raw=p.read_bytes(); assert hashlib.sha256(raw).hexdigest()==BASE
    out=Path(__file__).parent/'detached-scene-r54-lighting.mjs';out.write_text(transform_scene(raw.decode()));print(hashlib.sha256(out.read_bytes()).hexdigest())
