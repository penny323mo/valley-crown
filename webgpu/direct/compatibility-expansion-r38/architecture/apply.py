"""R38 original mason and carpenter frontage: import-safe additive transform."""
from pathlib import Path
D=Path(__file__).parent
old_town='compatibility-r37-settlement-town-pilot.mjs'
new_town='compatibility-r38-settlement-town-pilot.mjs'
old_house='compatibility-r37-house-frontage.mjs'
new_house='compatibility-r38-house-frontage.mjs'
old_garrison='compatibility-r37-garrison-frontage.mjs'
new_garrison='compatibility-r38-garrison-frontage.mjs'
old_pilot='compatibility-r37-garrison-pilot.mjs'
new_pilot='compatibility-r38-garrison-pilot.mjs'
extra='compatibility-r38-masons-carpenters.mjs'
def once(s,a,b):
    if s.count(a)!=1:raise ValueError(f'R38 architecture exact anchor {a[:100]!r} count={s.count(a)}')
    return s.replace(a,b,1)
def transform_scene(s):
    return once(once(s,'./'+old_town,'./'+new_town),'./'+old_pilot,'./'+new_pilot)
def overlay(src):
    src=Path(src)/'runtime'
    house=(src/old_house).read_text()
    house=once(house,"const DONOR=","import {sculptDwellingR38} from './"+extra+"';\nconst DONOR=")
    house=once(house,"const data=craftDwellingR37(matureHouseFrontageGeometry())","const data=sculptDwellingR38(craftDwellingR37(matureHouseFrontageGeometry()))")
    house=once(house,"data.triangles!==5570+data.actualR37DwellingWorkshop.actualAddedTriangles||","data.triangles!==5570+data.actualR37DwellingWorkshop.actualAddedTriangles+data.actualR38DwellingFrontage.actualAddedTriangles||data.actualR38DwellingFrontage.actualRoundedRidgeCaps!==9||")
    house=once(house,"actualR37DwellingWorkshop:data.actualR37DwellingWorkshop,","actualR37DwellingWorkshop:data.actualR37DwellingWorkshop,actualR38DwellingFrontage:data.actualR38DwellingFrontage,")
    house=once(house,"physical attic windows and covered three-step street entrance","refined ashlar foundation, heavy carved gables, leaded glazing, rounded ridge caps, physical attic windows and covered three-step street entrance")
    town=(src/old_town).read_text()
    town=once(town,'./'+old_house,'./'+new_house)
    town=once(town,"triangles(node)!==5570+composed?.evidence?.actualR37DwellingWorkshop?.actualAddedTriangles||","triangles(node)!==5570+composed?.evidence?.actualR37DwellingWorkshop?.actualAddedTriangles+composed?.evidence?.actualR38DwellingFrontage?.actualAddedTriangles||composed?.evidence?.actualR38DwellingFrontage?.actualRoundedRidgeCaps!==9||")
    town=once(town,"actualSourceTriangles:5570+composed.evidence.actualR37DwellingWorkshop.actualAddedTriangles","actualSourceTriangles:5570+composed.evidence.actualR37DwellingWorkshop.actualAddedTriangles+composed.evidence.actualR38DwellingFrontage.actualAddedTriangles")
    town=once(town,"candidateMatureHouse?5570+o.house.actualR37DwellingWorkshop.actualAddedTriangles:10982","candidateMatureHouse?5570+o.house.actualR37DwellingWorkshop.actualAddedTriangles+o.house.actualR38DwellingFrontage.actualAddedTriangles:10982")
    gar=(src/old_garrison).read_text()
    gar=once(gar,"const fail=m=>","import {sculptGarrisonR38} from './"+extra+"';\nconst fail=m=>")
    gar=once(gar,"const data=craftGarrisonR37(finishGarrisonR31(matureGarrisonGeometry()))","const data=sculptGarrisonR38(craftGarrisonR37(finishGarrisonR31(matureGarrisonGeometry())))")
    gar=once(gar,"+data.actualGatehousePrecinct.actualR37ArmouryCraft.actualAddedTriangles||","+data.actualGatehousePrecinct.actualR37ArmouryCraft.actualAddedTriangles+data.actualGatehousePrecinct.actualR38GarrisonEntrance.actualAddedTriangles||data.actualGatehousePrecinct.actualR38GarrisonEntrance.actualDressedArchVoussoirs!==12||")
    gar=once(gar,"masonry drip moulds and upper hall joinery'","masonry drip moulds, upper hall joinery, sculpted arch ring and exterior tower quoins'")
    pilot=(src/old_pilot).read_text()
    pilot=once(pilot,'./'+old_garrison,'./'+new_garrison)
    pilot=once(pilot,"+g?.actualR37ArmouryCraft?.actualAddedTriangles||","+g?.actualR37ArmouryCraft?.actualAddedTriangles+g?.actualR38GarrisonEntrance?.actualAddedTriangles||g?.actualR38GarrisonEntrance?.actualDressedArchVoussoirs!==12||")
    return {'runtime/'+k:v.encode() for k,v in ((new_town,town),(new_house,house),(new_garrison,gar),(new_pilot,pilot))}|{'runtime/'+extra:(D/extra).read_bytes()}
