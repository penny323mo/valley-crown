extends RefCounted
## Duel-only adaptation of R86 camera: actual active donor plus original query envelope.
## No world scaling, actor/sight/model edits, synthetic inputs or new map UI.
const Scope=preload("res://frontier_r62_duel_art_scope.gd")
const Home=preload("res://frontier_realm_home_frame.gd")
const Frame=preload("res://frontier_v14_civic_product_camera_frame.gd")
const BASE:=31.0
const LANDSCAPE=[19.5,21.0,22.5,24.5,27.0,29.0]
const PORTRAIT=[22.5,24.5,27.0,29.0]
const MAX_SHIFT:=8.0
const MIN_WORLD_ZOOM:=12.0
const MAX_WORLD_ZOOM:=145.0
static func _scope(v)->bool:
	return Scope.active_view(v) and v.sim._live(v.seat) and not v.match_paused and not v.orientation_suspended and is_instance_valid(v.camera) and v.camera.projection==Camera3D.PROJECTION_ORTHOGONAL and is_instance_valid(v.map_panel)
static func _rows(v)->Dictionary:
	if not _scope(v):return {}
	var cam:Camera3D=v.camera
	var vp:Rect2=v.get_viewport().get_visible_rect()
	if not vp.has_area() or vp.size.x<240. or vp.size.y<240.:return {}
	var safe:Rect2=vp.grow(-8.)
	# R70 actual current safe rect if mounted and valid; not a physical CSS
	# measurement for legacy native layouts. Fall back to logical viewport.
	var command=v.find_child("CommandDeck",true,false)
	if is_instance_valid(command) and is_instance_valid(command.get_parent()) and command.get_parent().has_meta("r70_hud_safe_rect"):
		var measured:Variant=command.get_parent().get_meta("r70_hud_safe_rect")
		if measured is Rect2 and measured.has_area() and measured.intersects(safe):safe=safe.intersection(measured)
	if not safe.has_area() or safe.size.x<160. or safe.size.y<160.:return {}
	var blocked:Array[Rect2]=Frame.controls(v,5.0)
	# Exact actual native UI Control exclusions already observed by the
	# duel route. Include their real clipped dimensions, not guessed bars.
	for row:Array in v._web72_exclusions():
		if row.size()==4:blocked.append(Rect2(row[0],row[1],row[2],row[3]).grow(5.))
	var status:=v.find_child("R70ActualMatchStatusDock",true,false) as Control
	if is_instance_valid(status) and status.is_visible_in_tree() and status.get_global_rect().has_area():blocked.append(status.get_global_rect().grow(5.))
	if blocked.is_empty():return {}
	var p:Dictionary=v.sim.players[v.seat]
	if not v.keep_views.has(v.seat) or not v.visible_now(p.keep) or not v.sim._visible(v.seat,p.keep):return {}
	var holder:Node3D=v.keep_views[v.seat]
	var castle:=holder.get_node_or_null("LicensedCompleteCastle") as MeshInstance3D
	if not is_instance_valid(castle) or not castle.is_visible_in_tree() or castle.mesh==null:return {}
	# Original query remains visible as a node with layers0 in genuine
	# R83 art. Use the actual rendered donor for size evidence, and keep
	# old native pick/query AABB as a conservative safety envelope.
	var visible_root:Node3D=castle
	if castle.layers==0:
		var detail:Dictionary=v.duel_detailed_keep.receipt(v)
		var donor:Node3D=v.duel_detailed_keep.donor
		if not detail.actual_visible_detail or not is_instance_valid(donor) or not donor.is_visible_in_tree() or donor.get_parent()!=castle:return {}
		visible_root=donor
	var actual:=Home.geometry_rect(cam,[visible_root])
	var query:=Home.geometry_rect(cam,[castle])
	if actual.is_empty() or query.is_empty() or not actual.box.has_area():return {}
	var castle_box:Rect2=actual.box.merge(query.box)
	# Include any actual floating title before scoring; no hidden enemy or
	# distant geometry, no screenshot overlay masquerading as native model.
	for n:Node in holder.find_children("*","Label3D",true,false):
		var l:=n as Label3D
		if not l.is_visible_in_tree() or l.font==null:continue
		var at:Vector2=cam.unproject_position(l.global_position)
		var ext:Vector2=(l.font.get_string_size(l.text,HORIZONTAL_ALIGNMENT_LEFT,-1,l.font_size)+Vector2.ONE*float(l.outline_size)*2.)*l.pixel_size*vp.size.y/cam.size
		castle_box=castle_box.merge(Rect2(at-ext*.5,ext))
	var actors:Array=[]
	for id:int in p.worker_ids+p.troop_ids:
		var a:Dictionary=v.sim._actor(v.seat,id)
		if a.is_empty() or not v.units.has(id) or not v.visible_now(a.pos) or not v.sim._visible(v.seat,a.pos):continue
		var node:Node3D=v.units[id]
		var wp:Vector3=node.global_position+Vector3.UP*.52
		if not node.is_visible_in_tree() or cam.is_position_behind(wp):continue
		actors.append({"id":id,"kind":"worker" if id in p.worker_ids else "troop","point":cam.unproject_position(wp)})
	var stocks:Array=[]
	for id:int in p.stocks:
		if id<0 or id>=v.sim.stock.size():continue
		var s:Dictionary=v.sim.stock[id]
		if s.owner!=v.seat or s.source>=0 or s.left<=0 or not v.visible_now(s.pos) or not v.sim._visible(v.seat,s.pos) or not v.resource_views.has(id):continue
		var mounted:=false
		for piece:Node in v.resource_views[id]:
			if piece is Node3D and piece.is_visible_in_tree():mounted=true;break
		if mounted:
			stocks.append({"id":id,"kind":int(s.kind),"point":cam.unproject_position(v.where(s.pos))})
	return {"view":vp,"safe":safe,"blocked":blocked,"castle":castle_box,"body":actual.box,"actual_visual_is_donor":visible_root!=castle,"actors":actors,"stocks":stocks,"center":vp.get_center()}
static func _fit(r:Rect2,d:Dictionary)->bool:
	return Frame.fits(r,d.safe,d.blocked)
static func _project(r:Rect2,d:Dictionary,ratio:float,shift:Vector2)->Rect2:
	var center:Vector2=d.center
	return Rect2(center+(r.position-center)*ratio+shift,r.size*ratio)
static func _count(d:Dictionary,ratio:float,shift:Vector2)->Dictionary:
	var workers:=0;var troops:=0;var ids:Array=[];var types:Dictionary={};var stock_ids:Array=[]
	for a:Dictionary in d.actors:
		if not _fit(_project(Rect2(a.point,Vector2.ZERO),d,ratio,shift).grow(7.),d):continue
		ids.append(a.id)
		if a.kind=="worker":workers+=1
		else:troops+=1
	for s:Dictionary in d.stocks:
		if _fit(_project(Rect2(s.point,Vector2.ZERO),d,ratio,shift).grow(9.),d):
			types[s.kind]=true;stock_ids.append(s.id)
	return {"workers":workers,"troops":troops,"actor_ids":ids,"stock_ids":stock_ids,"stock_types":types.keys()}
static func _rect_row(r:Rect2)->Array:return [r.position.x,r.position.y,r.size.x,r.size.y]
static func _score(v,d:Dictionary,opening:bool)->Dictionary:
	var cam:Camera3D=v.camera
	var original_size:float=cam.size
	var initial:Dictionary=_count(d,1.,Vector2.ZERO)
	# On fresh opening preserve a genuinely useful command pocket, not
	# blindly zoom to the castle while clipping every worker behind HUD.
	var min_workers:int=mini(4,int(initial.workers)) if opening else 0
	var min_troops:int=mini(1,int(initial.troops)) if opening else 0
	var min_stock_types:int=mini(2,initial.stock_types.size()) if opening else 0
	var origin:Vector3=v.focus
	var at:Vector2=cam.unproject_position(origin)
	var vx:Vector2=cam.unproject_position(origin+Vector3.RIGHT)-at
	var vz:Vector2=cam.unproject_position(origin+Vector3.BACK)-at
	var safe:Rect2=d.safe
	var center:Vector2=safe.get_center()
	var targets:Array=[]
	# Interior rectangle avoids actual HUD corners (including optional
	# right-side renderer opt-in strip). The body can never land there.
	for y:float in [-.12,0.,.12]:
		for x:float in [-.20,-.10,0.,.10,.20]:
			targets.append(center+safe.size*Vector2(x,y))
	var sizes:Array=LANDSCAPE if d.view.size.x>=d.view.size.y else PORTRAIT
	for wanted:float in sizes:
		if wanted>=original_size-.5:continue
		var ratio:float=original_size/wanted
		var b:=_project(d.castle,d,ratio,Vector2.ZERO)
		var ax:Vector2=vx*ratio
		var az:Vector2=vz*ratio
		var det:float=ax.cross(az)
		if absf(det)<.00001:continue
		var best:Dictionary={}
		for target:Vector2 in targets:
			var shift:Vector2=target-b.get_center()
			var delta:Vector2=-shift
			var move:=Vector3(delta.cross(az)/det,0.,ax.cross(delta)/det)
			var next:Vector3=origin+move
			var limit:float=v.sim.map.radius*v.CELL
			if move.length()>MAX_SHIFT or absf(next.x)>limit or absf(next.z)>limit:continue
			if not _fit(Rect2(b.position+shift,b.size).grow(6.),d):continue
			var tally:Dictionary=_count(d,ratio,shift)
			if tally.workers<min_workers or tally.troops<min_troops or tally.stock_types.size()<min_stock_types:continue
			# Stock diversity first, actors second, remaining center distance.
			var quality:float=tally.stock_types.size()*20.+tally.workers*3.+tally.troops*2.+tally.stock_ids.size()*.2-move.length()*.02
			if best.is_empty() or quality>best.quality:
				best={"size":wanted,"focus":next,"quality":quality,"tally":tally,"min_workers":min_workers,"min_troops":min_troops,"min_stock_types":min_stock_types,"predicted_body":_rect_row(_project(d.body,d,ratio,shift))}
		if not best.is_empty():return best
	return {}
static func apply(v,opening:bool=true)->Dictionary:
	if not _scope(v) or (opening and (v.sim.ticks!=0 or not is_equal_approx(v.camera.size,BASE))) or (not opening and v.camera.size<BASE):return {"applied":false,"reason":"outside exact fresh or explicit distant Home"}
	var data:=_rows(v)
	if data.is_empty():return {"applied":false,"reason":"actual own projection or HUD unavailable"}
	var proposed:=_score(v,data,opening)
	if proposed.is_empty():return {"applied":false,"reason":"no closer clear native tactical frame","old_size":v.camera.size}
	var old_size:float=v.camera.size;var old_focus:Vector3=v.focus
	var old_basis:Basis=v.camera.global_transform.basis
	var old_identity:int=v.camera.get_instance_id()
	v.camera.size=clampf(float(proposed.size),MIN_WORLD_ZOOM,MAX_WORLD_ZOOM)
	v.pan(Vector3(proposed.focus)-v.focus)
	var current:=_rows(v)
	var count_now:Dictionary={} if current.is_empty() else _count(current,1.,Vector2.ZERO)
	var valid:bool=not current.is_empty() and _fit(current.castle.grow(6.),current) and count_now.workers>=proposed.min_workers and count_now.troops>=proposed.min_troops and count_now.stock_types.size()>=proposed.min_stock_types and v.camera.get_instance_id()==old_identity and v.camera.global_transform.basis.is_equal_approx(old_basis)
	if not valid:
		v.camera.size=old_size;v.pan(old_focus-v.focus)
		v.update_map_marks()
		return {"applied":false,"reason":"actual projection or angle changed; original restored"}
	v.update_map_marks()
	return {"applied":true,"scope":"native actual projected rectangles, not raster or phone quality claim","opening":opening,"old_size":old_size,"new_size":v.camera.size,"old_focus":[old_focus.x,old_focus.z],"new_focus":[v.focus.x,v.focus.z],"old_castle_body":_rect_row(data.body),"new_castle_body":_rect_row(current.body),"visible_actor_ids":count_now.actor_ids,"visible_stock_ids":count_now.stock_ids,"stock_types":count_now.stock_types,"basis_unchanged":true,"input_projection_unchanged":true,"actual_visual_is_donor":current.actual_visual_is_donor}
