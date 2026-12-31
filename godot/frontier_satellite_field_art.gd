extends RefCounted
## Isolated resource art/interaction research. Actual model masks only.
## No owner/fog memory, no free stock, no AI or persistence.
const Satellite=preload("res://frontier_compact_satellite_match.gd")
const Geometry=preload("res://frontier_satellite_geometry_contract.gd")
const PhotoBerry=preload("res://frontier_realm_photo_berry.gd")
const PhotoOre=preload("res://frontier_realm_photo_ore.gd")
const NAMES=["糧食","木材","鐵礦"]
const Scope9=preload("res://frontier_compact_v9_scope.gd")
static func active(v)->bool:
	return Scope9.enabled() and v!=null and v.has_method("compact_v9_slot_active") and v.compact_v9_slot_active() and v.sim.get_script()==Satellite and v.sim.satellite_enabled()
static func is_field(v,id:int)->bool:
	return active(v) and v.sim.satellite_fields.has(id)
static func known(v,cell:Vector2i)->bool:
	return not v.staff_overview and v.visible_now(cell) and v.sim._visible(v.seat,cell)
static func center_known(v,id:int)->bool:
	return is_field(v,id) and known(v,v.sim.stock[id].pos)

# Fit each actual donor within a conservative circle inside the real
# square/hex cell. All shadow casting off; no canopy spill into hidden cells.
static func extent(piece:Node3D)->float:
	var result:=0.0
	for mesh:MeshInstance3D in piece.find_children("*","MeshInstance3D",true,false):
		if mesh.mesh==null:continue
		for i:int in 8:
			var d:Vector3=mesh.global_transform*mesh.get_aabb().get_endpoint(i)-piece.global_position
			result=maxf(result,Vector2(d.x,d.z).length())
	return result
static func fit(piece:Node3D,limit:float,wood:bool)->bool:
	var raw:=extent(piece)
	if raw<=.001:return false
	var scale_xy:=minf(1.,limit/raw)
	# A mature pine is naturally slender. Preserve more vertical silhouette
	# than crown width; food/ore use uniform scale to preserve donor shape.
	piece.scale=Vector3(scale_xy,maxf(scale_xy,.67) if wood else scale_xy,scale_xy)
	for mesh:MeshInstance3D in piece.find_children("*","MeshInstance3D",true,false):
		mesh.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return extent(piece)<=limit+.001
static func mount(v,pile:Dictionary,stock_art,grove_material:ShaderMaterial)->Node3D:
	if not is_field(v,pile.id):return null
	var g=v.sim;var mask:Array=g.map.stock_mask.get(pile.pos,[]).duplicate()
	if mask.is_empty():return null
	var root:=Node3D.new();root.name="SatelliteField%d"%pile.id;v.world.add_child(root);root.visible=false
	root.set_meta("satellite_node",pile.id)
	# Do not paint the physical footprint: leave the existing continuous
	# terrain visible. Actual collision remains the model's exact mask.
	# Scatter donors across the real cells, using a bounded stable ranking.
	# No extra ground decal, artificial rectangle or shadow into hidden cells.
	mask.sort_custom(func(a,b):var ka:int=posmod(hash(a-pile.pos),2147483647);var kb:int=posmod(hash(b-pile.pos),2147483647);return ka<kb if ka!=kb else (a.y<b.y if a.y!=b.y else a.x<b.x))
	var chosen:Array[Vector2i]=[pile.pos]
	var count:=mini(mask.size(),ceili(mask.size()*.72) if pile.kind==1 else ceili(mask.size()*.78) if pile.kind==0 else ceili(mask.size()*.67))
	for cell:Vector2i in mask:
		if chosen.size()>=count:break
		if cell!=pile.pos:chosen.append(cell)
	var pieces:Array=[]
	for cell:Vector2i in chosen:
		var seed:int=posmod(hash(cell-pile.pos),2147483647)
		var angle:=TAU*float(seed%257)/257.
		var offset:Vector3=Vector3(cos(angle),0.,sin(angle))*v.CELL*.055 if cell!=pile.pos else Vector3.ZERO
		var piece:=Node3D.new();piece.name="SatelliteFieldPiece";piece.position=v.where(cell)+offset;root.add_child(piece)
		var token:int=seed%3
		var donor:Node3D=null
		if pile.kind==1:
			donor=v.flora.tree(piece,Vector3.ZERO)
			if donor==null:donor=v.woodland.mount(piece,Vector3.ZERO,grove_material,hash(cell))
		else:
			donor=PhotoBerry.make(token,Vector3.ZERO) if pile.kind==0 else PhotoOre.make(token,Vector3.ZERO)
			if donor==null:donor=stock_art.make(pile.kind,token,Vector3.ZERO)
			if donor!=null:piece.add_child(donor)
		# The Flora donor's zero-local-position seed is otherwise identical.
		# Apply a stable yaw and vertical variation before conservative fit.
		if donor!=null and pile.kind==1:
			donor.rotation.y=angle
			donor.scale.y*=.86+.28*float(seed%19)/18.
		var fit_limit:float=v.CELL*(.44-.055 if cell!=pile.pos else .44)
		if donor==null or not fit(piece,fit_limit,pile.kind==1):
			piece.free();continue
		piece.set_meta("satellite_cell",cell);piece.set_meta("satellite_radius",extent(piece));piece.hide();pieces.append(piece)
	root.set_meta("satellite_pieces",pieces)
	return root

static func refresh_field(v,id:int,root:Node3D):
	if not is_instance_valid(root):return
	# Sight before current stock query; never expose hidden owner/quantity.
	var show:bool=center_known(v,id)
	if show:show=v.sim.stock[id].left>0
	root.visible=show
	for piece:Node3D in root.get_meta("satellite_pieces",[]):
		piece.visible=show and known(v,piece.get_meta("satellite_cell"))

static func pick(v,cell:Vector2i)->int:
	if not active(v) or not known(v,cell) or not v.sim._can_order(v.seat):return -1
	var best:=-1;var rank:=100
	for id:int in v.sim.satellite_fields:
		if not center_known(v,id):continue
		var pile:Dictionary=v.sim.stock[id]
		if pile.left<=0:continue
		var inside:bool=cell in v.sim.map.stock_mask.get(pile.pos,[])
		var perimeter:bool=cell in v.sim.satellite_contacts(id)
		if not inside and not perimeter:continue
		var score:int=v.sim.map.distance(cell-pile.pos)+(0 if inside else 20)
		if score<rank or (score==rank and id<best):rank=score;best=id
	return best

static func snapshot(v,id:int)->Dictionary:
	if not center_known(v,id) or not v.sim._can_order(v.seat):return {}
	var g=v.sim;var pile:Dictionary=g.stock[id]
	if pile.left<=0:return {}
	var data:Dictionary={"satellite":true,"id":id,"kind":pile.kind,"pos":pile.pos,"edge":1.,"assigned":0,"left":-1,"access":"據點未見"}
	# Do not disclose actual flag ownership/hostility or stock amount from
	# an unseen flag; its location is also not included in returned data.
	var flag:int=pile.source
	if flag<=0 or flag>=g.outposts.size() or not known(v,g.outposts[flag].pos):return data
	var owner:int=g.outposts[flag].owner
	if owner<0:
		data.left=pile.left;data.access="先佔領據點"
	elif owner==v.seat and pile.owner==v.seat:
		data.left=pile.left;data.access="選村民採集" if g._satellite_available(v.seat,id) else "據點暫不可採集"
		for worker:int in g.players[v.seat].worker_ids:
			var a:Dictionary=g.people[worker]
			if a.hp>0. and a.mode=="gather" and a.job==id:data.assigned+=1
	else:data.access="其他據點"
	return data
static func gather_click(v,id:int)->bool:
	if not center_known(v,id):return false
	var workers:Array=v.picked_units().filter(func(w):return not v.sim._actor(v.seat,w,true).is_empty())
	if workers.is_empty():return false
	var ordered:=0
	for w:int in workers:
		if v.player_gather(w,id):ordered+=1
	if ordered>0:
		v.status="村民已出發採集%s。"%NAMES[v.sim.stock[id].kind];v.compact_grid_after_order()
	else:
		var data:=snapshot(v,id)
		v.status=data.get("access","據點未見")+"。"
	# Consume only a visible field/perimeter click with actual worker intent;
	# failed neutral/contested gather must not become hidden fallback move.
	return true
