#!/usr/bin/env python3
"""Detached structure/provenance checks; deliberately not a GDScript parser."""
import json,re
from pathlib import Path
import apply
root=Path("/tmp/vc-r43-prep/map-layout/source-project")
here=Path(__file__).resolve().parent
checks={}
def check(name,p):
    assert p,name
    checks[name]=True
old=(root/apply.BRIDGE).read_text()
bridge=(here/"candidate"/apply.BRIDGE).read_text()
mod=(here/apply.MODULE).read_text()
base=(root/"frontier_team_match.gd").read_text()
sat=(root/"frontier_compact_satellite_match.gd").read_text()
view=(root/"frontier_team_view.gd").read_text()
check("all exact source pins",all(apply.digest((root/p).read_bytes())==h for p,h in apply.PINS.items()))
check("only generated bridge candidate and module",sorted(x.name for x in (here/"candidate").iterdir())==sorted([apply.BRIDGE,apply.MODULE]))
check("deterministic exact staged patch",apply.patch(old)==bridge)
check("legacy readback branch unchanged",old[old.index('\tif t=="placement_preview":'):]==bridge[bridge.index('\tif t=="placement_preview":'):])
check("default-off and distinct host profile",all(v in bridge for v in ('var qa_r44_ground_preview:=false','host.ground_preview_profile','r44-current-ground-preview-v1')))
check("native main authority prefix intact",all(v in bridge for v in ('not input_allowed()','int(q.session)!=sid','request_id<=last_request_id','last_request_id=request_id')))
check("only typed 2/4 square and 6 axial IDs",all(v in mod for v in ('frontier_v17_civic_crossroads_timber_match.gd','frontier_v35_civic_crossroads_food_access_match.gd','count not in [2,4]','count!=6','model.roster_enabled() and model.satellite_enabled()')))
check("housing cap exact paid source", 'housing_count(seat)>=GRAND_MAX_HOUSES' in base and 'model.housing_count(seat)>=model.GRAND_MAX_HOUSES' in mod)
check("no invented Age gate for house or barracks", 'players[seat].age' not in mod)
check("exact reserved pad neutral vs alternate paid path", 'center in model.map.seats[seat].yards' in mod and '_result("unsupported","reserved_pad_route")' in mod and 'model.build(owner,id,kind,pad)' in view and 'model.build_open(owner,id,kind,cell)' in view)
check("full visibility checks precede occupancy", mod.index('for c:Vector2i in footprint:\n\t\tif not model._visible')<mod.index('not model._free(c)'))
check("visibility uses view + native intersection", 'func(c):return _visible(g,c)' in bridge and 'return g.visible_now(p) and g.sim._visible(g.seat,p)' in bridge)
check("current explicit source footprints", 'model.site_footprint(kind,center)' in mod and 'model.site_contact(kind,center)' in mod)
check("satellite typed cargo guard parity", 'a.cargo>0 and satellite_fields.has(a.get("satellite_origin",-1))' in sat and 'a.cargo>0 and model.satellite_fields.has(a.get("satellite_origin",-1))' in mod)
check("typed hypothetical global route dispatch", 'return _satellite_placement_routes_survive(origin,seat,extra)' in sat and 'return _satellite_placement_routes_survive(origin,seat,{},required_contacts,minimum_contacts)' in sat and 'model._preview_barracks_routes_survive' in mod)
check("separate cargo delivery and site path checks", 'model._deposit_target(a)' in mod and 'model._preview_barracks_path_exists(a.pos,[start],extra)' in mod and 'model._preview_barracks_path_exists(start,model.site_contact(kind,center),extra)' in mod)
check("public road, flag collar, own home drive parity", all(x in mod for x in ('model.map.artery_cells.has(c)','model.map.distance(center-flag.pos)>model.map.yard_radius+2','model._flag_contested(i)','model.map.distance(c-flag.pos)<=1','model._clears_home_drive(player,footprint)')))
check("visible occupancy parity", all(x in mod for x in ('not model._free(c) or model.live_flag_stock_at(c)','b.hp>0.0 and b.pos in footprint')))
check("no paid / mutating methods", not re.search(r'model\.(?:build_open|build|_build_site|_pay|_search|_keep_path|_go_home|advance_ticks|_clear_path|_deposit_cargo)\(',mod))
check("no model field assignments", not re.search(r'(?m)^\s*model\.[a-zA-Z_].*?(?:\+=|-=|(?<![!=<>])=(?!=))',mod))
check("readback transport uses exact sequence and request gate", 'int(q.view_sequence)!=sampled' in bridge and 'result.merge({"session":sid,"kind":kind,"sample_sequence":sampled' in bridge)
check("rate limit from completion, explicit world and singleton", 'GROUND_PREVIEW_MIN_MS:=1250' in bridge and 'ground_preview_last_ms=Time.get_ticks_msec()' in bridge and 'not _world_point(g,Vector2(q.at[0],q.at[1]))' in bridge and 'g.picked_units().size()!=1' in bridge)
check("unknown and unsupported no footprint", 'if state in ["allowed","blocked"] and not footprint.is_empty():' in mod)
check("no hidden diagnostic actor/flag/route detail", 'row["worker"]=worker' in mod and 'row["footprint"]' in mod and 'row["flag"]' not in mod and 'row["route"]' not in mod and 'row["path"]' not in mod)
print(json.dumps({"schema":"r44-ground-preview-detached-source-check/1","pass":True,"count":len(checks),"checks":checks,"scope":"source structure/provenance only; no GDScript parse, native execution, PCK export or browser"},indent=2))
