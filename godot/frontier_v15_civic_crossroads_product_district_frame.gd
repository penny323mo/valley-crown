extends RefCounted
## Explicit user-selected developed settlement lens; pure view projection.
## No mutation, no speculative build payment/pathfinding, no hidden data.
const Home=preload("res://frontier_realm_home_frame.gd")
const Open=preload("res://frontier_v15_civic_crossroads_match.gd")
const OpenMap=preload("res://frontier_v15_civic_crossroads_geometry.gd")
const OldFrame=preload("res://frontier_v15_civic_crossroads_product_camera_frame.gd")
const Console=preload("res://frontier_v9_pocket_tactical_console.gd")
const DISTRICT:=18
const MAX_SITES:=8
const MAX_ACTORS:=9
const SIZES=[16.5,18.5,21.,23.,25.,27.,29.,31.]
const MAX_SHIFT:=13.0
static func current(v,c:Vector2i)->bool:
	return v.visible_now(c) and v.sim._visible(v.seat,c)
static func full(v,cells:Array)->bool:
	if cells.is_empty():return false
	for p:Vector2i in cells:
		if not current(v,p):return false
	return true
static func item(id,box:Rect2,pad:float,kind:String)->Dictionary:
	return {"id":id,"box":box,"pad":pad,"kind":kind}
static func geometry(v,nodes:Array)->Dictionary:
	return Home.geometry_rect(v.camera,nodes)
static func facing_cell_box(v,cells:Array)->Rect2:
	var r:=Rect2(v.camera.unproject_position(v.where(cells[0])),Vector2.ZERO)
	# Bounding actual footprint cell corners, not a decorative gold marker.
	for c:Vector2i in cells:
		var w:Vector3=v.where(c)
		for offset:Vector3 in [Vector3(-.43,0.,-.43),Vector3(-.43,0.,.43),Vector3(.43,0.,-.43),Vector3(.43,0.,.43)]:
			r=r.expand(v.camera.unproject_position(w+offset))
	return r
static func shoulders(v,p:Dictionary,physical:float)->Array:
	var g=v.sim
	var candidates:Array=[]
	var cells:Array=g.map.area(p.keep,12)
	cells.sort_custom(func(a,b):return g.map.distance(a-p.keep)<g.map.distance(b-p.keep) or (g.map.distance(a-p.keep)==g.map.distance(b-p.keep) and (a.x<b.x or (a.x==b.x and a.y<b.y))))
	# Current exposed geometry only. Not a promise of affordability, route,
	# flag control, or legal build; no build_open/_build_site dry-run.
	for c:Vector2i in cells:
		if g.map.distance(c-p.keep)<g.map.keep_radius+2 or not current(v,c):continue
		var mask:Array=g.site_footprint("barracks",c,false)
		if not full(v,mask):continue
		if mask.any(func(q):return not g._free(q) or g.map.artery_cells.has(q) or g.live_flag_stock_at(q)):continue
		if not g._clears_home_drive(p,mask):continue
		var occupied:=false
		for actor:Dictionary in g.people.values():
			if actor.pos in mask and current(v,actor.pos) and actor.hp>0.:occupied=true;break
		if occupied:continue
		var separated:=true
		for old:Dictionary in candidates:
			if g.map.distance(c-old.center)<4:separated=false;break
		if not separated:continue
		var row:=item(str(c),facing_cell_box(v,mask),3./physical,"open-geometry")
		row["center"]=c;row["cells"]=mask.duplicate()
		candidates.append(row)
		if candidates.size()>=16:break
	return candidates
static func actual_console_controls(v,pad:float)->Array[Rect2]:
	var result:Array[Rect2]=OldFrame.controls(v,pad)
	for name_:String in ["TacticalLedgerFrame","TacticalCommandRail","TacticalContextStrip","ActualCommandPage"]:
		var c:=v.find_child(name_,true,false) as Control
		if is_instance_valid(c) and c.is_visible_in_tree() and c.get_global_rect().has_area():
			result.append(c.get_global_rect().grow(pad))
	return result
static func collect(v)->Dictionary:
	if not v.console_active or v.console_plan.is_empty() or v.staff_overview or not is_instance_valid(v.camera) or not v._lab_scope() or not v.lab_wide or not preload("res://frontier_v19_civic_crossroads_product_geometry_scope.gd").exact(v.sim) or v.sim.map.get_script()!=OpenMap or v.sim.map.mirror_layout_id!=OpenMap.OPENLANDS_IDS.get(v.sim.players.size()):return {}
	var g=v.sim;var p:Dictionary=g.players[v.seat]
	if p.hp<=0. or not current(v,p.keep) or not v.keep_views.has(v.seat):return {}
	var holder:Node3D=v.keep_views[v.seat];var real:=holder.get_node_or_null("LicensedCompleteCastle")
	if not is_instance_valid(real):return {}
	var keep_nodes:Array=[real]
	var court:=holder.get_node_or_null("OccupiedPaving")
	if is_instance_valid(court) and court.is_visible_in_tree():keep_nodes.append(court)
	var keep:=geometry(v,keep_nodes)
	if keep.is_empty():return {}
	var vp:Rect2=v.get_viewport().get_visible_rect()
	var sf:Vector2=v.get_viewport().get_stretch_transform().get_scale()
	var safe:=Console.safe_area(v)
	if v._css_battle_scope():
		var measured:Dictionary=v.regional_css_battle_metrics()
		if not measured.get("ok",false):return {}
		sf=measured.scale
		var inset:=Vector2(8.,8.)/sf
		var bounds:Rect2=measured.logical_bounds
		safe=Rect2(bounds.position+inset,bounds.size-inset*2.)
	var physical:=minf(absf(sf.x),absf(sf.y))
	if physical<.01:return {}
	var kb:Rect2=keep.box
	for l:Node in holder.find_children("*","Label3D",true,false):
		var label:=l as Label3D
		if not label.is_visible_in_tree() or label.font==null:continue
		var at:Vector2=v.camera.unproject_position(label.global_position)
		var ext:Vector2=(label.font.get_string_size(label.text,HORIZONTAL_ALIGNMENT_LEFT,-1,label.font_size)+Vector2.ONE*float(label.outline_size)*2.)*label.pixel_size*vp.size.y/v.camera.size
		kb=kb.merge(Rect2(at-ext*.5,ext))
	var required:Array=[item(-1,kb,5./physical,"keep")]
	var paid:Array=[]
	for i:int in g.sites.size():
		var s:Dictionary=g.sites[i]
		if s.owner!=v.seat or not current(v,s.pos):continue
		if not s.done or s.get("hp",1.)<=0. or s.get("ruined",false) or not v.facilities.has(i):continue
		var d:int=g.map.distance(s.pos-p.keep)
		if d>DISTRICT or not full(v,g.site_footprint(s.kind,s.pos,s.get("legacy_pad",false))):continue
		var node:Node3D=v.facilities[i].model
		if not is_instance_valid(node) or not node.is_visible_in_tree():continue
		var r:=geometry(v,[node])
		if r.is_empty():continue
		var row:=item(i,r.box,4./physical,s.kind);row["distance"]=d
		paid.append(row)
	paid.sort_custom(func(a,b):return a.distance<b.distance or (a.distance==b.distance and a.id<b.id))
	if paid.size()<2:return {}
	paid=paid.slice(0,MAX_SITES)
	required.append_array(paid)
	var actors:Array=[]
	for id:int in p.worker_ids+p.troop_ids:
		if not v.units.has(id):continue
		var a:Dictionary=g._actor(v.seat,id)
		if a.is_empty() or not current(v,a.pos) or g.map.distance(a.pos-p.keep)>DISTRICT:continue
		var n:Node3D=v.units[id]
		if not n.is_visible_in_tree():continue
		var at:Vector2=v.camera.unproject_position(n.global_position+Vector3.UP*.52)
		var row:=item(id,Rect2(at,Vector2.ZERO),6./physical,"actor");row["distance"]=g.map.distance(a.pos-p.keep);row["worker"]=a.kind=="worker"
		actors.append(row)
	actors.sort_custom(func(a,b):return a.distance<b.distance or (a.distance==b.distance and a.id<b.id))
	actors=actors.slice(0,MAX_ACTORS)
	if not actors.any(func(a):return a.worker):return {}
	required.append_array(actors)
	var stocks:Array=[]
	for id:int in p.stocks:
		var s:Dictionary=g.stock[id]
		if s.owner!=v.seat or not current(v,s.pos) or s.left<=0 or s.source>=0 or not v.resource_views.has(id):continue
		if not v.resource_views[id].any(func(a):return a is Node3D and a.is_visible_in_tree()):continue
		var row:=item(id,Rect2(v.camera.unproject_position(v.where(s.pos)),Vector2.ZERO),8./physical,"stock")
		row["material"]=int(s.kind);stocks.append(row)
	var open:=shoulders(v,p,physical)
	if stocks.size()<3 or open.size()<2:return {}
	return {"required":required,"paid":paid,"actors":actors,"stocks":stocks,"open":open,"center":vp.get_center(),"safe":safe.intersection(vp.grow(-5./physical)),"blocked":actual_console_controls(v,4./physical),"entry":v.where(p.entry),"physical":physical}
static func projected(row:Dictionary,center:Vector2,ratio:float,shift:Vector2)->Rect2:
	return OldFrame.projected(row,center,ratio,shift)
static func exposed(rows:Array,d:Dictionary,ratio:float,shift:Vector2)->Array:
	return rows.filter(func(r):return OldFrame.fits(projected(r,d.center,ratio,shift),d.safe,d.blocked))
static func material_set(rows:Array)->Dictionary:
	var result:Dictionary={}
	for r:Dictionary in rows:result[r.material]=true
	return result
static func access(d:Dictionary)->Dictionary:
	# Actual current camera, not the entry-centered reference used for stock retention.
	if d.is_empty():return {}
	var paid:=exposed(d.paid,d,1.,Vector2.ZERO)
	var actors:=exposed(d.actors,d,1.,Vector2.ZERO)
	var stocks:=exposed(d.stocks,d,1.,Vector2.ZERO)
	var pair:=_open_pair(exposed(d.open,d,1.,Vector2.ZERO))
	return {"keep":exposed([d.required[0]],d,1.,Vector2.ZERO).size()==1,"paid":paid.map(func(r):return r.id),"actors":actors.map(func(r):return r.id),"stock":stocks.map(func(r):return r.id),"materials":material_set(stocks).keys(),"open":pair.map(func(r):return r.center),"all_required":exposed(d.required,d,1.,Vector2.ZERO).size()==d.required.size()}
static func _open_pair(rows:Array)->Array:
	# Independently usable, nonoverlapping exposed physical shoulders.
	for a:Dictionary in rows:
		for b:Dictionary in rows:
			if a.id==b.id:continue
			if not a.cells.any(func(c):return c in b.cells):return [a,b]
	return []
static func _rank(candidate:Dictionary,best:Dictionary)->bool:
	# Once all required true geometry and three materials fit, favor more
	# closer detail after minimum stock and shoulder guard; then more stock.
	if best.is_empty():return true
	if candidate.size!=best.size:return candidate.size<best.size
	if candidate.stocks.size()!=best.stocks.size():return candidate.stocks.size()>best.stocks.size()
	return candidate.cost<best.cost
static func plan(v)->Dictionary:
	var d:=collect(v)
	if d.is_empty() or d.blocked.is_empty():return {"qualified":false,"reason":"developed current visible settlement geometry unavailable"}
	var cam:Camera3D=v.camera;var origin:Vector3=v.focus
	var p0:Vector2=cam.unproject_position(origin)
	var xaxis:Vector2=cam.unproject_position(origin+Vector3.RIGHT)-p0
	var zaxis:Vector2=cam.unproject_position(origin+Vector3.BACK)-p0
	var det:=xaxis.cross(zaxis)
	if absf(det)<.00001:return {"qualified":false,"reason":"camera projection unavailable"}
	var to_entry:Vector3=d.entry-origin
	var entry_shift:Vector2=-xaxis*to_entry.x-zaxis*to_entry.z
	# Reference stock accessibility at a regular strategic31 centered on
	# own entry, not necessarily the user's current remote camera.
	var base_ratio:=cam.size/31.
	var base_stock:=exposed(d.stocks,d,base_ratio,entry_shift*base_ratio)
	var required_count:=maxi(3,maxi(ceili(base_stock.size()*.75),ceili(exposed(d.stocks,d,1.,Vector2.ZERO).size()*.75)))
	var best:Dictionary={}
	for size:float in SIZES:
		var ratio:=cam.size/size
		var shift0:=entry_shift*ratio
		var group:Rect2=projected(d.required[0],d.center,ratio,shift0)
		for row:Dictionary in d.required:group=group.merge(projected(row,d.center,ratio,shift0))
		var low:Vector2=d.safe.position-group.position;var high:Vector2=d.safe.end-group.end
		if low.x>high.x or low.y>high.y:continue
		# One bounded 11x11 screen search at each legal orthographic size.
		# Deterministic grid includes zero, center and outer feasible edges.
		var xs:Array=[low.x,high.x,clampf(0.,low.x,high.x)]
		var ys:Array=[low.y,high.y,clampf(0.,low.y,high.y)]
		for i:int in range(1,9):
			xs.append(lerpf(low.x,high.x,float(i)/9.));ys.append(lerpf(low.y,high.y,float(i)/9.))
		var xx:=xaxis*ratio;var zz:=zaxis*ratio;var determinant:=xx.cross(zz)
		for x:float in xs:
			for y:float in ys:
				var adjust:=Vector2(x,y);var shift:=shift0+adjust
				if exposed(d.required,d,ratio,shift).size()!=d.required.size():continue
				var delta:=Vector3((-adjust).cross(zz)/determinant,0.,xx.cross(-adjust)/determinant)
				var f:Vector3=d.entry+delta
				if delta.length()>MAX_SHIFT or absf(f.x)>v.sim.map.radius*v.CELL or absf(f.z)>v.sim.map.radius*v.CELL:continue
				var stocks:=exposed(d.stocks,d,ratio,shift)
				if stocks.size()<required_count or material_set(stocks).size()<3:continue
				var open:=_open_pair(exposed(d.open,d,ratio,shift))
				if open.size()!=2:continue
				var candidate:Dictionary={"qualified":true,"size":size,"focus":f,"stocks":stocks.map(func(r):return r.id),"paid":d.paid.map(func(r):return r.id),"actors":d.actors.map(func(r):return r.id),"open":open.map(func(r):return r.center),"cost":delta.length_squared(),"base_stock_count":base_stock.size()}
				if _rank(candidate,best):best=candidate
	if best.is_empty():return {"qualified":false,"reason":"no lens preserves paid district, actors, materials and two exposed open shoulders"}
	var before:=access(d)
	# Do not enlarge or pan a user's already complete readable district unless
	# the resulting view actually restores missing stock/material or shoulders.
	var no_gain:bool=before.all_required and before.materials.size()==3 and before.open.size()==2 and before.stock.size()>=best.stocks.size() and best.size>=cam.size
	if no_gain:return {"qualified":false,"reason":"current camera already preserves the complete district; no extra readable detail","before_access":before}
	best["before_access"]=before
	return best
static func verify(v,p:Dictionary)->bool:
	var d:=collect(v)
	if d.is_empty() or exposed(d.required,d,1.,Vector2.ZERO).size()!=d.required.size():return false
	var stocks:=exposed(d.stocks,d,1.,Vector2.ZERO)
	if stocks.map(func(r):return r.id)!=p.stocks or material_set(stocks).size()!=3:return false
	for cell:Vector2i in p.open:
		if not exposed(d.open,d,1.,Vector2.ZERO).any(func(r):return r.center==cell):return false
	return d.paid.map(func(r):return r.id)==p.paid and d.actors.map(func(r):return r.id)==p.actors
