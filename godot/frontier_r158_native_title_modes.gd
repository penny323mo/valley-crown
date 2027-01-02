extends RefCounted
## Native title presentation only. The existing router's current immutable
## admitted rows are the sole source of alternate modes. Standalone four
## player title remains one original request_lab_new(4,true) action.
const OpenlandsGeometry=preload("res://frontier_v15_civic_crossroads_geometry.gd")
const HomeStockSource=preload("res://frontier_map_layout.gd")
const ParallelStockGeometry=preload("res://frontier_v45_civic_parallel_fronts_geometry_candidate.gd")
const ROUTER_PATH="/root/R121NativeMatchRouter"
const ROUTER_SCRIPT="res://frontier_r121_native_match_router.gd"
const LARGE_MODE:=106
const LARGE_SAVE_MODE:=107
const PRACTICE_MODE:=108
const EXPECTED:Dictionary={
	2:{"scene":"res://frontier_r62_duel_art_view.tscn","view":"res://frontier_r62_duel_art_view.gd","model":"res://frontier_v17_civic_crossroads_timber_match.gd","width":197,"hex":false,"geometry":"v15_civic_crossroads_2p_geometry_v1","identity":"v17_civic_crossroads_timber_model_2p_v1","seed":2,"label":"1 對 1"},
	4:{"scene":"res://frontier_r51_spacing_view.tscn","view":"res://frontier_r51_spacing_view.gd","model":"res://frontier_r50_timber_reserved_contacts_candidate.gd","width":257,"hex":false,"geometry":"v15_civic_crossroads_4p_geometry_v1","identity":"v17_civic_crossroads_timber_model_4p_v1","seed":1,"label":"2 對 2"},
	6:{"scene":"res://frontier_r46_parallel_fronts_view.tscn","view":"res://frontier_r46_parallel_fronts_view.gd","model":"res://frontier_v45_civic_parallel_fronts_match_candidate.gd","width":337,"hex":true,"geometry":"v102_parallel_fronts_equal_neutral_geometry_v1","identity":"v102_parallel_fronts_equal_neutral_model_v1","seed":6,"label":"3 對 3"},
	LARGE_MODE:{"mode_key":LARGE_MODE,"count":6,"scene":"res://frontier_r46_parallel_fronts_view.tscn","view":"res://frontier_r46_parallel_fronts_view.gd","model":"res://frontier_v45_civic_parallel_fronts_match_candidate.gd","width":389,"hex":true,"geometry":"vc_large_parallel_research_geometry_v1","identity":"vc_large_parallel_research_model_v1","seed":6,"label":"大型六人戰場"},
	LARGE_SAVE_MODE:{"mode_key":LARGE_SAVE_MODE,"count":6,"scene":"res://frontier_r46_parallel_fronts_view.tscn","view":"res://frontier_r46_parallel_fronts_view.gd","model":"res://frontier_v45_civic_parallel_fronts_match_candidate.gd","width":389,"hex":true,"geometry":"vc_large_parallel_research_geometry_v1","identity":"vc_large_parallel_research_model_v1","seed":6,"label":"大型六人戰場・存檔"},
	PRACTICE_MODE:{"mode_key":PRACTICE_MODE,"count":6,"scene":"res://frontier_r46_parallel_fronts_view.tscn","view":"res://frontier_r46_parallel_fronts_view.gd","model":"res://frontier_v45_civic_parallel_fronts_match_candidate.gd","width":337,"hex":true,"geometry":"v102_parallel_fronts_equal_neutral_geometry_v1","identity":"v102_parallel_fronts_equal_neutral_model_v1","seed":6,"label":"3 對 3・練習","difficulty_profile":"practice","controller_profile":"vc-r102-native-six-practice-fresh/1"}
}
var title_ref:WeakRef
var rows:Dictionary={}
var buttons:Dictionary={}
var chosen:int=4
var layout_visible:=false
var geometry_hold:=false
var last_dispatch_count:int=0
var large_map_authenticated:=false
func mode_keys()->Array[int]:
	var keys:Array[int]=[2,4,6]
	if rows.has(PRACTICE_MODE):keys.append(PRACTICE_MODE)
	if rows.has(LARGE_MODE):keys.append(LARGE_MODE)
	if rows.has(LARGE_SAVE_MODE):keys.append(LARGE_SAVE_MODE)
	return keys

# The atlas is native Control drawing, not a screenshot. Two/four use
# labelled team formation only. Six uses authenticated authored static keep
# positions if available; no hidden live match, simulation or random preview.
class ModeAtlas extends Control:
	var seat_count:int=4
	var hex_shape:=false
	var authored_positions:Array=[]
	var authored_flags:Array=[]
	var authored_home_stocks:Array=[]
	var show_home_stocks:=false
	var chart_detail:=false
	var r455_routes:Array=[]
	var r455_ridge_segments:PackedVector2Array=PackedVector2Array()
	var r455_ridge_count:=0
	var r455_route_point_count:=0
	# The chart and legend use the same native vector draw operations.
	static func draw_stock_marker(target:CanvasItem,at:Vector2,kind:int,marker:float):
		if kind==0:
			target.draw_circle(at,marker+.7,Color("#14221a"),true,-1.,true)
			target.draw_circle(at,marker,Color("#efcb82"),true,-1.,true)
		elif kind==1:
			var box:=Rect2(at-Vector2.ONE*marker,Vector2.ONE*marker*2.)
			target.draw_rect(box.grow(.6),Color("#14221a"));target.draw_rect(box,Color("#82bb69"))
		else:
			var shape:=PackedVector2Array([at+Vector2(0.,-marker-1.),at+Vector2(marker+1.,marker),at+Vector2(-marker-1.,marker)])
			target.draw_colored_polygon(shape,Color("#c8dbe8"))
			shape.append(shape[0]);target.draw_polyline(shape,Color("#14221a"),.65,true)
	func _draw():
		var r:=Rect2(Vector2(5,4),size-Vector2(10,8))
		if r.size.x<25. or r.size.y<20.:return
		var c:=r.get_center()
		# Equal world units on both axes: never stretch a square or hex
		# to the aspect of its title row. Markers are a map key, not pixels.
		var factor:=minf(r.size.x*.46,r.size.y*(.46/.8660254 if hex_shape else .46))
		var poly:=PackedVector2Array()
		if hex_shape:
			for k:int in range(6):
				var q:float=float(k)*TAU/6.
				poly.append(c+Vector2(cos(q),sin(q))*factor)
		else:
			for v:Vector2 in [Vector2(-1,-1),Vector2(1,-1),Vector2(1,1),Vector2(-1,1)]:poly.append(c+v*factor)
		var terrain_chart:bool=chart_detail and r455_routes.size()==18 and r455_ridge_count==2164 and not r455_ridge_segments.is_empty()
		if chart_detail and not terrain_chart:draw_rect(r,Color("#101b17dc"))
		draw_colored_polygon(poly,Color("#293e30ef") if terrain_chart else Color("#293e30"))
		if terrain_chart:
			# Exact contiguous ridge rows, not fabricated contour scenery.
			var ridges:=PackedVector2Array()
			for q:Vector2 in r455_ridge_segments:ridges.append(c+q*factor)
			draw_multiline(ridges,Color("#0c1b15"),maxf(1.2,factor/168.),true)
			for route:Dictionary in r455_routes:
				var points:=PackedVector2Array()
				for q:Vector2 in route.points:points.append(c+q*factor)
				draw_polyline(points,Color("#8dc1c4b8") if route.team==0 else Color("#d99b87b8"),1.75,true)
		poly.append(poly[0]);draw_polyline(poly,Color("#a18a55"),1.5,true)
		var stock_chart:bool=chart_detail and show_home_stocks and authored_home_stocks.size()==seat_count*10
		if stock_chart:
			# Static map key: actual source cells, not vegetation render.
			# Shape plus color distinguishes each of three stock categories.
			var marker:float=clampf(factor*.018,1.8,2.6)
			for row:Dictionary in authored_home_stocks:
				var at:Vector2=c+row.at*factor
				draw_stock_marker(self,at,int(row.kind),marker)
		# Existing team markers remain distinct; a smaller marker on this
		# resource chart avoids covering close authored home stock centres.
		var radius:float=clampf(factor*.10,2.2,5. if stock_chart else (9. if chart_detail else 5.))
		if authored_positions.size()==seat_count:
			# Gold diamonds are neutral objective centres, not invented roads.
			var d:float=clampf(factor*.042,1.35,5.)
			for q:Vector2 in authored_flags:
				var a:=c+q*factor
				draw_colored_polygon(PackedVector2Array([a+Vector2(0,-d),a+Vector2(d,0),a+Vector2(0,d),a+Vector2(-d,0)]),Color("#debd7a"))
			for row:Dictionary in authored_positions:
				var q:Vector2=row.at
				var a:=c+q*factor
				var b:=Rect2(a-Vector2.ONE*radius,Vector2.ONE*radius*2.)
				draw_rect(b.grow(1.),Color("#101b17"))
				draw_rect(b,Color("#80bac9") if row.team==0 else Color("#c88775"))
				if chart_detail:
					draw_line(a-Vector2(radius*.55,0),a+Vector2(radius*.55,0),Color("#101b17"),1.5,true)
					draw_line(a-Vector2(0,radius*.55),a+Vector2(0,radius*.55),Color("#101b17"),1.5,true)
		else:
			# Explicitly labelled formation-only fallback (not actual map).
			for team:int in range(2):
				var side:float=-1. if team==0 else 1.
				for i:int in range(seat_count/2):
					var step:float=(float(i+1)/float(seat_count/2+1)-.5)*factor*1.38
					var a:=c+Vector2(side*factor*.50,step)
					draw_circle(a,radius+1.,Color("#101b17"))
					draw_circle(a,radius,Color("#80bac9") if team==0 else Color("#c88775"))

# Actual native vector markers, not font-dependent geometric glyphs.
# Use the same locale font as the map caption for supported text only.
class StockLegend extends Control:
	const PREFIX:="主城資源"
	const LABELS:Array[String]=["糧","木","鐵"]
	const SHAPES:Array[String]=["circle","square","triangle"]
	const COLORS:Array[String]=["#efcb82","#82bb69","#c8dbe8"]
	var locale_font:Font
	var font_px:int=17
	var last_draw_size:=Vector2.ZERO
	var drawn_markers:Array=[]
	func _text_width(value:String)->float:
		return ceilf(locale_font.get_string_size(value,HORIZONTAL_ALIGNMENT_LEFT,-1.,font_px).x)
	func wanted_width()->float:
		if locale_font==null:return INF
		var width:float=_text_width(PREFIX)+10.+24.
		for value:String in LABELS:width+=14.+4.+_text_width(value)+9.
		return width
	func wanted_height()->float:
		return maxf(28.,ceilf(locale_font.get_height(font_px))+10.) if locale_font!=null else INF
	func _draw():
		drawn_markers.clear();last_draw_size=Vector2.ZERO
		if locale_font==null or size.x<wanted_width() or size.y<wanted_height():return
		var x:float=(size.x-wanted_width())*.5+12.
		var baseline:float=(size.y-locale_font.get_height(font_px))*.5+locale_font.get_ascent(font_px)
		draw_string(locale_font,Vector2(x,baseline),PREFIX,HORIZONTAL_ALIGNMENT_LEFT,-1.,font_px,Color("#f1d8a4"))
		x+=_text_width(PREFIX)+10.
		for kind:int in LABELS.size():
			var at:=Vector2(x+7.,size.y*.5)
			ModeAtlas.draw_stock_marker(self,at,kind,4.5)
			x+=18.
			draw_string(locale_font,Vector2(x,baseline),LABELS[kind],HORIZONTAL_ALIGNMENT_LEFT,-1.,font_px,Color("#f1d8a4"))
			drawn_markers.append({"kind":kind,"shape":SHAPES[kind],"color":COLORS[kind],"label":LABELS[kind],"actual_local_center":[at.x,at.y]})
			x+=_text_width(LABELS[kind])+9.
		last_draw_size=size
	func drawn_ready()->bool:
		return is_visible_in_tree() and last_draw_size==size and drawn_markers.size()==3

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
# Title-only readable logical font sizes at the measured physical viewport scale.
var r306_text_scale:=1.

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

# The already pinned static R102 map has physically solid ridge cells
# and eighteen actual authored walkable lanes. This chart shows only
# those source points, not an unverified live render or hidden match.
func _r455_chart_point(cell:Vector2i)->Vector2:
	return Vector2(float(cell.x)+float(cell.y)*.5,float(cell.y)*.8660254)/168.

func _r455_chart_distance(cell:Vector2i)->int:
	return maxi(maxi(absi(cell.x),absi(cell.y)),absi(cell.x+cell.y))

func _r455_chart_data(raw:Dictionary)->Dictionary:
	var router:Node=_router()
	if not OS.has_feature("web") or not is_instance_valid(router) or not router.has_method("r402_private_six_requested") or not bool(router.call("r402_private_six_requested")) or r313_map_source_path!="res://candidate-layout-balanced-r102.json" or not r313_map_digest_verified or not r306_map_source_authenticated:return {}
	if not raw.get("terrain_ridge_cells") is Array or raw.terrain_ridge_cells.size()!=2164:return {}
	var ridges:Dictionary={}
	var ridge_rows:Dictionary={}
	for point:Variant in raw.terrain_ridge_cells:
		if not _r313_cell(point):return {}
		var cell:=Vector2i(int(point[0]),int(point[1]))
		if _r455_chart_distance(cell)>=168 or ridges.has(cell):return {}
		ridges[cell]=true
		if not ridge_rows.has(cell.y):ridge_rows[cell.y]=[]
		ridge_rows[cell.y].append(cell.x)
	var flags:Dictionary={}
	for point:Array in raw.flags:flags[Vector2i(int(point[0]),int(point[1]))]=true
	var routes:Array=[]
	var total_points:=0
	for row:Dictionary in raw.seats:
		if not _r313_cell(row.get("entry")) or not row.get("routes") is Array or row.routes.size()!=3:return {}
		var entry:=Vector2i(int(row.entry[0]),int(row.entry[1]))
		for lane:Variant in row.routes:
			if not lane is Array or lane.size()<2 or lane.size()>337:return {}
			var points:=PackedVector2Array()
			var prior:=entry
			var prior_step:=Vector2i.ZERO
			for i:int in lane.size():
				var point:Variant=lane[i]
				if not _r313_cell(point):return {}
				var cell:=Vector2i(int(point[0]),int(point[1]))
				if ridges.has(cell) or (i==0 and cell!=entry) or (i>0 and _r455_chart_distance(cell-prior)!=1):return {}
				if i==0:points.append(_r455_chart_point(cell))
				elif i==1:prior_step=cell-prior
				elif cell-prior!=prior_step:
					points.append(_r455_chart_point(prior))
					prior_step=cell-prior
				prior=cell
			if not flags.has(prior):return {}
			points.append(_r455_chart_point(prior))
			total_points+=lane.size()
			routes.append({"team":int(row.team),"points":points})
	if routes.size()!=18 or total_points!=1104:return {}
	# Collapse only exact contiguous same-row ridge cells; no convex hull
	# approximation across gaps, and no combination of distinct ridges.
	var segments:=PackedVector2Array()
	var keys:Array=ridge_rows.keys();keys.sort()
	for y:int in keys:
		var xs:Array=ridge_rows[y];xs.sort()
		var first:int=xs[0];var last:=first
		for i:int in range(1,xs.size()+1):
			if i<xs.size() and int(xs[i])==last+1:last=int(xs[i]);continue
			segments.append(_r455_chart_point(Vector2i(first,y))-Vector2(.5/168.,0.))
			segments.append(_r455_chart_point(Vector2i(last,y))+Vector2(.5/168.,0.))
			if i<xs.size():first=int(xs[i]);last=first
	return {"routes":routes,"ridge_segments":segments,"ridge_cells":ridges.size(),"route_points":total_points}

# Existing private Web title routes only. This does not admit a mode;
# all real router/title/start decisions remain in the existing code.
func _home_resource_chart_scope()->bool:
	if not OS.has_feature("web"):return false
	var args:PackedStringArray=OS.get_cmdline_user_args()
	var router:Node=_router()
	if not is_instance_valid(router):return false
	return args==PackedStringArray(["--vc-four-startup-memory-probe"]) or (args==PackedStringArray(["--vc-four-startup-memory-probe","--r402-private-six-r102-web"]) and router.has_method("r402_private_six_requested") and bool(router.call("r402_private_six_requested")))

# Authenticated R102 map's native local stock plan and actual seat
# reflection. Do not synthesize neutral/satellite nodes or invoke setup.
func _six_home_resource_data(raw:Dictionary)->Array:
	if not _home_resource_chart_scope() or r313_map_source_path!="res://candidate-layout-balanced-r102.json" or not r313_map_digest_verified or not r306_map_source_authenticated or not raw.get("local_stocks") is Array or raw.local_stocks.size()!=10:return []
	var kinds:Array[int]=[0,0,0]
	for item:Variant in raw.local_stocks:
		if not item is Dictionary or not _r313_cell(item.get("cell")) or not _r313_integral(item.get("kind"),0,2):return []
		var kind:int=int(item.kind)
		if not _r313_integral(item.get("amount"),[330,140,120][kind],[330,140,120][kind]):return []
		kinds[kind]+=1
	if kinds!=[2,6,2]:return []
	var map:=ParallelStockGeometry.new()
	var seen:Dictionary={}
	var stocks:Array=[]
	for seat:Dictionary in raw.seats:
		var id:=int(seat.seat)
		var keep:=Vector2i(int(seat.keep[0]),int(seat.keep[1]))
		for local:Dictionary in raw.local_stocks:
			var cell:Vector2i=keep+map.seat_local(Vector2i(int(local.cell[0]),int(local.cell[1])),id)
			if _r455_chart_distance(cell)>=168 or seen.has(cell):return []
			seen[cell]=true
			stocks.append({"seat":id,"kind":int(local.kind),"cell":[cell.x,cell.y],"at":_r455_chart_point(cell)})
	return stocks if stocks.size()==60 else []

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
	return {"positions":positions,"flags":flags,"r455_chart":_r455_chart_data(raw),"home_stocks":_six_home_resource_data(raw)}

# Separate authenticated large-map static schematic. No live state, no
# substitute of old 337 map or synthetic authored positions.
func _large_map_data()->Dictionary:
	large_map_authenticated=false
	var key:int=LARGE_MODE if rows.has(LARGE_MODE) else LARGE_SAVE_MODE
	if not rows.has(key):return {}
	var path:="res://candidate-layout-large-six-research.json"
	if FileAccess.get_sha256(path)!="7d1de790fb07c89bed840a3971fa4bbd5a51e44fa22f30a1f7925c00df50de57":return {}
	var raw:Variant=JSON.parse_string(FileAccess.get_file_as_string(path))
	if not raw is Dictionary or raw.get("schema")!=rows[key].geometry or raw.get("model_identity")!=rows[key].identity or raw.get("map_size")!=389 or raw.get("radius")!=194 or not raw.get("seats") is Array or raw.seats.size()!=6 or not raw.get("flags") is Array or raw.flags.size()!=7:return {}
	var positions:Array=[];var flags:Array=[];var seats:Dictionary={};var keep_cells:Dictionary={};var flag_cells:Dictionary={};var team_count:=[0,0]
	for r:Variant in raw.seats:
		if not r is Dictionary or not _r313_integral(r.get("seat"),0,5) or not _r313_integral(r.get("team"),0,1) or not _large_cell(r.get("keep")):return {}
		var id:int=int(r.seat);var team:int=int(r.team)
		var c:=Vector2i(int(r.keep[0]),int(r.keep[1]))
		if seats.has(id) or keep_cells.has(c):return {}
		seats[id]=true;keep_cells[c]=true;team_count[team]+=1
		positions.append({"at":Vector2(float(c.x)+float(c.y)*.5,float(c.y)*.8660254)/194.,"team":team})
	if team_count!=[3,3]:return {}
	for q:Variant in raw.flags:
		if not _large_cell(q):return {}
		var c:=Vector2i(int(q[0]),int(q[1]))
		if flag_cells.has(c):return {}
		flag_cells[c]=true
		flags.append(Vector2(float(c.x)+float(c.y)*.5,float(c.y)*.8660254)/194.)
	large_map_authenticated=true
	return {"positions":positions,"flags":flags}

func _large_cell(raw:Variant)->bool:
	return raw is Array and raw.size()==2 and _r313_integral(raw[0],-194,194) and _r313_integral(raw[1],-194,194) and absi(int(raw[0])+int(raw[1]))<=194

func _r306_label(t,host:Control,text:String,color:Color)->Label:
	var l:=Label.new();t.locale.label(l);l.text=text;l.horizontal_alignment=HORIZONTAL_ALIGNMENT_LEFT;l.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
	l.clip_text=true;l.mouse_filter=Control.MOUSE_FILTER_IGNORE;l.add_theme_color_override("font_color",color);host.add_child(l)
	return l

# This label reports the existing capability, never implies a slot exists.
func _r345_save_indicator(count:int)->String:
	var t=_title()
	if count in [LARGE_SAVE_MODE,PRACTICE_MODE] and rows.has(count):return "核驗續玩"
	if count in [2,6] and not OS.has_feature("web") and OS.get_cmdline_user_args().is_empty():return "核驗續玩"
	if count!=4:return "不儲存"
	if is_instance_valid(t) and t.r148_feature():return "核驗續玩"
	return "手動存檔"

func _r345_idle_status(count:int)->String:
	var t=_title()
	if count==PRACTICE_MODE:return "練習：較慢擴張 · 獨立核驗存檔"
	if count==LARGE_SAVE_MODE and rows.has(count):return "暫停時手動存檔 · 核驗後續玩"
	if count in [2,6] and not OS.has_feature("web") and OS.get_cmdline_user_args().is_empty():return "暫停時手動存檔 · 核驗後續玩"
	if count!=4:return "本局不設存檔 · 返回主選單即結束"
	if is_instance_valid(t) and t.r148_feature():return "暫停時手動存檔 · 核驗後續玩"
	return "暫停時手動存檔 · 暫未開放續玩"

func _r345_is_idle(text:String)->bool:
	return text in ["練習：較慢擴張 · 獨立核驗存檔","新戰局 · 不沿用舊存檔","本局不設存檔 · 返回主選單即結束","暫停時手動存檔 · 核驗後續玩","暫停時手動存檔 · 暫未開放續玩"]

# V15 2/4 uses pure authored shape functions, not a live preview or an
# independently copied coordinate table. Same exact square route identity,
# authored ring/radius, seat rotation, contiguous teams and neutral formula
# as the actual V15 setup. No setup(), terrain allocation, model or AI.
func _square_atlas_data(count:int)->Dictionary:
	if count not in [2,4] or not rows.has(count):return {}
	if rows[count].geometry!=OpenlandsGeometry.OPENLANDS_IDS[count] or rows[count].identity!=EXPECTED[count].identity or rows[count].width!=EXPECTED[count].width:return {}
	var spec:Array=OpenlandsGeometry.OPENLANDS_SPEC[count]
	if spec[0] or spec[1]*2+1!=rows[count].width:return {}
	var map:=OpenlandsGeometry.new()
	map.player_count=count;map.hex=false
	var teams: Array[int]=map.contiguous_assignment()
	var keeps:Array[Vector2i]=[]
	var positions:Array=[];var flags:Array=[]
	var radius:float=float(spec[1])
	for seat:int in count:
		var cell:Vector2i=map.rotate(Vector2i(spec[2],0),map.seat_turns(seat))
		keeps.append(cell)
		positions.append({"at":Vector2(cell)/radius,"team":teams[seat]})
	flags.append(Vector2.ZERO)
	if count==2:
		for y:int in [spec[3]+7,-spec[3]-7]:flags.append(Vector2(0,y)/radius)
	else:
		for seat:int in count:flags.append(Vector2(keeps[seat]+keeps[(seat+1)%count])*.5/radius)
	var stocks:Array=[]
	if _home_resource_chart_scope():
		# Same fields that determine V15's actual seat-local reflection.
		# The first six stock offsets and kinds come from the original
		# constants; later four use the exact V15 rear timber belts.
		map.mirror_layout_id=rows[count].geometry;map.profile_id="stronghold"
		map.resource_profile="belt";map.resource_pattern=0;map.landscape_profile="plain"
		var local:Array=HomeStockSource.VALLEY_STOCKS_2 if count==2 else HomeStockSource.VALLEY_STOCKS_4
		var rear:Array=OpenlandsGeometry.REAR_WOOD_BELTS[count]
		if local.size()==10 and rear.size()==4 and HomeStockSource.PILES.size()==6:
			var seen:Dictionary={}
			var valid:bool=true
			for seat:int in count:
				for i:int in 10:
					var offset:Vector2i=local[i] if i<6 else rear[i-6]
					var kind:int=int(HomeStockSource.PILES[i][1]) if i<6 else 1
					var cell:Vector2i=keeps[seat]+map.seat_local(offset,seat)
					if maxi(absi(cell.x),absi(cell.y))>=int(radius) or seen.has(cell) or kind not in [0,1,2]:valid=false;break
					seen[cell]=true
					stocks.append({"seat":seat,"kind":kind,"cell":[cell.x,cell.y],"at":Vector2(cell)/radius})
				if not valid:break
			if not valid or stocks.size()!=count*10:stocks.clear()
	return {"positions":positions,"flags":flags,"home_stocks":stocks}

var selected_chart:ModeAtlas
var selected_caption:Label
var selected_stock_legend:StockLegend
var selected_stock_backing:Panel
func hide_selected_chart():
	if is_instance_valid(selected_chart):selected_chart.hide();selected_chart.show_home_stocks=false
	if is_instance_valid(selected_caption):selected_caption.hide()
	if is_instance_valid(selected_stock_legend):selected_stock_legend.hide();selected_stock_legend.drawn_markers.clear();selected_stock_legend.last_draw_size=Vector2.ZERO
	if is_instance_valid(selected_stock_backing):selected_stock_backing.hide()

func _refresh_selected_chart():
	if not is_instance_valid(selected_chart) or not r306_atlas.has(chosen):return
	var source:ModeAtlas=r306_atlas[chosen]
	selected_chart.seat_count=source.seat_count
	selected_chart.hex_shape=source.hex_shape
	selected_chart.authored_positions=source.authored_positions.duplicate(true)
	selected_chart.authored_flags=source.authored_flags.duplicate()
	selected_chart.authored_home_stocks=source.authored_home_stocks.duplicate(true)
	if selected_chart.authored_home_stocks.size()!=selected_chart.seat_count*10:
		selected_chart.show_home_stocks=false
		if is_instance_valid(selected_stock_legend):selected_stock_legend.hide()
		if is_instance_valid(selected_stock_backing):selected_stock_backing.hide()
	selected_chart.r455_routes=source.r455_routes
	selected_chart.r455_ridge_segments=source.r455_ridge_segments
	selected_chart.r455_ridge_count=source.r455_ridge_count
	selected_chart.r455_route_point_count=source.r455_route_point_count
	selected_chart.queue_redraw()
	selected_caption.text="%d 格 · 地形路線示意"%rows[chosen].width if selected_chart.r455_routes.size()==18 and selected_chart.r455_ridge_count==2164 else "%d 格 · 主城與據點示意"%rows[chosen].width
	if source.authored_positions.size()!=source.seat_count:hide_selected_chart()

# Only a roomy native command-rail region; no squeeze of existing touch
# targets or opening a second page. In portrait/fallback the actual small
# schematics remain on the original route buttons.
func place_selected_chart(t,room:Rect2,safe:Rect2)->bool:
	hide_selected_chart()
	if not is_instance_valid(selected_chart) or not r306_atlas.has(chosen) or room.size.x<220. or room.size.y<215.:return false
	_refresh_selected_chart()
	if selected_chart.authored_positions.size()!=selected_chart.seat_count:return false
	var caption_h:float=32.
	var legend_h:=0.
	var side:float=minf(minf(room.size.x,room.size.y-caption_h),290.)
	t._font(selected_caption,17.)
	# Preserve the original map/terrain caption and previous title
	# validation. Resource legend consumes only the same chart room.
	if is_instance_valid(selected_stock_legend) and selected_chart.authored_home_stocks.size()==selected_chart.seat_count*10:
		selected_stock_legend.locale_font=selected_caption.get_theme_font("font")
		selected_stock_legend.font_px=selected_caption.get_theme_font_size("font_size")
		var wanted_h:float=selected_stock_legend.wanted_height()
		var smaller:float=minf(minf(room.size.x,room.size.y-caption_h-wanted_h),290.)
		if smaller>=240. and selected_stock_legend.wanted_width()<=smaller and _r316_line_width(selected_caption)<=smaller:
			legend_h=wanted_h;side=smaller;selected_chart.show_home_stocks=true
	var x:float=room.get_center().x-side*.5
	var y:float=room.end.y-side-caption_h-legend_h
	if _r316_line_width(selected_caption)>side:return false
	t._place(selected_caption,x,y+side,side,caption_h)
	t._place(selected_chart,x,y,side,side)
	if legend_h>0.:
		t._place(selected_stock_backing,x,y+side,side,caption_h+legend_h)
		t._place(selected_stock_legend,x,y+side+caption_h,side,legend_h)
	var chart_rects:Array[Rect2]=[selected_chart.get_global_rect(),selected_caption.get_global_rect()]
	if legend_h>0.:chart_rects.append(selected_stock_legend.get_global_rect())
	for r:Rect2 in chart_rects:
		if not safe.encloses(r) or not room.encloses(r):return false
	for b:Control in [t.title_new,t.records_button,t.lab_status,t.art_mark,t.build_mark]:
		if b.visible and chart_rects.any(func(r):return b.get_global_rect().intersects(r)):return false
	for card:Control in r306_cards.values():
		if card.visible and chart_rects.any(func(r):return card.get_global_rect().intersects(r)):return false
	selected_chart.show();selected_caption.show();selected_chart.queue_redraw()
	if legend_h>0.:
		selected_stock_backing.show();selected_stock_legend.show();selected_stock_legend.queue_redraw()
	return true

func _r306_mount_cards(t):
	var map_data:=_r306_map_data()
	var large_data:=_large_map_data()
	selected_chart=ModeAtlas.new();selected_chart.name="R414SelectedStrategicAtlas";selected_chart.chart_detail=true;selected_chart.mouse_filter=Control.MOUSE_FILTER_IGNORE;t.add_child(selected_chart)
	selected_stock_backing=Panel.new();selected_stock_backing.name="StaticHomeStockBacking";selected_stock_backing.mouse_filter=Control.MOUSE_FILTER_IGNORE;t.add_child(selected_stock_backing)
	selected_stock_backing.add_theme_stylebox_override("panel",t._button_style(Color("#101b17f5"),Color("#a18a55")))
	selected_caption=_r306_label(t,t,"",Color("#f1d8a4"));selected_caption.name="R414SelectedStrategicCaption";selected_caption.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	selected_stock_legend=StockLegend.new();selected_stock_legend.name="StaticHomeStockLegend";selected_stock_legend.mouse_filter=Control.MOUSE_FILTER_IGNORE;t.add_child(selected_stock_legend)
	selected_stock_legend.tooltip_text="原生開局主城資源；不含中立及外圍資源全圖。"
	hide_selected_chart()
	for count:int in mode_keys():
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
		var atlas:=ModeAtlas.new();atlas.name="R306StaticModeAtlas";atlas.mouse_filter=Control.MOUSE_FILTER_IGNORE;atlas.seat_count=6 if count in [LARGE_MODE,LARGE_SAVE_MODE,PRACTICE_MODE] else count;atlas.hex_shape=count in [6,LARGE_MODE,LARGE_SAVE_MODE,PRACTICE_MODE]
		if count in [2,4]:
			var square:=_square_atlas_data(count)
			if not square.is_empty():atlas.authored_positions=square.positions;atlas.authored_flags=square.flags;atlas.authored_home_stocks=square.get("home_stocks",[])
		if count in [6,PRACTICE_MODE] and r306_map_source_authenticated:atlas.authored_positions=map_data.positions;atlas.authored_flags=map_data.flags
		if count==6:atlas.authored_home_stocks=map_data.get("home_stocks",[])
		if count==6 and not map_data.get("r455_chart",{}).is_empty():
			var chart:Dictionary=map_data.r455_chart
			atlas.r455_routes=chart.routes;atlas.r455_ridge_segments=chart.ridge_segments;atlas.r455_ridge_count=chart.ridge_cells;atlas.r455_route_point_count=chart.route_points
		if count in [LARGE_MODE,LARGE_SAVE_MODE] and large_map_authenticated:atlas.authored_positions=large_data.positions;atlas.authored_flags=large_data.flags
		card.add_child(atlas);r306_atlas[count]=atlas
		var name:String="較慢擴張・獨立存檔" if count==PRACTICE_MODE else ("私人原生 · 大型 3 對 3" if count in [LARGE_MODE,LARGE_SAVE_MODE] else ("雙人木材前線" if count==2 else ("四人木材前線" if count==4 else ("均衡鐵礦前線" if rows.has(6) and rows[6].geometry=="v218_parallel_fronts_equal_service_geometry_v1" else "六人平行前線"))))
		var spec:String=("%d 格 · %d 名電腦"%[rows[count].width,rows[count].count-1]) if rows.has(count) else "未開放"
		var save:String=_r345_save_indicator(count)
		var state:String="未開放" if not rows.has(count) else ("已選" if count==chosen else "可開始")
		r306_card_labels[count]=[_r306_label(t,card,EXPECTED[count].label,Color("#f3dfae")),_r306_label(t,card,name,Color("#e0e6d6")),_r306_label(t,card,spec,Color("#bdc6af")),_r306_label(t,card,save+" · "+state if rows.has(count) else state,Color("#d3b77a")),_r306_label(t,card,"主城與據點示意" if atlas.authored_positions.size()==atlas.seat_count else "隊伍編制示意",Color("#b3c0ab"))]

func _r306_refresh_cards():
	_refresh_selected_chart()
	for count:int in r306_card_labels:
		var labels:Array=r306_card_labels[count]
		labels[3].text=(_r345_save_indicator(count)+" · "+("已選" if count==chosen else "可開始")) if rows.has(count) else "未開放"
		labels[0].add_theme_color_override("font_color",Color("#ffe2a0") if count==chosen else Color("#ddd4b4"))

func r306_layout_spec(width:float,height:float,minimum:float,gap:float,force_single:=false)->Dictionary:
	var cards:int=mode_keys().size()
	var columns:int=cards if not force_single and width>=float(cards)*maxf(minimum,172.)+gap*float(cards-1) else 1
	if cards==4 and columns==1 and width>=2.*maxf(minimum,172.)+gap:columns=2
	var cell_w:float=(width-gap*float(columns-1))/columns
	var normal_h:float=maxf(minimum,(222. if columns>2 else 136.)*r306_text_scale)
	var rows_n:int=ceili(float(cards)/float(columns))
	var per_row:float=(height-gap*float(rows_n-1))/float(rows_n)
	var compact:bool=per_row<maxf(minimum,(172. if columns>2 else 116.)*r306_text_scale)
	var card_h:float=minf(per_row,maxf(minimum,70.*r306_text_scale)) if compact else minf(normal_h,per_row)
	var total:float=card_h*rows_n+gap*float(rows_n-1)
	return {"columns":columns,"card_height":card_h,"total":total,"compact":compact,"fits":cell_w>=maxf(minimum,172. if columns>1 else 182.) and card_h>=minimum and total<=height}

func _r316_line_width(label:Label)->float:
	var font:Font=label.get_theme_font("font")
	var px:int=label.get_theme_font_size("font_size")
	return ceilf(font.get_string_size(label.text,HORIZONTAL_ALIGNMENT_LEFT,-1.,px).x)+1.

func _r316_line(t,label:Label,preferred:float,width:float)->float:
	t._font(label,preferred*r306_text_scale)
	while _r316_line_width(label)>width and label.get_theme_font_size("font_size")>12:
		t._font(label,float(label.get_theme_font_size("font_size")-1))
	return ceilf(maxf(label.get_combined_minimum_size().y,label.get_theme_font("font").get_height(label.get_theme_font_size("font_size"))))+2.

var r323_atlas_geometry:Dictionary={}

# ModeAtlas._draw requires (size-Vector2(10,8)) >= Vector2(25,20).
# The 30-pixel floor leaves a real drawable margin, not a hidden slot.
const R323_ATLAS_MIN_WIDTH:=37.
const R323_ATLAS_MIN_HEIGHT:=30.

func _r323_atlas_source_kind(count:int)->String:
	if count in [2,4] and r306_atlas.has(count) and r306_atlas[count].authored_positions.size()==count:return "source_derived_keep_and_objective_positions"
	return "authenticated_static_keep_and_objective_positions" if (count in [6,PRACTICE_MODE] and r306_map_source_authenticated) or (count in [LARGE_MODE,LARGE_SAVE_MODE] and large_map_authenticated) else "team_formation_only"

func _r323_set_caption(label:Label,count:int):
	label.text="主城與據點示意" if _r323_atlas_source_kind(count)!="team_formation_only" else "隊伍編制示意"

func _r323_clear_native_button_ink(b:Button):
	for key:String in ["font_color","font_hover_color","font_pressed_color","font_hover_pressed_color","font_focus_color","font_disabled_color","font_outline_color"]:b.add_theme_color_override(key,Color.TRANSPARENT)
	b.add_theme_constant_override("outline_size",0)

# Native command rail: three clear touch rows, not three opaque web cards.
# Map/formation provenance and the same Button objects remain the source.
var r318_rail_active:=false
func _r318_rail_box(fill:Color,edge:Color,selected:bool=false)->StyleBoxFlat:
	var style:=StyleBoxFlat.new()
	style.bg_color=fill;style.border_color=edge
	style.border_width_bottom=1
	style.border_width_left=3 if selected else 0
	style.content_margin_left=0.;style.content_margin_right=0.
	style.content_margin_top=0.;style.content_margin_bottom=0.
	return style

func _r318_restore_card_style(t):
	if not r318_rail_active:return
	r318_rail_active=false
	for count:int in r306_cards:
		var c:Control=r306_cards[count]
		for l:Label in r306_card_labels[count]:l.horizontal_alignment=HORIZONTAL_ALIGNMENT_LEFT
		if c is Button:
			c.add_theme_stylebox_override("normal",t._button_style(Color("#15261ee8"),Color("#877247")))
			c.add_theme_stylebox_override("hover",t._button_style(Color("#2b4634f0"),Color("#f1d49b")))
			c.add_theme_stylebox_override("pressed",t._button_style(Color("#334934f7"),Color("#e8c982")))
			c.remove_theme_stylebox_override("hover_pressed")
		else:c.add_theme_stylebox_override("panel",t._button_style(Color("#1a241fbb"),Color("#59634c")))

func r318_place_rail(t,area:Rect2,row_h:float,gap:float,minimum:float,safe:Rect2)->bool:
	r318_rail_active=true;layout_visible=true;geometry_hold=false;r306_columns=1;r306_compact=false
	r323_atlas_geometry.clear()
	var rects:Array[Rect2]=[]
	for index:int in range(mode_keys().size()):
		var count:int=mode_keys()[index]
		var card:Control=r306_cards[count]
		var x:float=area.position.x;var y:float=area.position.y+index*(row_h+gap)
		card.show()
		if card is Button:
			var b:Button=card
			_r323_clear_native_button_ink(b)
			b.add_theme_stylebox_override("normal",_r318_rail_box(Color("#12251c60"),Color("#c8af704a")))
			b.add_theme_stylebox_override("hover",_r318_rail_box(Color("#2b4536a0"),Color("#e5d0a0")))
			b.add_theme_stylebox_override("pressed",_r318_rail_box(Color("#304a34b0"),Color("#e8c982"),true))
			b.add_theme_stylebox_override("hover_pressed",_r318_rail_box(Color("#3a533abf"),Color("#e8c982"),true))
		else:card.add_theme_stylebox_override("panel",_r318_rail_box(Color("#16211d35"),Color("#59634c70")))
		t._place(card,x,y,area.size.x,row_h)
		var rect:Rect2=card.get_global_rect()
		if not safe.encloses(rect) or minf(rect.size.x,rect.size.y)<minimum or rects.any(func(q):return q.intersects(rect)):layout_visible=false
		rects.append(rect)
		var labels:Array=r306_card_labels[count];var atlas:Control=r306_atlas[count]
		for label:Label in labels:label.hide()
		_r323_set_caption(labels[4],count)
		card.tooltip_text=labels[4].text+" · "+labels[1].text
		for i:int in [0,1,2,3]:labels[i].show()
		var pad:float=6.;var map_w:float=minf(90.,area.size.x*.21)
		var tx:float=map_w+pad*2.;var tw:float=area.size.x-tx-pad
		var col:float=tw*.48
		var right:float=tw-col-4.
		var title_h:float=_r316_line(t,labels[0],20.,col)
		var state_h:float=_r316_line(t,labels[3],12.5,right)
		var name_h:float=_r316_line(t,labels[1],14.,col)
		var spec_h:float=_r316_line(t,labels[2],12.5,right)
		var top_h:float=maxf(title_h,state_h);var detail_h:float=maxf(name_h,spec_h)
		var lines_h:float=top_h+detail_h+2.
		var top:float=(row_h-lines_h)*.5
		labels[3].horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT
		labels[2].horizontal_alignment=HORIZONTAL_ALIGNMENT_RIGHT
		t._place(labels[0],tx,top,col,top_h)
		t._place(labels[3],tx+col+4.,top,right,top_h)
		t._place(labels[1],tx,top+top_h+2.,col,detail_h)
		t._place(labels[2],tx+col+4.,top+top_h+2.,right,detail_h)
		atlas.visible=true
		t._place(atlas,pad,pad,map_w,row_h-pad*2.)
		var placed:Array[Rect2]=[]
		var label_rows:Array=[]
		for j:int in [0,1,2,3]:
			var l:Label=labels[j];var r:Rect2=Rect2(l.position,l.size)
			if not Rect2(Vector2.ZERO,card.size).grow(-2.).encloses(r) or _r316_line_width(l)>r.size.x or l.get_combined_minimum_size().y>r.size.y or placed.any(func(q):return q.intersects(r)):layout_visible=false
			placed.append(r);var gr:Rect2=l.get_global_rect()
			label_rows.append({"role":j,"rect":[gr.position.x,gr.position.y,gr.size.x,gr.size.y]})
		var ar:Rect2=Rect2(atlas.position,atlas.size)
		if ar.size.x<R323_ATLAS_MIN_WIDTH or ar.size.y<R323_ATLAS_MIN_HEIGHT or placed.any(func(q):return q.intersects(ar)):layout_visible=false
		var a:Rect2=atlas.get_global_rect()
		r323_atlas_geometry[count]={"source_kind":_r323_atlas_source_kind(count),"actual_authored_seats":atlas.authored_positions.size(),"actual_authored_objectives":atlas.authored_flags.size(),"actual_drawable":true,"actual_rect":[a.position.x,a.position.y,a.size.x,a.size.y],"actual_caption_visible":false,"actual_caption_text":labels[4].text,"actual_visible_label_rects":label_rows,"compact":false}
		atlas.queue_redraw()
	geometry_hold=not layout_visible
	_r306_refresh_cards()
	return layout_visible

# The exact fourth no-argument practice choice gets a compact native
# landscape folio. Keep actual buttons and authenticated schematic atlas;
# only secondary redundant copy is omitted from each small cell.
func r318_place_practice_grid(t,area:Rect2,row_h:float,gap:float,minimum:float,safe:Rect2)->bool:
	if OS.has_feature("web") or mode_keys()!=[2,4,6,PRACTICE_MODE]:return false
	r318_rail_active=true;layout_visible=true;geometry_hold=false;r306_columns=2;r306_compact=true
	r323_atlas_geometry.clear()
	var cell_w:float=(area.size.x-gap)*.5
	var rects:Array[Rect2]=[]
	for index:int in range(4):
		var count:int=mode_keys()[index]
		var b:Button=buttons[count]
		b.show();_r323_clear_native_button_ink(b)
		b.add_theme_stylebox_override("normal",_r318_rail_box(Color("#12251c90"),Color("#c8af7068")))
		b.add_theme_stylebox_override("hover",_r318_rail_box(Color("#2b4536c0"),Color("#e5d0a0")))
		b.add_theme_stylebox_override("pressed",_r318_rail_box(Color("#304a34d0"),Color("#e8c982"),true))
		b.add_theme_stylebox_override("hover_pressed",_r318_rail_box(Color("#3a533adf"),Color("#e8c982"),true))
		t._place(b,area.position.x+(index%2)*(cell_w+gap),area.position.y+(index/2)*(row_h+gap),cell_w,row_h)
		var rect:Rect2=b.get_global_rect()
		if not safe.encloses(rect) or minf(rect.size.x,rect.size.y)<minimum or rects.any(func(q):return q.intersects(rect)):layout_visible=false
		rects.append(rect)
		var labels:Array=r306_card_labels[count];var atlas:Control=r306_atlas[count]
		for l:Label in labels:l.hide();l.horizontal_alignment=HORIZONTAL_ALIGNMENT_LEFT
		_r323_set_caption(labels[4],count)
		b.tooltip_text=labels[1].text+" · "+labels[2].text+" · "+labels[4].text
		labels[0].show();labels[3].show();atlas.show()
		var pad:=6.;var aw:float=clampf(cell_w*.23,42.,64.)
		var tx:float=aw+2.*pad;var tw:float=cell_w-tx-pad
		var head_h:float=_r316_line(t,labels[0],18.,tw)
		var state_h:float=_r316_line(t,labels[3],13.,tw)
		var ly:float=(row_h-head_h-state_h-3.)*.5
		t._place(labels[0],tx,ly,tw,head_h);t._place(labels[3],tx,ly+head_h+3.,tw,state_h)
		t._place(atlas,pad,pad,aw,row_h-2.*pad)
		var placed:Array[Rect2]=[];var label_rows:Array=[]
		for j:int in [0,3]:
			var l:Label=labels[j];var q:=Rect2(l.position,l.size)
			if not Rect2(Vector2.ZERO,b.size).grow(-2.).encloses(q) or _r316_line_width(l)>q.size.x or l.get_combined_minimum_size().y>q.size.y or placed.any(func(pr):return pr.intersects(q)):layout_visible=false
			placed.append(q);var gr:Rect2=l.get_global_rect()
			label_rows.append({"role":j,"rect":[gr.position.x,gr.position.y,gr.size.x,gr.size.y]})
		var ar:=Rect2(atlas.position,atlas.size)
		if not Rect2(Vector2.ZERO,b.size).grow(-2.).encloses(ar) or ar.size.x<R323_ATLAS_MIN_WIDTH or ar.size.y<R323_ATLAS_MIN_HEIGHT or placed.any(func(pr):return pr.intersects(ar)):layout_visible=false
		var a:Rect2=atlas.get_global_rect()
		r323_atlas_geometry[count]={"source_kind":_r323_atlas_source_kind(count),"actual_authored_seats":atlas.authored_positions.size(),"actual_authored_objectives":atlas.authored_flags.size(),"actual_drawable":true,"actual_rect":[a.position.x,a.position.y,a.size.x,a.size.y],"actual_caption_visible":false,"actual_caption_text":labels[4].text,"actual_visible_label_rects":label_rows,"compact":true}
		atlas.queue_redraw()
	geometry_hold=not layout_visible
	_r306_refresh_cards()
	return layout_visible

func r306_place(t,area:Rect2,spec:Dictionary,gap:float,minimum:float,safe:Rect2):
	_r318_restore_card_style(t)
	layout_visible=bool(spec.fits);geometry_hold=not layout_visible;r306_columns=spec.columns;r306_compact=spec.compact
	r323_atlas_geometry.clear()
	var card_w:float=(area.size.x-gap*float(r306_columns-1))/r306_columns
	var card_h:float=spec.card_height
	var rects:Array[Rect2]=[]
	for index:int in range(mode_keys().size()):
		var count:int=mode_keys()[index]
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
		elif r306_columns>1:
			var title_h:float=_r316_line(t,labels[0],21.,inner_w)
			var name_h:float=_r316_line(t,labels[1],14.,inner_w)
			var spec_h:float=_r316_line(t,labels[2],13.,inner_w)
			var state_h:float=_r316_line(t,labels[3],13.,inner_w)
			var caption_h:float=_r316_line(t,labels[4],12.,inner_w)
			if _r316_line_width(labels[4])>inner_w:
				labels[4].text="據點示意" if _r323_atlas_source_kind(count)!="team_formation_only" else "編制示意"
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
				labels[4].text="據點示意" if _r323_atlas_source_kind(count)!="team_formation_only" else "編制示意"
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
		if not row is Dictionary or not row.get("count") is int:return {}
		var key:Variant=row.get("mode_key",row.count)
		if not key is int or not EXPECTED.has(key) or out.has(key):return {}
		if key==LARGE_MODE and (OS.has_feature("web") or not route.has_method("large_private_native_admitted") or not route.large_private_native_admitted()):return {}
		if key==LARGE_SAVE_MODE and (OS.has_feature("web") or not route.has_method("large_save_native_admitted") or not route.large_save_native_admitted()):return {}
		if key==PRACTICE_MODE and (OS.has_feature("web") or not route.has_method("practice_native_admitted") or not route.practice_native_admitted()):return {}
		if key not in [LARGE_MODE,LARGE_SAVE_MODE,PRACTICE_MODE] and (key!=row.count or row.has("mode_key")):return {}
		var expected:Dictionary=EXPECTED[key]
		# Only exact source router + sealed private Web mode can present the
		# alternate balanced identity. Never accept a user-defined alias.
		if key==6 and OS.has_feature("web"):
			if route.has_method("r402_private_six_requested") and route.r402_private_six_requested():
				pass # exact default expected R102 geometry, no save capability
			elif route.has_method("r272_private_six_requested") and route.r272_private_six_requested():
				expected=expected.duplicate(true)
				expected["geometry"]="v218_parallel_fronts_equal_service_geometry_v1"
				expected["identity"]="v218_parallel_fronts_equal_service_model_v1"
			else:return {}
		for field:String in expected:
			if row.get(field)!=expected[field]:return {}
		if not ResourceLoader.exists(row.scene) or not row.get("detail") is String:return {}
		out[key]=row.duplicate(true)
	# Never imply playable alternate routes when the exact hub is not admitted.
	return out if out.has(4) else {}

func mount(t):
	title_ref=weakref(t)
	rows=_exact_rows()
	if rows.size()<2:return
	for count:int in mode_keys():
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
	var six_name:String="練習・較慢擴張" if chosen==PRACTICE_MODE else ("廣域前線（私人）" if chosen in [LARGE_MODE,LARGE_SAVE_MODE] else ("均衡鐵礦前線（私人）" if chosen==6 and rows[chosen].geometry=="v218_parallel_fronts_equal_service_geometry_v1" else "平行前線"))
	t.mode_name.text=(six_name if chosen in [6,LARGE_MODE,LARGE_SAVE_MODE,PRACTICE_MODE] else "木材前線")+"  ·  "+label
	t.mode_meta.text=("%d 格 · %d 名電腦 · "%[rows[chosen].width,rows[chosen].count-1])+_r345_save_indicator(chosen)
	t.mode_meta.tooltip_text=rows[chosen].detail
	_r306_refresh_cards()
	# Four-player records remain independently reachable for any selected mode.
	if t.native_duel_records_enabled():
		t.records_button.text="雙人續玩紀錄";t.records_button.tooltip_text="只限雙人本機紀錄；先選取並核驗，恢復後仍會暫停"
	elif t.native_practice_records_enabled():
		t.records_button.text="練習續玩紀錄";t.records_button.tooltip_text="只限練習六人獨立紀錄；不讀取普通六人存檔"
	elif t.native_large_records_enabled():
		t.records_button.text="大型六人續玩紀錄";t.records_button.tooltip_text="只限 389 格獨立本機紀錄；核驗後暫停恢復"
	elif t.native_six_records_enabled():
		t.records_button.text="六人續玩紀錄";t.records_button.tooltip_text="只限六人本機紀錄；先選取並核驗，恢復後仍會暫停"
	else:
		t.records_button.text="四人續玩紀錄" if t.r148_feature() else "四人存檔紀錄"
		t.records_button.tooltip_text="只限四人本機紀錄；先選取並核驗，恢復後仍會暫停" if t.r148_feature() else "只限四人本機紀錄；暫未開放續玩"
	if _r345_is_idle(t.lab_status.text):t.lab_status.text=_r345_idle_status(chosen)

func can_layout(width:float,minimum:float,gap:float)->bool:
	return rows.size()>=2 and width>=float(rows.size())*maxf(minimum,80.)+float(rows.size()-1)*gap

func place(x:float,y:float,width:float,height:float,gap:float,minimum:float,show_choices:bool,font_size:float,safe:Rect2):
	r323_atlas_geometry.clear()
	var t=_title()
	if not is_instance_valid(t):return
	_r318_restore_card_style(t)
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
	for key:int in mode_keys():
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
		var direct_router=_router()
		if is_instance_valid(direct_router) and direct_router.has_method("observe_accepted_native_four_fresh"):direct_router.observe_accepted_native_four_fresh(v)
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
		for n:int in mode_keys():
			if not buttons.has(n):continue
			var b:Button=buttons[n]
			if not is_instance_valid(b) or not b.is_visible_in_tree():continue
			var r:Rect2=b.get_global_rect()
			visible.append({"count":rows[n].count,"mode_key":n,"rect":[r.position.x,r.position.y,r.size.x,r.size.y],"enabled":not b.disabled,"actual_selected":b.button_pressed,"actual_pressed_connections":b.pressed.get_connections().size()})
	return {"schema":"vc-r158-native-inline-mode-title/1","actual_router_attached":is_instance_valid(_router()),"actual_router_admitted_modes":rows.keys(),"actual_visible_modes":visible,"actual_selected_count":int(rows[chosen].count) if rows.has(chosen) else chosen,"actual_selected_mode":chosen,"actual_layout_hold":geometry_hold,"actual_default_four":chosen==4,"actual_primary_name":String(t.title_new.name) if is_instance_valid(t) else "","actual_last_request_count":int(rows[last_dispatch_count].count) if rows.has(last_dispatch_count) else last_dispatch_count,"actual_last_request_mode":last_dispatch_count,"large_static_map_authenticated":large_map_authenticated,"actual_new_match_confirmed":false,"actual_native_authority_changed":false,"public_admission_changed":false,"r306_battlefield_cards":r306_cards.size(),"r318_native_command_rail":r318_rail_active,"r306_static_six_map_authenticated":r306_map_source_authenticated,"r313_static_six_map_source_reason":r313_map_source_reason,"r313_static_six_map_source_path":r313_map_source_path,"r313_static_six_map_digest_verified":r313_map_digest_verified,"r313_static_six_map_actual_seat_count":r313_map_seat_count,"r313_static_six_map_actual_flag_count":r313_map_flag_count,"r306_columns":r306_columns,"r306_compact":r306_compact,"r323_actual_atlas_layout":r323_atlas_geometry.duplicate(true),"r306_actual_raster_verified":false,"r414_selected_chart":{"actual_visible":is_instance_valid(selected_chart) and selected_chart.is_visible_in_tree(),"actual_mode":chosen,"actual_keep_count":selected_chart.authored_positions.size() if is_instance_valid(selected_chart) else 0,"actual_flag_count":selected_chart.authored_flags.size() if is_instance_valid(selected_chart) else 0,"r455_authored_route_count":selected_chart.r455_routes.size() if is_instance_valid(selected_chart) else 0,"r455_authored_route_point_count":selected_chart.r455_route_point_count if is_instance_valid(selected_chart) else 0,"r455_authored_ridge_cell_count":selected_chart.r455_ridge_count if is_instance_valid(selected_chart) else 0,"r455_exact_ridge_row_segment_count":selected_chart.r455_ridge_segments.size()/2 if is_instance_valid(selected_chart) else 0,"r455_actual_caption":selected_caption.text if is_instance_valid(selected_caption) else "","actual_home_resource_chart_visible":is_instance_valid(selected_chart) and selected_chart.is_visible_in_tree() and selected_chart.show_home_stocks and selected_chart.authored_home_stocks.size()==selected_chart.seat_count*10 and is_instance_valid(selected_stock_legend) and selected_stock_legend.is_visible_in_tree(),"actual_home_resource_legend":"主城資源 糧 木 鐵" if is_instance_valid(selected_stock_legend) and selected_stock_legend.drawn_ready() else "","actual_native_legend_markers":selected_stock_legend.drawn_markers.duplicate(true) if is_instance_valid(selected_stock_legend) and selected_stock_legend.drawn_ready() else [],"actual_native_legend_backing_visible":is_instance_valid(selected_stock_backing) and selected_stock_backing.is_visible_in_tree(),"actual_native_legend_size":[selected_stock_legend.size.x,selected_stock_legend.size.y] if is_instance_valid(selected_stock_legend) and selected_stock_legend.drawn_ready() else [],"actual_static_home_resource_cells":selected_chart.authored_home_stocks.map(func(r):return [r.seat,r.kind,r.cell]) if is_instance_valid(selected_chart) and selected_chart.is_visible_in_tree() and selected_chart.show_home_stocks else [],"actual_rect":str(selected_chart.get_global_rect()) if is_instance_valid(selected_chart) else ""}}
