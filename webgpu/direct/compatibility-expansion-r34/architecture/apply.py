"""Additive R34 civic architecture wrapper. Prior R33 modules remain exact."""
from pathlib import Path
import hashlib
D=Path(__file__).parent
old='compatibility-r33-sat-town-pilot.mjs'
new='compatibility-r34-roof-town-pilot.mjs'
extra='compatibility-r34-hall-lantern.mjs'
def once(s,a,b):
    if s.count(a)!=1:raise ValueError(f"R34 architecture exact anchor {a[:100]} count={s.count(a)}")
    return s.replace(a,b,1)
def transform_scene(s):
    return once(s,'./'+old,'./'+new)
def overlay(src):
    p=Path(src)/'runtime'/old
    s=p.read_text()
    s=once(s,"import {createR31CivicMaterials} from './compatibility-r31-civic-materials.mjs';","import {createR31CivicMaterials} from './compatibility-r31-civic-materials.mjs';\nimport {createR34HallLantern} from './"+extra+"';")
    s=once(s,'r31Civic=createR31CivicMaterials();','r31Civic=createR31CivicMaterials(),r34Lantern=createR34HallLantern();')
    s=once(s,'composed.evidence.actualR31CivicMineralMaterials=r31Civic.augment(composed.node,composed.evidence);','composed.evidence.actualR31CivicMineralMaterials=r31Civic.augment(composed.node,composed.evidence);\n       const r34=r34Lantern.augment(composed.node,composed.evidence);\n       composed.qualified_total_triangles+=r34.actualAddedTriangles;\n       composed.evidence={...composed.evidence,actualR34RoofLantern:r34,actualR34QualifiedTotalTriangles:composed.qualified_total_triangles};')
    s=once(s,'o.court.actualR26QualifiedTotalTriangles??','o.court.actualR34QualifiedTotalTriangles??o.court.actualR26QualifiedTotalTriangles??')
    s=once(s,'r31Civic.dispose();','r34Lantern.dispose();r31Civic.dispose();')
    return {'runtime/'+new:s.encode(),'runtime/'+extra:(D/extra).read_bytes()}
