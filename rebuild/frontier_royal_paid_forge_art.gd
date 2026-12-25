extends RefCounted
## Royal-only presentational workshop body. Price, construction, footprint,
## AI, save/codec, targeting and other facilities retain their original model.
## Query is exact current visible authored triangle geometry; no empty halo.
const SOURCE=preload("res://art/settlement/r090-cc0-forge-calibrated.res")
const Prior=preload("res://frontier_v9_r042b_workshop_query.gd")
const Finish=preload("res://frontier_v9_r041_district_finish.gd")
const ROLE_HALF:=Vector2(1.84,1.21)
const SCALE:=.33
const NAME:="RoyalPaidForgeBody"
const EPS_FORCE:=0.0002
static var chunks:Array=[]
static var valid_source:=false
static func ready()->bool:
	if valid_source:return true
	if SOURCE.get_surface_count()!=16:return false
	var faces:=SOURCE.get_faces()
	if faces.size()!=6480*3:return false
	for i:int in SOURCE.get_surface_count():
		var m:=SOURCE.surface_get_material(i) as StandardMaterial3D
		if m==null:return false
		if m.albedo_texture!=null and (not m.normal_enabled or m.normal_texture==null):return false
	var pending:Array=[]
	for start:int in range(0,faces.size(),96):
		var end:=mini(start+96,faces.size());var bound:=AABB(faces[start],Vector3.ZERO)
		for i:int in range(start+1,end):bound=bound.expand(faces[i])
		pending.append({"bounds":bound.grow(EPS_FORCE),"faces":faces.slice(start,end)})
	chunks=pending;valid_source=true
	return true
static func eligibility(view,id:int)->Node3D:
	if not view._r040_scope() or not view._lab_scope() or view.staff_overview or view.title_active or id<0 or id>=view.sim.sites.size() or not view.facilities.has(id):return null
	var s:Dictionary=view.sim.sites[id]
	if s.owner!=view.seat or s.kind!="siege_workshop" or not s.done or s.hp<=0. or s.get("ruined",false) or view.sim.players[s.owner].team!=0:return null
	for c:Vector2i in view.sim.site_footprint(s.kind,s.pos,s.get("legacy_pad",false)):
		if not view.visible_now(c) or not view.sim._visible(view.seat,c):return null
	var holder:Node3D=view.facilities[id].model
	if not is_instance_valid(holder) or not holder.is_visible_in_tree() or holder.get_child_count()<1:return null
	var body:=holder.get_child(0) as Node3D
	if not is_instance_valid(body) or body.scene_file_path!=Prior.ASSET or not body.is_visible_in_tree() or not body.get_meta("r041_active",false) or not body.scale.is_equal_approx(Finish.WORKSHOP_SCALE):return null
	return holder
static func fit(view,id:int,holder:Node3D,mesh:MeshInstance3D)->bool:
	var s:Dictionary=view.sim.sites[id]
	var mask:Array=view.sim.site_footprint(s.kind,s.pos,s.get("legacy_pad",false))
	var at:Vector3=view.where(s.pos)
	if not holder.position.is_equal_approx(at) or not holder.scale.is_equal_approx(Vector3.ONE) or not holder.rotation.is_equal_approx(Vector3.ZERO):return false
	# Full exact source bounding rectangle lies within preexisting role
	# rectangle. Actual footprint uses the symmetric union of this rectangle.
	var box:=mesh.mesh.get_aabb()
	var p0:=mesh.transform*box.position;var p1:=mesh.transform*box.end
	if maxf(absf(p0.x),absf(p1.x))>ROLE_HALF.x or maxf(absf(p0.z),absf(p1.z))>ROLE_HALF.y:return false
	for surface:int in SOURCE.get_surface_count():
		var a:Array=SOURCE.surface_get_arrays(surface)
		var p:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX]
		if ix.is_empty():return false
		for k:int in range(0,ix.size(),3):
			var x:Vector3=mesh.transform*p[ix[k]];var y:Vector3=mesh.transform*p[ix[k+1]];var z:Vector3=mesh.transform*p[ix[k+2]]
			for q:Vector3 in [x,y,z,(x+y)*.5,(y+z)*.5,(z+x)*.5,(x+y+z)/3.]:
				if view.cell_at(at+q) not in mask:return false
	return true
static func mount(view,id:int,holder:Node3D)->bool:
	if not ready() or holder.get_child_count()!=1:return false
	var old:Node3D=holder.get_child(0)
	var nodes:Array=old.find_children("*","MeshInstance3D",true,false)
	var previous:Array=[];var faces:=0
	for n:MeshInstance3D in nodes:
		if n.mesh==null:continue
		faces+=n.mesh.get_faces().size()
		previous.append({"mesh":n,"layers":n.layers,"shadow":n.cast_shadow})
	if faces!=2053*3 or previous.is_empty():return false
	var mesh:=MeshInstance3D.new();mesh.name=NAME;mesh.mesh=SOURCE
	var bb:=SOURCE.get_aabb();var center:=bb.get_center();center.y=bb.position.y
	mesh.scale=Vector3.ONE*SCALE;mesh.position=-center*SCALE
	mesh.layers=previous[0].layers;mesh.cast_shadow=previous[0].shadow
	if not fit(view,id,holder,mesh):mesh.free();return false
	for row:Dictionary in previous:
		row.mesh.layers=0;row.mesh.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	holder.add_child(mesh)
	view.royal_forge_rows[id]={"holder":holder,"prior":old,"body":mesh,"previous":previous}
	return true
static func release_id(view,id:int):
	if not view.royal_forge_rows.has(id):return
	var row:Dictionary=view.royal_forge_rows[id];view.royal_forge_rows.erase(id)
	for r:Dictionary in row.previous:
		if is_instance_valid(r.mesh):r.mesh.layers=r.layers;r.mesh.cast_shadow=r.shadow
	var mesh:MeshInstance3D=row.body
	if is_instance_valid(mesh):
		mesh.hide()
		if mesh.get_parent()!=null:mesh.get_parent().remove_child(mesh)
		mesh.queue_free()
static func release(view):
	for id:int in view.royal_forge_rows.keys():release_id(view,id)
static func release_invalid(view):
	for id:int in view.royal_forge_rows.keys():
		var row:Dictionary=view.royal_forge_rows[id]
		if not is_instance_valid(row.holder) or eligibility(view,id)!=row.holder or not is_instance_valid(row.body) or not row.body.is_visible_in_tree():release_id(view,id)
static func present(view):
	release_invalid(view)
	if not view._r040_scope() or view.staff_overview:return
	for id:int in view.facilities:
		if view.royal_forge_rows.has(id):continue
		var holder:=eligibility(view,id)
		if holder!=null:mount(view,id,holder)
static func active(view,id:int)->MeshInstance3D:
	if not view.royal_forge_rows.has(id):return null
	var row:Dictionary=view.royal_forge_rows[id]
	if not is_instance_valid(row.body) or not row.body.is_visible_in_tree() or row.body.layers==0 or eligibility(view,id)!=row.holder:return null
	return row.body
static func segment(mesh:MeshInstance3D,from:Vector3,to:Vector3)->bool:
	if not is_instance_valid(mesh) or not mesh.is_visible_in_tree() or mesh.layers==0 or mesh.mesh!=SOURCE or not ready():return false
	var a:=mesh.to_local(from);var b:=mesh.to_local(to)
	if SOURCE.get_aabb().grow(EPS_FORCE).intersects_segment(a,b)==null:return false
	var possible:Array=[]
	for chunk:Dictionary in chunks:
		if chunk.bounds.intersects_segment(a,b)==null:continue
		var ff:PackedVector3Array=chunk.faces
		for i:int in range(0,ff.size(),3):
			if Geometry3D.segment_intersects_triangle(a,b,ff[i],ff[i+1],ff[i+2])!=null:return true
		possible.append(ff)
	# Exact existing closed-edge numerical tolerance only, never a pick halo.
	for ff:PackedVector3Array in possible:
		for i:int in range(0,ff.size(),3):
			var bb:=AABB(ff[i],Vector3.ZERO).expand(ff[i+1]).expand(ff[i+2]).grow(EPS_FORCE)
			if bb.intersects_segment(a,b)==null:continue
			var p:=mesh.to_global(ff[i]);var q:=mesh.to_global(ff[i+1]);var r:=mesh.to_global(ff[i+2])
			if Prior.closed_edge_distance(from,to,p,q)<=Prior.CLOSED_EDGE_WORLD_METRES or Prior.closed_edge_distance(from,to,q,r)<=Prior.CLOSED_EDGE_WORLD_METRES or Prior.closed_edge_distance(from,to,r,p)<=Prior.CLOSED_EDGE_WORLD_METRES:return true
	return false
static func hit(view,id:int,ground:Vector3,ray:Vector3)->bool:
	var mesh:=active(view,id)
	if mesh==null:return false
	var s:Dictionary=view.sim.sites[id]
	if view.cell_at(ground) in view.sim.site_footprint(s.kind,s.pos,s.get("legacy_pad",false)):return true
	return segment(mesh,ground-ray*8.,ground)
static func markers(view):
	if view.staff_overview:return
	var bodies:Array[MeshInstance3D]=[]
	for id:int in view.royal_forge_rows:
		var body:=active(view,id)
		if body!=null:bodies.append(body)
	if bodies.is_empty():return
	var ray:Vector3=-view.camera.global_transform.basis.z
	for a:Dictionary in view.sim.people.values():
		if a.seat!=view.seat or a.hp<=0. or not view.units.has(a.id):continue
		var unit:Node3D=view.units[a.id]
		if not unit.is_visible_in_tree():continue
		var anchor:=unit.position+Vector3.UP*.52
		if not bodies.any(func(body):return segment(body,anchor-ray*8.,anchor)):continue
		if not view.own_keep_markers.has(a.id):
			var marker:=Label3D.new();marker.name="OwnOccludedKeepActor_%d"%a.id
			marker.text="◆";marker.billboard=BaseMaterial3D.BILLBOARD_ENABLED;marker.no_depth_test=true;marker.font=view.locale.body;marker.font_size=30;marker.pixel_size=.017
			marker.modulate=Color("#f6e6b2");marker.outline_size=4;view.world.add_child(marker);view.own_keep_markers[a.id]=marker
		var marker:Label3D=view.own_keep_markers[a.id];marker.position=anchor;marker.visible=true
