from pathlib import Path
import json,hashlib,difflib,re,io
from PIL import Image
D=Path(__file__).resolve().parent;W=D.parent;P=W/'vc-r361-integrated-private-source/project'
name='frontier_r341_six_house_thatch.gd';base=P/name
sha=lambda b:hashlib.sha256(b).hexdigest()
source=base.read_text()
assert sha(base.read_bytes())=='cfab3f796f009fd1e48d466ff1dd0662867387e357b6fb3d3080ec6ff2c68ad9'
raw_receipt=W/'vc-r361-six-paid-house-stages-browser-proof/receipt.json'
assert sha(raw_receipt.read_bytes())=='921d96213a1594e3fa45e38b186a9aa863baf84dd9cd5c9d4785c0fee5cf9aa9'
r=json.loads(raw_receipt.read_text())
def observed(k):
 return r['receipts'][k]['n']['r301_native_hud']['r341_native_house_thatch']
first=observed('actual_native_house_builder_work_finished');late=observed('inspect_completed_house_actual_current_route')
d1=first['r355_current_eligibility_diagnostic'];d2=late['r355_current_eligibility_diagnostic']
a=d1['actual_rows'][0];b=d2['actual_rows'][0]
assert (d1['actual_tick'],d1['actual_frame'],d1['actual_next_probe_tick'],d1['actual_last_roof_work_frame'])==(218,227,224,-1)
assert (d2['actual_tick'],d2['actual_frame'],d2['actual_next_probe_tick'],d2['actual_last_roof_work_frame'])==(234,239,224,238)
assert a['site']==b['site']==5 and a['actual_done'] and b['actual_done'] and a['actual_hp']==b['actual_hp']==180 and a['actual_footprint_count']==b['actual_footprint_count']==a['actual_current_visible_footprint_count']==b['actual_current_visible_footprint_count']==13
assert a['first_gate']=='original_source_authentication_not_yet_observed' and b['first_gate']=='existing_identity_qualified_not_actual_binding'
assert all(not x['actual_loaded'] and not x['actual_failed'] for x in d1['actual_cached_map_entries'].values())
assert all(x['actual_loaded'] and not x['actual_failed'] for x in d2['actual_cached_map_entries'].values())
assert b['actual_albedo_pixels']==[128,128] and b['actual_roughness_pixels']==[32,32] and b['actual_normal_pixels']==[] and b['actual_source_triangles']==284
assert not first['actual_current_own_visible_roofs'] and not late['actual_current_own_visible_roofs'] and not late['actual_current_errors'] and not late['source_error']
assert not r['actual_roof_same_paid_site_proof_pass']
def replace(a,b):
 global source
 assert source.count(a)==1,a
 source=source.replace(a,b)
replace('var error_by_site:Dictionary={}','''var error_by_site:Dictionary={}
# R367: follow a bounded set of already-current unfinished own housing
# sites. No eager textures, no hidden-state watch, no authority writes.
const R367_WATCH_CAP:int=8
var r367_watched:Dictionary={}
var r367_fast_wakes:int=0
var r367_last_fast_wake_tick:int=-1
var r367_same_frame_final_bind:int=0''')
replace('arch.reset();last_frame=-1;next_probe=0;reason="";error_by_site.clear()','''arch.reset();last_frame=-1;next_probe=0;reason="";error_by_site.clear()
	r367_watched.clear();r367_fast_wakes=0;r367_last_fast_wake_tick=-1;r367_same_frame_final_bind=0''')
replace('func tick(v)->void:','''# Existing model data is read only after actual current own center gate.
# Full footprint visibility is required for both watching and awakening.
func _r367_watch_current(v,id:int)->bool:
	if id<0 or id>=v.sim.sites.size() or not v.facilities.has(id):return false
	var s:Dictionary=v.sim.sites[id]
	if s.owner!=v.seat or s.kind!="housing" or not v.visible_now(s.pos) or not v.sim._visible(v.seat,s.pos):return false
	if v.sim.players[s.owner].team!=0 or s.hp<=0. or s.get("ruined",false):return false
	var cells:Array=v.sim.site_footprint(s.kind,s.pos,s.get("legacy_pad",false))
	return not cells.is_empty() and cells.all(func(c):return v.visible_now(c) and v.sim._visible(v.seat,c))

func _r367_notice_building(v,id:int)->void:
	if r367_watched.size()>=R367_WATCH_CAP or r367_watched.has(id) or arch.bound.has(id) or error_by_site.has(id) or not _r367_watch_current(v,id):return
	var s:Dictionary=v.sim.sites[id]
	if not s.done:r367_watched[id]=s.pos

func _r367_completion_wake(v)->bool:
	for id:int in r367_watched.keys():
		if not _r367_watch_current(v,id) or arch.bound.has(id) or error_by_site.has(id):
			r367_watched.erase(id);continue
		var s:Dictionary=v.sim.sites[id]
		if s.pos!=r367_watched[id]:
			r367_watched.erase(id);continue
		if not s.done:continue
		# No attempt until the actual current owned native completed model is
		# mounted and on screen. The full existing _eligible + _candidate
		# checks below remain mandatory before any map decode or bind.
		var h:=v.facilities[id].get("model") as Node3D
		if not is_instance_valid(h) or h.get_parent()!=v.world or not h.is_visible_in_tree() or h.get_node_or_null("StrongholdHouseBody")==null:continue
		if v.camera.is_position_behind(h.global_position) or not v.get_viewport().get_visible_rect().has_point(v.camera.unproject_position(h.global_position)):continue
		r367_watched.erase(id)
		r367_fast_wakes+=1;r367_last_fast_wake_tick=v.sim.ticks
		return true
	return false

func tick(v)->void:''')
replace('if not _ready_now(v) or v.sim.ticks<next_probe:return','if not _ready_now(v):return')
replace('if v.r142_keep.r296_frame==frame or v.r293_woodland.forest_work_frame==frame or v.r316_worker.r316_last_frame==frame:return\n\tfor id:int in v.facilities:', '''if v.r142_keep.r296_frame==frame or v.r293_woodland.forest_work_frame==frame or v.r316_worker.r316_last_frame==frame:return
	# Bypass only the idle polling interval when a tracked CURRENT legal
	# house newly completes. Never bypass readiness, fog, or art budget.
	if v.sim.ticks<next_probe:
		if not _r367_completion_wake(v):return
		next_probe=v.sim.ticks
	for id:int in v.facilities:''')
replace('var h:Node3D=arch._eligible(v,id)\n\t\tif h==null:continue','''if not v.sim.sites[id].done:
			_r367_notice_building(v,id);continue
		r367_watched.erase(id)
		var h:Node3D=arch._eligible(v,id)
		if h==null:continue''')
replace('last_frame=frame\n\t\tif not arch._band_ready("thatch"):', '''last_frame=frame
		var final_map_uploaded:=false
		if not arch._band_ready("thatch"):''')
replace('error_by_site[id]=reason\n\t\t\treturn\n\t\t# Existing R82 _apply binds all 3 true 2K maps atomically to','''error_by_site[id]=reason
				return
			# One exact source map decode/upload only. The final map's ready
			# material may bind on this same idle operation (no second decode
			# or geometry work). Recheck all native gates and same old role
			# after the final decode before any surface override.
			if not arch._band_ready("thatch"):return
			if not _ready_now(v) or arch._eligible(v,id)!=h:return
			var after:Dictionary=_candidate(v,id,h)
			if after.is_empty() or after.mesh!=row.mesh or after.old!=row.old or after.old_mesh!=row.old_mesh or after.old_override!=row.old_override or after.old_transform!=row.old_transform or after.world_pose!=row.world_pose or after.layers!=row.layers or after.shadow!=row.shadow:return
			row=after;final_map_uploaded=true
		# Existing R82 _apply binds all 3 true 2K maps atomically to''')
replace('error_by_site[id]="actual original pose/layers/shadow held"\n\t\treturn','''error_by_site[id]="actual original pose/layers/shadow held"
			return
		if final_map_uploaded:r367_same_frame_final_bind+=1
		return''')
replace('"actual_cached_map_entries":texture_rows,"actual_raster_verified":false','''"actual_cached_map_entries":texture_rows,"r367_completion_watch_cap":R367_WATCH_CAP,"r367_current_waiting_count":r367_watched.size(),"r367_actual_fast_completion_wakes":r367_fast_wakes,"r367_actual_last_fast_wake_tick":r367_last_fast_wake_tick,"r367_actual_same_frame_final_map_and_bind":r367_same_frame_final_bind,"actual_raster_verified":false''')
# Preserve _candidate and _ready_now function bytes, actual material apply, no gate relaxation.
def fn(s,n):return re.search(r'^func '+n+r'\([^\n]*\n.*?(?=^func |^#|\Z)',s,re.M|re.S).group(0).rstrip()
for n in ['_scope','_ready_now','_candidate','receipt']:
 assert fn(source,n)==fn(base.read_text(),n),n
assert source.count('arch._load_one("thatch")')==1 and source.count('arch._apply(id,[row])')==1
assert all(not l.startswith(' ') for l in source.splitlines() if l.strip())
# Actual licensed source byte verification, not texture resizing.
pins={'thatch_roof_angled_diff_2k.jpg.bin':'dd544436986e9be6ae80996fbd132c67b38c81e8ed1b7c4384a961efe87460b7','thatch_roof_angled_nor_gl_2k.jpg.bin':'e7b71772b830fb1a45f82cb796ace9233e5c331f4c3410aba142d8c69a8710e0','thatch_roof_angled_arm_2k.jpg.bin':'1d843bd2cf4476d1ae00c55a5d43a8a29a2dbc6e2215779bb51cee957f5893e7'}
maps={}
for f,pin in pins.items():
 raw=(P/'art/native-r110-thatch'/f).read_bytes();im=Image.open(io.BytesIO(raw))
 assert sha(raw)==pin and im.size==(2048,2048)
 maps[f]={'sha256':pin,'bytes':len(raw),'width':im.width,'height':im.height}
out=D/name;out.write_text(source)
patch=D/'source.patch';patch.write_text(''.join(difflib.unified_diff(base.read_text().splitlines(True),source.splitlines(True),fromfile='a/'+name,tofile='b/'+name)))
receipt={'schema':'vc-r367-house-roof-completion-source/1','status':'SOURCE_ONLY','source_receipt_input':str(raw_receipt.relative_to(W)),'actual_r361_browser_receipt_sha256':sha(raw_receipt.read_bytes()),'actual_observations':[{'tick':d1['actual_tick'],'frame':d1['actual_frame'],'next_probe':d1['actual_next_probe_tick'],'last_roof_work_frame':d1['actual_last_roof_work_frame'],'actual_original_source_state':a['actual_cached_original_source_state'],'actual_current_footprint_visible':13,'actual_paid_site_id':5,'all_maps_loaded':False,'actual_bound':False},{'tick':d2['actual_tick'],'frame':d2['actual_frame'],'next_probe':d2['actual_next_probe_tick'],'last_roof_work_frame':d2['actual_last_roof_work_frame'],'actual_original_source_state':b['actual_cached_original_source_state'],'actual_current_footprint_visible':13,'actual_paid_site_id':5,'all_maps_loaded':True,'actual_bound':False,'actual_original_pixels':[128,0,32]}],'actual_root_cause_bounded':'At tick218 existing next-probe224 suppressed binder; by tick234 all three maps decoded without error but still prior material, last work frame238 vs observed239. Existing code returns after every load including final, requiring a fourth separate eligible frame to bind. No source/map mismatch or later bind failure proven: native fog witness stopped independently.','source_change':'Bounded watch of own current fully visible unfinished houses; at most 8, no raw texture load until original completed visible native role admission. Wake from idle probe only when an actual completed mounted onscreen house observed; final map decode may immediately bind on same deferred art operation after rechecking exact original eligibility, model, slot, material, mesh, pose, layers and shadow. One decode per frame, no geometry change, no second load, no wait.','exact_parent_source':str(base.relative_to(W)),'base_sha256':sha(base.read_bytes()),'candidate_sha256':sha(out.read_bytes()),'patch_sha256':sha(patch.read_bytes()),'changed_paths':[name],'original_2k_maps_verified':maps,'source_original_role_triangles':284,'original_identity_scope_ready_candidate_unchanged':True,'actual_r361_later_fog_hold_not_reclassified':True,'new_raw_assets':0,'new_uid_paths':0,'actual_material_bound':False,'actual_runtime':False,'actual_raster':False,'physical_phone':False}
(D/'source-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt,indent=2))
