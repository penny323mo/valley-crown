#!/usr/bin/env python3
"""Source-only exact R336 materialized preimport six native contextual rally."""
from pathlib import Path
import hashlib,json,difflib
D=Path(__file__).resolve().parent;W=D.parent;B=W/'vc-r336-integrated-private-source';P=B/'project'
def need(v,m):
 if not v:raise RuntimeError('HOLD '+m)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(p,h):
 need(sha(p)==h,'pin '+str(p));return json.loads(p.read_text())
def dump(p,o):p.write_text(json.dumps(o,sort_keys=True,indent=2)+'\n')
base=load(B/'source-receipt.json','30a623054dee42424487ce180eb234ae7e3cf355b2dad6dd779f123a4d4a0212')
need(base['actual_materialization'] and base['actual_import']==False,'exact materialized R336 preimport, no claimed actual import')
src=load(B/'pre-import-source-files.json',base['source_files_sha256']);imp=load(B/'pre-import-import-files.json',base['import_files_sha256']);full=load(B/'pre-import-full-files.json',base['full_files_sha256'])
need(len(src)==2646 and len(imp)==810 and len(full)==3548,'exact actual R336 preimport ledger')
files=['frontier_r46_parallel_fronts_view.gd','frontier_r46_parallel_fronts_scope.gd','frontier_team_view.gd','frontier_team_match.gd','frontier_r51_spacing_view.gd','frontier_r173_native_direct_rally.gd','frontier_v9_pocket_console_restore_base.gd','frontier_r135_parallel_growth.gd','frontier_r142_six_ground.gdshader','frontier_r142_six_ground_atlas.gd','frontier_r142_six_materials.gd','frontier_r293_six_woodland.gd','frontier_r332_six_pine_alpha.gd']
need(all(src[k]==sha(P/k) for k in files),'exact critical actual source bytes')
target=files[0];old=(P/target).read_text()
view=(P/files[2]).read_text();model=(P/files[3]).read_text();four=(P/files[4]).read_text();helper=(P/files[5]).read_text()
need('func direct_production_rally_from_blank(_screen:Vector2,_cell:Vector2i)->bool:return false' in view and 'and direct_production_rally_from_blank(screen,cell):return' in view and 'func direct_production_rally_from_blank(' not in old and 'func select_facility(' not in old,'exact missing six context hook')
need('return r173_direct_rally.blank_ground(self,screen,cell)' in four and 'g.set_rally(v.seat,id,cell)' in helper,'existing four native precedent')
need('if not _free(to) or not _deployment_routes().has(to):return false' in model and 'sites[facility].rally=to' in model and 'if s.has("rally") and _visible(s.owner,s.rally) and _free(s.rally):' in model and 'order_move(s.owner,troop_id,s.rally)' in model,'exact native paid deployment/rally authority')
needle='func exact_open_pad_fallback_active()->bool:return _lab_scope() and not staff_overview'
need(old.count(needle)==1,'safe exact six native insertion point')
patch='''# R337: the inherited final blank-ground dispatch already protects all
# actual actor/facility/keep/tower/resource/flag target picks. R46 lacked
# an override and deselected a production hall on a legitimate empty tap.
# Exact current R218 only; retain old explicit rally mode and every original
# input/placement/formation/paid training rule. No new model or saved state.
func _r337_direct_rally_eligible()->bool:
	if not ParallelScope.active_view(self) or not sim.r218_identity() or get_tree().current_scene!=self or not is_processing_unhandled_input() or get_viewport().gui_disable_input or get_viewport().disable_3d:return false
	if OS.has_feature("web") and not r272_web_route_gate_valid(false):return false
	if match_paused or orientation_suspended or transition_pending or match_menu_open() or expanded_map_open() or debrief!=null or not pending.is_empty() or rally_mode or construction_retreat_actor>=0:return false
	if selected>=0 or not selected_group.is_empty() or not picked_units().is_empty() or selected_resource>=0 or selected_facility<0 or selected_facility>=sim.sites.size():return false
	var site:Dictionary=sim.sites[selected_facility]
	if site.owner!=seat or site.kind not in ["barracks","stable"] or not site.done or site.get("hp",0.)<=0. or not sim.can_edit_rally(seat,selected_facility):return false
	if not visible_now(site.pos) or not sim._visible(seat,site.pos) or not facilities.has(selected_facility):return false
	var footprint:Array[Vector2i]=sim.site_footprint(site.kind,site.pos,site.get("legacy_pad",false))
	if footprint.is_empty() or not footprint.all(func(c):return visible_now(c) and sim._visible(seat,c)):return false
	var node:Node3D=facilities[selected_facility].get("model") as Node3D
	return is_instance_valid(node) and node.is_visible_in_tree()

func select_facility(picked:int)->bool:
	var ok:bool=super.select_facility(picked)
	if ok and _r337_direct_rally_eligible():
		status="已選%s｜點空地設定新兵集合點。" % facility_name(sim.sites[selected_facility].kind)
	return ok

func direct_production_rally_from_blank(screen:Vector2,cell:Vector2i)->bool:
	# Called exclusively by the real final native no-target branch at
	# actual tap/click. Never handle DOWN/drag/pinch, actor/stock picks or
	# alter existing queued production; native set_rally owns legality.
	if not _r337_direct_rally_eligible() or not touch.positions.is_empty():return false
	if not get_viewport().get_visible_rect().has_point(screen) or sim.map.distance(cell)>=sim.map.radius or not visible_now(cell) or not sim._visible(seat,cell):return false
	if not sim._free(cell) or int(sim.map.stock_cover.get(sim.map.index(cell),0))>0 or sim.live_flag_stock_at(cell):return false
	for i:int in sim.outposts.size():
		var flag:Dictionary=sim.outposts[i]
		if not visible_now(flag.pos) or not sim._visible(seat,flag.pos):continue
		if sim.map.distance(cell-flag.pos)<=2:return false
		if flags.has(i):
			var marker:Node3D=flags[i] as Node3D
			if is_instance_valid(marker) and marker.is_visible_in_tree() and screen.distance_to(camera.unproject_position(marker.position))<=14.:return false
	# This single original authoritative API applies existing current
	# route reachability, native ownership, sight and exact paid unit
	# deployment semantics. No resource, queue, actor or site mutation
	# here other than the original accepted rally marker.
	if not sim.set_rally(seat,selected_facility,cell):return false
	status="已設新兵集合點｜點空地可更改。"
	compact_grid_after_order()
	return true

'''
new=old.replace(needle,patch+needle,1);need(new.replace(patch,'',1)==old,'single exact insertion')
out=D/target;out.write_text(new)
(D/'r337-direct-rally.patch').write_text(''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='a/'+target,tofile='b/'+target)))
dump(D/'expected-pre-import-source-files.json',src|{target:sha(out)})
dump(D/'expected-pre-import-full-files.json',full|{target:sha(out)})
actual=W/'vc-r330-six-gameplay-first-browser-proof'/'actual-native-completion-semantic-adjudication.json'
rr=load(actual,'2d38d02907a86f45b4f26bdfcf695fd58805fc5fc09b71637333e9e2bb3b23eb')
need(rr['actual_native_completion_semantically_verified'] and rr['actual_same_paid_site']['kind']=='housing','real six paid construction proof, not rally proof')
receipt={'schema':'vc-r337-r218-native-contextual-production-rally-source-only/1','base_materialized_preimport_source_receipt_sha256':sha(B/'source-receipt.json'),'base_materialized_preimport_source_files_sha256':base['source_files_sha256'],'base_materialized_preimport_import_files_sha256':base['import_files_sha256'],'base_materialized_preimport_full_files_sha256':base['full_files_sha256'],'base_actual_import_not_claimed':True,'critical_exact_source_pins':{k:src[k] for k in files},'forward_existing_source_changes':{target:{'old':src[target],'new':sha(out)}},'inverse_existing_source_changes':{target:{'old':sha(out),'new':src[target]}},'expected_preimport_source_files_sha256':sha(D/'expected-pre-import-source-files.json'),'expected_preimport_full_files_sha256':sha(D/'expected-pre-import-full-files.json'),'expected_preimport_counts':{'source':2646,'imports':810,'full':3548,'new_uid':0},'source_only':True,'actual_import':False,'actual_materialization':False,'actual_runtime':False,'actual_paid_rally_proof':False,'source_patch_sha256':sha(D/'r337-direct-rally.patch'),'recipe_sha256':sha(Path(__file__)),'source_defect':'Actual inherited base final no-target branch delegates optional direct rally hook; R51 4P implements, R46 six lacks override so genuine blank-ground tap deselects a production hall. R337 adds only exact active R218 mode callback to selected completed owned barracks/stable and short action hint. Existing explicit rally remains.','authority':'Single existing sim.set_rally under actual current native point dispatch; checks actual live selection/scene/current input/route scope, no selected units, no pending/rally/construction/drag/modal, current own visible complete hall model, full current footprint, destination dual current fog/native free/no stock/flag and native reachability. On rejection original ordinary deselect preserved. No invented paid queue or actor; later real train() payment/cap/FIFO/deployment/order_move exactly unchanged.','evidence':'R330 actual private six browser proved genuine 45W house completion/12→15 worker cap in semantic/visual receipts; this does NOT establish paid barracks/rally or actual R337. Existing R173 four-player native contextual source precedent not used as six evidence.','r330_semantic_receipt_sha256':sha(actual),'disjoint':'Only frontier_r46_parallel_fronts_view.gd insertion; no edits R135/R334 V9 menu/R331 ground or R332 pine, no shared team model/view/helper/4P changes. Exact historical R102 rejected via r218_identity. No new persistent state or public route.','qualification_next':'Actual six real paid barracks70W native site completes, select hall input, blank visible destination actual callback rally; event-time R312 own site readback already exposes rally current visible cell and actual fee, queue; then actual ordinary spear30F20W train and native spawned actor moves to rally; explicit old rally, invalid blocked/fog/target picks retain original semantics. One focused actual future proof, no runtime here.'}
dump(D/'source-receipt.json',receipt);print(sha(D/'source-receipt.json'),sha(out),receipt['source_patch_sha256'])
