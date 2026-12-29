"""R36 original construction-scale limestone and charcoal slate material pass."""
from pathlib import Path
D=Path(__file__).parent
old='compatibility-r35-finish-town-pilot.mjs'
new='compatibility-r36-crafted-town-pilot.mjs'
extra='compatibility-r36-crafted-masonry.mjs'
def once(s,a,b):
    if s.count(a)!=1:raise ValueError(f'R36 architecture exact anchor {a[:100]} count={s.count(a)}')
    return s.replace(a,b,1)
def transform_scene(s):return once(s,'./'+old,'./'+new)
def overlay(src):
    s=(Path(src)/'runtime'/old).read_text()
    s=once(s,"import {createR35ArchitectureFinishes} from './compatibility-r35-architectural-finishes.mjs';","import {createR36CraftedMasonry} from './"+extra+"';")
    s=once(s,'r35Finishes=createR35ArchitectureFinishes()','r36Masonry=createR36CraftedMasonry()')
    s=once(s,'composed.evidence.actualR35ArchitectureFinishes=r35Finishes.augment(composed.node,composed.evidence);','composed.evidence.actualR36CraftedMasonry=r36Masonry.augment(composed.node,composed.evidence);')
    s=once(s,'r35Finishes.dispose();','r36Masonry.dispose();')
    return {'runtime/'+new:s.encode(),'runtime/'+extra:(D/extra).read_bytes()}
