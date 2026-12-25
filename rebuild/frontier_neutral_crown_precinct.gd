extends RefCounted
## Original presentation from existing CC0 modular walls. No new collision, resource or claim rule.
const Fort=preload("res://frontier_realm_curtain_compound.gd")
const Stone=preload("res://frontier_realm_stone_forecourt.gd")
var coherent_finish:=true
const CELL=0.85
var rows:Array=[]
var failure:=""
var meshes:Dictionary={}
func _mesh(count:int)->ArrayMesh:
	if meshes.has(count):return meshes[count]
	var source:=load(Fort.DONOR) as PackedScene
	if source==null:failure="packed source missing";return null
	var node:=source.instantiate();var donor:Dictionary={}
	for name:String in [Fort.SIDE,Fort.BACK]:
		var part:=node.find_child(name,true,false) as MeshInstance3D
		if part==null or part.mesh==null:failure="mesh missing "+name;node.free();return null
		donor[name]=part.mesh
	node.free()
	var source_gate:=load("res://art/fort/fort.gltf") as PackedScene
	if source_gate==null:failure="missing authentic gate source";return null
	var gate_tree:=source_gate.instantiate();var gate:=gate_tree.find_child("wall_thin_gate_01",true,false) as MeshInstance3D
	if gate==null or gate.mesh==null:failure="missing authentic gate";gate_tree.free();return null
	donor["wall_thin_gate_01"]=gate.mesh;gate_tree.free()
	var length:float=4.25 if count==2 else 7.10
	# Authentic original arch with asymmetric adjacent wings. The cavity
	# remains real geometry, but a low collapsed threshold visibly closes it.
	var gate_width:=length*.43
	var parts:Array=[["wall_thin_gate_01",Vector3(1.35,3.15,gate_width),Vector3.ZERO,0.],[Fort.SIDE,Vector3(1.15,2.05,length*.29),Vector3(0.,0.,-length*.355),0.],[Fort.BACK,Vector3(1.10,1.38,length*.29),Vector3(0.,0.,length*.355),0.]]
	var builders:Dictionary={};var material_pairs:Dictionary={}
	for role:String in ["wall","trim"]:
		var tool:=SurfaceTool.new();tool.begin(Mesh.PRIMITIVE_TRIANGLES);builders[role]=tool
	for row:Array in parts:
		var part:Mesh=donor[row[0]];var tr:=Fort.fit(part,row[1],row[2],row[3]);var seen:Dictionary={}
		for i:int in part.get_surface_count():
			var m:=part.surface_get_material(i) as StandardMaterial3D;var role:=Fort.material_role(m)
			if role.is_empty() or seen.has(role) or m.albedo_texture==null or m.normal_texture==null:failure="material partition "+str(row[0])+" "+role;return null
			seen[role]=true;var pair:=[m.albedo_texture.resource_path,m.normal_texture.resource_path]
			var tool:SurfaceTool=builders[role]
			if not material_pairs.has(role):
				var finish:=_ruin_finish(m,role)
				if finish==null:failure="finish missing "+role;return null
				material_pairs[role]=pair;tool.set_material(finish)
			elif material_pairs[role]!=pair:failure="donor material pair mismatch "+str(row[0])+" "+role;return null
			tool.append_from(part,i,tr)
		if seen.size()!=2:failure="material count "+str(row[0]);return null
	var wall_tool:SurfaceTool=builders["wall"]
	var debris:=_rubble(gate_width)
	for mesh_part:Array in debris:
		wall_tool.append_from(mesh_part[0],0,mesh_part[1])
	var out:=ArrayMesh.new()
	for role:String in ["wall","trim"]:
		var tool:SurfaceTool=builders[role];tool.index();tool.commit(out)
	if out.get_surface_count()!=2 or Fort.triangle_count(out)>2550 or Fort.triangle_count(out)<2396:failure="actual mesh count "+str(Fort.triangle_count(out))+" surfaces "+str(out.get_surface_count());return null
	meshes[count]=out
	return out
func _accept(v,c:Vector2i)->bool:
	var m=v.sim.map;var gate:=mini(absi(c.x),absi(c.y))
	if m.hex:gate=mini(gate,absi(c.x+c.y))
	if m.distance(c)>=m.radius or absi(m.distance(c)-m.inner_ring)>2 or gate<=m.central_gate_half_width:return false
	var idx:int=m.index(c)
	if m.static_solid[idx]==0 or int(m.stock_cover.get(idx,0))>0 or m.artery_cells.has(c):return false
	for f:Dictionary in v.sim.outposts:
		if f.pos==c:return false
	for s:Dictionary in m.seats:
		if s.keep==c or c in s.yards:return false
	return true
func _touch(v,p:Vector3,found:Dictionary)->bool:
	# Both exact native ground selectors must authorize every sample.
	var c:Vector2i=v.cell_at(Vector3(p.x,0.,p.z));var terrain_cell:Vector2i=v.terrain_art._cell(Vector2(p.x,p.z))
	for q:Vector2i in [c,terrain_cell]:
		if not _accept(v,q):failure="unpaid/nonblocked/gate/stock/artery "+str(q);return false
		found[q]=true
	return true
func _fit(v,source:ArrayMesh,tr:Transform3D)->Array:
	var found:Dictionary={};var bounds:=source.get_aabb();var pad:=.08
	# Conservative full projected bounding rectangle lattice incl padded boundary.
	for ix:int in ceili((bounds.size.x+2.*pad)/.08)+1:
		for iz:int in ceili((bounds.size.z+2.*pad)/.08)+1:
			var local:=Vector3(bounds.position.x-pad+float(ix)*.08,0.,bounds.position.z-pad+float(iz)*.08)
			if not _touch(v,tr*local,found):return []
	# Every actual source transformed triangle vertex/edge/interior checked at <=.10m spacing.
	for surface:int in source.get_surface_count():
		var a:Array=source.surface_get_arrays(surface);var points:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var indices:PackedInt32Array=a[Mesh.ARRAY_INDEX] if a[Mesh.ARRAY_INDEX]!=null else PackedInt32Array();var count:int=indices.size() if not indices.is_empty() else points.size()
		for k:int in range(0,count,3):
			var p0:=tr*points[indices[k] if not indices.is_empty() else k];var p1:=tr*points[indices[k+1] if not indices.is_empty() else k+1];var p2:=tr*points[indices[k+2] if not indices.is_empty() else k+2]
			var steps:=maxi(1,ceili(maxf(p0.distance_to(p1),maxf(p1.distance_to(p2),p2.distance_to(p0)))/.10))
			for i:int in steps+1:
				for j:int in steps+1-i:
					if not _touch(v,p0+(p1-p0)*float(i)/steps+(p2-p0)*float(j)/steps,found):return []
	return found.keys()
func mount(v)->bool:
	if not rows.is_empty() or not is_instance_valid(v.world) or v.sim==null:return false
	var m=v.sim.map;var source:=_mesh(v.sim.players.size())
	if source==null:
		if failure=="":failure="licensed donor mesh unavailable"
		return false
	var prospective:Array=[];var all_cells:Dictionary={}
	var anchor_z:int=10 if v.sim.players.size()==2 else 12
	var canonical:Array=[Vector2i(m.inner_ring,-int(m.inner_ring/2))] if m.hex else [Vector2i(m.inner_ring,-anchor_z),Vector2i(m.inner_ring,anchor_z)]
	for turn:int in (6 if m.hex else 4):
		for anchor:Vector2i in canonical:
			var q:Vector2i=m.rotate(anchor,turn);var tangent:Vector2=m.world_position(m.rotate(Vector2i(0,1),turn),CELL).normalized();var tr:=Transform3D(Basis(Vector3.UP,atan2(tangent.x,tangent.y)),v.where(q)+Vector3.UP*.34)
			var cells:=_fit(v,source,tr)
			if cells.is_empty():return false
			for c:Vector2i in cells:
				if all_cells.has(c):failure="overlapping ruins "+str(c);return false
				all_cells[c]=true
			prospective.append({"anchor":q,"transform":tr,"cells":cells})
	# Commit only once every symmetric group really fits existing blocked geometry.
	for r:Dictionary in prospective:
		var n:=MeshInstance3D.new();n.name="NeutralCrownCollapsedGatehouse";n.mesh=source;n.transform=r.transform;n.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF;n.hide();v.world.add_child(n);r.node=n;rows.append(r)
	refresh(v,true);return true
func refresh(v,enabled:bool):
	for r:Dictionary in rows:
		var n:Node3D=r.node
		if not is_instance_valid(n):continue
		n.visible=enabled and not v.staff_overview and r.cells.all(func(c):return v.visible_now(c) and v.sim._visible(v.seat,c))
func release():
	for r:Dictionary in rows:
		var n:Node3D=r.node
		if is_instance_valid(n):n.hide();n.queue_free()
	rows.clear()

func _ruin_finish(original:StandardMaterial3D,role:String)->StandardMaterial3D:
	if original==null or not original.albedo_texture or not original.normal_texture:return null
	var m:=original.duplicate() as StandardMaterial3D
	if coherent_finish:
		if not Stone.stone_wall(m):return null
		m.uv1_triplanar=true;m.uv1_world_triplanar=true
		m.uv1_scale=Vector3.ONE*.44;m.uv1_triplanar_sharpness=5.
		m.normal_scale=.24 if role=="wall" else .16
		m.roughness=1.;m.metallic=0.;m.metallic_texture=null;m.metallic_specular=.045
		m.ao_light_affect=.35 if role=="wall" else .29
		m.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
		m.albedo_color=Color(.81,.85,.89) if role=="wall" else Color(.68,.72,.77)
		return m
	m.roughness=1.;m.metallic=0.;m.metallic_specular=.065
	m.normal_enabled=true;m.normal_scale=.45
	m.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	return m

func _debris_mesh(size:Vector3,phase:int)->ArrayMesh:
	# Original authored, closed irregular rubble volume; no fake or detached art.
	# Six irregular ring points and asymmetric heights break rectangular silhouettes.
	var points=[Vector2(-.50,-.42),Vector2(-.18,-.50),Vector2(.48,-.34),Vector2(.50,.22),Vector2(.17,.50),Vector2(-.43,.35)]
	var levels=[.65,.95,.72,.52,.82,.62]
	var bottom:Array[Vector3]=[];var top:Array[Vector3]=[]
	for i in 6:
		var p:Vector2=points[i]
		bottom.append(Vector3(p.x*size.x,0.,p.y*size.z))
		top.append(Vector3((p.x+sin(float(i+phase)*2.1)*.035)*size.x,levels[(i+phase)%6]*size.y,(p.y+cos(float(i+phase)*2.1)*.035)*size.z))
	var roof:=Vector3(0.,size.y*.86,0.)
	var floor:=Vector3.ZERO
	var st:=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 6:
		var j:=(i+1)%6
		_debris_tri(st,bottom[i],top[i],top[j],false)
		_debris_tri(st,bottom[i],top[j],bottom[j],false)
		_debris_tri(st,roof,top[j],top[i],true)
		_debris_tri(st,floor,bottom[i],bottom[j],true)
	st.generate_normals();st.generate_tangents()
	return st.commit()
func _debris_tri(st:SurfaceTool,a:Vector3,b:Vector3,c:Vector3,roof:bool):
	var normal:Vector3=(b-a).cross(c-a).normalized()
	for p:Vector3 in [a,b,c]:
		var uv:=Vector2(p.x,p.z) if roof else Vector2(p.z if absf(normal.x)>absf(normal.z) else p.x,p.y)
		st.set_uv(uv/2.33);st.add_vertex(p)
func _rubble(w:float)->Array:
	var width:=w*.56
	return [[_debris_mesh(Vector3(1.32,1.10,width),0),Transform3D(Basis(),Vector3(.04,0.,0.))],[_debris_mesh(Vector3(.88,.66,w*.25),2),Transform3D(Basis(Vector3.UP,.32),Vector3(.45,0.,-w*.24))],[_debris_mesh(Vector3(.75,.79,w*.23),4),Transform3D(Basis(Vector3.UP,-.25),Vector3(-.46,0.,w*.23))]]
