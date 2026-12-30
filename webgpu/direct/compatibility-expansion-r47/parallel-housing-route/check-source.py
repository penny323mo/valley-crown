#!/usr/bin/env python3
"""Static generated source checks only; no GDScript compiler or browser."""
from pathlib import Path
import json,hashlib
h=Path(__file__).resolve().parent;c=h/'candidate'
r=json.loads((c/'source-receipt.json').read_text());b=(c/'frontier_r47_parallel_housing_bridge.gd').read_text();v=(c/'frontier_r47_parallel_housing_view.gd').read_text();s=(c/'frontier_r47_parallel_housing_scope.gd').read_text();a=(c/'frontier_r47_parallel_housing_settlement_authority.gd').read_text();w=(c/'frontier_r47_parallel_housing_stock_authority.gd').read_text();proof=(h/'proof_parallel_housing_route_native.gd').read_text()
checks={
 'all eight generated files exact':all(hashlib.sha256((c/n).read_bytes()).hexdigest()==d for n,d in r['outputs'].items()),
 'prior actual exported R46 source pin used':r['prior_actual_r46_pck_sha256']=='76e859804318be7ca2d238333530ef6ed36901759fd87147e75d6c2ac5bbc35b' and r['native_pack_pin'] is None,
 'additive original parent bridge subclass':b.startswith('extends "res://frontier_v21_crossroads_webgpu_bridge.gd"'),
 'new view and scope script exact':'const VIEW_PATH="res://frontier_r47_parallel_housing_view.gd"' in s and 'frontier_r47_parallel_housing_bridge.gd' in v and 'frontier_r47_parallel_housing_scope.gd' in v,
 'prior model and AI unchanged':'frontier_v45_civic_parallel_fronts_match_candidate.gd' in s and 'frontier_r46_parallel_fronts_ai.gd' in s and 'frontier_r46_parallel_fronts_private.gd' in v,
 'new route art uses new actual scope':'frontier_r47_parallel_housing_scope.gd' in a and 'frontier_r47_parallel_housing_scope.gd' in w and 'SixSettlement.capture(g,6)' in b and 'SixStock.capture(g,packet.stocks,6)' in b,
 'fresh-only actual view readback separate':'ValleyCrownParallelHousingReadback' in v and 'ValleyCrownParallelFrontsReadback' not in v and 'fresh_only_codec_unqualified' in v,
 'new bridge mount profile, geometry, model and advisory':all(k in b for k in ['h.six_authority_profile===\'vc-r47-parallel-housing-six/1\'','h.six_authority_geometry===\'v45_civic_parallel_fronts_6p_native_geometry_candidate_v1\'','h.six_authority_model===\'v45_civic_parallel_fronts_6p_native_model_candidate_v1\'','h.ground_preview_profile===\'r46-parallel-ground-preview-v1\'']),
 'lineage unique and active marker conditional':'packet["lineage"]=47' in b and 'if housing_enabled():packet.six_authority["housing_preview_profile"]' in b,
 'explicit default off native QA only':'var qa_parallel_housing_preview:=false' in b and 'if qa_native and qa_parallel_housing_preview:return true' in b,
 'parent dispatch delegated for every other command':'q.get("type","")!="placement_preview_current_v1":return super.dispatch(raw)' in b,
 'base common live gates for new dispatch':all(k in b for k in ['provisional_model_id!=0','raw.length()>MAX_REQUEST','q.get("schema","")!=PROTOCOL','not input_allowed()','int(q.session)!=sid','request_id<=last_request_id','last_request_id=request_id']),
 'same session reset per actual new model':'var sid:=super.session()' in b and 'if sid>0 and sid!=preview_session:' in b,
 'explicit exact preview profile and current native scope':'if not housing_enabled():return _reply(false,"unknown_action",request_id)' in b and 'if not HousingPreview.supported(g.sim)' in b,
 'request identity model/geometry exact':'q.get("model","")!=HousingModel or q.get("geometry","")!=SixGeometry' in b,
 'current pending/sequence/worker eligible':'not g.placement_ui_active()' in b and 'int(q.view_sequence)!=sampled' in b and 'g.picked_units().size()!=1' in b,
 'actual native projected candidate exact':'g.cell_at(g.ground_on_screen(Vector2(q.at[0],q.at[1])))' in b and 'int(q.expected_cell[0])!=cell.x' in b,
 'current view native readback and cooldown':'func(c):return _visible(g,c)' in b and 'HOUSING_MIN_MS:=1250' in b and 'preview_last_ms=Time.get_ticks_msec()' in b,
 'read-only capture exactly one path':b.count('HousingPreview.capture(')==1 and all(k not in b[b.index('func dispatch'): ] for k in ['g.sim.build_open(','_touch(g,','g.refresh(','g.advance_one(']),
 'exact separate advisory ACK':'_reply(true,"read_only_parallel_current_housing_preview",request_id)' in b and 'reply["placement_preview_current_v1"]=result' in b,
 'actual future native proof no direct model paid or selection injection':'.build_open(' not in proof and 'g.selected=' not in proof and 'command(b,s,"world_tap_px"' in proof and 'g.title_new.pressed.emit()' in proof,
 'actual future target and mask/cost':'TARGET:=Vector2i(25,-111)' in proof and 'mask.size()==13' in proof and 'after==[115,65,24]' in proof and 'before_digest==digest(g)' in proof,
 'single actual advisory after default-off and one raw replay denied':proof.count('command(b,s,"placement_preview_current_v1",attrs)')==2 and 'var off:=command' in proof and 'var preview:=command' in proof and 'b.dispatch(preview_raw)' in proof and 'off.reason=="unknown_action"' in proof,
 'proof actual old R46 and old codec deny':'not prior.snapshot().active' in proof and 'not OldCodec.new()._typed_scope(g.sim)' in proof,
 'source-only candidate not compiled':r['compiled'] is False and r['native_run'] is False and r['exported'] is False and r['browser'] is False,
}
if not all(checks.values()):raise SystemExit([k for k,v in checks.items() if not v])
print(json.dumps({'schema':'r47-parallel-housing-route-static-check/1','scope':'static pattern checks of exact generated source and future native proof; no GDScript parser, native runtime, new PCK or browser','checks':checks,'count':len(checks),'pass':True},indent=2))
