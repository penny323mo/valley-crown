extends Control
## Tactical map renders only the player's explored coverage and authorized markers.
signal destination_requested(ground:Vector2)
const IronworkHUD=preload("res://frontier_realm_ironwork_theme.gd")
const FieldFolio=preload("res://frontier_realm_field_folio.gd")
var field_folio:=false
var ironwork_style:=false
const RASTER:=56
# Source sampling through the exact existing map_pixels mapping:
# 128² vs 96², still nearest/authored classes; no interpolation across fog.
const REALM_RASTER:=128
const R221_OUTSIDE=0x10171a
const R221_UNKNOWN=0x1a2627
# All input colors come from the exact existing RealmMapPalette. Uniform
# unknown/outside remain uniform. No nearest-color/terrain inference.
const R221_PALETTE={
	0x10171a:Color("#131c24"),
	0x1a2627:Color("#293744"),
	0x313e2f:Color("#566852"),
	0x5e4f33:Color("#a08c61"),
	0x4c4531:Color("#82744e"),
	0x2b4b5b:Color("#477589"),
	0x43433d:Color("#74726a"),
	0x586e42:Color("#819d5e"),
	0xad8c55:Color("#e6c788"),
	0x887348:Color("#bbac74"),
	0x46899e:Color("#79c2dc"),
	0x898477:Color("#b7b09c")}
const R221_FOOD=Color("#b5ae69")
const R221_WOOD=Color("#91ae76")
const R221_IRON=Color("#b39b83")
const R221_TEAM_BLUE=Color("#71a8bb")
const R221_TEAM_RED=Color("#ca7266")
var r221_explored_fraction:float=-1.
var r221_palette_admitted:bool=false
var r221_known_pixels:int=0
var r221_inside_pixels:int=0
const MARGIN:=Vector2(9,24)
var bounds:=Rect2(-1,-1,2,2)
var texture_map:ImageTexture
var caption_font:Font
var marks:Array=[]
var focus:=Vector2.ZERO
var visible_box:=PackedVector2Array()
var realm_style:=false
var realm_hex:=false
var expanded_style:=false
var show_watchtower_legend:=false
var legend_only:=false

func _ready():
	mouse_filter=Control.MOUSE_FILTER_STOP
	custom_minimum_size=Vector2(190,144)

func set_realm_style(enabled:bool,hex_shape:bool):
	realm_style=enabled;realm_hex=hex_shape
	if realm_style:texture_filter=CanvasItem.TEXTURE_FILTER_NEAREST
	queue_redraw()

func set_field_folio(enabled:bool):
	field_folio=enabled;queue_redraw()

func set_ironwork(enabled:bool):
	ironwork_style=enabled;queue_redraw()

func raster_size()->int:
	return REALM_RASTER if realm_style else RASTER

func set_frame(world_bounds:Rect2):
	bounds=world_bounds
	queue_redraw()

func _r221_palette_image(image:Image)->Image:
	r221_palette_admitted=false;r221_explored_fraction=-1.;r221_known_pixels=0;r221_inside_pixels=0
	if not realm_style or image==null or image.get_format()!=Image.FORMAT_RGB8 or image.get_size()!=Vector2i(REALM_RASTER,REALM_RASTER):return image
	var data:PackedByteArray=image.get_data()
	if data.size()!=image.get_width()*image.get_height()*3:return image
	var converted:PackedByteArray=data.duplicate()
	var known:int=0
	var inside:int=0
	for i:int in range(0,data.size(),3):
		var key:int=(int(data[i])<<16)|(int(data[i+1])<<8)|int(data[i+2])
		# Reject the complete presentation conversion if the incoming producer
		# isn't the exact known class palette. Never infer a hidden class.
		if not R221_PALETTE.has(key):return image
		var color:Color=R221_PALETTE[key]
		converted[i]=color.r8;converted[i+1]=color.g8;converted[i+2]=color.b8
		if key!=R221_OUTSIDE:
			inside+=1
			if key!=R221_UNKNOWN:known+=1
	if inside<=0:return image
	r221_palette_admitted=true;r221_known_pixels=known;r221_inside_pixels=inside
	r221_explored_fraction=float(known)/float(inside)
	return Image.create_from_data(image.get_width(),image.get_height(),false,Image.FORMAT_RGB8,converted)

func set_bitmap(image:Image):
	var actual:Image=_r221_palette_image(image)
	if texture_map==null:texture_map=ImageTexture.create_from_image(actual)
	elif texture_map.get_size()==Vector2(actual.get_size()):texture_map.update(actual)
	else:texture_map=ImageTexture.create_from_image(actual)
	# Existing expanded atlas shares this exact live texture. No separate
	# visibility sampler or independent map state.
	queue_redraw()

func update_marks(next_marks:Array,center_world:Vector2,coverage:PackedVector2Array):
	if next_marks==marks and focus.is_equal_approx(center_world) and visible_box==coverage:return
	marks=next_marks
	focus=center_world
	visible_box=coverage
	queue_redraw()

func area()->Rect2:
	var r:=Rect2(MARGIN,size-MARGIN-Vector2(9,9))
	if not expanded_style:return r
	# Preserve the public world aspect ratio in the expanded view, without
	# changing the collapsed transform or the authoritative raster.
	var factor:=minf(r.size.x/bounds.size.x,r.size.y/bounds.size.y)
	var fitted:=bounds.size*factor
	return Rect2(r.get_center()-fitted*0.5,fitted)

func screen_at(ground:Vector2)->Vector2:
	var r:=area()
	return r.position+(ground-bounds.position)/bounds.size*r.size

func _draw():
	if legend_only:_draw_legend();return
	if realm_style:_draw_realm();return
	var panel:=Rect2(Vector2.ZERO,size)
	draw_style_box(back(),panel)
	draw_string(caption_font if caption_font!=null else ThemeDB.fallback_font,Vector2(10,18),"戰術圖",HORIZONTAL_ALIGNMENT_LEFT,-1,16,Color("#ded1ae"))
	var r:=area()
	if texture_map!=null:draw_texture_rect(texture_map,r,false)
	draw_rect(r,Color("#73785a"),false,1.0)
	for mark in marks:
		var p:=screen_at(mark.where)
		if not r.has_point(p):continue
		if mark.kind=="keep":
			draw_rect(Rect2(p-Vector2.ONE*3.1,Vector2.ONE*6.2),mark.tint)
		elif mark.kind=="flag":
			draw_colored_polygon(PackedVector2Array([p+Vector2(0,-3.5),p+Vector2(3.5,0),p+Vector2(0,3.5),p+Vector2(-3.5,0)]),mark.tint)
		elif mark.kind=="stock":
			draw_rect(Rect2(p-Vector2.ONE*1.3,Vector2.ONE*2.6),mark.tint)
		else:draw_circle(p,1.7,mark.tint,true,-1.0,true)
	# Clip the actual ground-projected quadrilateral; avoid a false axis-aligned view.
	if visible_box.size()==4:
		var frame:=PackedVector2Array()
		for corner in visible_box:frame.append(screen_at(corner))
		var boundary:=PackedVector2Array([r.position,Vector2(r.end.x,r.position.y),r.end,Vector2(r.position.x,r.end.y)])
		for polygon in Geometry2D.intersect_polygons(frame,boundary):
			if polygon.size()<3:continue
			polygon.append(polygon[0])
			draw_polyline(polygon,Color("#e6d7a8"),1.0,true)
	# Only distinguish the existing authorized home marker; never add new info.
	for mark in marks:
		if mark.kind!="keep" or not mark.get("home",false):continue
		var p:=screen_at(mark.where)
		if not r.grow(-7.0).has_point(p):continue
		for x in [-1,1]:
			for y in [-1,1]:
				var corner:=p+Vector2(x,y)*5.5
				var bracket:=PackedVector2Array([corner-Vector2(3.5*x,0),corner,corner-Vector2(0,3.5*y)])
				draw_polyline(bracket,Color("#171b19"),3.0,true)
				draw_polyline(bracket,Color("#fff0be"),1.5,true)


# Public map domain only; no roads, ponds or enemy information in outline.
func realm_boundary(r:Rect2)->PackedVector2Array:
	var a:=r.position;var z:=r.end
	if not realm_hex:return PackedVector2Array([a,Vector2(z.x,a.y),z,Vector2(a.x,z.y),a])
	return PackedVector2Array([Vector2(z.x,r.get_center().y),Vector2(a.x+r.size.x*.75,z.y),Vector2(a.x+r.size.x*.25,z.y),Vector2(a.x,r.get_center().y),Vector2(a.x+r.size.x*.25,a.y),Vector2(a.x+r.size.x*.75,a.y),Vector2(z.x,r.get_center().y)])

func _realm_facility(mark:Dictionary,p:Vector2):
	var tint:Color=mark.tint
	if not mark.get("done",false):
		draw_rect(Rect2(p-Vector2.ONE*2.2,Vector2.ONE*4.4),Color("#d1c599"),false,1.)
		return
	match mark.role:
		"market":
			draw_colored_polygon(PackedVector2Array([p+Vector2(0,-3.6),p+Vector2(3.6,0),p+Vector2(0,3.6),p+Vector2(-3.6,0)]),Color("#e9c66e"))
			draw_circle(p,1.1,Color("#4e3921"))
		"siege_workshop":
			draw_colored_polygon(PackedVector2Array([p+Vector2(0,-3.7),p+Vector2(3.8,3),p+Vector2(-3.8,3)]),Color("#d28b59"))
			draw_line(p+Vector2(-1.7,1.3),p+Vector2(1.7,1.3),Color("#38291e"),1.)
		"farm":
			draw_rect(Rect2(p-Vector2(3.2,2.0),Vector2(6.4,4.0)),Color("#c8bd72"))
			draw_line(p+Vector2(-1.3,-1.5),p+Vector2(-1.3,1.5),Color("#736642"),1.)
			draw_line(p+Vector2(1.3,-1.5),p+Vector2(1.3,1.5),Color("#736642"),1.)
		"watchtower":
			draw_colored_polygon(PackedVector2Array([p+Vector2(-3,-3),p+Vector2(3,-3),p+Vector2(2,0),p+Vector2(2,3),p+Vector2(-2,3),p+Vector2(-2,0)]),tint.lightened(.30))
			draw_line(p+Vector2(-3,-4),p+Vector2(3,-4),Color("#eacb87"),1.)
		"housing":
			draw_colored_polygon(PackedVector2Array([p+Vector2(-2.9,2.9),p+Vector2(-2.9,-.5),p+Vector2(0,-3.4),p+Vector2(2.9,-.5),p+Vector2(2.9,2.9)]),tint.lightened(.23))
		_:
			draw_rect(Rect2(p-Vector2.ONE*2.6,Vector2.ONE*5.2),tint.lightened(.12))
			draw_rect(Rect2(p-Vector2.ONE*.95,Vector2.ONE*1.9),Color("#28363a"))

# Optional native read-only fixture witness; no new bridge or model data.
func r221_receipt()->Dictionary:
	var actual_counts:Dictionary={}
	for mark:Dictionary in marks:
		var role:String=String(mark.get("kind",""))
		actual_counts[role]=int(actual_counts.get(role,0))+1
	return {"schema":"vc-r221-native-tactical-atlas-readability/1","actual_palette_source_admitted":r221_palette_admitted,"actual_source_raster_size":texture_map.get_size() if texture_map!=null else Vector2.ZERO,"actual_explored_sample_pixels":r221_known_pixels,"actual_inside_sample_pixels":r221_inside_pixels,"actual_source_mark_counts":actual_counts,"actual_real_camera_only_destination_signal":true,"actual_raster_verified":false}

func _r221_resource(tint:Color,p:Vector2,sz:float):
	var outline:=Color("#101920")
	if tint.is_equal_approx(R221_FOOD):
		var points:=PackedVector2Array([p+Vector2(0,-sz),p+Vector2(sz,0),p+Vector2(0,sz),p+Vector2(-sz,0)])
		draw_colored_polygon(points,Color("#ead489"))
		points.append(points[0]);draw_polyline(points,outline,1.1,true)
	elif tint.is_equal_approx(R221_WOOD):
		var points:=PackedVector2Array([p+Vector2(0,-sz),p+Vector2(sz,sz*.82),p+Vector2(-sz,sz*.82)])
		draw_colored_polygon(points,Color("#98d17e"))
		points.append(points[0]);draw_polyline(points,outline,1.1,true)
	elif tint.is_equal_approx(R221_IRON):
		var box:=Rect2(p-Vector2.ONE*sz*.83,Vector2.ONE*sz*1.66)
		draw_rect(box,Color("#c9d8de"));draw_rect(box,outline,false,1.1)
	else:
		# Unknown mark role is drawn as existing generic source tint; no
		# invented resource type or inferred stock ownership.
		draw_circle(p,sz,tint,true,-1.,true)
func _r221_team_color(tint:Color)->Color:
	if tint.is_equal_approx(R221_TEAM_BLUE):return Color("#a0dceb")
	if tint.is_equal_approx(R221_TEAM_RED):return Color("#f18d81")
	return tint
func _r221_team_names()->Dictionary:
	for mark:Dictionary in marks:
		if mark.kind=="keep" and mark.get("home",false):
			if mark.tint.is_equal_approx(R221_TEAM_BLUE):return {"blue":"我方","red":"敵方"}
			if mark.tint.is_equal_approx(R221_TEAM_RED):return {"blue":"敵方","red":"我方"}
	# No own home marker means no guess about ownership.
	return {"blue":"藍方","red":"紅方"}
func _r221_units(r:Rect2,f:Font):
	var groups:Dictionary={}
	for mark:Dictionary in marks:
		if mark.kind!="unit":continue
		var p:Vector2=screen_at(mark.where)
		var sz:float=4.2 if expanded_style else 3.2
		if not r.grow(-3.8).has_point(p):continue
		var selected:bool=mark.get("selected",false)
		var tint:Color=_r221_team_color(mark.tint)
		if expanded_style:
			# Expanded atlas retains every original actual authorized position.
			draw_circle(p,sz+1.2,Color("#101920"),true,-1.,true)
			draw_circle(p,sz,tint,true,-1.,true)
			if selected:draw_arc(p,sz+2.3,0.,TAU,24,Color("#f7e39a"),1.6,true)
			continue
		# Collapsed map aggregate only directly supplied same-team marks in
		# the same 9 logical-pixel cell. Draw exact arithmetic centroid and
		# true count, never an inferred position, unit, path or command.
		var cell:Vector2i=Vector2i(floori((p.x-r.position.x)/9.),floori((p.y-r.position.y)/9.))
		var key:String="%d:%d:%s:%s"%[cell.x,cell.y,tint.to_html(),str(selected)]
		if not groups.has(key):groups[key]={"sum":Vector2.ZERO,"count":0,"selected":selected,"tint":tint}
		var group:Dictionary=groups[key];group.sum+=p;group.count+=1
	for group:Dictionary in groups.values():
		var p:Vector2=Vector2(group.sum)/float(group.count)
		var sz:float=3.2 if int(group.count)==1 else 5.
		draw_circle(p,sz+1.,Color("#101920"),true,-1.,true)
		draw_circle(p,sz,group.tint,true,-1.,true)
		if group.selected:draw_arc(p,sz+2.,0.,TAU,20,Color("#f7e39a"),1.35,true)
		if group.count>1:
			var text:String=str(group.count)
			var font_size:int=10
			var width:float=f.get_string_size(text,HORIZONTAL_ALIGNMENT_LEFT,-1.,font_size).x
			draw_string(f,p+Vector2(-width*.5,3.3),text,HORIZONTAL_ALIGNMENT_LEFT,-1,font_size,Color("#14232a"))
func _draw_legend():
	var f:Font=caption_font if caption_font!=null else ThemeDB.fallback_font
	var tint:=R221_TEAM_BLUE
	# Same real existing building role symbols, now arranged compactly
	# as two columns to expose actual resource and fog states as well.
	var roles:Array=["housing","farm","market","siege_workshop","barracks"]
	var labels:Array=["民居","農田","市集","工場","兵營"]
	if show_watchtower_legend:roles.append("watchtower");labels.append("瞭望塔")
	for i:int in roles.size():
		var p:=Vector2(11+124*(i%2),16+26*floori(float(i)/2.))
		_realm_facility({"role":roles[i],"done":true,"tint":tint},p)
		draw_string(f,p+Vector2(13,5),labels[i],HORIZONTAL_ALIGNMENT_LEFT,-1,17,Color("#e2d6b9"))
	for i:int in range(3):
		var p:=Vector2(10+78*i,102)
		_r221_resource([R221_FOOD,R221_WOOD,R221_IRON][i],p,4.5)
		draw_string(f,p+Vector2(12,5),["糧食","木材","鐵礦"][i],HORIZONTAL_ALIGNMENT_LEFT,-1,16,Color("#e5e1ce"))
	for i:int in range(3):
		var p:=Vector2(10+78*i,134)
		var color:Color=[R221_PALETTE[0x586e42],R221_PALETTE[0x313e2f],R221_PALETTE[R221_UNKNOWN]][i]
		draw_rect(Rect2(p-Vector2.ONE*4.3,Vector2.ONE*8.6),color)
		draw_string(f,p+Vector2(10,5),["可見","已探","未知"][i],HORIZONTAL_ALIGNMENT_LEFT,-1,15,Color("#d8ded3"))
	draw_circle(Vector2(12,167),3.4,tint,true,-1.,true)
	draw_arc(Vector2(12,167),6.0,0,TAU,20,Color("#f7e39a"),1.5,true)
	draw_string(f,Vector2(25,172),"已選單位",HORIZONTAL_ALIGNMENT_LEFT,-1,17,Color("#f7e39a"))
	draw_string(f,Vector2(8,193),"點圖移鏡｜唔係移兵",HORIZONTAL_ALIGNMENT_LEFT,-1,14,Color("#b8cbb9"))

func _draw_realm():
	var r:=area()
	draw_style_box(back(),Rect2(Vector2.ZERO,size))
	var f:Font=caption_font if caption_font!=null else ThemeDB.fallback_font
	var themed:bool=bool(get_meta("r126_field_atlas",false))
	var heading:String="戰術圖"
	if r221_palette_admitted and r221_explored_fraction>=0.:
		# Exact percentage of known SAMPLE PIXELS, not hidden model cells.
		var candidate:String="戰圖 %d%%"%roundi(r221_explored_fraction*100.)
		if f.get_string_size(candidate,HORIZONTAL_ALIGNMENT_LEFT,-1.,16).x<=size.x-96.:heading=candidate
	draw_string(f,Vector2(10,18),heading,HORIZONTAL_ALIGNMENT_LEFT,-1,16,Color("#f0e1b6") if themed else Color("#eadcbd"))
	var names:=_r221_team_names()
	if size.x>=165.:
		draw_circle(Vector2(size.x-84,13),3.3,_r221_team_color(R221_TEAM_BLUE));draw_string(f,Vector2(size.x-77,18),names.blue,HORIZONTAL_ALIGNMENT_LEFT,-1,13,Color("#d8ded3"))
		draw_circle(Vector2(size.x-40,13),3.3,_r221_team_color(R221_TEAM_RED));draw_string(f,Vector2(size.x-33,18),names.red,HORIZONTAL_ALIGNMENT_LEFT,-1,13,Color("#d8ded3"))
	else:
		draw_circle(Vector2(size.x-47,13),3.3,_r221_team_color(R221_TEAM_BLUE));draw_circle(Vector2(size.x-19,13),3.3,_r221_team_color(R221_TEAM_RED))
	draw_rect(r,Color("#1d2f33") if themed else Color("#121c20"))
	if texture_map!=null:draw_texture_rect(texture_map,r,false)
	draw_polyline(realm_boundary(r),Color("#b3ab88") if themed else Color("#8d9a76"),1.6 if themed else 1.2,true)
	# Actual producer-authorized marks only; no extra model data.
	var mark_scale:float=1.35 if expanded_style else 1.
	for role in ["stock","facility","flag","keep"]:
		for mark in marks:
			if mark.kind!=role:continue
			var p:Vector2=screen_at(mark.where)
			if not r.grow(-3.8).has_point(p):continue
			match role:
				"stock":_r221_resource(mark.tint,p,3.1*mark_scale)
				"facility":_realm_facility(mark,p)
				"flag":
					var d:float=3.8*mark_scale
					var shape:=PackedVector2Array([p+Vector2(0,-d),p+Vector2(d,0),p+Vector2(0,d),p+Vector2(-d,0)])
					draw_colored_polygon(shape,mark.tint)
					shape.append(shape[0]);draw_polyline(shape,Color("#101920"),1.3,true)
				"keep":
					var box:=Rect2(p-Vector2.ONE*4.*mark_scale,Vector2.ONE*8.*mark_scale)
					draw_rect(box.grow(1.),Color("#101920"))
					draw_rect(box,_r221_team_color(mark.tint))
					draw_rect(box,Color("#f1dfae"),false,1.2)
	_r221_units(r,f)
	# Keep the existing true world-projected camera quadrilateral and boundary.
	if visible_box.size()==4:
		var frame:=PackedVector2Array()
		for corner in visible_box:frame.append(screen_at(corner))
		var boundary:=PackedVector2Array([r.position,Vector2(r.end.x,r.position.y),r.end,Vector2(r.position.x,r.end.y)])
		for polygon in Geometry2D.intersect_polygons(frame,boundary):
			if polygon.size()<3:continue
			polygon.append(polygon[0])
			draw_polyline(polygon,Color("#101920"),3.5,true)
			draw_polyline(polygon,Color("#fff0be"),1.65,true)
	# Actual native focus point, never a hidden target or proposed path.
	var aim:=screen_at(focus)
	if r.grow(-5.).has_point(aim):
		draw_line(aim-Vector2(3,0),aim+Vector2(3,0),Color("#fff0be"),1.1,true)
		draw_line(aim-Vector2(0,3),aim+Vector2(0,3),Color("#fff0be"),1.1,true)
	for mark in marks:
		if mark.kind!="keep" or not mark.get("home",false):continue
		var p:=screen_at(mark.where)
		if not r.grow(-7.).has_point(p):continue
		for x in [-1,1]:
			for y in [-1,1]:
				var corner:=p+Vector2(x,y)*5.5
				var bracket:=PackedVector2Array([corner-Vector2(3.5*x,0),corner,corner-Vector2(0,3.5*y)])
				draw_polyline(bracket,Color("#171b19"),3.,true)
				draw_polyline(bracket,Color("#fff0be"),1.5,true)

func back(allow_ironwork:bool=true)->StyleBox:
	var skin:=StyleBoxFlat.new()
	if bool(get_meta("r126_field_atlas",false)):
		skin.bg_color=Color("#293e35ee");skin.border_color=Color("#b8a17a")
		skin.set_corner_radius_all(3);skin.border_width_top=2;skin.border_width_bottom=3;skin.border_width_left=1;skin.border_width_right=1
		skin.shadow_size=3;skin.shadow_color=Color("#18211c70");skin.shadow_offset=Vector2(0,2)
		return skin
	skin.bg_color=Color("#151f21ed")
	skin.border_color=Color("#9d8b60")
	skin.set_corner_radius_all(7)
	skin.set_border_width_all(1)
	if field_folio and allow_ironwork:return FieldFolio.adapted("frame",skin)
	return IronworkHUD.adapted("frame",skin) if ironwork_style and allow_ironwork else skin

func world_at(local:Vector2)->Vector2:
	var r:=area()
	return bounds.position+(local-r.position)/r.size*bounds.size

# Exact native opt-in host uses the existing destination signal.
# No competing world gesture, fog readback or model mutation.
var native_navigation_host:WeakRef
var native_drag_index:=-1
var native_drag_blocked:=false
var native_drag_geometry:Array=[]
var native_drag_last:=Vector2.INF

func native_cancel_drag():
	if native_drag_index>=0:native_drag_blocked=true

func native_observe_touch(event:InputEventScreenTouch,raw_count:int):
	if native_drag_index<0:return
	if event.pressed and raw_count>1:native_cancel_drag()
	elif not event.pressed and event.index==native_drag_index:
		native_drag_index=-1;native_drag_blocked=false;native_drag_geometry.clear();native_drag_last=Vector2.INF

func _native_geometry()->Array:
	return [get_global_transform_with_canvas(),area(),get_viewport_rect()]

func _native_drag_destination(point:Vector2):
	if not point.is_finite() or not area().has_point(point):return
	var target:=world_at(point)
	if target.is_finite() and (not native_drag_last.is_finite() or native_drag_last.distance_to(target)>.05):
		native_drag_last=target;destination_requested.emit(target)

func _native_touch_navigation(event:InputEvent,host)->bool:
	if not is_instance_valid(host) or not host.native_minimap_route(self) or not (event is InputEventScreenTouch or event is InputEventScreenDrag):return false
	# Exact GUI touch never becomes world input. Raw IDs identify the held
	# finger even if its OS index is not zero.
	if event is InputEventScreenTouch:
		if event.pressed:
			if native_drag_index>=0:native_cancel_drag()
			elif not event.canceled and host.native_minimap_drag_allowed(self) and host.r_touch_raw_ids.size()==1 and host.r_touch_raw_ids.has(event.index) and area().has_point(event.position):
				native_drag_index=event.index;native_drag_blocked=false;native_drag_geometry=_native_geometry();native_drag_last=Vector2.INF
				_native_drag_destination(event.position)
		elif event.index==native_drag_index:
			native_drag_index=-1;native_drag_blocked=false;native_drag_geometry.clear();native_drag_last=Vector2.INF
	elif event.index==native_drag_index and not native_drag_blocked:
		if not host.native_minimap_drag_allowed(self) or host.r_touch_raw_ids.size()!=1 or not host.r_touch_raw_ids.has(event.index) or native_drag_geometry!=_native_geometry():native_cancel_drag()
		else:_native_drag_destination(event.position)
	accept_event()
	return true

func _gui_input(event:InputEvent):
	if event.device==InputEvent.DEVICE_ID_EMULATION:return
	var host=native_navigation_host.get_ref() if native_navigation_host!=null else null
	if _native_touch_navigation(event,host):return
	var point=Vector2.INF
	if event is InputEventScreenTouch and event.pressed and not event.canceled and event.index==0:point=event.position
	if event is InputEventMouseButton and event.pressed and event.button_index==MOUSE_BUTTON_LEFT:point=event.position
	if point.is_finite() and area().has_point(point):
		destination_requested.emit(world_at(point))
		accept_event()
