"""R37 paid settlement workshop architecture. Import-safe additive transform."""
from pathlib import Path
D=Path(__file__).parent
old_town='compatibility-r36-crafted-town-pilot.mjs'
new_town='compatibility-r37-settlement-town-pilot.mjs'
old_house='compatibility-r24-house-frontage.mjs'
new_house='compatibility-r37-house-frontage.mjs'
old_garrison='compatibility-r31-garrison-frontage.mjs'
new_garrison='compatibility-r37-garrison-frontage.mjs'
old_pilot='compatibility-r31-garrison-pilot.mjs'
new_pilot='compatibility-r37-garrison-pilot.mjs'
extra='compatibility-r37-settlement-craft.mjs'
def once(s,a,b):
    if s.count(a)!=1:raise ValueError(f'R37 architecture exact anchor {a[:100]!r} count={s.count(a)}')
    return s.replace(a,b,1)
def transform_scene(s):
    return once(once(s,'./'+old_town,'./'+new_town),'./'+old_pilot,'./'+new_pilot)
def overlay(src):
    src=Path(src)/'runtime'
    house=(src/old_house).read_text()
    house=once(house,"const DONOR=","import {craftDwellingR37} from './"+extra+"';\nconst DONOR=")
    house=once(house,"const data=matureHouseFrontageGeometry()","const data=craftDwellingR37(matureHouseFrontageGeometry())")
    house=once(house,"data.triangles!==5570","data.triangles!==5570+data.actualR37DwellingWorkshop.actualAddedTriangles||data.actualR37DwellingWorkshop.actualAttachedCrossDormers!==2||data.actualR37DwellingWorkshop.actualRecessedDormerWindows!==2")
    house=once(house,"actualR24Dwelling:data.actualR24Dwelling,","actualR24Dwelling:data.actualR24Dwelling,actualR37DwellingWorkshop:data.actualR37DwellingWorkshop,")
    house=once(house,"'original late-medieval gabled guild house, genuine stone base and broad timber jetty, continuous steep tiled roof, open masonry flue and column-supported street canopy'","'original late-medieval cross-dormered workshop house, genuine stone base, timber jetty, physical attic windows and covered three-step street entrance'")
    house=once(house,"0xaecae6","0xc6c0b2")
    town=(src/old_town).read_text()
    town=once(town,'./'+old_house,'./'+new_house)
    town=once(town,"triangles(node)!==5570","triangles(node)!==5570+composed?.evidence?.actualR37DwellingWorkshop?.actualAddedTriangles||composed?.evidence?.actualR37DwellingWorkshop?.actualAttachedCrossDormers!==2")
    town=once(town,"actualSourceTriangles:5570","actualSourceTriangles:5570+composed.evidence.actualR37DwellingWorkshop.actualAddedTriangles")
    town=once(town,"candidateMatureHouse?5570:10982","candidateMatureHouse?5570+o.house.actualR37DwellingWorkshop.actualAddedTriangles:10982")
    gar=(src/old_garrison).read_text()
    gar=once(gar,"const fail=m=>","import {craftGarrisonR37} from './"+extra+"';\nconst fail=m=>")
    gar=once(gar,"const data=finishGarrisonR31(matureGarrisonGeometry())","const data=craftGarrisonR37(finishGarrisonR31(matureGarrisonGeometry()))")
    gar=once(gar,"+data.actualGatehousePrecinct.actualR31MilitaryEmblems.actualAddedTriangles||","+data.actualGatehousePrecinct.actualR31MilitaryEmblems.actualAddedTriangles+data.actualGatehousePrecinct.actualR37ArmouryCraft.actualAddedTriangles||data.actualGatehousePrecinct.actualR37ArmouryCraft.actualOriginalAttachedHallDripMoulds!==4||")
    gar=once(gar,"and restrained original folded cloth sign'","and restrained original folded cloth sign, warm fired roof, masonry drip moulds and upper hall joinery'")
    pilot=(src/old_pilot).read_text()
    pilot=once(pilot,'./'+old_garrison,'./'+new_garrison)
    pilot=once(pilot,"+g?.actualR31MilitaryEmblems?.actualAddedTriangles||","+g?.actualR31MilitaryEmblems?.actualAddedTriangles+g?.actualR37ArmouryCraft?.actualAddedTriangles||g?.actualR37ArmouryCraft?.actualOriginalAttachedHallDripMoulds!==4||")
    return {'runtime/'+k:v.encode() for k,v in ((new_town,town),(new_house,house),(new_garrison,gar),(new_pilot,pilot))}|{'runtime/'+extra:(D/extra).read_bytes()}
