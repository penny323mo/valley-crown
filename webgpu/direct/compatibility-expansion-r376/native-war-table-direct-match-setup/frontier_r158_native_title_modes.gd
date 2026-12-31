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
# R376: one native roster rail and one selected map dossier. Original
# route buttons and Start callback are reused; no extra menu or scene.
const R376Geometry=preload("res://frontier_v15_civic_crossroads_geometry.gd")
var r376_panel:Panel
var r376_board:R376Board
var r376_name:Label
var r376_meta:Label
var r376_caption:Label
var r376_rail_label:Label
var r376_active:=false
var r376_board_source:=""
var r376_current_data:Dictionary={}
var r376_layout_info:Dictionary={}

class R376Board extends Control:
	# Not a screen capture, not a generated terrain image, not fog intel.
	# Orthographic strategic atlas, equal logical units on either axis.
	var hex_shape:=false
	var keeps:Array=[]
	var objectives:Array=[]
	var exact_layout:=false
	func _notification(what:int):
		if what==NOTIFICATION_RESIZED:queue_redraw()
	func _draw():
		var r:=Rect2(Vector2.ZERO,size)
		if minf(r.size.x,r.size.y)<42.:return
		draw_rect(r,Color("#17231e"))
		var c:Vector2=r.get_center();var scale:float=minf(r.size.x,r.size.y)*.405
		var base:PackedVector2Array=PackedVector2Array([Vector2(-1,-1),Vector2(1,-1),Vector2(1,1),Vector2(-1,1)])
		if hex_shape:
			base=PackedVector2Array()
			for i:int in range(6):
				var angle:float=float(i)*TAU/6.
				base.append(Vector2(cos(angle),sin(angle)))
		var outline:=PackedVector2Array()
		for p:Vector2 in base:outline.append(c+p*scale)
		draw_colored_polygon(outline,Color("#38483a"))
		outline.append(outline[0]);draw_polyline(outline,Color("#ae9b6a"),1.5,true)
		# Small cartographic crosshair and concentric border are scale
		# cues only, not painted roads/resources or a claim of terrain.
		var inner:=PackedVector2Array()
		for p:Vector2 in base:inner.append(c+p*scale*.94)
		inner.append(inner[0]);draw_polyline(inner,Color("#7c8058"),1.,true)
		if not exact_layout:return
		var mark:float=clampf(scale*.063,3.2,10.)
		for q:Vector2 in objectives:
			var at:Vector2=c+q*scale;var k:float=mark*.62
			var diamond:=PackedVector2Array([at+Vector2(0,-k),at+Vector2(k,0),at+Vector2(0,k),at+Vector2(-k,0)])
			draw_colored_polygon(diamond,Color("#d4b970"));diamond.append(diamond[0]);draw_polyline(diamond,Color("#302c20"),1.,true)
		for row:Dictionary in keeps:
			var at:Vector2=c+Vector2(row.at)*scale
			var fill:Color=Color("#9ccbd2") if row.team==0 else Color("#d9907d")
			draw_circle(at,mark*1.30,Color("#17231e"))
			# Castle pictogram centred at the source keep coordinate.
			var body:=Rect2(at-Vector2(mark*.75,mark*.40),Vector2(mark*1.50,mark*.95))
			draw_rect(body,fill)
			for dx:float in [-.60,0.,.60]:draw_rect(Rect2(at+Vector2(mark*(dx-.16),-mark*.78),Vector2(mark*.32,mark*.52)),fill)
			draw_rect(Rect2(at-Vector2(mark*.18,-mark*.12),Vector2(mark*.36,mark*.43)),Color("#26322c"))

func _r376_data(count:int)->Dictionary:
	if not rows.has(count):return {}
	var row:Dictionary=rows[count]
	if count==6:
		if not r306_map_source_authenticated or not r306_atlas.has(6):return {}
		var old:ModeAtlas=r306_atlas[6]
		if old.authored_positions.size()!=6 or old.authored_flags.size()!=7:return {}
		return {"keeps":old.authored_positions.duplicate(true),"objectives":old.authored_flags.duplicate(),"source":"authenticated_static_keep_and_objective_positions","hex":true}
	# Reproduce ONLY the exact constants/formulas in the existing civic
	# geometry source. Never instantiate or run setup/gameplay from title.
	if count not in [2,4] or row.geometry!=R376Geometry.OPENLANDS_IDS[count] or row.identity!=EXPECTED[count].identity:return {}
	var spec:Array=R376Geometry.OPENLANDS_SPEC[count]
	if spec.size()!=5 or spec[0]!=false or int(spec[1])*2+1!=row.width:return {}
	if count==2 and spec!=[false,98,64,16,3] or count==4 and spec!=[false,128,72,20,3]:return {}
	var radius:float=float(spec[1]);var keep_cells:Array[Vector2i]=[];var positions:Array=[];var flags:Array=[Vector2.ZERO]
	for i:int in range(count):
		var p:=Vector2i(int(spec[2]),0)
		for turn:int in range(i*2 if count==2 else i):p=Vector2i(-p.y,p.x)
		keep_cells.append(p);positions.append({"at":Vector2(p)/radius,"team":0 if i*2<count else 1})
	if count==2:
		var a:float=float(int(spec[3])+7)/radius
		flags.append(Vector2(0.,a));flags.append(Vector2(0.,-a))
	else:
		for i:int in range(count):flags.append((Vector2(keep_cells[i])+Vector2(keep_cells[(i+1)%count]))/(2.*radius))
	return {"keeps":positions,"objectives":flags,"source":"exact_civic_source_constant_schematic","hex":false}

func _r376_mount(t):
	r376_panel=Panel.new();r376_panel.name="R376SelectedBattleWarTable";r376_panel.mouse_filter=Control.MOUSE_FILTER_IGNORE
	var frame:StyleBoxFlat=t._button_style(Color("#111d19e6"),Color("#927d4b"));frame.shadow_size=0;frame.set_corner_radius_all(2)
	r376_panel.add_theme_stylebox_override("panel",frame);t.add_child(r376_panel);r376_panel.hide()
	r376_board=R376Board.new();r376_board.name="R376SelectedStaticMap";r376_board.mouse_filter=Control.MOUSE_FILTER_IGNORE;r376_panel.add_child(r376_board)
	r376_name=_r306_label(t,r376_panel,"",Color("#f2e4bd"))
	r376_meta=_r306_label(t,r376_panel,"",Color("#d0d9c6"))
	r376_caption=_r306_label(t,r376_panel,"",Color("#c3ba92"))
	r376_rail_label=_r306_label(t,t,"選擇戰場",Color("#f2e4bd"));r376_rail_label.hide()

func r376_clear():
	r376_active=false;r376_layout_info.clear()
	if is_instance_valid(r376_panel):r376_panel.hide()
	if is_instance_valid(r376_rail_label):r376_rail_label.hide()

func _r376_update_selected():
	if not is_instance_valid(r376_board) or not rows.has(chosen):return
	r376_current_data=_r376_data(chosen)
	r376_board_source=str(r376_current_data.get("source","source_unavailable"))
	r376_board.hex_shape=bool(rows[chosen].hex)
	r376_board.keeps=r376_current_data.get("keeps",[])
	r376_board.objectives=r376_current_data.get("objectives",[])
	r376_board.exact_layout=not r376_current_data.is_empty()
	r376_board.queue_redraw()
	var title_name:String="雙人木材前線" if chosen==2 else ("四人木材前線" if chosen==4 else ("均衡鐵礦前線" if rows[chosen].geometry=="v218_parallel_fronts_equal_service_geometry_v1" else "六人平行前線"))
	r376_name.text=title_name
	r376_meta.text="%d × %d 格 · %d 名電腦"%[rows[chosen].width,rows[chosen].width,chosen-1]
	r376_caption.text="主城與據點示意 · %d 主城 · %d 據點"%[r376_board.keeps.size(),r376_board.objectives.size()] if r376_board.exact_layout else "據點資料未能核對"
	if r376_active:
		var t=_title()
		if is_instance_valid(t):t._request_layout()

func _r376_tab_style(t,b:Button):
	for key:String in ["font_color","font_hover_color","font_focus_color","font_disabled_color"]:b.add_theme_color_override(key,Color("#e9dfc6"))
	for key:String in ["font_pressed_color","font_hover_pressed_color"]:b.add_theme_color_override(key,Color("#fbdf9b"))
	b.add_theme_color_override("font_outline_color",Color.TRANSPARENT)
	for style:String in ["normal","hover","pressed"]:
		var fill:Color=Color("#121c17c4") if style=="normal" else (Color("#2c3f2ef0") if style=="hover" else Color("#354936ed"))
		var edge:Color=Color("#8c8059") if style=="normal" else Color("#e1c785")
		var box:StyleBoxFlat=t._button_style(fill,edge);box.shadow_size=0;box.set_corner_radius_all(2)
		box.content_margin_left=4.;box.content_margin_right=4.;box.content_margin_top=4.;box.content_margin_bottom=4.
		if style=="pressed":box.border_width_bottom=4
		b.add_theme_stylebox_override(style,box)

func r376_place_rail(t,rect:Rect2,safe:Rect2,touch:float,gap:float)->bool:
	layout_visible=false;geometry_hold=false;r323_atlas_geometry.clear()
	if rows.size()<2 or rect.size.y<touch:return false
	var actual_count:int=buttons.size();var cell:float=(rect.size.x-gap*float(actual_count-1))/actual_count
	if cell<touch:return false
	var occupied:Array[Rect2]=[];var index:int=0
	for n:int in [2,4,6]:
		var card:Control=r306_cards[n]
		for label:Label in r306_card_labels[n]:label.hide()
		r306_atlas[n].hide()
		if not buttons.has(n):card.hide();continue
		var b:Button=buttons[n]
		_r376_tab_style(t,b);b.show();b.clip_text=true
		var font_size:float=clampf(rect.size.y*.42,15.,25.)
		t._font(b,font_size)
		while b.get_combined_minimum_size().x>cell and b.get_theme_font_size("font_size")>12:t._font(b,float(b.get_theme_font_size("font_size")-1))
		t._place(b,rect.position.x+float(index)*(cell+gap),rect.position.y,cell,rect.size.y)
		var live:Rect2=b.get_global_rect()
		if b.get_combined_minimum_size().x>cell or not safe.encloses(live) or minf(live.size.x,live.size.y)<touch or occupied.any(func(prev):return prev.intersects(live)):
			for button:Button in buttons.values():button.hide()
			geometry_hold=true;return false
		occupied.append(live);index+=1
		r323_atlas_geometry[n]={"source_kind":"selected_only_war_table","actual_drawable":false,"actual_rect":[],"actual_caption_visible":false,"actual_visible_label_rects":[]}
	layout_visible=true;r306_columns=actual_count;r306_compact=true
	for n:int in buttons:buttons[n].set_pressed_no_signal(n==chosen)
	return true

func r376_place_table(t,rect:Rect2,safe:Rect2)->bool:
	if not is_instance_valid(r376_panel) or not safe.encloses(rect):return false
	r376_panel.show();t._place(r376_panel,rect.position.x,rect.position.y,rect.size.x,rect.size.y)
	var pad:float=clampf(rect.size.x*.035,7.,13.);var inner:float=rect.size.x-2.*pad
	var name_h:float=_r316_line(t,r376_name,clampf(rect.size.y*.105,16.,25.),inner)
	var meta_h:float=_r316_line(t,r376_meta,clampf(rect.size.y*.067,12.,17.),inner)
	r376_caption.text="主城與據點示意 · %d 主城 · %d 據點"%[r376_board.keeps.size(),r376_board.objectives.size()] if r376_board.exact_layout else "據點資料未能核對"
	var caption_h:float=_r316_line(t,r376_caption,clampf(rect.size.y*.060,12.,15.),inner)
	if _r316_line_width(r376_caption)>inner and r376_board.exact_layout:
		r376_caption.text="%d 主城 · %d 據點（示意）"%[r376_board.keeps.size(),r376_board.objectives.size()]
		caption_h=_r316_line(t,r376_caption,12.,inner)
	var draw_h:float=rect.size.y-pad*2.-name_h-meta_h-caption_h-9.
	if draw_h<42. or inner<72. or _r316_line_width(r376_name)>inner or _r316_line_width(r376_meta)>inner or _r316_line_width(r376_caption)>inner:r376_panel.hide();return false
	var y:float=pad
	t._place(r376_name,pad,y,inner,name_h);y+=name_h+3.
	t._place(r376_meta,pad,y,inner,meta_h);y+=meta_h+3.
	t._place(r376_board,pad,y,inner,draw_h);y+=draw_h+3.
	t._place(r376_caption,pad,y,inner,caption_h)
	var actual:Rect2=r376_panel.get_global_rect();var table:Rect2=r376_board.get_global_rect()
	if not safe.encloses(actual) or not actual.encloses(table) or not r376_panel.get_global_rect().encloses(r376_caption.get_global_rect()):r376_panel.hide();return false
	return true

func r376_receipt()->Dictionary:
	return {"active":r376_active,"selected_count":chosen,"source_kind":r376_board_source,"source_current_identity":rows.get(chosen,{}).get("geometry","") if r376_active else "","exact_static_keeps":r376_board.keeps.size() if r376_active else 0,"exact_static_objectives":r376_board.objectives.size() if r376_active else 0,"actual_one_selected_map_board":r376_panel.is_visible_in_tree() if is_instance_valid(r376_panel) else false,"layout":r376_layout_info.duplicate(true),"actual_gameplay_render":false,"new_match_confirmed":false}

# The atlas is native Control drawing, not a screenshot. Two/four use
# labelled team formation only. Six uses authenticated authored static keep
# positions if available; no hidden live match, simulation or random preview.
class ModeAtlas extends Control:
	var seat_count:int=4
	var hex_shape:=false
	var authored_positions:Array=[]
	var authored_flags:Array=[]
	func _draw():
		var r:=Rect2(Vector2(5,4),size-Vector2(10,8))
		if r.size.x<25. or r.size.y<20.:return
		draw_rect(r,Color("#24382d"))
		var c:=r.get_center()
		if hex_shape:
			var poly:=PackedVector2Array()
			for k:int in range(6):
				var q:float=float(k)*TAU/6.
				poly.append(c+Vector2(cos(q)*r.size.x*.44,sin(q)*r.size.y*.44))
			draw_colored_polygon(poly,Color("#354a36"))
			poly.append(poly[0]);draw_polyline(poly,Color("#a18a55"),1.5,true)
		else:
			draw_rect(r.grow(-3),Color("#40513b"))
			draw_rect(r.grow(-3),Color("#a18a55"),false,1.5)
		draw_line(c-Vector2(0,r.size.y*.38),c+Vector2(0,r.size.y*.38),Color("#c7b17c80"),1.,true)
		var radius:float=clampf(minf(r.size.x,r.size.y)*.075,3.,6.)
		if authored_positions.size()==seat_count:
			for f:Vector2 in authored_flags:
				var at:=c+Vector2(f.x*r.size.x*.40,f.y*r.size.y*.39)
				draw_circle(at,1.8,Color("#cdb87b"))
			for row:Dictionary in authored_positions:
				var q:Vector2=row.at
				var p:=c+Vector2(q.x*r.size.x*.42,q.y*r.size.y*.39)
				draw_circle(p,radius+1.,Color("#101b17"))
				draw_circle(p,radius,Color("#80bac9") if row.team==0 else Color("#c88775"))
		else:
			for team:int in range(2):
				var side:float=-1. if team==0 else 1.
				for i:int in range(seat_count/2):
					var step:float=(float(i+1)/float(seat_count/2+1)-.5)*r.size.y*.69
					var p:=c+Vector2(side*r.size.x*.23,step)
					draw_circle(p,radius+1.,Color("#101b17"))
					draw_circle(p,radius,Color("#80bac9") if team==0 else Color("#c88775"))

var r306_cards:Dictionary={}
var r306_card_labels:Dictionary={}
var r306_atlas:Dictionary={}
var r306_map_source_authenticated:=false
var r313_map_source_reason:="not_read"
var r313_map_source_path:=""
var r313_map_digest_verified:=false
var r313_map_seat_count:=0
var r313_map_flag_count:=0
var r306_columns:int=3
var r306_compact:=false

# Godot JSON numeric values are floats. Normalize validated integral
# values before exact comparisons or Array membership; do not weaken the
# pinned source digest or substitute a synthetic six-player map.
func _r313_integral(raw:Variant,minimum:int,maximum:int)->bool:
	if not (raw is int or raw is float):return false
	var n:=float(raw)
	return is_finite(n) and n>=float(minimum) and n<=float(maximum) and n==floor(n)

func _r313_cell(raw:Variant)->bool:
	if not raw is Array or raw.size()!=2:return false
	if not _r313_integral(raw[0],-168,168) or not _r313_integral(raw[1],-168,168):return false
	return absi(int(raw[0])+int(raw[1]))<=168

func _r313_map_hold(reason:String)->Dictionary:
	r313_map_source_reason=reason
	return {}

func _r306_map_data()->Dictionary:
	r306_map_source_authenticated=false
	r313_map_source_reason="not_read"
	r313_map_source_path=""
	r313_map_digest_verified=false
	r313_map_seat_count=0
	r313_map_flag_count=0
	if not rows.has(6):return _r313_map_hold("six_not_admitted")
	var private_six:bool=rows[6].geometry=="v218_parallel_fronts_equal_service_geometry_v1"
	var path:String="res://candidate-layout-balanced-r218.json" if private_six else "res://candidate-layout-balanced-r102.json"
	var digest:String="8ea6980ea1149125344aefafb012b066d59b30af3f8e9e660e813d1949c8eeaf" if private_six else "c7fa574901421f4dfe15f4d37d30956362c8204cd01a8dc6625680ec69c441c2"
	r313_map_source_path=path
	if not FileAccess.file_exists(path):return _r313_map_hold("source_missing")
	if FileAccess.get_sha256(path)!=digest:return _r313_map_hold("source_digest_mismatch")
	r313_map_digest_verified=true
	var raw:Variant=JSON.parse_string(FileAccess.get_file_as_string(path))
	if not raw is Dictionary:return _r313_map_hold("json_not_object")
	if raw.get("schema")!=rows[6].geometry or raw.get("model_identity")!=rows[6].identity:return _r313_map_hold("route_identity_mismatch")
	if not _r313_integral(raw.get("map_size"),337,337) or not _r313_integral(raw.get("radius"),168,168):return _r313_map_hold("dimensions_invalid")
	if not raw.get("seats") is Array or raw.seats.size()!=6:return _r313_map_hold("seat_count_invalid")
	if not raw.get("flags") is Array or raw.flags.size()!=7:return _r313_map_hold("flag_count_invalid")
	var positions:Array=[];var flags:Array=[]
	var team_counts:Array[int]=[0,0]
	var seat_ids:Dictionary={};var keep_cells:Dictionary={};var flag_cells:Dictionary={}
	for seat:Variant in raw.seats:
		if not seat is Dictionary:return _r313_map_hold("seat_not_object")
		if not _r313_integral(seat.get("seat"),0,5):return _r313_map_hold("seat_id_invalid")
		if not _r313_integral(seat.get("team"),0,1):return _r313_map_hold("seat_team_invalid")
		if not _r313_cell(seat.get("keep")):return _r313_map_hold("keep_cell_invalid")
		var id:=int(seat.seat);var team:=int(seat.team)
		var cell:=Vector2i(int(seat.keep[0]),int(seat.keep[1]))
		if seat_ids.has(id) or keep_cells.has(cell):return _r313_map_hold("duplicate_seat_or_keep")
		seat_ids[id]=true;keep_cells[cell]=true;team_counts[team]+=1
		var q:=Vector2(cell)
		positions.append({"at":Vector2(q.x+q.y*.5,q.y*.8660254)/168.,"team":team})
	if team_counts[0]!=3 or team_counts[1]!=3:return _r313_map_hold("team_distribution_invalid")
	r313_map_seat_count=positions.size()
	for q:Variant in raw.flags:
		if not _r313_cell(q):return _r313_map_hold("flag_cell_invalid")
		var cell:=Vector2i(int(q[0]),int(q[1]))
		if flag_cells.has(cell):return _r313_map_hold("duplicate_flag")
		flag_cells[cell]=true
		flags.append(Vector2(float(cell.x)+float(cell.y)*.5,float(cell.y)*.8660254)/168.)
	r313_map_flag_count=flags.size()
	r306_map_source_authenticated=true
	r313_map_source_reason="exact_source_verified"
	return {"positions":positions,"flags":flags}

func _r306_label(t,host:Control,text:String,color:Color)->Label:
	var l:=Label.new();t.locale.label(l);l.text=text;l.horizontal_alignment=HORIZONTAL_ALIGNMENT_LEFT;l.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
	l.clip_text=true;l.mouse_filter=Control.MOUSE_FILTER_IGNORE;l.add_theme_color_override("font_color",color);host.add_child(l)
	return l

# This label reports the existing capability, never implies a slot exists.
func _r345_save_indicator(count:int)->String:
	if count!=4:return "不儲存"
	var t=_title()
	if is_instance_valid(t) and t.r148_feature():return "核驗續玩"
	return "手動存檔"

func _r345_idle_status(count:int)->String:
	if count!=4:return "本局不設存檔 · 返回主選單即結束"
	var t=_title()
	if is_instance_valid(t) and t.r148_feature():return "暫停時手動存檔 · 核驗後續玩"
	return "暫停時手動存檔 · 暫未開放續玩"

func _r345_is_idle(text:String)->bool:
	return text in ["新戰局 · 不沿用舊存檔","本局不設存檔 · 返回主選單即結束","暫停時手動存檔 · 核驗後續玩","暫停時手動存檔 · 暫未開放續玩"]

func _r306_mount_cards(t):
	var map_data:=_r306_map_data()
	for count:int in [2,4,6]:
		var card:Control=buttons.get(count)
		if card==null:
			var locked:=Panel.new();locked.name="R306UnavailableMode"+str(count);locked.mouse_filter=Control.MOUSE_FILTER_IGNORE
			locked.add_theme_stylebox_override("panel",t._button_style(Color("#1a241fbb"),Color("#59634c")))
			t.add_child(locked);card=locked
		else:
			var btn:=card as Button
			# Retain real Button text/callback/parent for native route and
			# accessibility; detailed visual labels are noninteractive.
			for key:String in ["font_color","font_hover_color","font_pressed_color","font_hover_pressed_color","font_focus_color","font_disabled_color","font_outline_color"]:btn.add_theme_color_override(key,Color.TRANSPARENT)
			btn.add_theme_constant_override("outline_size",0)
			btn.clip_text=true
			btn.add_theme_stylebox_override("normal",t._button_style(Color("#15261ee8"),Color("#877247")))
			btn.add_theme_stylebox_override("hover",t._button_style(Color("#2b4634f0"),Color("#f1d49b")))
			btn.add_theme_stylebox_override("pressed",t._button_style(Color("#334934f7"),Color("#e8c982")))
		card.hide()
		r306_cards[count]=card
		var atlas:=ModeAtlas.new();atlas.name="R306StaticModeAtlas";atlas.mouse_filter=Control.MOUSE_FILTER_IGNORE;atlas.seat_count=count;atlas.hex_shape=count==6
		if count==6 and r306_map_source_authenticated:atlas.authored_positions=map_data.positions;atlas.authored_flags=map_data.flags
		card.add_child(atlas);r306_atlas[count]=atlas
		var name:String="雙人木材前線" if count==2 else ("四人木材前線" if count==4 else ("均衡鐵礦前線" if rows.has(6) and rows[6].geometry=="v218_parallel_fronts_equal_service_geometry_v1" else "六人平行前線"))
		var spec:String=("%d 格 · %d 名電腦"%[rows[count].width,count-1]) if rows.has(count) else "未開放"
		var save:String=_r345_save_indicator(count)
		var state:String="未開放" if not rows.has(count) else ("已選" if count==chosen else "可開始")
		r306_card_labels[count]=[_r306_label(t,card,EXPECTED[count].label,Color("#f3dfae")),_r306_label(t,card,name,Color("#e0e6d6")),_r306_label(t,card,spec,Color("#bdc6af")),_r306_label(t,card,save+" · "+state if rows.has(count) else state,Color("#d3b77a")),_r306_label(t,card,"主城與據點示意" if count==6 and r306_map_source_authenticated else "隊伍編制示意",Color("#b3c0ab"))]

func _r306_refresh_cards():
	for count:int in r306_card_labels:
		var labels:Array=r306_card_labels[count]
		labels[3].text=(_r345_save_indicator(count)+" · "+("已選" if count==chosen else "可開始")) if rows.has(count) else "未開放"
		labels[0].add_theme_color_override("font_color",Color("#ffe2a0") if count==chosen else Color("#ddd4b4"))

func r306_layout_spec(width:float,height:float,minimum:float,gap:float)->Dictionary:
	var columns:int=3 if width>=3.*maxf(minimum,172.)+gap*2. else 1
	var cell_w:float=(width-gap*float(columns-1))/columns
	var normal_h:float=maxf(minimum,222. if columns==3 else 136.)
	var rows_n:int=1 if columns==3 else 3
	var per_row:float=(height-gap*float(rows_n-1))/float(rows_n)
	var compact:bool=per_row<maxf(minimum,172. if columns==3 else 116.)
	var card_h:float=maxf(minimum,70.) if compact else minf(normal_h,per_row)
	var total:float=card_h*rows_n+gap*float(rows_n-1)
	return {"columns":columns,"card_height":card_h,"total":total,"compact":compact,"fits":cell_w>=maxf(minimum,172. if columns==3 else 182.) and total<=height}

func _r316_line_width(label:Label)->float:
	var font:Font=label.get_theme_font("font")
	var px:int=label.get_theme_font_size("font_size")
	return ceilf(font.get_string_size(label.text,HORIZONTAL_ALIGNMENT_LEFT,-1.,px).x)+1.

func _r316_line(t,label:Label,preferred:float,width:float)->float:
	t._font(label,preferred)
	while _r316_line_width(label)>width and label.get_theme_font_size("font_size")>12:
		t._font(label,float(label.get_theme_font_size("font_size")-1))
	return ceilf(maxf(label.get_combined_minimum_size().y,label.get_theme_font("font").get_height(label.get_theme_font_size("font_size"))))+2.

var r323_atlas_geometry:Dictionary={}

# ModeAtlas._draw requires (size-Vector2(10,8)) >= Vector2(25,20).
# The 30-pixel floor leaves a real drawable margin, not a hidden slot.
const R323_ATLAS_MIN_WIDTH:=37.
const R323_ATLAS_MIN_HEIGHT:=30.

func _r323_atlas_source_kind(count:int)->String:
	return "authenticated_static_keep_and_objective_positions" if count==6 and r306_map_source_authenticated else "team_formation_only"

func _r323_set_caption(label:Label,count:int):
	label.text="主城與據點示意" if count==6 and r306_map_source_authenticated else "隊伍編制示意"

func _r323_clear_native_button_ink(b:Button):
	var t=_title()
	if is_instance_valid(t):
		b.add_theme_stylebox_override("normal",t._button_style(Color("#15261ee8"),Color("#877247")))
		b.add_theme_stylebox_override("hover",t._button_style(Color("#2b4634f0"),Color("#f1d49b")))
		b.add_theme_stylebox_override("pressed",t._button_style(Color("#334934f7"),Color("#e8c982")))
	for key:String in ["font_color","font_hover_color","font_pressed_color","font_hover_pressed_color","font_focus_color","font_disabled_color","font_outline_color"]:b.add_theme_color_override(key,Color.TRANSPARENT)
	b.add_theme_constant_override("outline_size",0)

func r306_place(t,area:Rect2,spec:Dictionary,gap:float,minimum:float,safe:Rect2):
	layout_visible=bool(spec.fits);geometry_hold=not layout_visible;r306_columns=spec.columns;r306_compact=spec.compact
	r323_atlas_geometry.clear()
	var card_w:float=(area.size.x-gap*float(r306_columns-1))/r306_columns
	var card_h:float=spec.card_height
	var rects:Array[Rect2]=[]
	for index:int in range(3):
		var count:int=[2,4,6][index]
		var card:Control=r306_cards[count]
		card.visible=layout_visible
		if not layout_visible:continue
		var col:int=index%r306_columns;var row:int=index/r306_columns
		t._place(card,area.position.x+float(col)*(card_w+gap),area.position.y+float(row)*(card_h+gap),card_w,card_h)
		var rect:=card.get_global_rect()
		if not safe.encloses(rect) or minf(rect.size.x,rect.size.y)<minimum or rects.any(func(other):return other.intersects(rect)):layout_visible=false;geometry_hold=true
		rects.append(rect)
		var labels:Array=r306_card_labels[count];var atlas:Control=r306_atlas[count]
		for label:Label in labels:label.show()
		if buttons.has(count):_r323_clear_native_button_ink(buttons[count])
		_r323_set_caption(labels[4],count)
		var pad:float=8.
		var caption_gap:float=3.
		var inner_w:float=card_w-pad*2.
		atlas.visible=not r306_compact
		labels[4].visible=atlas.visible
		if r306_compact:
			# Compact still has the actual playable/selected state and full
			# native target, with no stacked or cropped secondary copy.
			for i:int in [1,2,4]:labels[i].hide()
			var top_h:float=_r316_line(t,labels[0],20.,inner_w)
			var state_h:float=_r316_line(t,labels[3],13.,inner_w)
			t._place(labels[0],pad,pad,inner_w,top_h)
			t._place(labels[3],pad,card_h-pad-state_h,inner_w,state_h)
		elif r306_columns==3:
			var title_h:float=_r316_line(t,labels[0],21.,inner_w)
			var name_h:float=_r316_line(t,labels[1],14.,inner_w)
			var spec_h:float=_r316_line(t,labels[2],13.,inner_w)
			var state_h:float=_r316_line(t,labels[3],13.,inner_w)
			var caption_h:float=_r316_line(t,labels[4],12.,inner_w)
			if _r316_line_width(labels[4])>inner_w:
				labels[4].text="據點示意" if count==6 and r306_map_source_authenticated else "編制示意"
				caption_h=_r316_line(t,labels[4],12.,inner_w)
			var name_y:float=pad+title_h+caption_gap
			var top:float=name_y+name_h+caption_gap
			var bottom:float=card_h-pad-state_h
			var spec_y:float=bottom-spec_h-caption_gap
			var caption_y:float=spec_y-caption_h-caption_gap
			t._place(labels[0],pad,pad,inner_w,title_h)
			t._place(labels[1],pad,name_y,inner_w,name_h)
			t._place(labels[2],pad,spec_y,inner_w,spec_h)
			t._place(labels[3],pad,bottom,inner_w,state_h)
			# Keep an honest schematic caption and real atlas only when the
			# actual line heights leave enough drawing space.
			var atlas_h:float=caption_y-top-caption_gap
			# Preserve the native schematic in its own measured slot. If
			# a shorter normal card cannot fit a separate caption, use the
			# space from that row and put the truthful caption in the
			# card's tooltip, never hide otherwise drawable atlas pixels.
			var caption_fits:bool=atlas_h>=R323_ATLAS_MIN_HEIGHT and _r316_line_width(labels[4])<=inner_w
			if not caption_fits:atlas_h=spec_y-top-caption_gap
			atlas.visible=atlas_h>=R323_ATLAS_MIN_HEIGHT and inner_w>=R323_ATLAS_MIN_WIDTH
			labels[4].visible=atlas.visible and caption_fits
			card.tooltip_text=labels[4].text
			if atlas.visible:
				t._place(atlas,pad,top,inner_w,atlas_h)
				if labels[4].visible:t._place(labels[4],pad,caption_y,inner_w,caption_h)
		else:
			var left:float=card_w*.39
			var aw:float=left-pad*2.
			var tx:float=left+pad;var tw:float=card_w-tx-pad
			var title_h:float=_r316_line(t,labels[0],19.,tw)
			var name_h:float=_r316_line(t,labels[1],13.,tw)
			var spec_h:float=_r316_line(t,labels[2],13.,tw)
			var state_h:float=_r316_line(t,labels[3],12.,tw)
			var caption_h:float=_r316_line(t,labels[4],12.,aw)
			if _r316_line_width(labels[4])>aw:
				labels[4].text="據點示意" if count==6 and r306_map_source_authenticated else "編制示意"
				caption_h=_r316_line(t,labels[4],12.,aw)
			var cy:float=card_h-pad-caption_h
			var caption_fits:bool=_r316_line_width(labels[4])<=aw and cy-pad-caption_gap>=R323_ATLAS_MIN_HEIGHT
			var atlas_h:float=cy-pad-caption_gap if caption_fits else card_h-pad*2.
			atlas.visible=aw>=R323_ATLAS_MIN_WIDTH and atlas_h>=R323_ATLAS_MIN_HEIGHT
			labels[4].visible=atlas.visible and caption_fits
			card.tooltip_text=labels[4].text
			if atlas.visible:
				t._place(atlas,pad,pad,aw,atlas_h)
				if labels[4].visible:t._place(labels[4],pad,cy,aw,caption_h)
			var row_y:float=pad
			t._place(labels[0],tx,row_y,tw,title_h);row_y+=title_h+caption_gap
			t._place(labels[1],tx,row_y,tw,name_h);row_y+=name_h+caption_gap
			t._place(labels[2],tx,row_y,tw,spec_h)
			t._place(labels[3],tx,card_h-pad-state_h,tw,state_h)
		# Use actual native minimum heights and real measured text widths
		# after sizing; a narrow secondary row is hidden rather than clipped.
		var placed:Array[Rect2]=[]
		for i:int in [0,3,1,2,4]:
			var label:Label=labels[i]
			if not label.visible:continue
			var lr:=Rect2(label.position,label.size)
			var valid:bool=Rect2(Vector2.ZERO,card.size).grow(-2.).encloses(lr) and _r316_line_width(label)<=lr.size.x and label.get_combined_minimum_size().y<=lr.size.y and not placed.any(func(pr):return pr.intersects(lr))
			if not valid:
				if i in [0,3]:layout_visible=false;geometry_hold=true
				else:label.hide()
				# Caption and diagram are independently defensible. A
				# clipped caption does not invalidate a real map/formation.
				if i==4:card.tooltip_text=label.text
				continue
			placed.append(lr)
		if atlas.visible:
			var ar:=Rect2(atlas.position,atlas.size)
			if not Rect2(Vector2.ZERO,card.size).grow(-2.).encloses(ar) or ar.size.x<R323_ATLAS_MIN_WIDTH or ar.size.y<R323_ATLAS_MIN_HEIGHT or placed.any(func(pr):return pr.intersects(ar)):
				atlas.hide();labels[4].hide()
		var current_rect:=atlas.get_global_rect()
		var label_rects:Array=[]
		for i:int in range(labels.size()):
			if labels[i].visible:
				var q:Rect2=labels[i].get_global_rect()
				label_rects.append({"role":i,"rect":[q.position.x,q.position.y,q.size.x,q.size.y]})
		r323_atlas_geometry[count]={"source_kind":_r323_atlas_source_kind(count),"actual_authored_seats":r306_atlas[count].authored_positions.size(),"actual_authored_objectives":r306_atlas[count].authored_flags.size(),"actual_drawable":atlas.visible,"actual_rect":[current_rect.position.x,current_rect.position.y,current_rect.size.x,current_rect.size.y] if atlas.visible else [],"actual_caption_visible":labels[4].visible,"actual_caption_text":labels[4].text,"actual_visible_label_rects":label_rects,"compact":r306_compact}
		if buttons.has(count):
			r323_atlas_geometry[count]["actual_hover_pressed_font_alpha"]=buttons[count].get_theme_color("font_hover_pressed_color").a
		atlas.queue_redraw()
	if not layout_visible:
		for card:Control in r306_cards.values():card.hide()
		for count:int in r323_atlas_geometry:
			r323_atlas_geometry[count]["actual_drawable"]=false
			r323_atlas_geometry[count]["actual_rect"]=[]
			r323_atlas_geometry[count]["actual_caption_visible"]=false
			r323_atlas_geometry[count]["actual_visible_label_rects"]=[]
	_r306_refresh_cards()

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
	_r306_mount_cards(t)
	_r376_mount(t)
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
	_title().lab_status.text=_r345_idle_status(n)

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
	t.mode_meta.text=("%d 格 · %d 名電腦 · "%[rows[chosen].width,chosen-1])+_r345_save_indicator(chosen)
	t.mode_meta.tooltip_text=rows[chosen].detail
	_r306_refresh_cards()
	_r376_update_selected()
	# Four-player records remain independently reachable for any selected mode.
	t.records_button.text="四人續玩紀錄" if t.r148_feature() else "四人存檔紀錄"
	t.records_button.tooltip_text="只限四人本機紀錄；先選取並核驗，恢復後仍會暫停" if t.r148_feature() else "只限四人本機紀錄；暫未開放續玩"
	if _r345_is_idle(t.lab_status.text):t.lab_status.text=_r345_idle_status(chosen)

func can_layout(width:float,minimum:float,gap:float)->bool:
	return rows.size()>=2 and width>=float(rows.size())*maxf(minimum,80.)+float(rows.size()-1)*gap

func place(x:float,y:float,width:float,height:float,gap:float,minimum:float,show_choices:bool,font_size:float,safe:Rect2):
	r323_atlas_geometry.clear()
	var t=_title()
	if not is_instance_valid(t):return
	for count:int in r306_cards:
		var card:Control=r306_cards[count]
		if not buttons.has(count):card.hide()
		for label:Label in r306_card_labels[count]:label.hide()
		r306_atlas[count].hide()
		if buttons.has(count):
			var b:Button=buttons[count]
			b.add_theme_color_override("font_color",Color("#e5d8b6"))
			b.add_theme_color_override("font_hover_color",Color("#fff2cc"))
			b.add_theme_color_override("font_pressed_color",Color("#fff2cc"))
			b.add_theme_color_override("font_hover_pressed_color",Color("#fff2cc"))
			b.add_theme_color_override("font_focus_color",Color("#fff2cc"))
			b.add_theme_color_override("font_disabled_color",Color("#b9c0b2"))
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
	elif t.lab_status.text=="其他戰場選擇需較大畫面。":t.lab_status.text=_r345_idle_status(chosen)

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
	return {"schema":"vc-r158-native-inline-mode-title/1","actual_router_attached":is_instance_valid(_router()),"actual_router_admitted_modes":rows.keys(),"actual_visible_modes":visible,"actual_selected_count":chosen,"actual_layout_hold":geometry_hold,"actual_default_four":chosen==4,"actual_primary_name":String(t.title_new.name) if is_instance_valid(t) else "","actual_last_request_count":last_dispatch_count,"actual_new_match_confirmed":false,"actual_native_authority_changed":false,"public_admission_changed":false,"r306_battlefield_cards":r306_cards.size(),"r306_static_six_map_authenticated":r306_map_source_authenticated,"r313_static_six_map_source_reason":r313_map_source_reason,"r313_static_six_map_source_path":r313_map_source_path,"r313_static_six_map_digest_verified":r313_map_digest_verified,"r313_static_six_map_actual_seat_count":r313_map_seat_count,"r313_static_six_map_actual_flag_count":r313_map_flag_count,"r306_columns":r306_columns,"r306_compact":r306_compact,"r323_actual_atlas_layout":r323_atlas_geometry.duplicate(true),"r306_actual_raster_verified":false,"r376_selected_war_table":r376_receipt()}
