"""Composable source-only R55 projected contact overlay; no build/push."""
from pathlib import Path
import hashlib
BASE_SHA='08452536507346a10e6e46cd9007ecf2ca8bf4afe2a3028214461c9b662d103a'
def transform_scene(s):
    anchors=[
        ("import {createSixContactGrade} from './compatibility-parallel-contact-r47-art.mjs';", "import {createSixDirectionalContactGrade} from './compatibility-parallel-contact-r55.mjs';"),
        ("const contactGrade=createSixContactGrade(T);", "const contactGrade=createSixDirectionalContactGrade(T,{software:r54Quality.readAfterDraw().softwareConfirmed===true});")
    ]
    for old,new in anchors:
        if s.count(old)!=1: raise ValueError('exact R55 contact anchor: '+old)
        s=s.replace(old,new)
    return s
if __name__=='__main__':
    p=Path('/tmp/vc-r54-parallel-private/runtime/compatibility-parallel-scene-r54-hq.mjs')
    b=p.read_bytes();assert hashlib.sha256(b).hexdigest()==BASE_SHA
    out=Path(__file__).parent/'detached-scene-r55-contact.mjs';out.write_text(transform_scene(b.decode()))
    print(hashlib.sha256(out.read_bytes()).hexdigest())
