"""R35 original physical roof/wall finishes; prior R34 modules remain byte exact."""
from pathlib import Path
D=Path(__file__).parent
old='compatibility-r34-roof-town-pilot.mjs'
new='compatibility-r35-finish-town-pilot.mjs'
extra='compatibility-r35-architectural-finishes.mjs'
def once(s,a,b):
    if s.count(a)!=1:raise ValueError(f'R35 architecture exact anchor {a[:100]} count={s.count(a)}')
    return s.replace(a,b,1)
def transform_scene(s):return once(s,'./'+old,'./'+new)
def overlay(src):
    s=(Path(src)/'runtime'/old).read_text()
    s=once(s,"import {createR34HallLantern} from './compatibility-r34-hall-lantern.mjs';","import {createR34HallLantern} from './compatibility-r34-hall-lantern.mjs';\nimport {createR35ArchitectureFinishes} from './"+extra+"';")
    s=once(s,'r34Lantern=createR34HallLantern();','r34Lantern=createR34HallLantern(),r35Finishes=createR35ArchitectureFinishes();')
    s=once(s,'composed.evidence={...composed.evidence,actualR34RoofLantern:r34,actualR34QualifiedTotalTriangles:composed.qualified_total_triangles};','composed.evidence={...composed.evidence,actualR34RoofLantern:r34,actualR34QualifiedTotalTriangles:composed.qualified_total_triangles};\n       composed.evidence.actualR35ArchitectureFinishes=r35Finishes.augment(composed.node,composed.evidence);')
    s=once(s,'r34Lantern.dispose();','r35Finishes.dispose();r34Lantern.dispose();')
    return {'runtime/'+new:s.encode(),'runtime/'+extra:(D/extra).read_bytes()}
