extends Control
## Presentation-only screen-space world anchor; no model commands, no remembered HP.
## One mouse-transparent canvas Control, bounded display, no particle or mesh churn.
const Home=preload("res://frontier_realm_home_frame.gd")
const INK=Color("#17201ce8")
const EDGE=Color("#9c9371")
const FULL=Color("#92a779")
const HURT=Color("#d7a04f")
const CRITICAL=Color("#c96952")
const FIX=Color("#78c6ae")
const TEXT=Color("#f5e6c3")
const SHADOW=Color("#101612")
var rows:Array[Dictionary]=[]
var font:Font
var pixels_per_logical:=1.0
var last_display:Array[Dictionary]=[]

func mount(parent:Control,body_font:Font):
	name="CompactHallWorldFeedback"
	mouse_filter=Control.MOUSE_FILTER_IGNORE
	focus_mode=Control.FOCUS_NONE
	clip_contents=true
	font=body_font
	parent.add_child(self)
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)

func clear_frame():
	if not rows.is_empty():
		rows.clear();last_display.clear();queue_redraw()

func authorized(v,site_position:Vector2i)->bool:
	return v.visible_now(site_position) and v.sim._visible(v.seat,site_position)

func top_world(model:Node3D)->float:
	# Geometry-only cache, never a health/repair cache. Use actual mounted
	# compact meshes; no larger donor shape or arbitrary billboard scale.
	if model.has_meta("compact_feedback_top_y"):return float(model.get_meta("compact_feedback_top_y"))
	var height:=0.8
	for child in model.find_children("*","MeshInstance3D",true,false):
		var mesh:=child as MeshInstance3D
		if mesh.mesh==null:continue
		var box:=mesh.mesh.get_aabb()
		for j:int in 8:
			var point:Vector3=mesh.to_global(box.get_endpoint(j))
			height=maxf(height,point.y-model.global_position.y)
	model.set_meta("compact_feedback_top_y",height)
	return height

func actual_repairers(v,eligible:Dictionary)->Dictionary:
	var result:Dictionary={}
	if eligible.is_empty():return result
	# Draw a repair badge only for an actual visible worker at contact,
	# not an assignment, hidden worker, reserved fee or cached prior state.
	for actor_id:int in v.units:
		if not v.units[actor_id].is_visible_in_tree() or not v.sim.people.has(actor_id):continue
		var a:Dictionary=v.sim.people[actor_id]
		if not authorized(v,a.pos):continue
		if a.kind!="worker" or a.hp<=0.0 or a.mode!="repair" or a.cargo!=0 or a.pos!=a.goal:continue
		var job:Dictionary=a.get("repair_order",{})
		if job.get("kind","")!="facility":continue
		var id:int=int(job.get("target",-1))
		if not eligible.has(id):continue
		var site:Dictionary=eligible[id]
		if a.seat!=site.owner or a.pos not in v.sim.site_contact(site.kind,site.pos,site.get("legacy_pad",false)):continue
		if not v.units.has(a.id) or not v.units[a.id].is_visible_in_tree():continue
		result[id]=true
	return result

func real_holder(v,id:int,site:Dictionary)->Node3D:
	return v.facilities[id].get("model") if site.done else v.facilities[id].get("foundation")

func present(v):
	if not is_instance_valid(v.camera) or v.title_active or v.staff_overview or v.sim.winner>=0 or not v.sim.valley_compact_hall_combat_enabled():clear_frame();return
	var eligible:Dictionary={}
	for id:int in v.facilities:
		if id<0 or id>=v.sim.sites.size():continue
		var s:Dictionary=v.sim.sites[id]
		if not v.sim._combat_hall(s.kind) or not authorized(v,s.pos):continue
		# HP is evaluated only after actual current fog authority. Known/remembered
		# enemy structures have no panel, no repair indicator and no stale number.
		if s.hp<=0.0 or s.get("ruined",false):continue
		var holder:Node3D=real_holder(v,id,s)
		if not is_instance_valid(holder) or not holder.is_visible_in_tree():continue
		eligible[id]=s
	var active:=actual_repairers(v,eligible)
	var viewport_scale:Vector2=get_viewport().get_stretch_transform().get_scale()
	var physical_scale:=maxf(.1,minf(absf(viewport_scale.x),absf(viewport_scale.y)))
	pixels_per_logical=physical_scale
	var px:=1.0/physical_scale
	var size_px:=Vector2(68.,21.)
	var size_logical:=size_px*px
	var safe:=get_viewport().get_visible_rect()
	var blocked:Array[Rect2]=[]
	if not eligible.is_empty():blocked=Home.hud(v)
	var candidates:Array[Dictionary]=[]
	for id:int in eligible:
		var s:Dictionary=eligible[id]
		var holder:Node3D=real_holder(v,id,s)
		var anchor:Vector3=holder.global_position+Vector3.UP*(top_world(holder)+.15)
		if v.camera.is_position_behind(anchor):continue
		var point:Vector2=v.camera.unproject_position(anchor)
		var ceiling:float=float(v.sim._building_spec(s.kind).hp)
		var hp:float=clampf(float(s.hp),0.,ceiling)
		if ceiling<=0.:continue
		candidates.append({"id":id,"point":point,"hp":ceili(hp),"max":ceili(ceiling),"ratio":hp/ceiling,"repair":active.has(id),"allied":v.sim.allied(v.seat,s.owner)})
	# Damaged/repairing hall gets precedence if two labels would overlap.
	candidates.sort_custom(func(a,b):return (a.repair and not b.repair) or (a.repair==b.repair and (a.ratio<b.ratio or (a.ratio==b.ratio and a.id<b.id))))
	var new_rows:Array[Dictionary]=[]
	var occupied:Array[Rect2]=[]
	for item:Dictionary in candidates:
		# Prefer immediately above actual roof. Do not cover HUD or other labels,
		# and never move the visual cue arbitrarily away from the structure.
		var box:=Rect2(item.point-Vector2(size_logical.x*.5,size_logical.y+2.*px),size_logical)
		if not Home.fits(box,safe,blocked) or not Home.fits(box,safe,occupied):continue
		item["rect"]=box
		item.erase("point")
		new_rows.append(item)
		occupied.append(box.grow(2.*px))
	if rows!=new_rows:
		rows=new_rows
		last_display=rows.duplicate(true)
		queue_redraw()

func visible_receipt(site:int)->Dictionary:
	# Current authorization-only draw row; no hidden or remembered HP record.
	for item:Dictionary in last_display:
		if item.id==site:return item.duplicate(true)
	return {}

func _draw():
	if font==null:return
	var px:=1.0/pixels_per_logical
	var label_size:=maxi(9,roundi(11.*px))
	for item:Dictionary in rows:
		var box:Rect2=item.rect
		var origin:=box.position
		var ratio:float=item.ratio
		var fill:Color=FIX if item.repair else (FULL if ratio>=.999 else (HURT if ratio>.35 else CRITICAL))
		var border:Color=fill if ratio<.999 or item.repair else (EDGE if item.allied else Color("#bfa184"))
		draw_rect(Rect2(origin+Vector2(1.,1.)*px,box.size),SHADOW)
		draw_rect(box,INK)
		draw_rect(box,border,false,px)
		var bar:=Rect2(origin+Vector2(3.,15.)*px,Vector2(62.,3.)*px)
		draw_rect(bar,Color("#44342c"))
		draw_rect(Rect2(bar.position,Vector2(bar.size.x*ratio,bar.size.y)),fill)
		# Numerals preserve exact user-readable distinction for modest early hits.
		var label:="%d/%d"%[item.hp,item.max]
		var text_width:=box.size.x-6.*px
		var text_x:=origin.x+3.*px
		if item.repair:
			# Visible repair badge: plus shape avoids a missing-glyph dependency.
			var center:=origin+Vector2(8.,7.)*px
			draw_line(center-Vector2(3.,0.)*px,center+Vector2(3.,0.)*px,FIX,2.*px)
			draw_line(center-Vector2(0.,3.)*px,center+Vector2(0.,3.)*px,FIX,2.*px)
			text_x+=9.*px;text_width-=9.*px
		elif ratio<.999:
			# Angular damaged-state seal, distinct from ordinary full HP.
			var c:=origin+Vector2(8.,7.)*px
			draw_colored_polygon(PackedVector2Array([c+Vector2(0.,-3.)*px,c+Vector2(3.,0.)*px,c+Vector2(0.,3.)*px,c+Vector2(-3.,0.)*px]),fill)
			text_x+=9.*px;text_width-=9.*px
		draw_string(font,Vector2(text_x,origin.y+12.*px),label,HORIZONTAL_ALIGNMENT_CENTER,text_width,label_size,TEXT)
