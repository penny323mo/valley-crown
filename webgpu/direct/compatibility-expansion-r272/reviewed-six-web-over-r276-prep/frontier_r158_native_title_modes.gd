extends RefCounted
## Native title presentation only. The existing router's current immutable
## admitted rows are the sole source of alternate modes. Standalone four
## player title remains one original request_lab_new(4,true) action.
const ROUTER_PATH="/root/R121NativeMatchRouter"
const ROUTER_SCRIPT="res://frontier_r121_native_match_router.gd"
const EXPECTED:Dictionary={
	2:{"scene":"res://frontier_r62_duel_art_view.tscn","view":"res://frontier_r62_duel_art_view.gd","model":"res://frontier_v17_civic_crossroads_timber_match.gd","width":197,"hex":false,"geometry":"v15_civic_crossroads_2p_geometry_v1","identity":"v17_civic_crossroads_timber_model_2p_v1","seed":2,"label":"1 對 1"},
	4:{"scene":"res://frontier_r51_spacing_view.tscn","view":"res://frontier_r51_spacing_view.gd","model":"res://frontier_r50_timber_reserved_contacts_candidate.gd","width":257,"hex":false,"geometry":"v15_civic_crossroads_4p_geometry_v1","identity":"v17_civic_crossroads_timber_model_4p_v1","seed":1,"label":"2 對 2"},
	6:{"scene":"res://frontier_r46_parallel_fronts_view.tscn","view":"res://frontier_r46_parallel_fronts_view.gd","model":"res://frontier_v45_civic_parallel_fronts_match_candidate.gd","width":337,"hex":true,"geometry":"v102_parallel_fronts_equal_neutral_geometry_v1","identity":"v102_parallel_fronts_equal_neutral_model_v1","seed":6,"label":"3 對 3"}
}
var title_ref:WeakRef
var rows:Dictionary={}
var buttons:Dictionary={}
var chosen:int=4
var layout_visible:=false
var geometry_hold:=false
var last_dispatch_count:int=0

func _title():return title_ref.get_ref() if title_ref!=null else null
func _router():
	var t=_title()
	if not is_instance_valid(t) or not is_instance_valid(t.owner_view):return null
	var r:Node=t.owner_view.get_node_or_null(ROUTER_PATH)
	if not is_instance_valid(r) or r.get_script()==null or r.get_script().resource_path!=ROUTER_SCRIPT or not r.has_method("admitted_rows") or not r.has_method("request_mode"):return null
	return r

func _exact_rows()->Dictionary:
	var route=_router()
	if not is_instance_valid(route):return {}
	var admitted:Variant=route.admitted_rows()
	if not admitted is Array:return {}
	var out:Dictionary={}
	for row:Variant in admitted:
		if not row is Dictionary or not row.get("count") is int or not EXPECTED.has(row.count) or out.has(row.count):return {}
		var expected:Dictionary=EXPECTED[row.count]
		# Only exact source router + sealed private Web mode can present the
		# alternate balanced identity. Never accept a user-defined alias.
		if row.count==6 and OS.has_feature("web"):
			if not route.has_method("r272_private_six_requested") or not route.r272_private_six_requested():return {}
			expected=expected.duplicate(true)
			expected["geometry"]="v218_parallel_fronts_equal_service_geometry_v1"
			expected["identity"]="v218_parallel_fronts_equal_service_model_v1"
		for key:String in expected:
			if row.get(key)!=expected[key]:return {}
		if not ResourceLoader.exists(row.scene) or not row.get("detail") is String:return {}
		out[row.count]=row.duplicate(true)
	# Never imply playable alternate routes when the exact hub is not admitted.
	return out if out.has(4) else {}

func mount(t):
	title_ref=weakref(t)
	rows=_exact_rows()
	if rows.size()<2:return
	for count:int in [2,4,6]:
		if not rows.has(count):continue
		var b:=Button.new()
		b.name="R158NativeMode"+str(count)
		t.locale.button(b);b.text=rows[count].label
		b.toggle_mode=true;b.mouse_filter=Control.MOUSE_FILTER_STOP
		b.add_theme_color_override("font_color",Color("#e5d8b6"))
		b.add_theme_color_override("font_hover_color",Color("#fff2cc"))
		b.add_theme_color_override("font_pressed_color",Color("#162019"))
		b.add_theme_stylebox_override("normal",t._button_style(Color("#15251e"),Color("#887246")))
		b.add_theme_stylebox_override("hover",t._button_style(Color("#40523a"),Color("#e8c982")))
		b.add_theme_stylebox_override("pressed",t._button_style(Color("#d8bb78"),Color("#f4daa0")))
		t.add_child(b);b.hide()
		b.pressed.connect(_choose.bind(count))
		buttons[count]=b
	_update_copy()

func count()->int:return rows.size()

func _interactive()->bool:
	var t=_title()
	if not is_instance_valid(t) or not is_instance_valid(t.owner_view) or not t.is_visible_in_tree() or not is_instance_valid(t.title_new) or t.title_new.disabled:return false
	var v=t.owner_view
	if not v.title_active or v.transition_pending or v.lab_new_pending or not is_instance_valid(v.lab_menu) or not v.lab_menu.is_ancestor_of(t) or is_instance_valid(t.records_modal):return false
	if v.has_method("r148_continue_enabled") and v.r148_continue_busy:return false
	var route=_router()
	return not is_instance_valid(route) or not route.pending

func _choose(n:int):
	if not _interactive() or not layout_visible or not buttons.has(n) or not buttons[n].is_visible_in_tree():return
	var live:=_exact_rows()
	if not live.has(n):
		_update_copy()
		_title().lab_status.text="此戰場未開放；未開始任何戰局。"
		return
	chosen=n
	_update_copy()

func _update_copy():
	var t=_title()
	if not is_instance_valid(t):return
	for n:int in buttons:
		if is_instance_valid(buttons[n]):buttons[n].set_pressed_no_signal(n==chosen)
	# Single admitted four player route: keep exact original title content and
	# NewSpacingFour control name, including existing records wording.
	if rows.size()<2:return
	var label:String=EXPECTED[chosen].label
	t.title_new.name="NewSpacingFour" if chosen==4 else "R158StartNativeMatch"+str(chosen)
	t.title_new.text="開始 "+label
	var six_name:String="均衡鐵礦前線（私人）" if chosen==6 and rows[chosen].geometry=="v218_parallel_fronts_equal_service_geometry_v1" else "平行前線"
	t.mode_name.text=(six_name if chosen==6 else "木材前線")+"  ·  "+label
	t.mode_meta.text=("%d 格 · %d 名電腦 · "%[rows[chosen].width,chosen-1])+("手動存檔" if chosen==4 else "不儲存")
	t.mode_meta.tooltip_text=rows[chosen].detail
	t.records_button.text="四人存檔"
	t.records_button.tooltip_text="四人戰局手動存檔紀錄"

func can_layout(width:float,minimum:float,gap:float)->bool:
	return rows.size()>=2 and width>=float(rows.size())*maxf(minimum,80.)+float(rows.size()-1)*gap

func place(x:float,y:float,width:float,height:float,gap:float,minimum:float,show_choices:bool,font_size:float,safe:Rect2):
	var t=_title()
	if not is_instance_valid(t):return
	layout_visible=show_choices and can_layout(width,minimum,gap)
	geometry_hold=rows.size()>=2 and not layout_visible
	var n:=buttons.size()
	if n==0:return
	var w:float=(width-gap*float(n-1))/float(n)
	var i:=0
	for key:int in [2,4,6]:
		if not buttons.has(key):continue
		var b:Button=buttons[key]
		b.visible=layout_visible
		if layout_visible:
			t._font(b,clampf(font_size,13.,19.))
			t._place(b,x+float(i)*(w+gap),y,w,height)
			i+=1
	# Actual final rects, not design declarations; hold alternate buttons
	# rather than leave an unsafe or clipped target visible.
	if layout_visible:
		var checked:Array[Rect2]=[]
		for b:Button in buttons.values():
			var r:Rect2=b.get_global_rect()
			var overlaps:=checked.any(func(existing):return existing.intersects(r))
			if not safe.encloses(r) or minf(r.size.x,r.size.y)<minimum or overlaps:
				layout_visible=false;geometry_hold=true
				for other:Button in buttons.values():other.hide()
				break
			checked.append(r)
	if geometry_hold:t.lab_status.text="其他戰場選擇需較大畫面。"
	elif t.lab_status.text=="其他戰場選擇需較大畫面。":t.lab_status.text="新戰局 · 不沿用舊存檔"

func start():
	if not _interactive():return
	var t=_title()
	var v=t.owner_view
	if chosen==4:
		last_dispatch_count=4
		v.request_lab_new(4,true)
		return
	# No fallback to 4 when the user explicitly chose another mode.
	var live:=_exact_rows()
	var route=_router()
	if not is_instance_valid(route) or not live.has(chosen):
		t.lab_status.text="所選戰場現時未開放；未開始任何戰局。"
		return
	if route.request_mode(chosen,v):
		last_dispatch_count=chosen
	else:t.lab_status.text="戰場未能啟動；請重新選擇。"

func receipt()->Dictionary:
	var t=_title()
	var visible:Array=[]
	if is_instance_valid(t):
		for n:int in [2,4,6]:
			if not buttons.has(n):continue
			var b:Button=buttons[n]
			if not is_instance_valid(b) or not b.is_visible_in_tree():continue
			var r:Rect2=b.get_global_rect()
			visible.append({"count":n,"rect":[r.position.x,r.position.y,r.size.x,r.size.y],"enabled":not b.disabled,"actual_selected":b.button_pressed,"actual_pressed_connections":b.pressed.get_connections().size()})
	return {"schema":"vc-r158-native-inline-mode-title/1","actual_router_attached":is_instance_valid(_router()),"actual_router_admitted_modes":rows.keys(),"actual_visible_modes":visible,"actual_selected_count":chosen,"actual_layout_hold":geometry_hold,"actual_default_four":chosen==4,"actual_primary_name":String(t.title_new.name) if is_instance_valid(t) else "","actual_last_request_count":last_dispatch_count,"actual_new_match_confirmed":false,"actual_native_authority_changed":false,"public_admission_changed":false}
