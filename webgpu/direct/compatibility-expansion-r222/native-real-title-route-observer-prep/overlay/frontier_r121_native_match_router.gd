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
var pending:=false
var current_count:=4
var actual_source_view_id:=0
var r122_route_epoch:=0

func _admitted(count:int)->bool:
	var table:Dictionary=WEB_ADMITTED if OS.has_feature("web") else NATIVE_ADMITTED
	return table.get(count,false)==true

func admitted_rows()->Array:
	var rows:Array=[]
	for count:int in [2,4,6]:
		var r:Dictionary=MODES[count]
		if _admitted(count) and ResourceLoader.exists(r.scene):rows.append(r.duplicate(true))
	return rows

func _exact_view(v,row:Dictionary)->bool:
	return is_instance_valid(v) and v.get_script()!=null and v.get_script().resource_path==row.view and get_tree().current_scene==v

func _current_hub(v)->bool:
	return _exact_view(v,MODES[4]) and v.title_active and not v.transition_pending and not v.lab_new_pending and not v.r148_continue_busy and not v.save_busy and is_instance_valid(v.lab_menu) and v.lab_menu.find_child("R118ReadOnlyRecordsModal",true,false)==null

func request_mode(count:int,from_view:Node)->bool:
	if pending or not _admitted(count) or not MODES.has(count) or not _current_hub(from_view):return false
	if count==4:
		# Exactly existing direct native start flow, no reentry via router.
		from_view.request_lab_new(4,true)
		return true
	if not ResourceLoader.exists(MODES[count].scene):return false
	pending=true
	actual_source_view_id=from_view.get_instance_id()
	for control:Node in from_view.lab_menu.find_children("*","Button",true,false):
		(control as Button).disabled=true
	_switch_mode.call_deferred(count,actual_source_view_id)
	return true

func _switch_mode(count:int,source_id:int):
	var tree:=get_tree()
	await tree.process_frame # native button release/mouse-emulation boundary
	var current:Node=tree.current_scene
	if not pending or source_id!=actual_source_view_id or not _current_hub(current) or current.get_instance_id()!=source_id:
		pending=false
		if _current_hub(current):_unlock_failed_hub(current,"戰場選擇已失效")
		return
	var row:Dictionary=MODES[count]
	# change_scene_to_file guarantees old viewport/bridge/timer teardown;
	# no simultaneous full battle worlds or renderer/input ownership.
	var err:=tree.change_scene_to_file(row.scene)
	if err!=OK:
		pending=false
		if _current_hub(current):_unlock_failed_hub(current,"戰場未能載入")
		return
	await tree.scene_changed
	_clear_route_observations(count)
	var v:Node=tree.current_scene
	if not pending or not _exact_view(v,row) or not v.title_active or v.transition_pending:
		await _return_hub("戰場身份未能核對")
		return
	# Only exact native route's own entry method creates model, binds AI,
	# constructs fog/UI, and starts simulation; never manufacture success.
	v.request_lab_new(count,true)
	for frame:int in range(120):
		await tree.process_frame
		if not _exact_view(v,row):break
		if _actual_match(v,row):
			current_count=count
			pending=false
			actual_source_view_id=0
			_publish_route_observation(count,true)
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
		if not v.bots._selected(seat):return false
	# 2/6 have no save; their own exact scopes, underlying native setup,
	# and per-mode gates remain primary. Router adds one cross-route fence.
	return is_instance_valid(v.pause_ui) and not is_instance_valid(v.pause_ui.save_button)

func return_from_confirmed_match(v:Node)->bool:
	if pending or current_count not in [2,6] or not _actual_match(v,MODES[current_count]) or (not v.match_paused and v.sim.winner<0):return false
	pending=true
	_return_hub.call_deferred("")
	return true

func _return_hub(message:String):
	var tree:=get_tree()
	var err:=tree.change_scene_to_file(HUB)
	if err!=OK:
		pending=false
		var v:Node=tree.current_scene
		if is_instance_valid(v) and is_instance_valid(v.lab_status):v.lab_status.text="返回主選單失敗"
		return
	await tree.scene_changed
	_clear_route_observations(4)
	var v:Node=tree.current_scene
	if _exact_view(v,MODES[4]) and v.title_active and is_instance_valid(v.lab_status) and not message.is_empty():v.lab_status.text=message
	pending=false
	current_count=4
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

func _r209_current_selected(v)->Array:
	var rows:Array=[]
	var model=v.sim
	for id:int in v.picked_units():
		var a:Dictionary=model._actor(v.seat,id,true)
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

func _r209_readonly():
	if not OS.has_feature("web"):return
	var v:Node=get_tree().current_scene
	r209_sequence+=1
	var result:Dictionary={"schema":"vc-r222-private-native-duel-route/1","private":true,"public":false,"sequence":r209_sequence,"epoch":r122_route_epoch,"pending":pending,"current_count":current_count,"state":"transition","native_canvas_only":true,"native_duel_command_host":false,"buttons":[],"web_admission":[2,4],"native_observed_ms":Time.get_ticks_msec()}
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
		elif not pending and current_count==4 and _exact_view(v,MODES[4]) and not v.title_active:
			result["state"]="four_native_unchanged"
	JavaScriptBridge.eval("window.ValleyCrownR222NativeRoute=Object.assign("+JSON.stringify(result)+",{published_browser_ms:performance.now()})",true)
