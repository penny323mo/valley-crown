extends RefCounted
## Private R008 exact pocket flag wide fresh camera only. Pure actual current-visible own
## geometry projection; no map, AI, actor, fog, art or input modification.
const Home=preload("res://frontier_realm_home_frame.gd")
const Open=preload("res://frontier_v15_civic_crossroads_match.gd")
const BASE_SIZE:=31.0
const PRIMARY=[22.0,23.0,24.0]
const BACKOFF=[25.5,27.0,29.0]
const MAX_WORLD_SHIFT:=9.0
static func fits(r:Rect2,safe:Rect2,blocked:Array[Rect2])->bool:
	if not safe.encloses(r):return false
	for box:Rect2 in blocked:
		if box.intersects(r):return false
	return true
static func controls(v,pad:float)->Array[Rect2]:
	var result:Array[Rect2]=[]
	for name:String in ["TeamHeader","RealmResourceLedger","RealmMatchStatusColumn","RealmNavigationDock","CommandDeck","TacticalMap","GrandEconomyPanel","GrandContextToggle","ExpandTacticalMap","FieldFeedbackTray"]:
		var c:=v.find_child(name,true,false) as Control
		if is_instance_valid(c) and c.is_visible_in_tree():
			var r:=c.get_global_rect()
			if r.has_area():result.append(r.grow(pad))
	if is_instance_valid(v.pause_ui) and is_instance_valid(v.pause_ui.open_button) and v.pause_ui.open_button.is_visible_in_tree():
		result.append(v.pause_ui.open_button.get_global_rect().grow(pad))
	return result
static func collect(v)->Dictionary:
	if not v._lab_scope() or not v.lab_wide or not preload("res://frontier_v19_civic_crossroads_product_geometry_scope.gd").exact(v.sim) or v.staff_overview or not is_instance_valid(v.camera):return {}
	var p:Dictionary=v.sim.players[v.seat]
	var cam:Camera3D=v.camera
	var vp:Rect2=v.get_viewport().get_visible_rect()
	var scale:Vector2=v.get_viewport().get_stretch_transform().get_scale()
	if v._css_battle_scope():
		var measured:Dictionary=v.regional_css_battle_metrics()
		if not measured.get("ok",false):return {}
		scale=measured.scale
	var physical_scale:=minf(absf(scale.x),absf(scale.y))
	if physical_scale<=0.01 or not vp.has_area() or not v.visible_now(p.keep) or not v.sim._visible(v.seat,p.keep) or not v.keep_views.has(v.seat):return {}
	var holder:Node3D=v.keep_views[v.seat]
	if not holder.is_visible_in_tree():return {}
	var castle:=holder.get_node_or_null("LicensedCompleteCastle") as MeshInstance3D
	if castle==null or not castle.is_visible_in_tree() or castle.mesh==null:return {}
	var nodes:Array=[castle]
	var court:=holder.get_node_or_null("OccupiedPaving") as MeshInstance3D
	if is_instance_valid(court) and court.is_visible_in_tree():nodes.append(court)
	var geo:Dictionary=Home.geometry_rect(cam,nodes)
	if geo.is_empty():return {}
	var keep_box:Rect2=geo.box
	var castle_geo:Dictionary=Home.geometry_rect(cam,[castle])
	if castle_geo.is_empty():return {}
	var logical_per_meter:float=vp.size.y/cam.size
	for l:Node in holder.find_children("*","Label3D",true,false):
		var label:=l as Label3D
		if not label.is_visible_in_tree() or label.font==null:continue
		var label_at:Vector2=cam.unproject_position(label.global_position)
		var extent:Vector2=(label.font.get_string_size(label.text,HORIZONTAL_ALIGNMENT_LEFT,-1,label.font_size)+Vector2.ONE*float(label.outline_size)*2.)*label.pixel_size*logical_per_meter
		keep_box=keep_box.merge(Rect2(label_at-extent*.5,extent))
	var required:Array=[{"id":-1,"box":keep_box,"pad":4./physical_scale}]
	var actor_rows:Array=[]
	var ids:Array=p.worker_ids+p.troop_ids
	if ids.size()!=9 or p.worker_ids.size()!=7 or p.troop_ids.size()!=2:return {}
	for id:int in ids:
		var a:Dictionary=v.sim._actor(v.seat,id)
		if a.is_empty() or not v.units.has(id) or not v.visible_now(a.pos) or not v.sim._visible(v.seat,a.pos):return {}
		var actor:Node3D=v.units[id]
		var wp:Vector3=actor.position+Vector3.UP*.52
		if not actor.is_visible_in_tree() or cam.is_position_behind(wp):return {}
		var pos:Vector2=cam.unproject_position(wp)
		# Six physical pixels around actual raw touch anchor. Only actual
		# HUD buttons must be >=44px; dense RTS actors are not 44px tiles.
		required.append({"id":id,"box":Rect2(pos,Vector2.ZERO),"pad":6./physical_scale})
		actor_rows.append({"id":id,"pos":pos})
	var stocks:Array=[]
	for id:int in p.stocks:
		if id<0 or id>=v.sim.stock.size():continue
		var stock:Dictionary=v.sim.stock[id]
		if stock.owner!=v.seat or stock.source>=0 or stock.left<=0 or not v.visible_now(stock.pos) or not v.sim._visible(v.seat,stock.pos) or not v.resource_views.has(id):continue
		var mounted:=false
		for piece:Node in v.resource_views[id]:
			if piece is Node3D and piece.is_visible_in_tree():mounted=true;break
		if not mounted:continue
		var at:Vector2=cam.unproject_position(v.where(stock.pos))
		stocks.append({"id":id,"kind":stock.kind,"box":Rect2(at,Vector2.ZERO),"pad":8./physical_scale})
	var blocked:=controls(v,4./physical_scale)
	if blocked.is_empty() or stocks.is_empty():return {}
	return {"required":required,"stocks":stocks,"safe":vp.grow(-5./physical_scale),"blocked":blocked,"center":vp.get_center(),"actor_rows":actor_rows,"castle":castle_geo.box,"physics_scale":physical_scale}
static func projected(item:Dictionary,center:Vector2,ratio:float,delta:Vector2)->Rect2:
	var b:Rect2=item.box
	return Rect2(center+(b.position-center)*ratio+delta,b.size*ratio).grow(float(item.pad))
static func stock_ids(data:Dictionary,ratio:float,delta:Vector2)->Array:
	var out:Array=[]
	for row:Dictionary in data.stocks:
		if fits(projected(row,data.center,ratio,delta),data.safe,data.blocked):out.append(row.id)
	return out
static func stock_types(data:Dictionary,ids:Array)->Dictionary:
	var d:Dictionary={}
	for s:Dictionary in data.stocks:
		if s.id in ids:d[s.kind]=true
	return d
static func group_fits(data:Dictionary,ratio:float,delta:Vector2)->bool:
	for row:Dictionary in data.required:
		if not fits(projected(row,data.center,ratio,delta),data.safe,data.blocked):return false
	return true
static func _axis(low:float,high:float,center:float,extras:Array)->Array:
	if low>high:return []
	var d:Dictionary={}
	var vals:Array=[low,high,clampf(0.,low,high),clampf(center,low,high)]
	for i:int in range(1,12):vals.append(lerpf(low,high,float(i)/12.))
	for x:float in extras:vals.append(clampf(x,low,high))
	for x:float in vals:d[snappedf(x,.125)]=true
	return d.keys()
static func _best_size(v,data:Dictionary,size:float,old_stocks:Array,types:Dictionary)->Dictionary:
	var ratio:=BASE_SIZE/size
	var body:Rect2=projected(data.required[0],data.center,ratio,Vector2.ZERO)
	for row:Dictionary in data.required:
		body=body.merge(projected(row,data.center,ratio,Vector2.ZERO))
	var safe:Rect2=data.safe
	var need:Vector2=safe.get_center()-body.get_center()
	var ppu:float=v.get_viewport().get_visible_rect().size.y/size
	var max_screen:=ppu*MAX_WORLD_SHIFT
	var lo:Vector2=Vector2(maxf(safe.position.x-body.position.x,-max_screen),maxf(safe.position.y-body.position.y,-max_screen))
	var hi:Vector2=Vector2(minf(safe.end.x-body.end.x,max_screen),minf(safe.end.y-body.end.y,max_screen))
	if lo.x>hi.x or lo.y>hi.y:return {}
	var xs:Array=[];var ys:Array=[]
	for hud:Rect2 in data.blocked:
		xs.append(hud.position.x-body.end.x-1.);xs.append(hud.end.x-body.position.x+1.)
		ys.append(hud.position.y-body.end.y-1.);ys.append(hud.end.y-body.position.y+1.)
	var ax:=_axis(lo.x,hi.x,need.x,xs);var ay:=_axis(lo.y,hi.y,need.y,ys)
	var origin:Vector3=v.focus
	var center:Vector2=v.camera.unproject_position(origin)
	var xaxis:Vector2=(v.camera.unproject_position(origin+Vector3.RIGHT)-center)*ratio
	var zaxis:Vector2=(v.camera.unproject_position(origin+Vector3.BACK)-center)*ratio
	var det:float=xaxis.cross(zaxis)
	if absf(det)<.00001:return {}
	var best:Dictionary={}
	# Preserve all represented currently reachable material kinds, and at
	# least 75% of the baseline actual accessible stock centers. Rank first
	# exact retained baseline stock IDs then all reachable stock centers.
	var minimum:=ceili(float(old_stocks.size())*.75)
	for x:float in ax:
		for y:float in ay:
			var shift:=Vector2(x,y)
			if not group_fits(data,ratio,shift):continue
			var displacement:=Vector3((-shift).cross(zaxis)/det,0.,xaxis.cross(-shift)/det)
			var focus:Vector3=origin+displacement
			var limit:float=v.sim.map.radius*v.CELL
			if displacement.length()>MAX_WORLD_SHIFT or absf(focus.x)>limit or absf(focus.z)>limit:continue
			var accessible:=stock_ids(data,ratio,shift)
			var material:=stock_types(data,accessible)
			if not types.keys().all(func(k):return material.has(k)):continue
			var retained:=0
			for id:int in old_stocks:
				if id in accessible:retained+=1
			if retained<minimum:continue
			var cost:=displacement.length_squared()
			if best.is_empty() or retained>best.retained or (retained==best.retained and (accessible.size()>best.accessible.size() or (accessible.size()==best.accessible.size() and cost<best.cost))):
				best={"size":size,"focus":focus,"shift":shift,"retained":retained,"accessible":accessible,"cost":cost}
	return best
static func _better(a:Dictionary,b:Dictionary)->bool:
	return not a.is_empty() and (b.is_empty() or a.retained>b.retained or (a.retained==b.retained and (a.accessible.size()>b.accessible.size() or (a.accessible.size()==b.accessible.size() and a.size<b.size))))
static func plan(v)->Dictionary:
	var d:=collect(v)
	if d.is_empty():return {"qualified":false,"reason":"missing actual own actor/keep/current-visible HUD geometry"}
	if not is_equal_approx(v.camera.size,BASE_SIZE):return {"qualified":false,"reason":"not exact fresh R008 base31"}
	var old:=stock_ids(d,1.,Vector2.ZERO)
	var types:=stock_types(d,old)
	if not group_fits(d,1.,Vector2.ZERO) or types.size()<3:return {"qualified":false,"reason":"baseline own anchors or all resource types not fully accessible","baseline_stocks":old,"baseline_types":types}
	var best:Dictionary={}
	for options:Array in [PRIMARY,BACKOFF]:
		for size:float in options:
			var candidate:=_best_size(v,d,size,old,types)
			if _better(candidate,best):best=candidate
		if not best.is_empty():break
	if best.is_empty():return {"qualified":false,"reason":"no closer crop preserves required current own anchors and stock coverage","baseline_stocks":old,"baseline_types":types}
	best["qualified"]=true
	best["baseline_size"]=BASE_SIZE;best["baseline_focus"]=v.focus
	best["baseline_stocks"]=old;best["baseline_types"]=types
	best["baseline_castle"]=d.castle
	best["baseline_actor_rows"]=d.actor_rows
	return best
static func verify_applied(v,plan_:Dictionary)->Dictionary:
	var d:=collect(v)
	if d.is_empty() or not group_fits(d,1.,Vector2.ZERO):return {"ok":false,"reason":"actual projection not clear"}
	var ids:=stock_ids(d,1.,Vector2.ZERO)
	var types:=stock_types(d,ids)
	if ids!=plan_.accessible or not plan_.baseline_types.keys().all(func(k):return types.has(k)):return {"ok":false,"reason":"actual stock projection differs from predicted"}
	return {"ok":true,"actual_stocks":ids,"actual_types":types,"actual_castle":d.castle,"actual_actor_rows":d.actor_rows}
