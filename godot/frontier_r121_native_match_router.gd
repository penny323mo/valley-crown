extends Node
## Source-only candidate, not registered in existing R119. Combined export
## qualification must explicitly replace immutable admission table; runtime
## URLs, JS, saves, analytics and remote flags cannot enable extra routes.
const HUB="res://frontier_r51_spacing_view.tscn"
const NATIVE_ADMITTED:Dictionary={2:true,4:true,6:true}
# Explicit source-only private opt-in in this distinct candidate PCK only.
# Original public/default R204 source retains WEB_ADMITTED={4:true}.
const WEB_ADMITTED:Dictionary={2:true,4:true}
const MODES:Dictionary={
	2:{"count":2,"label":"1 對 1","detail":"雙人木材前線 · 197 格 · 不儲存","scene":"res://frontier_r62_duel_art_view.tscn","view":"res://frontier_r62_duel_art_view.gd","model":"res://frontier_v17_civic_crossroads_timber_match.gd","geometry":"v15_civic_crossroads_2p_geometry_v1","identity":"v17_civic_crossroads_timber_model_2p_v1","width":197,"hex":false,"seed":2},
	4:{"count":4,"label":"2 對 2","detail":"四人木材前線 · 257 格 · 手動存檔紀錄","scene":HUB,"view":"res://frontier_r51_spacing_view.gd","model":"res://frontier_r50_timber_reserved_contacts_candidate.gd","geometry":"v15_civic_crossroads_4p_geometry_v1","identity":"v17_civic_crossroads_timber_model_4p_v1","width":257,"hex":false,"seed":1},
	6:{"count":6,"label":"3 對 3","detail":"六人平行前線 · 六角地形 · 不儲存","scene":"res://frontier_r46_parallel_fronts_view.tscn","view":"res://frontier_r46_parallel_fronts_view.gd","model":"res://frontier_v45_civic_parallel_fronts_match_candidate.gd","geometry":"v102_parallel_fronts_equal_neutral_geometry_v1","identity":"v102_parallel_fronts_equal_neutral_model_v1","width":337,"hex":true,"seed":6}
}
# Distinct private native mode key; actual player count remains six.
# The normal 337 row, old save namespace and Web tables never admit it.
const LARGE_MODE:=106
const LARGE_SAVE_MODE:=107
const PRACTICE_MODE:=108
const LARGE_MANIFEST="res://candidate-layout-large-six-research.json"
const LARGE_MANIFEST_SHA="7d1de790fb07c89bed840a3971fa4bbd5a51e44fa22f30a1f7925c00df50de57"
const LARGE_NATIVE_ROW:Dictionary={"mode_key":LARGE_MODE,"count":6,"label":"大型六人戰場","detail":"廣域 389 格 · 私人原生 · 不儲存","scene":"res://frontier_r46_parallel_fronts_view.tscn","view":"res://frontier_r46_parallel_fronts_view.gd","model":"res://frontier_v45_civic_parallel_fronts_match_candidate.gd","geometry":"vc_large_parallel_research_geometry_v1","identity":"vc_large_parallel_research_model_v1","width":389,"hex":true,"seed":6}
const LARGE_SAVE_NATIVE_ROW:Dictionary={"mode_key":LARGE_SAVE_MODE,"count":6,"label":"大型六人戰場・存檔","detail":"廣域 389 格 · 私人原生 · 獨立核驗續玩","scene":"res://frontier_r46_parallel_fronts_view.tscn","view":"res://frontier_r46_parallel_fronts_view.gd","model":"res://frontier_v45_civic_parallel_fronts_match_candidate.gd","geometry":"vc_large_parallel_research_geometry_v1","identity":"vc_large_parallel_research_model_v1","width":389,"hex":true,"seed":6}
const PRACTICE_NATIVE_ROW:Dictionary={"mode_key":PRACTICE_MODE,"count":6,"label":"3 對 3・練習","detail":"337 格 · 較慢擴張 · 私人原生 · 獨立存檔","scene":"res://frontier_r46_parallel_fronts_view.tscn","view":"res://frontier_r46_parallel_fronts_view.gd","model":"res://frontier_v45_civic_parallel_fronts_match_candidate.gd","geometry":"v102_parallel_fronts_equal_neutral_geometry_v1","identity":"v102_parallel_fronts_equal_neutral_model_v1","width":337,"hex":true,"seed":6,"difficulty_profile":"practice","controller_profile":"vc-r102-native-six-practice-fresh/1"}
var practice_native_current:=false
var large_native_current:=false
var large_native_mode:=0

# Existing default Web rows stay 2/4. The additional exact R218 row is
# exposed only by this distinct source overlay + the sealed private build
# argument and the actual packaged original R218 manifest digest.
const R402Gate=preload("res://frontier_r402_private_r102_gate.gd")
const R402_WEB_ROW:Dictionary={"count":6,"label":"3 對 3","detail":"六人平行前線 · 私人 R102 · 不儲存","scene":R402Gate.SCENE,"view":R402Gate.VIEW,"model":R402Gate.MODEL,"geometry":R402Gate.GEOMETRY_ID,"identity":R402Gate.MODEL_ID,"width":337,"hex":true,"seed":6}
var r402_web_admission_ready:=false
const R272_WEB_ARG="--r272-private-six-balanced-web"
const R272_MANIFEST="res://candidate-layout-balanced-r218.json"
const R272_MANIFEST_SHA="8ea6980ea1149125344aefafb012b066d59b30af3f8e9e660e813d1949c8eeaf"
const R272_BALANCED_WEB_ROW:Dictionary={"count":6,"label":"3 對 3","detail":"六人均衡鐵礦前線 · 六角地形 · 私人試玩 · 不儲存","scene":"res://frontier_r46_parallel_fronts_view.tscn","view":"res://frontier_r46_parallel_fronts_view.gd","model":"res://frontier_v45_civic_parallel_fronts_match_candidate.gd","geometry":"v218_parallel_fronts_equal_service_geometry_v1","identity":"v218_parallel_fronts_equal_service_model_v1","width":337,"hex":true,"seed":6}
var r272_web_admission_ready:=false
var r272_pending_count:=0
var pending:=false
var current_count:=4
var actual_source_view_id:=0
var r122_route_epoch:=0

func r272_private_six_requested()->bool:
	return OS.has_feature("web") and r272_web_admission_ready and R272_WEB_ARG in OS.get_cmdline_user_args() and not R402Gate.ARG in OS.get_cmdline_user_args()
func r402_private_six_requested()->bool:
	return OS.has_feature("web") and r402_web_admission_ready and R402Gate.exact_args(OS.get_cmdline_user_args())
func large_private_native_admitted()->bool:
	return not OS.has_feature("web") and OS.get_cmdline_user_args()==PackedStringArray(["--vc-large-six-native-research"]) and FileAccess.file_exists(LARGE_MANIFEST) and FileAccess.get_sha256(LARGE_MANIFEST)==LARGE_MANIFEST_SHA and ResourceLoader.exists(LARGE_NATIVE_ROW.scene) and ResourceLoader.exists(LARGE_NATIVE_ROW.model)
func large_save_native_admitted()->bool:
	return NativeSixCheckpoint.new(true)._native_enabled() and FileAccess.file_exists(LARGE_MANIFEST) and FileAccess.get_sha256(LARGE_MANIFEST)==LARGE_MANIFEST_SHA and ResourceLoader.exists(LARGE_SAVE_NATIVE_ROW.scene) and ResourceLoader.exists(LARGE_SAVE_NATIVE_ROW.model)
func large_native_route_mount_allowed(v:Node)->bool:
	return r272_pending_count in [LARGE_MODE,LARGE_SAVE_MODE] and _admitted(r272_pending_count) and pending and current_count==4 and actual_source_view_id!=0 and _exact_view(v,_mode_row(r272_pending_count)) and v.title_active and not v.transition_pending
func large_save_route_allowed(v:Node)->bool:
	return large_save_native_admitted() and _exact_view(v,LARGE_SAVE_NATIVE_ROW) and ((pending and r272_pending_count==LARGE_SAVE_MODE and actual_source_view_id!=0 and current_count==4) or (not pending and large_native_mode==LARGE_SAVE_MODE and current_count==6))
# This source-native opt-in is not admitted on Web, alternate command-line
# geometry or old slots. The user must select the distinct practice card.
func practice_native_admitted()->bool:
	return NativeSixCheckpoint.enabled() and ResourceLoader.exists(PRACTICE_NATIVE_ROW.scene) and ResourceLoader.exists("res://frontier_r46_parallel_fronts_practice_ai.gd")
func practice_route_allowed(v:Node)->bool:
	return practice_native_admitted() and _exact_view(v,PRACTICE_NATIVE_ROW) and ((pending and r272_pending_count==PRACTICE_MODE and actual_source_view_id!=0 and current_count==4) or (not pending and practice_native_current and current_count==6))
func _mode_row(count:int)->Dictionary:
	if count==PRACTICE_MODE:return PRACTICE_NATIVE_ROW
	if count==LARGE_MODE:return LARGE_NATIVE_ROW
	if count==LARGE_SAVE_MODE:return LARGE_SAVE_NATIVE_ROW
	if count==6 and r402_private_six_requested():return R402_WEB_ROW
	return R272_BALANCED_WEB_ROW if count==6 and r272_private_six_requested() else MODES[count]
func _admitted(count:int)->bool:
	if count==PRACTICE_MODE:return practice_native_admitted()
	if count==LARGE_MODE:return large_private_native_admitted()
	if count==LARGE_SAVE_MODE:return large_save_native_admitted()
	if count==6 and (r272_private_six_requested() or r402_private_six_requested()):return true
	var table:Dictionary=WEB_ADMITTED if OS.has_feature("web") else NATIVE_ADMITTED
	return table.get(count,false)==true
func r272_six_route_mount_allowed(v:Node)->bool:
	return r272_private_six_requested() and pending and r272_pending_count==6 and current_count==4 and actual_source_view_id!=0 and _exact_view(v,R272_BALANCED_WEB_ROW) and v.title_active and not v.transition_pending

func r402_six_route_mount_allowed(v:Node)->bool:
	return r402_private_six_requested() and pending and r272_pending_count==6 and current_count==4 and actual_source_view_id!=0 and _exact_view(v,R402_WEB_ROW) and v.title_active and not v.transition_pending

# Actual mount/reflow may run before input is released. The live hold and
# release are checked separately in the router and view.
func r402_six_view_allowed(v:Node)->bool:
	return r402_private_six_requested() and _exact_view(v,R402_WEB_ROW) and ((pending and r272_pending_count==6 and current_count==4 and actual_source_view_id!=0) or (not pending and current_count==6))

func admitted_rows()->Array:
	var rows:Array=[]
	for count:int in [2,4,6]:
		var r:Dictionary=_mode_row(count)
		if _admitted(count) and ResourceLoader.exists(r.scene):
			var copy:Dictionary=r.duplicate(true)
			if count==2 and NativeDuelCheckpoint.enabled():copy.detail="雙人木材前線 · 197 格 · 手動存檔紀錄"
			if count==6 and NativeSixCheckpoint.enabled():copy.detail="六人平行前線 · 六角地形 · 手動存檔紀錄"
			rows.append(copy)
	if practice_native_admitted():rows.append(PRACTICE_NATIVE_ROW.duplicate(true))
	if large_private_native_admitted():rows.append(LARGE_NATIVE_ROW.duplicate(true))
	if large_save_native_admitted():rows.append(LARGE_SAVE_NATIVE_ROW.duplicate(true))
	return rows

func _exact_view(v,row:Dictionary)->bool:
	return is_instance_valid(v) and v.get_script()!=null and v.get_script().resource_path==row.view and get_tree().current_scene==v

func _current_hub(v)->bool:
	return _exact_view(v,MODES[4]) and v.title_active and not v.transition_pending and not v.lab_new_pending and not v.r148_continue_busy and not v.save_busy and is_instance_valid(v.lab_menu) and v.lab_menu.find_child("R118ReadOnlyRecordsModal",true,false)==null

# Native fresh 4/6 loading presentation only. The existing router owns
# this single CanvasLayer across change_scene_to_file; no second scene,
# input dispatch, save read, new action or gameplay authority.
const R435_TITLE_ART="res://art/native-r76-title/valley-title-artwork.webp"
class R435LoadingFolio extends CanvasLayer:
	var cover:Control
	var image:TextureRect
	var shade:ColorRect
	var mode_label:Label
	var stage_label:Label
	var background_source:String=""
	func mount(art:Texture2D,font_body:Font,font_title:Font,mode_text:String):
		layer=120
		cover=Control.new();cover.name="R435NativeLoadingCover";cover.mouse_filter=Control.MOUSE_FILTER_STOP;add_child(cover)
		cover.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		cover.clip_contents=true
		image=TextureRect.new();image.texture=art;image.mouse_filter=Control.MOUSE_FILTER_IGNORE;image.expand_mode=TextureRect.EXPAND_IGNORE_SIZE;image.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_COVERED
		cover.add_child(image);image.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		background_source=art.resource_path
		shade=ColorRect.new();shade.color=Color("#101914a8");shade.mouse_filter=Control.MOUSE_FILTER_IGNORE
		cover.add_child(shade);shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		mode_label=Label.new();mode_label.text=mode_text;mode_label.mouse_filter=Control.MOUSE_FILTER_IGNORE
		mode_label.add_theme_font_override("font",font_body);mode_label.add_theme_color_override("font_color",Color("#e3ce9c"))
		mode_label.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART;mode_label.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
		cover.add_child(mode_label)
		stage_label=Label.new();stage_label.mouse_filter=Control.MOUSE_FILTER_IGNORE
		stage_label.add_theme_font_override("font",font_title);stage_label.add_theme_color_override("font_color",Color("#f2e5c4"))
		stage_label.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART;stage_label.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
		cover.add_child(stage_label)
		cover.resized.connect(_layout)
		_layout()
	func _layout():
		if not is_instance_valid(cover) or not cover.is_inside_tree() or cover.size.x<=0. or cover.size.y<=0.:return
		var safe:Rect2=cover.get_viewport().get_visible_rect()
		if OS.get_name() in ["iOS","Android"] and DisplayServer.get_name()!="headless":
			var native:=DisplayServer.get_display_safe_area()
			var inv:Transform2D=cover.get_viewport().get_screen_transform().affine_inverse()
			var a:Vector2=inv*Vector2(native.position)
			var z:Vector2=inv*Vector2(native.end)
			var inset:=Rect2(a,z-a)
			if inset.has_area() and safe.intersects(inset):safe=safe.intersection(inset)
		var margin:float=minf(maxf(14.,minf(safe.size.x,safe.size.y)*.04),minf(safe.size.x,safe.size.y)*.15)
		safe=safe.grow(-margin)
		if not safe.has_area():return
		var portrait:bool=safe.size.y>safe.size.x
		var width:float=safe.size.x if portrait else minf(safe.size.x*.78,700.)
		var title_size:int=roundi(clampf(minf(width*.075,safe.size.y*.10),24.,52.))
		var mode_size:int=roundi(clampf(float(title_size)*.52,15.,24.))
		stage_label.add_theme_font_size_override("font_size",title_size)
		mode_label.add_theme_font_size_override("font_size",mode_size)
		stage_label.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER if portrait else HORIZONTAL_ALIGNMENT_LEFT
		mode_label.horizontal_alignment=stage_label.horizontal_alignment
		var stage_h:float=minf(safe.size.y*.42,maxf(float(title_size)*2.2,stage_label.get_combined_minimum_size().y+6.))
		var mode_h:float=minf(safe.size.y*.25,maxf(float(mode_size)*1.8,mode_label.get_combined_minimum_size().y+4.))
		var x:float=safe.position.x
		var y:float=safe.end.y-stage_h-mode_h-6.
		mode_label.position=Vector2(x,y);mode_label.size=Vector2(width,mode_h)
		stage_label.position=Vector2(x,y+mode_h+6.);stage_label.size=Vector2(width,stage_h)
	func set_stage(text:String):
		stage_label.text=text
		_layout()

var r435_loading_folio:R435LoadingFolio
var r435_loading_receipt:Dictionary={}
var r435_loading_source_id:int=0
var r435_loading_count:int=0
func _r435_begin_fresh(count:int,source:Node)->bool:
	# Exact default, user-selected native route only. Private flags,
	# practice/389, Web, 2P, restores and direct standalone scenes unchanged.
	if OS.has_feature("web") or not OS.get_cmdline_user_args().is_empty() or count not in [4,6] or current_count!=4 or not _exact_view(source,MODES[4]) or not source.title_active or is_instance_valid(r435_loading_folio):return false
	if not is_instance_valid(source.r118_title_records):return false
	var title:Node=source.r118_title_records.get_parent()
	if title==null or title.get_script()==null or title.get_script().resource_path!="res://frontier_r122_cinematic_direct_title.gd" or title.r158_modes.chosen!=count:return false
	# This is the title's existing approved decorative artwork. It is not
	# a screenshot or rendering proof. Fail open to the original visuals.
	var art:Texture2D=title.get("fallback_source") as Texture2D
	if art==null or art.resource_path!=R435_TITLE_ART or art.get_size()!=Vector2(1599,900) or title.locale.body==null or title.locale.display==null:return false
	# Require the actual title font coverage for all visible stage text.
	var stage_font:Font=title.locale.display
	for c:String in "正在建立戰場載入主城與部隊":
		if not stage_font.has_char(c.unicode_at(0)):stage_font=title.locale.body;break
	for c:String in "正在建立戰場載入主城與部隊":
		if not stage_font.has_char(c.unicode_at(0)):return false
	r435_loading_source_id=source.get_instance_id();r435_loading_count=count
	r435_loading_folio=R435LoadingFolio.new();r435_loading_folio.name="R435NativeFreshLoadingFolio";add_child(r435_loading_folio)
	r435_loading_folio.mount(art,title.locale.body,stage_font,"%s · %d 格"%[MODES[count].label,MODES[count].width])
	r435_loading_receipt={"schema":"vc-r435-native-fresh-loading-folio/1","mode":count,"source_view":source.get_instance_id(),"actual_art_source":art.resource_path,"actual_art_size":[1599,900],"art_is_decorative":true,"actual_stages":[],"actual_no_new_buttons":r435_loading_folio.find_children("*","Button",true,false).is_empty(),"actual_added_3d_viewports":0,"actual_raster_verified":false}
	_r435_stage(count,"request_accepted","正在建立戰場")
	return true
func _r435_stage(count:int,key:String,copy:String):
	if count!=r435_loading_count or not is_instance_valid(r435_loading_folio):return
	r435_loading_folio.set_stage(copy)
	var v:Node=get_tree().current_scene
	var menu:CanvasLayer=v.get("lab_menu") as CanvasLayer if is_instance_valid(v) else null
	var above:bool=is_instance_valid(menu) and r435_loading_folio.layer>menu.layer and r435_loading_folio.cover.is_visible_in_tree()
	r435_loading_receipt.actual_stages.append({"stage":key,"frame":Engine.get_process_frames(),"actual_cover_visible":r435_loading_folio.cover.is_visible_in_tree(),"actual_layer_above_scene_menu":above,"actual_scene":v.scene_file_path if is_instance_valid(v) else ""})
func _r435_finish(count:int,why:String,confirmed:bool):
	if count!=r435_loading_count or not is_instance_valid(r435_loading_folio):return
	r435_loading_receipt["actual_confirmed_native_battle"]=confirmed
	r435_loading_receipt["actual_finish_reason"]=why
	remove_child(r435_loading_folio)
	r435_loading_receipt["actual_removed"]=not r435_loading_folio.is_inside_tree()
	r435_loading_folio.queue_free();r435_loading_folio=null
	r435_loading_count=0;r435_loading_source_id=0
func _r435_watch_four(source_id:int):
	# Existing 4P request owns all enable/disable, callbacks, scene and
	# error behavior. Observer only clears our cover at the actual result.
	for i:int in 120:
		await get_tree().process_frame
		if r435_loading_count!=4 or r435_loading_source_id!=source_id or not is_instance_valid(r435_loading_folio):return
		var v:Node=get_tree().current_scene
		if not _exact_view(v,MODES[4]) or v.get_instance_id()!=source_id:
			_r435_finish(4,"source_changed",false);return
		if _actual_match(v,MODES[4]):
			_r435_finish(4,"native_match_confirmed",true);return
		if not v.lab_new_pending and not v.transition_pending:
			_r435_finish(4,"original_route_finished_without_confirmation",false);return
	_r435_finish(4,"observation_limit_original_route_owns_result",false)

func observe_accepted_native_four_fresh(source:Node):
	# The exact R158 title intentionally owns direct four dispatch.
	# Presentation observes only a request actually admitted by that route.
	if is_instance_valid(source) and source.lab_new_pending and _r435_begin_fresh(4,source):_r435_watch_four.call_deferred(source.get_instance_id())

func request_mode(count:int,from_view:Node)->bool:
	if pending or not _admitted(count) or (not MODES.has(count) and count not in [LARGE_MODE,LARGE_SAVE_MODE,PRACTICE_MODE]) or not _current_hub(from_view):return false
	if count==4:
		# Exactly existing direct native start flow, no reentry via router.
		from_view.request_lab_new(4,true)
		observe_accepted_native_four_fresh(from_view)
		return true
	if not ResourceLoader.exists(_mode_row(count).scene):return false
	pending=true
	r272_pending_count=count
	actual_source_view_id=from_view.get_instance_id()
	for control:Node in from_view.lab_menu.find_children("*","Button",true,false):
		(control as Button).disabled=true
	_r435_begin_fresh(count,from_view)
	_switch_mode.call_deferred(count,actual_source_view_id)
	return true

func _switch_mode(count:int,source_id:int):
	var tree:=get_tree()
	await tree.process_frame # native button release/mouse-emulation boundary
	var current:Node=tree.current_scene
	if not pending or r272_pending_count!=count or source_id!=actual_source_view_id or not _admitted(count) or not _current_hub(current) or current.get_instance_id()!=source_id:
		pending=false;r272_pending_count=0
		if _current_hub(current):_unlock_failed_hub(current,"戰場選擇已失效")
		_r435_finish(count,"original_route_rejected",false)
		return
	var row:Dictionary=_mode_row(count)
	# change_scene_to_file guarantees old viewport/bridge/timer teardown;
	# no simultaneous full battle worlds or renderer/input ownership.
	var err:=tree.change_scene_to_file(row.scene)
	if err!=OK:
		pending=false;r272_pending_count=0
		if _current_hub(current):_unlock_failed_hub(current,"戰場未能載入")
		_r435_finish(count,"original_scene_switch_failed",false)
		return
	_r435_stage(count,"scene_switch_accepted","正在載入戰場")
	await tree.scene_changed
	_clear_route_observations(int(row.count))
	var v:Node=tree.current_scene
	if not pending or not _exact_view(v,row) or not v.title_active or v.transition_pending:
		await _return_hub("戰場身份未能核對")
		return
	_r435_stage(count,"exact_scene_entered","正在建立主城與部隊")
	# Only exact native route's own entry method creates model, binds AI,
	# constructs fog/UI, and starts simulation; never manufacture success.
	v.request_lab_new(int(row.count),true)
	for frame:int in range(120):
		await tree.process_frame
		if not _exact_view(v,row):break
		if _actual_match(v,row):
			current_count=int(row.count)
			practice_native_current=count==PRACTICE_MODE
			large_native_current=count in [LARGE_MODE,LARGE_SAVE_MODE]
			large_native_mode=count if large_native_current else 0
			pending=false
			r272_pending_count=0
			actual_source_view_id=0
			# The Web six model, fog, five exact AIs and real no-save UI
			# already validated. Now release only that held real scene.
			if OS.has_feature("web") and count==6 and not (v.r402_confirm_web_route(self) if r402_private_six_requested() else v.r272_confirm_web_route(self)):
				pending=true
				await _return_hub("六人戰場未能解除輸入保護")
				return
			_publish_route_observation(int(row.count),true)
			_r435_finish(count,"native_match_confirmed",true)
			return
		if frame>3 and v.title_active and not v.lab_new_pending and not v.transition_pending:break
	await _return_hub("戰場未通過原生控制器核對")

func _unlock_failed_hub(v:Node,message:String):
	if is_instance_valid(v.lab_status):v.lab_status.text=message
	for control:Node in v.lab_menu.find_children("*","Button",true,false):(control as Button).disabled=false
	var selector:Node=v.lab_menu.find_child("R121ActualModeSelector",true,false)
	if is_instance_valid(selector):selector.route_failed()

func _actual_match(v,row:Dictionary)->bool:
	if not _exact_view(v,row) or v.title_active or v.transition_pending or not v._lab_scope() or not is_instance_valid(v.camera) or v.lab_count!=row.count or v.seat!=0 or v.sim==null or v.bots==null:return false
	var model=v.sim
	if model.get_script()==null or model.get_script().resource_path!=row.model or model.open_identity!=row.identity or model.players.size()!=row.count or model.map.width!=row.width or model.map.mirror_layout_id!=row.geometry or model.map.hex!=row.hex or v.keep_views.size()!=row.count or v.sight_now.size()!=row.width*row.width or v.sight_then.size()!=row.width*row.width:return false
	if not is_same(v.bots.match_state,model) or v.bots.human_seat!=0 or model.home_food_handoff_seat!=0:return false
	for seat:int in range(1,row.count):
		if row==PRACTICE_NATIVE_ROW and not model._live(seat):continue
		if not v.bots._selected(seat):return false
	# Same authored terrain, explicitly distinct native difficulty and
	# exact practice controller; the standard 6P route cannot alias it.
	if row==PRACTICE_NATIVE_ROW:
		if not practice_route_allowed(v) or not v.r_native_six_practice_mode() or v.bots.get_script().resource_path!="res://frontier_r46_parallel_fronts_practice_ai.gd" or not range(1,6).all(func(s):return not model._live(s) or v.bots.practice_scope(s)) or not v.r_native_six_save_mode() or v.session_seed!=6 or not is_instance_valid(v.pause_ui) or v.pause_ui.get_script().resource_path!="res://frontier_native_six_manual_pause.gd" or not is_instance_valid(v.pause_ui.manual_button) or not v.pause_ui._practice_profile:return false
	elif row.count==6 and (v.r_native_six_practice_mode() or v.bots.get_script().resource_path!="res://frontier_r46_parallel_fronts_ai.gd"):return false
	# Independent native large row must be reached only from this exact
	# title dispatch; no direct scene or other six-mode alias.
	if row==LARGE_NATIVE_ROW:
		if not large_private_native_admitted() or not model.large_identity() or v.session_seed!=6 or not ((pending and r272_pending_count==LARGE_MODE and current_count==4) or (not pending and large_native_mode==LARGE_MODE and current_count==6)):return false
		if v.r_native_six_save_mode() or not is_instance_valid(v.pause_ui) or v.pause_ui.get_script().resource_path!="res://frontier_r46_parallel_fronts_pause.gd":return false
	if row==LARGE_SAVE_NATIVE_ROW:
		if not large_save_route_allowed(v) or not model.large_identity() or v.session_seed!=6 or not v.r_native_six_save_mode() or not v.r_native_large_save_mode() or not is_instance_valid(v.pause_ui) or v.pause_ui.get_script().resource_path!="res://frontier_native_six_manual_pause.gd" or not is_instance_valid(v.pause_ui.manual_button):return false
	# Six Web must use the actual alternate identity and its real
	# setup-only six-seat service proof, never the old R102 fallback.
	if OS.has_feature("web") and row.count==6 and row.identity==R402Gate.MODEL_ID:
		if not r402_private_six_requested() or row!=R402_WEB_ROW or model.r218_identity() or v.session_seed!=6 or not v.r402_web_route_gate_valid(pending and r272_pending_count==6):return false
		if pending and r272_pending_count==6 and r402_fresh_model_proof(v).is_empty():return false
		if not pending and not v.r402_route_release.get("actual_initial_resource_proof",{}).get("ok",false):return false
		if not v.last_start.get("r301_native_hud_mounted",false) or not is_instance_valid(v.r301_battle_hud) or not v.r301_battle_hud.active(v):return false
		if v.r_native_six_save_mode() or model.r401_research_scope() or not is_instance_valid(v.pause_ui) or v.pause_ui.get_script().resource_path!="res://frontier_r46_parallel_fronts_pause.gd":return false
	elif OS.has_feature("web") and row.count==6:
		if not r272_private_six_requested() or not model.r218_identity() or not v.r272_web_route_gate_valid(pending and r272_pending_count==6):return false
		var proof:Dictionary=model.r218_access_evidence
		if proof.get("actual_model_setup_tick",-1)!=0 or not proof.get("actual_equal_per_lane",false) or not proof.get("actual_native_home_and_stock_totals_unchanged",false) or proof.get("rows",[]).size()!=6:return false
		for seat:int in 6:
			if proof.rows[seat].seat!=seat or proof.rows[seat].actual_native_bonus_contact_steps!=[43,44,87]:return false
	# 2/6 have no save; their own exact scopes, underlying native setup,
	# and per-mode gates remain primary. Router adds one cross-route fence.
	return is_instance_valid(v.pause_ui) and not is_instance_valid(v.pause_ui.save_button)

# Only sampled at held tick0. Initial actual totals, no live opposing
# values. R102 authored geometry checks reachability in its own setup.
func r402_fresh_model_proof(v:Node)->Dictionary:
	if not r402_six_view_allowed(v) or v.sim==null or v.sim.ticks!=0 or not v.r402_web_route_gate_valid(true):return {}
	return R402Gate.actual_fresh_model_proof(v.sim)

func return_from_confirmed_match(v:Node)->bool:
	if pending or current_count not in [2,6] or not _actual_match(v,_mode_row(PRACTICE_MODE if practice_native_current else (large_native_mode if large_native_current else current_count))) or (not v.match_paused and v.sim.winner<0):return false
	pending=true;r272_pending_count=0
	_return_hub.call_deferred("")
	return true

func _return_hub(message:String):
	r272_pending_count=0
	var tree:=get_tree()
	var err:=tree.change_scene_to_file(HUB)
	if err!=OK:
		pending=false
		var v:Node=tree.current_scene
		if is_instance_valid(v) and is_instance_valid(v.lab_status):v.lab_status.text="返回主選單失敗"
		_r435_finish(6,"original_hub_return_failed",false)
		if (r272_private_six_requested() or r402_private_six_requested()) and current_count==6 and _exact_view(v,_mode_row(6)) and is_instance_valid(v.pause_ui) and is_instance_valid(v.pause_ui.mode_label):v.pause_ui.mode_label.text="返回主選單失敗｜請重試"
		return
	await tree.scene_changed
	_clear_route_observations(4)
	var v:Node=tree.current_scene
	if _exact_view(v,MODES[4]) and v.title_active and is_instance_valid(v.lab_status) and not message.is_empty():v.lab_status.text=message
	pending=false
	_r435_finish(6,"original_returned_to_hub",false)
	current_count=4
	practice_native_current=false
	large_native_current=false
	large_native_mode=0
	actual_source_view_id=0
	_publish_route_observation(4,false)

func _clear_route_observations(expected_count:int):
	r122_route_epoch+=1
	if not OS.has_feature("web"):return
	JavaScriptBridge.eval("delete window.ValleyCrownSpacingReadback;delete window.ValleyCrownR87NativeReadback;delete window.ValleyCrownParallelFrontsReadback;delete window.ValleyCrownR122SixNativeReadback;delete window.ValleyCrownR90FourNativeAim;delete window.ValleyCrownR209NativeRoute;delete window.ValleyCrownR222NativeRoute;",true)
	_publish_route_observation(expected_count,false)

func _publish_route_observation(expected_count:int,actual_bound:bool):
	if not OS.has_feature("web"):return
	var row:Dictionary={"schema":"vc-r122-native-route-observation/1","epoch":r122_route_epoch,"expected_count":expected_count,"actual_native_bound":actual_bound,"transition":pending}
	JavaScriptBridge.eval("window.ValleyCrownR122RouteState=Object.assign("+JSON.stringify(row)+",{published_browser_ms:performance.now()})",true)

# Private current 2P native route observation only; no input generation or
# JS commands. The existing R51 passive 4P host must detach at scene exit.
# R62 deliberately has no Web command host; ordinary native canvas receives
# all actual physical touches and every real model command remains native.
var r209_sequence:int=0
func _ready():
	if not OS.has_feature("web"):return
	# A missing / altered raw manifest is a held route, not a claim of
	# balanced gameplay. Actual model setup still independently checks it.
	r402_web_admission_ready=R402Gate.enabled()
	if R272_WEB_ARG in OS.get_cmdline_user_args():
		r272_web_admission_ready=FileAccess.file_exists(R272_MANIFEST) and FileAccess.get_sha256(R272_MANIFEST)==R272_MANIFEST_SHA and ResourceLoader.exists(R272_BALANCED_WEB_ROW.scene) and ResourceLoader.exists(R272_BALANCED_WEB_ROW.view) and ResourceLoader.exists(R272_BALANCED_WEB_ROW.model)
	var timer:=Timer.new()
	timer.process_mode=Node.PROCESS_MODE_ALWAYS
	timer.wait_time=.5
	timer.timeout.connect(_r209_readonly)
	add_child(timer)
	timer.start()

func _r209_button(b:Button,action:String,rows:Array,vp:Rect2):
	if not is_instance_valid(b) or not b.is_inside_tree() or not b.is_visible_in_tree() or b.disabled:return
	var clip:Rect2=b.get_global_rect().intersection(vp)
	var parent:Node=b.get_parent()
	while parent!=null:
		if parent is Control and parent.clip_contents:clip=clip.intersection(parent.get_global_rect())
		parent=parent.get_parent()
	if not clip.has_area():return
	rows.append({"action":action,"name":String(b.name),"clip":[clip.position.x,clip.position.y,clip.size.x,clip.size.y],"pressed_connections":b.pressed.get_connections().size()})

func _r209_static_resource_totals(model)->Dictionary:
	# Only authored aggregate starting quantities, never live opposing
	# balances, cargo, remaining stock, coordinates, roads or fog.
	var totals:Array=[]
	var counts:Array=[]
	for row:Dictionary in model.map.seats:
		var sum:Array=[0,0,0]
		for stock:Dictionary in row.resources:sum[int(stock.kind)]+=int(stock.amount)
		totals.append(sum);counts.append(row.resources.size())
	return {"authored_home_totals":totals,"authored_home_count":counts,"authored_equal":totals.size()==2 and totals[0]==totals[1] and counts[0]==counts[1],"native_static_only":true}

# Historical duel observer is worker-only. Private six observes the same
# genuine current owned selection for workers AND troops; no selection,
# order, input, visibility, command or model state is modified.
func _r209_current_selected(v,workers_only:bool=true)->Array:
	var rows:Array=[]
	var model=v.sim
	for id:int in v.picked_units():
		var a:Dictionary=model._actor(v.seat,id,workers_only)
		if a.is_empty() or not v.visible_now(a.pos) or not model._visible(v.seat,a.pos):continue
		var goal:Variant=null
		if v.visible_now(a.goal) and model._visible(v.seat,a.goal):goal=[a.goal.x,a.goal.y]
		rows.append({"id":id,"own":true,"kind":a.kind,"cell":[a.pos.x,a.pos.y],"mode":a.mode,"visible_goal":goal,"cargo":a.cargo})
		if rows.size()>=8:break
	return rows

# R222: the concrete mounted R51 title is the cinematic R122 subclass,
# not its R118 records base. Query that actual live object and exact
# production signal owners; no synthetic controls or dispatch are introduced.
func _r222_exact_pressed(b:Button,expected:Object,method:StringName,args:Array)->bool:
	if not is_instance_valid(b) or not is_instance_valid(expected):return false
	var connections:Array=b.pressed.get_connections()
	if connections.size()!=1:return false
	var callback:Callable=connections[0].get("callable",Callable())
	return callback.is_valid() and callback.get_object()==expected and callback.get_method()==method and callback.get_bound_arguments()==args

func _r222_title_observation(v:Node,vp:Rect2)->Dictionary:
	var output:Dictionary={"title_observation":{"schema":"vc-r222-live-concrete-native-title/1","actual_current_hub":_current_hub(v),"actual_expected_script":"res://frontier_r122_cinematic_direct_title.gd","actual_observed_script":"","actual_owner_bound":false,"actual_real_button_callbacks":false,"actual_selected_button_consistent":false,"actual_live_safe_geometry":false,"actual_no_input_or_authority_mutation":true},"buttons":[]}
	var diag:Dictionary=output.title_observation
	if not diag.actual_current_hub:return output
	var records:Button=v.r118_title_records
	var primary:Button=v.title_new
	if not is_instance_valid(records) or not is_instance_valid(primary):return output
	var t:Node=records.get_parent()
	if not is_instance_valid(t) or t.get_script()==null:return output
	diag.actual_observed_script=t.get_script().resource_path
	if diag.actual_observed_script!=diag.actual_expected_script:return output
	diag.actual_owner_bound=t.owner_view==v and t.records_button==records and t.title_new==primary and records.get_parent()==t and primary.get_parent()==t and v.lab_menu.is_ancestor_of(t)
	if not diag.actual_owner_bound:return output
	var modes:RefCounted=t.r158_modes
	if not is_instance_valid(modes):return output
	var rec:Dictionary=t.r158_mode_receipt()
	output["title_modes"]=rec
	var admitted:Array=[]
	for count:int in [2,4,6]:
		if _admitted(count):admitted.append(count)
	var chosen:int=rec.get("actual_selected_count",0)
	var rows:Array=[]
	var callbacks_ok:bool=_r222_exact_pressed(primary,t,&"r158_start_selected",[])
	var selected_ok:bool=admitted.has(chosen) and rec.get("actual_router_admitted_modes",[])==admitted and chosen==modes.chosen
	for count:int in admitted:
		var b:Button=modes.buttons.get(count)
		var actual:bool=is_instance_valid(b) and b.get_parent()==t and b.name==StringName("R158NativeMode"+str(count))
		callbacks_ok=callbacks_ok and actual and _r222_exact_pressed(b,modes,&"_choose",[count])
		selected_ok=selected_ok and actual and b.button_pressed==(count==chosen)
		if actual:
			var before:int=rows.size()
			_r209_button(b,"mode_"+str(count),rows,vp)
			if rows.size()>before:
				rows.back()["actual_instance"]=str(b.get_instance_id())
				rows.back()["actual_selected"]=b.button_pressed
				rows.back()["actual_exact_connected_callback"]=_r222_exact_pressed(b,modes,&"_choose",[count])
	var primary_before:int=rows.size()
	_r209_button(primary,"start_selected",rows,vp)
	if rows.size()>primary_before:
		rows.back()["actual_instance"]=str(primary.get_instance_id())
		rows.back()["actual_selected_count"]=chosen
		rows.back()["actual_exact_connected_callback"]=_r222_exact_pressed(primary,t,&"r158_start_selected",[])
	diag.actual_real_button_callbacks=callbacks_ok
	diag.actual_selected_button_consistent=selected_ok and String(primary.name)==("NewSpacingFour" if chosen==4 else "R158StartNativeMatch"+str(chosen))
	diag.actual_live_safe_geometry=rows.size()==admitted.size()+1 and not rec.get("actual_layout_hold",true) and modes.layout_visible
	if not diag.actual_real_button_callbacks or not diag.actual_selected_button_consistent or not diag.actual_live_safe_geometry:return output
	# Current real clipped bounds only; the browser independently checks CSS
	# touch area and document hit. Never publish fabricated or guessed targets.
	output.buttons=rows
	return output

# R328: a real currently running six frame may request the same native
# route observation before the optional art stages. The original timer
# remains the pause/title/transition reporter. Both use one six throttle;
# no republishing cached route timestamps or synthetic input/clock.
const R328_SIX_ROUTE_INTERVAL_MS:=350
var r328_route_last_ms:int=-1000
var r328_route_last_model:int=0
var r328_route_last_epoch:int=-1

func r328_publish_current_six(v:Node):
	if not (r272_private_six_requested() or r402_private_six_requested()) or pending or current_count!=6 or not _exact_view(v,_mode_row(6)) or v.sim==null or v.staff_overview:return
	var now:int=Time.get_ticks_msec()
	if r328_route_last_model==v.sim.get_instance_id() and r328_route_last_epoch==r122_route_epoch and now-r328_route_last_ms<R328_SIX_ROUTE_INTERVAL_MS:return
	_r209_readonly(true)

func _r209_readonly(from_six_frame:bool=false):
	if not OS.has_feature("web"):return
	var v:Node=get_tree().current_scene
	var six_candidate:bool=not pending and current_count==6 and (r272_private_six_requested() or r402_private_six_requested()) and _exact_view(v,_mode_row(6)) and v.sim!=null and not v.staff_overview
	var six_live:bool=six_candidate and _actual_match(v,_mode_row(6))
	if from_six_frame and not six_live:return
	if six_live:
		var now:int=Time.get_ticks_msec()
		var model_id:int=v.sim.get_instance_id()
		if r328_route_last_model==model_id and r328_route_last_epoch==r122_route_epoch and now-r328_route_last_ms<R328_SIX_ROUTE_INTERVAL_MS:return
		r328_route_last_model=model_id;r328_route_last_epoch=r122_route_epoch;r328_route_last_ms=now
	r209_sequence+=1
	var result:Dictionary={"schema":"vc-r222-private-native-duel-route/1","private":true,"public":false,"sequence":r209_sequence,"epoch":r122_route_epoch,"pending":pending,"current_count":current_count,"state":"transition","native_canvas_only":true,"native_duel_command_host":false,"buttons":[],"web_admission":([2,4,6] if (r272_private_six_requested() or r402_private_six_requested()) else [2,4]),"native_observed_ms":Time.get_ticks_msec()}
	if is_instance_valid(v):
		var vp:Rect2=v.get_viewport().get_visible_rect()
		result["viewport"]=[vp.position.x,vp.position.y,vp.size.x,vp.size.y]
		result["scene_instance"]=str(v.get_instance_id())
		result["view_script"]=v.get_script().resource_path if v.get_script()!=null else ""
		if not pending and _current_hub(v):
			# Current concrete title controls and actual callback identity.
			result["state"]="hub"
			var title_observation:Dictionary=_r222_title_observation(v,vp)
			result.merge(title_observation,true)
		elif not pending and current_count==2 and _actual_match(v,MODES[2]) and not v.staff_overview:
			var model=v.sim
			var input_ready:bool=not v.match_paused and not v.orientation_suspended and v.debrief==null and not v.match_menu_open() and not v.expanded_map_open() and model.winner<0
			result.merge({"state":"duel","model_instance":str(model.get_instance_id()),"model_script":model.get_script().resource_path,"native_identity":model.open_identity,"geometry":model.map.mirror_layout_id,"seats":model.players.size(),"width":model.map.width,"hex":model.map.hex,"human_seat":v.seat,"bot_count":model.players.size()-1,"tick":model.ticks,"keep_nodes":v.keep_views.size(),"fog_size":v.sight_now.size(),"current_fog_nonzero":v.sight_now.size()-v.sight_now.count(0),"explored_fog_nonzero":v.sight_then.size()-v.sight_then.count(0),"paused":v.match_paused,"input_allowed":input_ready,"save_mode":"fresh_only_codec_unqualified","static_resources":_r209_static_resource_totals(model),"own_selected":_r209_current_selected(v),"actual_no_save_button":not is_instance_valid(v.pause_ui.save_button)},true)
			if is_instance_valid(v.pause_ui):
				if v.match_paused:
					if is_instance_valid(v.pause_ui.confirmation) and v.pause_ui.confirmation.is_visible_in_tree():
						if v.pause_ui.pending_action=="title":_r209_button(v.pause_ui.confirmed_button,"confirm_return",result.buttons,vp)
					else:_r209_button(v.pause_ui.find_child("ReturnPocketTitle",true,false) as Button,"return_title",result.buttons,vp)
				else:_r209_button(v.pause_ui.open_button,"pause",result.buttons,vp)
		elif six_live:
			var model=v.sim
			var input_ready:bool=not v.match_paused and not v.orientation_suspended and v.debrief==null and not v.match_menu_open() and not v.expanded_map_open() and model.winner<0 and v.is_processing() and v.is_processing_unhandled_input() and not v.get_viewport().gui_disable_input
			var resources:Dictionary=_r209_static_resource_totals(model)
			resources["authored_equal"]=resources.authored_home_totals.size()==6 and resources.authored_home_count.size()==6 and resources.authored_home_totals.all(func(a):return a==resources.authored_home_totals[0]) and resources.authored_home_count.all(func(a):return a==resources.authored_home_count[0])
			# Static identical per-assigned-lane contact distances only.
			# Never disclose hidden live opposing stock, positions or routes.
			if r402_private_six_requested():
				result.merge({"state":"six_r102_private","model_instance":str(model.get_instance_id()),"model_script":model.get_script().resource_path,"native_identity":model.open_identity,"geometry":model.map.mirror_layout_id,"seats":model.players.size(),"width":model.map.width,"hex":model.map.hex,"human_seat":v.seat,"bot_count":model.players.size()-1,"tick":model.ticks,"keep_nodes":v.keep_views.size(),"fog_size":v.sight_now.size(),"paused":v.match_paused,"input_allowed":input_ready,"save_mode":"fresh_only_codec_unqualified","research_admitted":model.r401_research_scope(),"actual_six_manual_slot_closed":not v.r_native_six_save_mode(),"static_resources":resources,"actual_no_save_button":not is_instance_valid(v.pause_ui.save_button),"actual_route_release":v.r402_route_release.duplicate(true),"own_selected":_r209_current_selected(v,false)},true)
			else:
				result.merge({"state":"six_balanced_private","model_instance":str(model.get_instance_id()),"model_script":model.get_script().resource_path,"native_identity":model.open_identity,"geometry":model.map.mirror_layout_id,"seats":model.players.size(),"width":model.map.width,"hex":model.map.hex,"human_seat":v.seat,"bot_count":model.players.size()-1,"tick":model.ticks,"keep_nodes":v.keep_views.size(),"fog_size":v.sight_now.size(),"current_fog_nonzero":v.sight_now.size()-v.sight_now.count(0),"explored_fog_nonzero":v.sight_then.size()-v.sight_then.count(0),"paused":v.match_paused,"input_allowed":input_ready,"save_mode":"fresh_only_codec_unqualified","static_resources":resources,"actual_initial_iron_service_equal":true,"actual_initial_assigned_lane_contact_steps":[43,44,87],"actual_no_save_button":not is_instance_valid(v.pause_ui.save_button),"actual_route_release":v.r272_route_release.duplicate(true),"own_selected":_r209_current_selected(v,false),"actual_own_selected_observer_scope":"current_visible_owned_any_actor"},true)
			if v.match_paused:
				if is_instance_valid(v.pause_ui.confirmation) and v.pause_ui.confirmation.is_visible_in_tree():
					if v.pause_ui.pending_action=="title":_r209_button(v.pause_ui.confirmed_button,"confirm_return",result.buttons,vp)
				else:_r209_button(v.pause_ui.find_child("ReturnPocketTitle",true,false) as Button,"return_title",result.buttons,vp)
			else:_r209_button(v.pause_ui.open_button,"pause",result.buttons,vp)
		elif not pending and current_count==4 and _exact_view(v,MODES[4]) and not v.title_active:
			result["state"]="four_native_unchanged"
	if six_live:
		result["r328_current_route_observation"]={"actual_exact_six_frame_callback":from_six_frame,"actual_native_sample_started_ms":result.native_observed_ms,"actual_native_sample_finished_ms":Time.get_ticks_msec(),"native_publication_minimum_interval_ms":R328_SIX_ROUTE_INTERVAL_MS,"actual_no_cached_timestamp_refresh":true}
	JavaScriptBridge.eval("window.ValleyCrownR222NativeRoute=Object.assign("+JSON.stringify(result)+",{published_browser_ms:performance.now()})",true)

# Native default 1v1 verified restore is independent from fresh-mode
# dispatch. No legacy slot, remote request or arbitrary payload mount.
const NativeDuelCheckpoint=preload("res://frontier_native_duel_view_checkpoint.gd")
const NativeDuelSlot=preload("res://frontier_native_duel_manual_slot.gd")
var native_duel_resume_pending:=false
var native_duel_payload:Dictionary={}
func native_duel_route_allowed(v:Node)->bool:
	return NativeDuelCheckpoint.enabled() and _exact_view(v,MODES[2]) and ((not pending and current_count==2) or (pending and r272_pending_count==2 and actual_source_view_id!=0 and current_count==4))
func _duel_resume_source_valid(v:Node,source:Node)->bool:
	return NativeDuelCheckpoint.enabled() and _exact_view(v,MODES[4]) and current_count==4 and v.title_active and not v.transition_pending and not v.lab_new_pending and not v.r148_continue_busy and not v.save_busy and is_instance_valid(source) and source.get_script()!=null and source.get_script().resource_path=="res://frontier_r122_cinematic_direct_title.gd" and source.owner_view==v and is_instance_valid(v.r118_title_records) and v.r118_title_records.get_parent()==source and is_instance_valid(v.lab_menu) and v.lab_menu.is_ancestor_of(source) and is_instance_valid(source.records_modal)
func request_duel_resume(v:Node,source:Node,id:String,sha:String,tick:int,modal_id:int,button_id:int)->bool:
	if pending or not _admitted(2) or not _duel_resume_source_valid(v,source) or not source.native_duel_records.selection_matches(id,sha,tick,modal_id,button_id,false):return false
	pending=true;r272_pending_count=2;actual_source_view_id=v.get_instance_id();native_duel_resume_pending=true;native_duel_payload.clear()
	source.native_duel_records.set_loading()
	_finish_duel_resume.call_deferred(source,id,sha,tick,modal_id,button_id,actual_source_view_id)
	return true
func _duel_resume_rejected(source):
	pending=false;r272_pending_count=0;actual_source_view_id=0;native_duel_resume_pending=false;native_duel_payload.clear()
	if is_instance_valid(source):source.native_duel_records.restore_rejected()
func _finish_duel_resume(source,id:String,sha:String,tick:int,modal_id:int,button_id:int,source_id:int):
	await get_tree().process_frame
	var current:Node=get_tree().current_scene
	if not pending or not native_duel_resume_pending or r272_pending_count!=2 or not _duel_resume_source_valid(current,source) or actual_source_view_id!=source_id or current.get_instance_id()!=source_id or not source.native_duel_records.selection_matches(id,sha,tick,modal_id,button_id,true):
		_duel_resume_rejected(source);return
	var checked:Dictionary=NativeDuelSlot.new().read_verified(id)
	if not checked.ok or checked.sha256!=sha or checked.tick!=tick:
		_duel_resume_rejected(source);return
	native_duel_payload=checked
	var tree:=get_tree()
	if tree.change_scene_to_file(MODES[2].scene)!=OK:
		_duel_resume_rejected(source);return
	await tree.scene_changed
	_clear_route_observations(2)
	var v:Node=tree.current_scene
	var accepted:bool=native_duel_route_allowed(v) and v.title_active and v.r_native_duel_restore_from_router(self)
	native_duel_payload.clear();native_duel_resume_pending=false
	if not accepted or not _actual_match(v,MODES[2]) or not v.match_paused:
		await _return_hub("未能恢復雙人戰局｜存檔未改動")
		return
	current_count=2;pending=false;r272_pending_count=0;actual_source_view_id=0
	_publish_route_observation(2,true)
func take_duel_resume_payload(v:Node)->Dictionary:
	if not native_duel_resume_pending or not pending or not native_duel_route_allowed(v) or not v.title_active or native_duel_payload.is_empty():return {}
	var clear=native_duel_payload.duplicate()
	native_duel_payload.clear()
	return clear

const NativeSixCheckpoint=preload("res://frontier_native_six_view_checkpoint.gd")
const NativeSixSlot=preload("res://frontier_native_six_manual_slot.gd")
var native_six_resume_pending:=false
var native_six_payload:Dictionary={}
func native_six_route_allowed(v:Node)->bool:
	return not practice_native_current and not large_native_current and NativeSixCheckpoint.enabled() and _exact_view(v,MODES[6]) and ((not pending and current_count==6) or (pending and r272_pending_count==6 and actual_source_view_id!=0 and current_count==4))
var native_six_resume_large:=false
var native_six_resume_practice:=false
func _six_resume_source_valid(v:Node,source:Node,large:bool=false,practice:bool=false)->bool:
	return not (large and practice) and (practice_native_admitted() if practice else (large_save_native_admitted() if large else NativeSixCheckpoint.enabled())) and _exact_view(v,MODES[4]) and current_count==4 and v.title_active and not v.transition_pending and not v.lab_new_pending and not v.r148_continue_busy and not v.save_busy and is_instance_valid(source) and source.get_script()!=null and source.get_script().resource_path=="res://frontier_r122_cinematic_direct_title.gd" and (source.native_practice_records_enabled() if practice else (source.native_large_records_enabled() if large else source.native_six_records_enabled())) and source.owner_view==v and is_instance_valid(v.r118_title_records) and v.r118_title_records.get_parent()==source and is_instance_valid(v.lab_menu) and v.lab_menu.is_ancestor_of(source) and is_instance_valid(source.records_modal)
func request_six_resume(v:Node,source:Node,id:String,sha:String,tick:int,modal_id:int,button_id:int,large:bool=false,practice:bool=false)->bool:
	var key:int=PRACTICE_MODE if practice else (LARGE_SAVE_MODE if large else 6)
	if pending or not _admitted(key) or not _six_resume_source_valid(v,source,large,practice):return false
	var records=source.native_practice_records if practice else (source.native_large_records if large else source.native_six_records)
	if not records.selection_matches(id,sha,tick,modal_id,button_id,false):return false
	pending=true;r272_pending_count=key;actual_source_view_id=v.get_instance_id();native_six_resume_pending=true;native_six_resume_large=large;native_six_resume_practice=practice;native_six_payload.clear()
	records.set_loading()
	_finish_six_resume.call_deferred(source,id,sha,tick,modal_id,button_id,actual_source_view_id,large,practice)
	return true
func _six_resume_rejected(source,large:bool=false,practice:bool=false):
	pending=false;r272_pending_count=0;actual_source_view_id=0;native_six_resume_pending=false;native_six_resume_large=false;native_six_resume_practice=false;native_six_payload.clear()
	if is_instance_valid(source):
		var records=source.native_practice_records if practice else (source.native_large_records if large else source.native_six_records)
		records.restore_rejected()
func _finish_six_resume(source,id:String,sha:String,tick:int,modal_id:int,button_id:int,source_id:int,large:bool=false,practice:bool=false):
	await get_tree().process_frame
	var current:Node=get_tree().current_scene
	var key:int=PRACTICE_MODE if practice else (LARGE_SAVE_MODE if large else 6)
	if not pending or not native_six_resume_pending or native_six_resume_large!=large or native_six_resume_practice!=practice or r272_pending_count!=key or not _six_resume_source_valid(current,source,large,practice) or actual_source_view_id!=source_id or current.get_instance_id()!=source_id:
		_six_resume_rejected(source,large,practice);return
	var records=source.native_practice_records if practice else (source.native_large_records if large else source.native_six_records)
	if not records.selection_matches(id,sha,tick,modal_id,button_id,true):
		_six_resume_rejected(source,large,practice);return
	var checked:Dictionary=NativeSixSlot.new(large,practice).read_verified(id)
	if not checked.ok or checked.sha256!=sha or checked.tick!=tick:
		_six_resume_rejected(source,large,practice);return
	native_six_payload=checked
	var tree:=get_tree()
	var row:Dictionary=_mode_row(key)
	if tree.change_scene_to_file(row.scene)!=OK:
		_six_resume_rejected(source,large,practice);return
	await tree.scene_changed
	_clear_route_observations(6)
	var v:Node=tree.current_scene
	var accepted:bool=(practice_route_allowed(v) if practice else (large_save_route_allowed(v) if large else native_six_route_allowed(v))) and v.title_active and v.r_native_six_restore_from_router(self)
	native_six_payload.clear();native_six_resume_pending=false;native_six_resume_large=false;native_six_resume_practice=false
	if not accepted or not _actual_match(v,row) or not v.match_paused:
		await _return_hub("未能恢復六人戰局｜存檔未改動")
		return
	current_count=6;practice_native_current=practice;large_native_current=large;large_native_mode=key if large else 0;pending=false;r272_pending_count=0;actual_source_view_id=0
	_publish_route_observation(6,true)
func take_six_resume_payload(v:Node)->Dictionary:
	if not native_six_resume_pending or not pending or not (practice_route_allowed(v) if native_six_resume_practice else (large_save_route_allowed(v) if native_six_resume_large else native_six_route_allowed(v))) or not v.title_active or native_six_payload.is_empty():return {}
	var clear=native_six_payload.duplicate()
	native_six_payload.clear()
	return clear
