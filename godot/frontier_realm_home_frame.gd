extends RefCounted
## Explicit Home camera only. Orthographic affine screen translations of
## actual currently rendered own architecture; no model, sight or viewport
## changes, no hostile or hidden geometry, no camera movement while scoring.
const NEARBY_RADIUS:=18
const MAX_SITES:=8
const PADDING:=4.0
static func enabled(v)->bool:
	var g=v.sim
	return not v.staff_overview and v.stronghold_dev and v.realm_difficulty in ["normal","practice"] and g.economy_profile in ["grand_estates_realm","grand_estates_realm_charter"] and g.victory_profile=="conquest" and g.map.profile_id=="stronghold" and g.map.resource_profile=="belt" and g.map.resource_pattern==0 and g.map.landscape_profile!="highlands" and g.settlement_profile=="classic" and g.development_profile=="standard" and g._live(v.seat)
static func _points(camera:Camera3D,node:Node,points:Array[Vector2])->void:
	if node is Node3D and not node.is_visible_in_tree():return
	if node is MeshInstance3D:
		var m:=node as MeshInstance3D
		if m.mesh!=null:
			var box:=m.mesh.get_aabb()
			for i:int in 8:
				var q:=box.position+Vector3(box.size.x if i&1 else 0.,box.size.y if i&2 else 0.,box.size.z if i&4 else 0.)
				points.append(camera.unproject_position(m.to_global(q)))
	for child:Node in node.get_children():_points(camera,child,points)
static func geometry_rect(camera:Camera3D,nodes:Array)->Dictionary:
	var points:Array[Vector2]=[]
	for node in nodes:
		if is_instance_valid(node):_points(camera,node,points)
	if points.is_empty():return {}
	var box:=Rect2(points[0],Vector2.ZERO)
	for q:Vector2 in points:box=box.expand(q)
	return {"box":box}
static func targets(v)->Array:
	var g=v.sim;var p:Dictionary=g.players[v.seat]
	if not enabled(v) or not v.keep_views.has(v.seat) or not v.visible_now(p.keep) or not g._visible(v.seat,p.keep):return []
	var keep:Node3D=v.keep_views[v.seat]
	var castle:=keep.get_node_or_null("LicensedCompleteCastle")
	var actual:=geometry_rect(v.camera,[castle])
	if actual.is_empty():return []
	var result:Array=[{"id":-1,"box":actual.box,"rank":-1}]
	var owned:Array=[]
	for i:int in g.sites.size():
		var s:Dictionary=g.sites[i]
		if s.owner!=v.seat:continue
		if s.get("hp",1.)<=0 or not v.visible_now(s.pos) or not g._visible(v.seat,s.pos) or not v.facilities.has(i):continue
		var distance:int=g.map.distance(s.pos-p.keep)
		if distance>NEARBY_RADIUS:continue
		var art:Dictionary=v.facilities[i]
		var source:Array=[art.foundation,art.model] if art.model!=art.foundation else [art.foundation]
		var mesh_box:=geometry_rect(v.camera,source)
		if not mesh_box.is_empty():owned.append({"id":i,"box":mesh_box.box,"rank":distance})
	owned.sort_custom(func(a,b):return a.rank<b.rank or (a.rank==b.rank and a.id<b.id))
	result.append_array(owned.slice(0,MAX_SITES))
	return result
static func _add_control(control,rects:Array[Rect2])->void:
	if is_instance_valid(control) and control is Control and control.is_visible_in_tree():
		var r:Rect2=control.get_global_rect()
		if r.has_area():rects.append(r.grow(PADDING))
static func hud(v)->Array[Rect2]:
	var rects:Array[Rect2]=[]
	for name:String in ["TeamHeader","RealmNavigationDock","CommandDeck","TacticalMap","GrandEconomyPanel","GrandContextToggle","ExpandTacticalMap","FieldFeedbackTray"]:
		_add_control(v.find_child(name,true,false),rects)
	if is_instance_valid(v.pause_ui):_add_control(v.pause_ui.open_button,rects)
	if v.practice_guide!=null:
		_add_control(v.practice_guide.toggle,rects)
		_add_control(v.practice_guide.backing,rects)
	return rects
static func _shift(r:Rect2,offset:Vector2)->Rect2:return Rect2(r.position+offset,r.size)
static func fits(box:Rect2,safe:Rect2,blocked:Array[Rect2])->bool:
	if not safe.encloses(box):return false
	for hit:Rect2 in blocked:
		if hit.intersects(box):return false
	return true
static func _partial_area(box:Rect2,safe:Rect2,blocked:Array[Rect2])->float:
	var clipped:=box.intersection(safe)
	if not clipped.has_area():return 0.
	var covered:Array[Rect2]=[];var xs:Array[float]=[clipped.position.x,clipped.end.x]
	for r:Rect2 in blocked:
		var hit:=clipped.intersection(r)
		if hit.has_area():covered.append(hit);xs.append(hit.position.x);xs.append(hit.end.x)
	xs.sort()
	var area:=clipped.get_area()
	for i:int in range(1,xs.size()):
		var width:float=xs[i]-xs[i-1]
		if width<=0.:continue
		var middle:float=(xs[i]+xs[i-1])*.5;var ys:Array=[]
		for hit:Rect2 in covered:
			if hit.position.x<=middle and hit.end.x>=middle:ys.append(Vector2(hit.position.y,hit.end.y))
		ys.sort_custom(func(a,b):return a.x<b.x)
		var length:=0.;var end:float=-INF
		for span:Vector2 in ys:
			if span.x>=end:length+=span.y-span.x;end=span.y
			elif span.y>end:length+=span.y-end;end=span.y
		area-=width*length
	return maxf(0.,area)
static func _axis_value(values:Dictionary,x:float):
	if is_finite(x):values[snappedf(x,.125)]=true
static func _shifts(items:Array,safe:Rect2,blocked:Array[Rect2])->Array:
	var xs:Dictionary={0.:true};var ys:Dictionary={0.:true}
	for item:Dictionary in items:
		var b:Rect2=item.box
		_axis_value(xs,safe.position.x-b.position.x+.25);_axis_value(xs,safe.end.x-b.end.x-.25)
		_axis_value(ys,safe.position.y-b.position.y+.25);_axis_value(ys,safe.end.y-b.end.y-.25)
		_axis_value(xs,safe.get_center().x-b.get_center().x);_axis_value(ys,safe.get_center().y-b.get_center().y)
		for r:Rect2 in blocked:
			_axis_value(xs,r.position.x-b.end.x-.25);_axis_value(xs,r.end.x-b.position.x+.25)
			_axis_value(ys,r.position.y-b.end.y-.25);_axis_value(ys,r.end.y-b.position.y+.25)
	var x:Array=xs.keys();var y:Array=ys.keys();x.sort();y.sort()
	return [x,y]
static func _rank(items:Array,offset:Vector2,safe:Rect2,blocked:Array[Rect2])->int:
	# Nearest settlement takes precedence over all farther sites; all fit
	# earns the maximum. Keep is evaluated separately as the fixed anchor.
	var score:=0
	for i:int in range(1,items.size()):
		score=score*2+int(fits(_shift(items[i].box,offset),safe,blocked))
	return score
static func plan(v)->Dictionary:
	var g=v.sim;var entry:Vector3=v.where(g.players[v.seat].entry)
	var items:=targets(v)
	if items.is_empty():return {"focus":entry,"qualified":false}
	var safe:Rect2=v.get_viewport().get_visible_rect().grow(-PADDING);var blocked:=hud(v)
	if not safe.has_area() or blocked.is_empty():return {"focus":entry,"qualified":false}
	var origin:Vector3=v.focus
	var center:Vector2=v.camera.unproject_position(origin)
	var x_axis:Vector2=v.camera.unproject_position(origin+Vector3.RIGHT)-center
	var z_axis:Vector2=v.camera.unproject_position(origin+Vector3.BACK)-center
	var det:=x_axis.cross(z_axis)
	if absf(det)<.00001:return {"focus":entry,"qualified":false}
	var base_shift:Vector2=-x_axis*(entry.x-origin.x)-z_axis*(entry.z-origin.z)
	for item:Dictionary in items:item.box=_shift(item.box,base_shift)
	var shifts:=_shifts(items,safe,blocked)
	var bound:float=g.map.radius*v.CELL
	var best:Dictionary={};var keep:Rect2=items[0].box
	# Full keep first. If physically impossible at this exact zoom, score
	# visible keep area and then nearest sites, never alter angle or scale.
	for full:bool in [true,false]:
		if not best.is_empty():break
		for x:float in shifts[0]:
			for y:float in shifts[1]:
				var delta:=Vector2(-x,-y)
				var f:=entry+Vector3(delta.cross(z_axis)/det,0.,x_axis.cross(delta)/det)
				f.x=clampf(f.x,-bound,bound);f.z=clampf(f.z,-bound,bound)
				var actual:Vector2=-x_axis*(f.x-entry.x)-z_axis*(f.z-entry.z)
				var shifted:=_shift(keep,actual);var clear:=fits(shifted,safe,blocked)
				if full and not clear:continue
				var area:float=keep.get_area() if clear else _partial_area(shifted,safe,blocked)
				if not full and not best.is_empty() and area<best.area-.001:continue
				var score:=_rank(items,actual,safe,blocked)
				var distance:=f.distance_squared_to(entry)
				if best.is_empty() or area>best.area+.001 or (absf(area-best.area)<=.001 and (score>best.score or (score==best.score and distance<best.distance-.00001))):
					best={"focus":f,"qualified":true,"keep_full":clear,"area":area,"score":score,"distance":distance,"count":items.size()}
	# Same entry fallback even if rendering bounds cannot be established.
	return best if not best.is_empty() else {"focus":entry,"qualified":false}
