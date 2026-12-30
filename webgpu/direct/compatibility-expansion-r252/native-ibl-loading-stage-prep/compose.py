from pathlib import Path
import hashlib,json,difflib
D=Path(__file__).resolve().parent;W=D.parent;P=W/'vc-r243-integrated-private-source/project';V=P/'frontier_r51_spacing_view.gd';H=P/'frontier_r220_native_sky_ibl.gd';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(H)=='0f7214e8d2c89fdfb3adf403740f4ab89e4c34f25a48a77275956134f3fbea89'
oldv=V.read_text(); oldh=H.read_text()
def one(s,a,b):
 assert s.count(a)==1,(a,s.count(a));return s.replace(a,b,1)
def patch_helper(s):
 s=one(s,'const AA_ARG=', 'const LOADING_ARG="--r252-native-sky-loading-private"\nconst AA_ARG=')
 s=one(s,'func should_wait(v)->bool:', '''static func loading_requested()->bool:
	return requested() and LOADING_ARG in OS.get_cmdline_user_args()

func try_loading(v,backing:Vector2i,canvas_ok:bool)->bool:
	# Only the exact original fresh Start call, after native real model,
	# controller, fog, camera and original light mount, before process enable.
	# This is not active-battle instability bypass. One attempt, no fallback
	# to R220 active-bind or rerender if the initial loading gate holds.
	if not loading_requested() or attempted:return false
	attempted=true
	if not Scope.active_view(v) or v.is_processing() or v.sim.ticks!=0 or v.match_paused or v.transition_pending or v.orientation_suspended or not v.touch.positions.is_empty() or not canvas_ok:
		reason="r252_exact_fresh_loading_scope_held";return false
	model_id=v.sim.get_instance_id()
	var vp:Viewport=v.get_viewport()
	if backing.x<=0 or backing.y<=0 or backing.x*backing.y>MAX_OUTPUT_PIXELS or vp.msaa_3d!=Viewport.MSAA_DISABLED or not is_equal_approx(vp.scaling_3d_scale,1.) or vp.use_hdr_2d or vp.use_xr or vp.gui_disable_input or vp.disable_3d:
		reason="r252_fresh_loading_budget_or_viewport_held";return false
	queued=true;reason="r252_one_fresh_native_loading_request"
	return commit(v)

func loading_hold(reason_text:String)->void:
	if not loading_requested():return
	retire(reason_text)
	attempted=true

func should_wait(v)->bool:''')
 s=one(s,'return requested() and not attempted and Scope.active_view(v) and v.sim.ticks<MIN_NATIVE_TICK','return requested() and not loading_requested() and not attempted and Scope.active_view(v) and v.sim.ticks<MIN_NATIVE_TICK')
 s=one(s,'if not requested() or attempted or not Scope.active_view(v) or v.sim.ticks<MIN_NATIVE_TICK:return false','if not requested() or loading_requested() or attempted or not Scope.active_view(v) or v.sim.ticks<MIN_NATIVE_TICK:return false')
 return s

def patch_view(s):
 anchor='var r220_ibl=R220SkyIBL.new()\n'
 s=one(s,anchor,anchor+'''# R252 optional bounded genuine first loading frame. No additional 3D world,
# renderer, gameplay model or synthetic GPU work. Original title stays 2D.
const R252_LOAD_LIMIT_MS:=1500
var r252_loading:=false
var r252_load_model:int=0
var r252_load_world:int=0
var r252_load_started:int=0
var r252_load_backing:=Vector2i.ZERO
var r252_load_layer:CanvasLayer
var r252_load_receipt:Dictionary={}
func _r252_prepare_fresh_loading()->bool:
	if not R220SkyIBL.loading_requested():return false
	var backing:Vector2i=_r126_actual_canvas_backing()
	var b:Dictionary=R161NativeQuality.read_canvas()
	var ok:bool=_r126_quality_enabled() and R161NativeQuality.enabled() and r161_high_requested and bool(r126_quality_receipt.get("actual_canvas_budget_admitted",false)) and b.get("schema","")=="vc-r161-native-canvas-budget/1" and int(b.get("activePointerCount",-1))==0 and not b.get("pendingResize",true) and r174_quality_model==sim.get_instance_id() and r174_quality_backing==backing and is_equal_approx(r174_stage_cap,1.)
	# Source bridge stays native-only: current transition flag will fence all
	# existing native scope/JS input while actual fresh draw is awaited.
	if is_instance_valid(spacing_render_bridge) and (spacing_render_bridge.transition_state!="native" or spacing_render_bridge.transition_changed_process):ok=false
	r252_load_receipt={"schema":"vc-r252-native-fresh-loading-ibl/1","actual_requested":true,"actual_loading_mount_attempted":true,"actual_process_off_before_mount":not is_processing(),"actual_tick_before_mount":sim.ticks,"actual_backing":[backing.x,backing.y],"actual_same_native_environment_requested":false,"actual_native_postdraw_seen":false,"actual_gpu_completion_verified":false,"actual_raster_verified":false,"actual_phone_verified":false,"actual_original_active_battle_stability_unchanged":true,"actual_no_new_3d_viewport":true}
	if not r220_ibl.try_loading(self,backing,ok):
		r252_load_receipt["actual_reason"]=r220_ibl.reason;return false
	r252_load_model=sim.get_instance_id();r252_load_world=world.get_instance_id();r252_load_backing=backing;r252_load_started=Time.get_ticks_msec();r252_loading=true
	r252_load_receipt["actual_same_native_environment_requested"]=true
	r252_load_receipt["actual_model_instance"]=str(r252_load_model)
	# Keep the already disabled original simulator off for exactly this
	# bounded first genuine render. No active game/clicks until completion.
	transition_pending=true
	get_viewport().gui_disable_input=true
	r252_load_layer=CanvasLayer.new();r252_load_layer.name="R252NativeLightLoading";r252_load_layer.layer=127;add_child(r252_load_layer)
	var panel:=ColorRect.new();panel.color=Color(0.035,0.06,0.05,.72);panel.mouse_filter=Control.MOUSE_FILTER_STOP;r252_load_layer.add_child(panel);panel.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var text:=Label.new();text.text="正在載入戰場光影…";text.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER;text.vertical_alignment=VERTICAL_ALIGNMENT_CENTER;text.add_theme_font_size_override("font_size",24);text.mouse_filter=Control.MOUSE_FILTER_IGNORE;panel.add_child(text);text.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	RenderingServer.frame_post_draw.connect(_r252_first_actual_draw,CONNECT_ONE_SHOT)
	get_tree().create_timer(float(R252_LOAD_LIMIT_MS)/1000.,true,false,true).timeout.connect(_r252_loading_deadline.bind(r252_load_model,r252_load_world),CONNECT_ONE_SHOT)
	return true
func _r252_first_actual_draw()->void:
	if r252_loading:call_deferred("_r252_finish_loading",r252_load_model,r252_load_world,true)
func _r252_loading_deadline(model_id:int,world_id:int)->void:
	if r252_loading and r252_load_model==model_id and r252_load_world==world_id:_r252_finish_loading(model_id,world_id,false)
func _r252_clear_loading()->void:
	if RenderingServer.frame_post_draw.is_connected(_r252_first_actual_draw):RenderingServer.frame_post_draw.disconnect(_r252_first_actual_draw)
	if is_instance_valid(r252_load_layer):
		if r252_load_layer.get_parent()==self:remove_child(r252_load_layer)
		r252_load_layer.queue_free()
	r252_load_layer=null
	if r252_loading:
		get_viewport().gui_disable_input=false
		transition_pending=false
	r252_loading=false;r252_load_model=0;r252_load_world=0;r252_load_backing=Vector2i.ZERO
func _r252_finish_loading(model_id:int,world_id:int,actual_postdraw:bool)->void:
	if not r252_loading or model_id!=r252_load_model or world_id!=r252_load_world:return
	var elapsed:int=Time.get_ticks_msec()-r252_load_started
	var backing:Vector2i=r252_load_backing
	var same_scene_model:bool=not title_active and lab_ready and sim!=null and sim.get_instance_id()==model_id and is_instance_valid(world) and world.get_instance_id()==world_id
	var exact:bool=same_scene_model and not is_processing() and not match_paused and sim.ticks==0
	var b:Dictionary=R161NativeQuality.read_canvas()
	var canvas_ok:bool=b.get("schema","")=="vc-r161-native-canvas-budget/1" and int(b.get("activePointerCount",-1))==0 and not b.get("pendingResize",true) and _r126_actual_canvas_backing()==backing
	_r252_clear_loading()
	var current:bool=exact and SpacingScope.active_view(self)
	var bound:bool=current and bool(r220_ibl.receipt(self).get("actual_native_environment_bound",false))
	var accepted:bool=bound and canvas_ok and actual_postdraw and elapsed>=0 and elapsed<=R252_LOAD_LIMIT_MS
	r252_load_receipt["actual_native_postdraw_seen"]=actual_postdraw
	r252_load_receipt["actual_loading_elapsed_ms"]=elapsed
	r252_load_receipt["actual_same_current_native_tick_zero"]=current
	r252_load_receipt["actual_current_environment_kept"]=accepted
	r252_load_receipt["actual_gpu_completion_verified"]=false
	r252_load_receipt["actual_reason"]="actual_loading_postdraw_with_environment_bound_gpu_unverified" if accepted else "loading_hold_restore_original_environment_no_retry"
	if not accepted:r220_ibl.loading_hold("r252_loading_postdraw_or_current_scope_held")
	if same_scene_model:
		# Resume original process lifecycle even if a real background/pause/
		# resize changed eligibility during the hold; _process itself respects
		# its original pause/orientation controls. Never start a replacement.
		_r174_begin_stage("r252_loading_completed_standard_base" if accepted else "r252_loading_fallback_standard_base")
		set_process(true)
''')
 # Exact fresh New only; Continue stays original R220 default logic (loading option is fresh only).
 s=one(s,'\tr86_tactical_camera_receipt=R86TacticalCamera.apply(self,true)\n\t_r130_apply_lighting()\n\t_r126_apply_default_render_quality()\n\tset_process(true)\n\treturn true','\tr86_tactical_camera_receipt=R86TacticalCamera.apply(self,true)\n\t_r130_apply_lighting()\n\t_r126_apply_default_render_quality()\n\tif not _r252_prepare_fresh_loading():set_process(true)\n\treturn true')
 s=one(s,'func _show_lab_menu():\n\tr148_continue_busy', 'func _show_lab_menu():\n\t_r252_clear_loading()\n\tr252_load_receipt.clear()\n\tr148_continue_busy')
 s=one(s,'func _exit_tree():\n\tif RenderingServer', 'func _exit_tree():\n\t_r252_clear_loading()\n\tif RenderingServer')
 s=one(s,'func _input(event:InputEvent):\n\tif is_instance_valid(r123_command_trace)', 'func _input(event:InputEvent):\n\tif r252_loading:\n\t\tget_viewport().set_input_as_handled();return\n\tif is_instance_valid(r123_command_trace)')
 s=one(s,'func _unhandled_input(event:InputEvent):\n\tif is_instance_valid(r123_command_trace)', 'func _unhandled_input(event:InputEvent):\n\tif r252_loading:\n\t\tget_viewport().set_input_as_handled();return\n\tif is_instance_valid(r123_command_trace)')
 s=one(s,'func command(action:String):\n\tif action==', 'func command(action:String):\n\tif r252_loading:return\n\tif action==')
 s=one(s,'\tresult["r118_manual_save"]=', '\tif R220SkyIBL.loading_requested():result["r252_native_ibl_loading"]=r252_load_receipt.duplicate(true)\n\tresult["r118_manual_save"]=')
 return s
if __name__=='__main__':
 for p,o,n in [(H,oldh,patch_helper(oldh)),(V,oldv,patch_view(oldv))]:
  (D/p.name).write_text(n);(D/(p.stem+'.patch')).write_text(''.join(difflib.unified_diff(o.splitlines(True),n.splitlines(True),fromfile=p.name,tofile=p.name)))
 print({p.name:sha(D/p.name) for p in (H,V)})
