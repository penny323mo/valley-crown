from pathlib import Path
from itertools import chain
D=Path(__file__).resolve().parent
def replace(s,a,b):
    if s.count(a)!=1: raise ValueError((a,s.count(a)))
    return s.replace(a,b)
def overlay(src:Path):
    src=Path(src)
    rt=src/'runtime'
    town=(rt/'compatibility-r26-town-pilot.mjs').read_text()
    town=replace(town,"import {createR26EntranceArchitecture} from './compatibility-r26-entrance-architecture.mjs';","import {createR26EntranceArchitecture} from './compatibility-r26-entrance-architecture.mjs';\nimport {createR31CivicMaterials} from './compatibility-r31-civic-materials.mjs';")
    town=replace(town,"r26Entrance=createR26EntranceArchitecture();","r26Entrance=createR26EntranceArchitecture(),r31Civic=createR31CivicMaterials();")
    town=replace(town,"composed.evidence={...composed.evidence,actualR26EntranceArchitecture:r26,actualR26QualifiedTotalTriangles:composed.qualified_total_triangles};","composed.evidence={...composed.evidence,actualR26EntranceArchitecture:r26,actualR26QualifiedTotalTriangles:composed.qualified_total_triangles};\n       composed.evidence.actualR31CivicMineralMaterials=r31Civic.augment(composed.node,composed.evidence);")
    town=replace(town,"r26Entrance.dispose();court?.dispose();","r31Civic.dispose();r26Entrance.dispose();court?.dispose();")
    front=(rt/'compatibility-r24-garrison-frontage.mjs').read_text()
    front=replace(front,"import {GARRISON_FRONTAGE,matureGarrisonGeometry} from './compatibility-r24-garrison-geometry.mjs';","import {GARRISON_FRONTAGE,matureGarrisonGeometry} from './compatibility-r24-garrison-geometry.mjs';\nimport {finishGarrisonR31} from './compatibility-r31-garrison-emblems.mjs';")
    front=replace(front,"const data=matureGarrisonGeometry(),rows=[];","const data=finishGarrisonR31(matureGarrisonGeometry()),rows=[];")
    front=replace(front,"data.actualGatehousePrecinct.actualR21GarrisonMasonry.actualAddedTriangles+504||","data.actualGatehousePrecinct.actualR21GarrisonMasonry.actualAddedTriangles+504+data.actualGatehousePrecinct.actualR31MilitaryEmblems.actualAddedTriangles||")
    pilot=(rt/'compatibility-r24-garrison-pilot.mjs').read_text()
    pilot=replace(pilot,'./compatibility-r24-garrison-frontage.mjs','./compatibility-r31-garrison-frontage.mjs')
    pilot=replace(pilot,'5854+g?.actualR21GarrisonMasonry?.actualAddedTriangles+504||','5854+g?.actualR21GarrisonMasonry?.actualAddedTriangles+504+g?.actualR31MilitaryEmblems?.actualAddedTriangles||g?.actualR31MilitaryEmblems?.actualAttachedPaintedShieldSigns!==3||')
    return {
        'runtime/compatibility-r31-town-pilot.mjs':town.encode(),
        'runtime/compatibility-r31-garrison-frontage.mjs':front.encode(),
        'runtime/compatibility-r31-garrison-pilot.mjs':pilot.encode(),
        **{'runtime/'+p.name:p.read_bytes() for p in D.glob('compatibility-r31-*.mjs')}
    }
def transform_scene(s):
    return s.replace('./compatibility-r26-town-pilot.mjs','./compatibility-r31-town-pilot.mjs').replace('./compatibility-r24-garrison-pilot.mjs','./compatibility-r31-garrison-pilot.mjs')
