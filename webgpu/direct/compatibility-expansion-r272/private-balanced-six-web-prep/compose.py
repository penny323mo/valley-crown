#!/usr/bin/env python3
"""Source-only exact R270 overlay. No import/runtime/push/export."""
from pathlib import Path
import hashlib,json,difflib
D=Path(__file__).resolve().parent
B=D.parent/'vc-r270-integrated-private-source'
P=B/'project'
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha((B/'actual-import-receipt.json').read_bytes())=='df40c0e5947a79351424e312fdf2b26865cd4f638f2c044b59f48f6ebbf01a6d'
ledger=json.loads((B/'actual-source-files.json').read_text())
assert sha((B/'actual-source-files.json').read_bytes())=='4aa6fffb89504e6de49ef29063332c7404eb80d8948e35663c3a0de63cb4654c'
assert sha((P/'candidate-layout-balanced-r218.json').read_bytes())=='8ea6980ea1149125344aefafb012b066d59b30af3f8e9e660e813d1949c8eeaf'
changes={}
def edit(name,pairs):
 path=P/name
 old=path.read_text();s=old
 assert sha(old.encode())==ledger[name],name
 for a,b in pairs:
  assert s.count(a)==1,(name,a[:80],s.count(a))
  s=s.replace(a,b)
 back=s
 for a,b in reversed(pairs):
  assert back.count(b)==1,(name,b[:80],back.count(b))
  back=back.replace(b,a)
 assert back==old,name
 (D/name).write_text(s)
 (D/(name+'.patch')).write_text(''.join(difflib.unified_diff(old.splitlines(True),s.splitlines(True),fromfile='a/'+name,tofile='b/'+name)))
 changes[name]={'before':sha(old.encode()),'after':sha(s.encode()),'bytes':len(s.encode()),'exact_inverse':True}
edit('frontier_v45_civic_parallel_fronts_geometry_candidate.gd',[
('static func r218_native_requested()->bool:\n\treturn not OS.has_feature("web") and R218_NATIVE_ARG in OS.get_cmdline_user_args()','''static func r218_native_requested()->bool:
	return not OS.has_feature("web") and R218_NATIVE_ARG in OS.get_cmdline_user_args()
# Distinct private Web export argument only; not the old native direct
# test argument, query string, storage or JavaScript command admission.
const R272_WEB_ARG="--r272-private-six-balanced-web"
static func r272_web_requested()->bool:
	return OS.has_feature("web") and R272_WEB_ARG in OS.get_cmdline_user_args()
static func r218_variant_requested()->bool:
	return r218_native_requested() or r272_web_requested()'''),
('var alternate:bool=requested_layout_identity==R218_ID and r218_native_requested()','var alternate:bool=requested_layout_identity==R218_ID and r218_variant_requested()')])
edit('frontier_v45_civic_parallel_fronts_match_candidate.gd',[
('static func r218_native_requested()->bool:return ParallelMap.r218_native_requested()','''static func r218_native_requested()->bool:return ParallelMap.r218_native_requested()
static func r218_variant_requested()->bool:return ParallelMap.r218_variant_requested()
static func r272_web_requested()->bool:return ParallelMap.r272_web_requested()'''),
('return r218_native_requested() and open_identity==R218_MODEL_ID','return r218_variant_requested() and open_identity==R218_MODEL_ID'),
('var alternate:bool=requested_layout_identity==R218_MODEL_ID and r218_native_requested()','var alternate:bool=requested_layout_identity==R218_MODEL_ID and r218_variant_requested()'),
('"scope":"initial native service only; no actual battle outcome or Web admission"','"scope":"initial native service only; no actual battle outcome or Web runtime proof"')])
edit('frontier_r46_parallel_fronts_private.gd',[
('preset==Scope.R218_PRESET and Scope.Model.r218_native_requested()','preset==Scope.R218_PRESET and Scope.Model.r218_variant_requested()')])
router='frontier_r121_native_match_router.gd'
edit(router,[
('var pending:=false','''# Existing default Web rows stay 2/4. The additional exact R218 row is
# exposed only by this distinct source overlay + the sealed private build
# argument and the actual packaged original R218 manifest digest.
const R272_WEB_ARG="--r272-private-six-balanced-web"
const R272_MANIFEST="res://candidate-layout-balanced-r218.json"
const R272_MANIFEST_SHA="8ea6980ea1149125344aefafb012b066d59b30af3f8e9e660e813d1949c8eeaf"
const R272_BALANCED_WEB_ROW:Dictionary={"count":6,"label":"3 對 3","detail":"六人均衡鐵礦前線 · 六角地形 · 私人試玩 · 不儲存","scene":"res://frontier_r46_parallel_fronts_view.tscn","view":"res://frontier_r46_parallel_fronts_view.gd","model":"res://frontier_v45_civic_parallel_fronts_match_candidate.gd","geometry":"v218_parallel_fronts_equal_service_geometry_v1","identity":"v218_parallel_fronts_equal_service_model_v1","width":337,"hex":true,"seed":6}
var r272_web_admission_ready:=false
var r272_pending_count:=0
var pending:=false'''),
('func _admitted(count:int)->bool:\n\tvar table:Dictionary=WEB_ADMITTED if OS.has_feature("web") else NATIVE_ADMITTED\n\treturn table.get(count,false)==true','''func r272_private_six_requested()->bool:
	return OS.has_feature("web") and r272_web_admission_ready and R272_WEB_ARG in OS.get_cmdline_user_args()
func _mode_row(count:int)->Dictionary:
	return R272_BALANCED_WEB_ROW if count==6 and r272_private_six_requested() else MODES[count]
func _admitted(count:int)->bool:
	if count==6 and r272_private_six_requested():return true
	var table:Dictionary=WEB_ADMITTED if OS.has_feature("web") else NATIVE_ADMITTED
	return table.get(count,false)==true
func r272_six_route_mount_allowed(v:Node)->bool:
	return r272_private_six_requested() and pending and r272_pending_count==6 and current_count==4 and actual_source_view_id!=0 and _exact_view(v,R272_BALANCED_WEB_ROW) and v.title_active and not v.transition_pending'''),
('var r:Dictionary=MODES[count]','var r:Dictionary=_mode_row(count)'),
('if not ResourceLoader.exists(MODES[count].scene):return false\n\tpending=true\n\tactual_source_view_id=from_view.get_instance_id()','''if not ResourceLoader.exists(_mode_row(count).scene):return false
	pending=true
	r272_pending_count=count
	actual_source_view_id=from_view.get_instance_id()'''),
('if not pending or source_id!=actual_source_view_id or not _current_hub(current) or current.get_instance_id()!=source_id:\n\t\tpending=false','''if not pending or r272_pending_count!=count or source_id!=actual_source_view_id or not _admitted(count) or not _current_hub(current) or current.get_instance_id()!=source_id:
		pending=false;r272_pending_count=0'''),
('var row:Dictionary=MODES[count]','var row:Dictionary=_mode_row(count)'),
('if err!=OK:\n\t\tpending=false\n\t\tif _current_hub(current)','if err!=OK:\n\t\tpending=false;r272_pending_count=0\n\t\tif _current_hub(current)'),
('''		if _actual_match(v,row):
			current_count=count
			pending=false
			actual_source_view_id=0
			_publish_route_observation(count,true)
			return''','''		if _actual_match(v,row):
			current_count=count
			pending=false
			r272_pending_count=0
			actual_source_view_id=0
			# The Web six model, fog, five exact AIs and real no-save UI
			# already validated. Now release only that held real scene.
			if OS.has_feature("web") and count==6 and not v.r272_confirm_web_route(self):
				pending=true
				await _return_hub("六人戰場未能解除輸入保護")
				return
			_publish_route_observation(count,true)
			return'''),
('''	# 2/6 have no save; their own exact scopes, underlying native setup,
	# and per-mode gates remain primary. Router adds one cross-route fence.
	return is_instance_valid(v.pause_ui) and not is_instance_valid(v.pause_ui.save_button)''','''	# Six Web must use the actual alternate identity and its real
	# setup-only six-seat service proof, never the old R102 fallback.
	if OS.has_feature("web") and row.count==6:
		if not r272_private_six_requested() or not model.r218_identity() or not v.r272_web_route_gate_valid(pending and r272_pending_count==6):return false
		var proof:Dictionary=model.r218_access_evidence
		if proof.get("actual_model_setup_tick",-1)!=0 or not proof.get("actual_equal_per_lane",false) or not proof.get("actual_native_home_and_stock_totals_unchanged",false) or proof.get("rows",[]).size()!=6:return false
		for seat:int in 6:
			if proof.rows[seat].seat!=seat or proof.rows[seat].actual_native_bonus_contact_steps!=[43,44,87]:return false
	# 2/6 have no save; their own exact scopes, underlying native setup,
	# and per-mode gates remain primary. Router adds one cross-route fence.
	return is_instance_valid(v.pause_ui) and not is_instance_valid(v.pause_ui.save_button)'''),
('not _actual_match(v,MODES[current_count])','not _actual_match(v,_mode_row(current_count))'),
('pending=true\n\t_return_hub.call_deferred("")','pending=true;r272_pending_count=0\n\t_return_hub.call_deferred("")'),
('func _return_hub(message:String):\n\tvar tree:=get_tree()','func _return_hub(message:String):\n\tr272_pending_count=0\n\tvar tree:=get_tree()'),
('func _ready():\n\tif not OS.has_feature("web"):return\n\tvar timer:=Timer.new()','''func _ready():
	if not OS.has_feature("web"):return
	# A missing / altered raw manifest is a held route, not a claim of
	# balanced gameplay. Actual model setup still independently checks it.
	if R272_WEB_ARG in OS.get_cmdline_user_args():
		r272_web_admission_ready=FileAccess.file_exists(R272_MANIFEST) and FileAccess.get_sha256(R272_MANIFEST)==R272_MANIFEST_SHA and ResourceLoader.exists(R272_BALANCED_WEB_ROW.scene) and ResourceLoader.exists(R272_BALANCED_WEB_ROW.view) and ResourceLoader.exists(R272_BALANCED_WEB_ROW.model)
	var timer:=Timer.new()'''),
('"web_admission":[2,4],"native_observed_ms"','"web_admission":([2,4,6] if r272_private_six_requested() else [2,4]),"native_observed_ms"'),
('''		elif not pending and current_count==4 and _exact_view(v,MODES[4]) and not v.title_active:
			result["state"]="four_native_unchanged"''','''		elif not pending and current_count==6 and r272_private_six_requested() and _actual_match(v,_mode_row(6)) and not v.staff_overview:
			var model=v.sim
			var input_ready:bool=not v.match_paused and not v.orientation_suspended and v.debrief==null and not v.match_menu_open() and not v.expanded_map_open() and model.winner<0 and v.is_processing() and not v.get_viewport().gui_disable_input
			var resources:Dictionary=_r209_static_resource_totals(model)
			resources["authored_equal"]=resources.authored_home_totals.size()==6 and resources.authored_home_count.size()==6 and resources.authored_home_totals.all(func(a):return a==resources.authored_home_totals[0]) and resources.authored_home_count.all(func(a):return a==resources.authored_home_count[0])
			# Static identical per-assigned-lane contact distances only.
			# Never disclose hidden live opposing stock, positions or routes.
			result.merge({"state":"six_balanced_private","model_instance":str(model.get_instance_id()),"model_script":model.get_script().resource_path,"native_identity":model.open_identity,"geometry":model.map.mirror_layout_id,"seats":model.players.size(),"width":model.map.width,"hex":model.map.hex,"human_seat":v.seat,"bot_count":model.players.size()-1,"tick":model.ticks,"keep_nodes":v.keep_views.size(),"fog_size":v.sight_now.size(),"current_fog_nonzero":v.sight_now.size()-v.sight_now.count(0),"explored_fog_nonzero":v.sight_then.size()-v.sight_then.count(0),"paused":v.match_paused,"input_allowed":input_ready,"save_mode":"fresh_only_codec_unqualified","static_resources":resources,"actual_initial_iron_service_equal":true,"actual_initial_assigned_lane_contact_steps":[43,44,87],"actual_no_save_button":not is_instance_valid(v.pause_ui.save_button),"actual_route_release":v.r272_route_release.duplicate(true),"own_selected":_r209_current_selected(v)},true)
			if v.match_paused:
				if is_instance_valid(v.pause_ui.confirmation) and v.pause_ui.confirmation.is_visible_in_tree():
					if v.pause_ui.pending_action=="title":_r209_button(v.pause_ui.confirmed_button,"confirm_return",result.buttons,vp)
				else:_r209_button(v.pause_ui.find_child("ReturnPocketTitle",true,false) as Button,"return_title",result.buttons,vp)
			else:_r209_button(v.pause_ui.open_button,"pause",result.buttons,vp)
		elif not pending and current_count==4 and _exact_view(v,MODES[4]) and not v.title_active:
			result["state"]="four_native_unchanged"''')])
edit('frontier_r158_native_title_modes.gd',[
('''		var expected:Dictionary=EXPECTED[row.count]
		for key:String in expected:''','''		var expected:Dictionary=EXPECTED[row.count]
		# Only exact source router + sealed private Web mode can present the
		# alternate balanced identity. Never accept a user-defined alias.
		if row.count==6 and OS.has_feature("web"):
			if not route.has_method("r272_private_six_requested") or not route.r272_private_six_requested():return {}
			expected=expected.duplicate(true)
			expected["geometry"]="v218_parallel_fronts_equal_service_geometry_v1"
			expected["identity"]="v218_parallel_fronts_equal_service_model_v1"
		for key:String in expected:'''),
('t.mode_name.text=("平行前線" if chosen==6 else "木材前線")+"  ·  "+label','''var six_name:String="均衡鐵礦前線（私人）" if chosen==6 and rows[chosen].geometry=="v218_parallel_fronts_equal_service_geometry_v1" else "平行前線"
	t.mode_name.text=(six_name if chosen==6 else "木材前線")+"  ·  "+label''')])
view='frontier_r46_parallel_fronts_view.gd'
edit(view,[
('var last_start:Dictionary={}', '''var last_start:Dictionary={}
var r272_hold_model:int=0
var r272_hold_prior_unhandled:=false
var r272_hold_viewport:Viewport
var r272_route_release:Dictionary={}'''),
('func _lab_scope()->bool:', '''# Web route only: exact pending router dispatch and actual current view.
# Native direct R218 retains its original explicit non-Web path.
func _r272_routed_variant()->bool:
	if not ParallelScope.Model.r272_web_requested():return false
	var router:Node=get_node_or_null("/root/R121NativeMatchRouter")
	return is_instance_valid(router) and router.get_script()!=null and router.get_script().resource_path=="res://frontier_r121_native_match_router.gd" and router.has_method("r272_six_route_mount_allowed") and router.r272_six_route_mount_allowed(self)
func _r272_hold_web_route()->bool:
	var vp:Viewport=get_viewport()
	if not ParallelScope.active_view(self) or not sim.r218_identity() or sim.ticks!=0 or is_processing() or vp.gui_disable_input or vp.disable_3d or not is_processing_unhandled_input() or r272_hold_model!=0:return false
	r272_hold_model=sim.get_instance_id()
	r272_hold_prior_unhandled=is_processing_unhandled_input()
	r272_hold_viewport=vp
	set_process_unhandled_input(false);vp.gui_disable_input=true
	return true
func _r272_release_route_hold():
	if r272_hold_model!=0:
		if is_instance_valid(r272_hold_viewport):r272_hold_viewport.gui_disable_input=false
		set_process_unhandled_input(r272_hold_prior_unhandled)
	r272_hold_model=0;r272_hold_viewport=null
func r272_web_route_gate_valid(held:bool)->bool:
	if not ParallelScope.active_view(self) or not sim.r218_identity():return false
	if held:
		return r272_hold_model==sim.get_instance_id() and r272_hold_viewport==get_viewport() and get_viewport().gui_disable_input and not is_processing() and not is_processing_unhandled_input() and sim.ticks==0
	return r272_hold_model==0 and r272_route_release.get("actual_model_instance","")==str(sim.get_instance_id()) and r272_route_release.get("actual_tick_zero_at_router_release",false)
func r272_confirm_web_route(router:Node)->bool:
	if router!=get_node_or_null("/root/R121NativeMatchRouter") or not is_instance_valid(router) or not router.r272_private_six_requested() or router.pending or router.current_count!=6 or not r272_web_route_gate_valid(true):return false
	r272_route_release={"actual_model_instance":str(sim.get_instance_id()),"actual_router_epoch":router.r122_route_epoch,"actual_tick_zero_at_router_release":sim.ticks==0,"actual_process_off_before_release":not is_processing(),"actual_gui_held_before_release":get_viewport().gui_disable_input,"actual_unhandled_input_held_before_release":not is_processing_unhandled_input()}
	_r272_release_route_hold();set_process(true)
	r272_route_release["actual_process_running"]=is_processing()
	r272_route_release["actual_input_released"]=not get_viewport().gui_disable_input and is_processing_unhandled_input()
	return r272_route_release.actual_process_running and r272_route_release.actual_input_released

func _lab_scope()->bool:'''),
('func _show_lab_menu():\n\t_r142_light_reset_lighting();','func _show_lab_menu():\n\t_r272_release_route_hold();r272_route_release.clear()\n\t_r142_light_reset_lighting();'),
('if _r218_direct_variant():heading.text="六人均衡鐵礦前線（私人）";title_new.text="開始均衡鐵礦前線"','if _r218_direct_variant() or _r272_routed_variant():heading.text="六人均衡鐵礦前線（私人）";title_new.text="開始均衡鐵礦前線"'),
('if _r218_direct_variant() else "對稱初始路距｜AI 戰略尚未完整驗證"','if (_r218_direct_variant() or _r272_routed_variant()) else "對稱初始路距｜AI 戰略尚未完整驗證"'),
('''	var r:=ParallelEntry.start(ParallelScope.R218_PRESET if _r218_direct_variant() else ParallelScope.PRESET,count,session_seed)''','''	var routed_web:bool=_r272_routed_variant()
	# No unadmitted standalone/direct six Web start or fallback to R102.
	if OS.has_feature("web") and not routed_web:return false
	var r:=ParallelEntry.start(ParallelScope.R218_PRESET if (_r218_direct_variant() or routed_web) else ParallelScope.PRESET,count,session_seed)'''),
('''	_r142_light_apply_lighting()
	set_process(true)
	return true''','''	_r142_light_apply_lighting()
	if routed_web:
		# Router must confirm the actual alternate model, six keeps,
		# native five AIs, fog and no-save UI before the game clock/input.
		if not _r272_hold_web_route():
			_show_lab_menu();lab_status.text="六人戰場輸入保護未能建立";return false
		return true
	set_process(true)
	return true'''),
('''	var input_ready:bool=active and not match_paused and not orientation_suspended and debrief==null and not match_menu_open() and not expanded_map_open() and sim.winner<0
	result.merge({"schema":"vc-r122-six-native-readback/1","profile":ParallelScope.PROFILE,"geometry":ParallelScope.Geometry.CANDIDATE_ID,"model":ParallelScope.Model.PARALLEL_MODEL_ID,"sequence":r122_native_readback_seq,"native_canvas_only":true,"renderer_created":false,"native_draw_lease":false,"input_allowed":input_ready,"native_observed_ms":Time.get_ticks_msec()},true)''','''	var active_web:bool=active and ParallelScope.Model.r272_web_requested() and sim.r218_identity()
	var input_ready:bool=active and r272_hold_model==0 and not match_paused and not orientation_suspended and debrief==null and not match_menu_open() and not expanded_map_open() and sim.winner<0 and is_processing() and not get_viewport().gui_disable_input
	result.merge({"schema":"vc-r122-six-native-readback/1","profile":("vc-r272-private-six-balanced-web/1" if active_web else ParallelScope.PROFILE),"geometry":(sim.map.mirror_layout_id if active else ""),"model":(sim.open_identity if active else ""),"actual_model_instance":(str(sim.get_instance_id()) if active else ""),"sequence":r122_native_readback_seq,"native_canvas_only":true,"renderer_created":false,"native_draw_lease":false,"input_allowed":input_ready,"native_observed_ms":Time.get_ticks_msec(),"actual_route_release":r272_route_release.duplicate(true)},true)'''),
('func _exit_tree():\n\t_r142_light_reset_lighting();','func _exit_tree():\n\t_r272_release_route_hold()\n\t_r142_light_reset_lighting();')])
# Recreate exact full proposed source ledger, same source paths; no import.
expected=dict(ledger)
for n,row in changes.items():expected[n]=row['after']
(D/'expected-source-files.json').write_text(json.dumps(expected,indent=2,sort_keys=True)+'\n')
receipt={'schema':'vc-r272-guarded-balanced-six-web-source/1','source_only':True,'public':False,'actual_runtime':False,
 'base_actual_import_receipt_sha256':sha((B/'actual-import-receipt.json').read_bytes()),'base_source_files_sha256':sha((B/'actual-source-files.json').read_bytes()),
 'base_import_count':806,'source_count':len(expected),'new_source_paths':[],'new_raw_assets':[],'new_uid':[],
 'exact_source_changes':changes,'expected_source_files_sha256':sha((D/'expected-source-files.json').read_bytes()),
 'all_other_source_paths_unchanged':True,'original_balanced_manifest_sha256':sha((P/'candidate-layout-balanced-r218.json').read_bytes()),
 'native_default_unchanged':True,'default_web_admission_unchanged':[2,4],'explicit_private_web_admission':[2,4,6],
 'required_private_argument':'--r272-private-six-balanced-web',
 'scope':'real 337 axial R218 variant only, actual native exact 5 bots/no-save/current camera and fog; clock and UI/unhandled input held until router exact actual verification',
 'future_browser_observation_gates_sha256':sha((D/'proof-gates.mjs').read_bytes()),'future_one_pass_proof_plan_sha256':sha((D/'README.md').read_bytes()),
 'actual_browser_playability_verified':False,'actual_phone_performance_verified':False,'actual_raster_verified':False,'actual_save_supported':False}
(D/'source-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(sha((D/'source-receipt.json').read_bytes()))
