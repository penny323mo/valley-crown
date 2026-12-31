extends RefCounted
## Existing Tevy keep donor deck receives authentic licensed original
## Poly Haven coping/merlon and gate-arch trim surfaces. No extrusions,
## resculpt or newly merged topology. Keep original query/actors/fog.
const Source="res://art/fort/fort.gltf"
const SourceSHA="5ceb58cd2ca03b48a00645dd38bcfdf5d8db8050e7b4d86324a6379d956f098e"
# The complete glTF document has 22 mesh definitions, but its active
# scene deliberately includes only [1,2,6,12,17]. The exact cap node
# is #10, actually imported in the existing curtain donor's scene.
const CapSource="res://art/fort/fort_curtain.gltf"
const CapSourceSHA="4f371cb63a571edcf1dadd658b91f99ff511e7cd7f23554af387f9166ef133df"
const FortBin="res://art/fort/modular_fort_01.bin"
const FortBinSHA="de86e71af4cd5b37006914a8e7ae7de59b245b73364317f1886285a6aa797f57"
const R317PackedPins:Array[Dictionary]=[
	{"path":"res://art/fort/fort.gltf.import","sha":"a4619e32e4c43e415ce15d7068ff912f686c32bb79394b28cd0c578cca514fce"},
	{"path":"res://art/fort/fort_curtain.gltf.import","sha":"c7c18161793eae0fd5235a80d7f5b60bd7bf61559209a2598c83e7b3fc06a48b"},
	{"path":"res://.godot/imported/fort.gltf-10b00b4f73055382be6b469ca63b1565.scn","sha":"4bb64f2c5c2973733e3d0ab814ca52bf68b8980c39eb15b23dca0d46b00235a0"},
	{"path":"res://.godot/imported/fort_curtain.gltf-1e09bb48b6fc0b45091111b92ae75af8.scn","sha":"a64b4f6180101e79cee2b7e05ca957ea579230e4ae1e2612f1642c12f5f6b568"},
]
const Curtain=preload("res://frontier_realm_curtain_compound.gd")
const Precinct=preload("res://frontier_stronghold_precinct.gd")
const Occupancy=preload("res://frontier_team_role_occupancy.gd")
const Profile="vc-r306-authentic-six-keep-coping-arch/1"
var holder:Node3D
var parts:Array[MeshInstance3D]=[]
var material:StandardMaterial3D
var caps:Mesh
var gate:Mesh
var deck_support:Array=[]
var gate_support:Dictionary={}
var error:=""
var last_camera:=Transform3D.IDENTITY
var last_tick:int=-1
var safe:=false
var r317_source_auth:=false
func reset():
	if is_instance_valid(holder):holder.hide();holder.queue_free()
	holder=null;parts.clear();material=null;caps=null;gate=null;deck_support.clear();gate_support.clear();error="";last_tick=-1;last_camera=Transform3D.IDENTITY;safe=false;r317_source_auth=false
func hide():
	if is_instance_valid(holder):holder.hide()
	safe=false

func _source_support(keep)->bool:
	var rows:Array=[]
	var port:MeshInstance3D
	for n in keep.donor.find_children("*","MeshInstance3D",true,false):
		var node:=n as MeshInstance3D
		if node==null or node.mesh==null or node.mesh.get_surface_count()!=1:continue
		var m:=node.mesh.surface_get_material(0) as StandardMaterial3D
		if m==null:continue
		var a:Array=node.mesh.surface_get_arrays(0)
		var indices:PackedInt32Array=a[Mesh.ARRAY_INDEX]
		if m.resource_name=="dressed_l1" and indices.size()==6702*3:rows.append(node)
		if m.resource_name=="wood_l1" and indices.size()==180*3:port=node
	if rows.size()!=1 or port==null:return false
	var dressed:MeshInstance3D=rows[0]
	if keep.r296_dressed.get("mesh")!=dressed:return false
	var local:Transform3D=keep.donor.global_transform.affine_inverse()*dressed.global_transform
	var arr:Array=dressed.mesh.surface_get_arrays(0)
	var positions:PackedVector3Array=arr[Mesh.ARRAY_VERTEX];var ids:PackedInt32Array=arr[Mesh.ARRAY_INDEX]
	var areas:Dictionary={-1:0.,1:0.}
	var counts:Dictionary={-1:0,1:0}
	for i:int in range(0,ids.size(),3):
		var a:Vector3=local*positions[ids[i]];var b:Vector3=local*positions[ids[i+1]];var c:Vector3=local*positions[ids[i+2]]
		if absf(a.y-11.02)>.025 or absf(b.y-11.02)>.025 or absf(c.y-11.02)>.025:continue
		var side:int=1 if a.x>0. else -1
		var ok:=true
		for q:Vector3 in [a,b,c]:
			if q.x*side<7.98 or q.x*side>16.22 or q.z< -2.43 or q.z>-.67:ok=false
		if not ok:continue
		var area:float=absf(Vector2(b.x-a.x,b.z-a.z).cross(Vector2(c.x-a.x,c.z-a.z)))*.5
		areas[side]+=area;counts[side]+=1
	deck_support.clear()
	for side:int in [-1,1]:
		if counts[side]!=8 or areas[side]<13.5 or areas[side]>14.3:return false
		deck_support.append({"side":side,"source_top_y":11.02,"actual_flat_top_triangles":counts[side],"actual_source_deck_area":areas[side]})
	var port_transform:Transform3D=keep.donor.global_transform.affine_inverse()*port.global_transform
	var pb:AABB=port_transform*port.mesh.get_aabb()
	if pb.position.x< -2.0 or pb.end.x>2.0 or pb.size.x<3.2 or pb.position.z<9.90 or pb.end.z>10.50 or pb.position.y< -.1 or pb.end.y<4.7:return false
	gate_support={"actual_retained_portcullis_mesh":true,"actual_portcullis_aabb":[pb.position.x,pb.position.y,pb.position.z,pb.size.x,pb.size.y,pb.size.z],"actual_portcullis_triangles":180}
	return true

func _r317_auth_sources()->bool:
	if not OS.has_feature("web"):
		return FileAccess.get_sha256(Source)==SourceSHA and FileAccess.get_sha256(CapSource)==CapSourceSHA and FileAccess.get_sha256(FortBin)==FortBinSHA
	for pin:Dictionary in R317PackedPins:
		if not FileAccess.file_exists(pin.path) or FileAccess.get_sha256(pin.path)!=pin.sha:return false
	return true

func _extract(source:Node3D,name:String,mesh_name:String,expected:int,vertices:int,expected_position:Vector3,expected_size:Vector3)->Mesh:
	var node:=source.find_child(name,true,false) as MeshInstance3D
	if node==null or node.mesh==null or node.mesh.resource_name!=mesh_name or node.mesh.get_surface_count()!=2:return null
	# Select exact authored trim role; preserve every indexed source
	# vertex, tangent, normal, UV and triangle without a SurfaceTool/merge.
	var slot:=-1
	for i:int in range(2):
		var m:=node.mesh.surface_get_material(i) as StandardMaterial3D
		if m!=null and m.resource_name=="modular_fort_01_trim_1":slot=i
	if slot<0:return null
	var arr:Array=node.mesh.surface_get_arrays(slot)
	var idx:PackedInt32Array=arr[Mesh.ARRAY_INDEX]
	if idx.size()!=expected*3 or arr[Mesh.ARRAY_VERTEX].size()!=vertices or arr[Mesh.ARRAY_NORMAL].size()!=vertices or arr[Mesh.ARRAY_TANGENT].size()!=vertices*4 or arr[Mesh.ARRAY_TEX_UV].size()!=vertices:return null
	var result:=ArrayMesh.new()
	result.add_surface_from_arrays(node.mesh.surface_get_primitive_type(slot),arr)
	result.surface_set_material(0,node.mesh.surface_get_material(slot))
	if Curtain.triangle_count(result)!=expected or result.get_aabb().position.distance_to(expected_position)>.01 or result.get_aabb().size.distance_to(expected_size)>.01:return null
	return result

func _part(parent:Node3D,mesh:Mesh,dimensions:Vector3,centre:Vector3,yaw:float,name:String,layers:int)->MeshInstance3D:
	var n:=MeshInstance3D.new();n.mesh=mesh;n.name=name
	n.transform=Curtain.fit(mesh,dimensions,centre,yaw)
	n.layers=layers;n.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.set_surface_override_material(0,material)
	parent.add_child(n);parts.append(n)
	return n

func _aperture_clear(part:MeshInstance3D)->bool:
	# Exact source trim triangle projection must leave the old doorway's
	# conservative inner rectangle unoccluded. Native gate/query unchanged.
	var aperture:Array[Vector2]=[Vector2(-1.50,.35),Vector2(1.50,.35),Vector2(1.50,4.25),Vector2(-1.50,4.25)]
	var box:=Rect2(Vector2(-1.50,.35),Vector2(3.,3.90))
	var arr:Array=part.mesh.surface_get_arrays(0)
	var pp:PackedVector3Array=arr[Mesh.ARRAY_VERTEX];var ids:PackedInt32Array=arr[Mesh.ARRAY_INDEX]
	for i:int in range(0,ids.size(),3):
		var t:Array[Vector2]=[]
		for j:int in 3:
			var q:Vector3=part.transform*pp[ids[i+j]];t.append(Vector2(q.x,q.y))
		var rect:=Rect2(t[0],Vector2.ZERO).expand(t[1]).expand(t[2]).grow(.0001)
		if rect.intersects(box,true) and Occupancy.convex_overlap(t,aperture):return false
	return true

func _live_safe(v,keep)->bool:
	if not keep.current_visible_detail(v) or not keep._r263_current(v) or v.camera==null or parts.size()!=3 or keep.r296_dressed.is_empty():return false
	var current:StandardMaterial3D=keep.r296_dressed.material
	if current==null or material.albedo_texture!=current.albedo_texture or material.normal_texture!=current.normal_texture or material.ao_texture!=current.ao_texture or material.roughness_texture!=material.ao_texture:return false
	var footprint:Array=v.sim.civic_keep_footprint(v.seat)
	var ray:Vector3=-v.camera.global_transform.basis.z
	var base:Node3D=v.keep_views[v.seat]
	for part:MeshInstance3D in parts:
		if not is_instance_valid(part) or part.mesh not in [caps,gate] or part.layers!=keep.original_layers or part.cast_shadow!=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF or part.get_active_material(0)!=material:return false
		for corner:Vector3 in keep._corners(part.mesh.get_aabb()):
			var p:Vector3=part.to_global(corner)
			var local:Vector3=keep.original.to_local(p)
			# Keep inside the exact old native click/query AABB AND current
			# owned axial footprint; no newly clickable or occluding region.
			if not keep.OLD_BOUNDS.grow(.001).has_point(local):return false
			var cell:Vector2i=v.cell_at(p)
			if cell not in footprint or not keep._current_cell(v,cell) or v.camera.is_position_behind(p):return false
			var ground:Vector3=v.ground_on_screen(v.camera.unproject_position(p))
			if v.stronghold_at(v.cell_at(ground),ground,ray)!=v.seat:return false
		for a:Dictionary in v.sim.people.values():
			if v.sim.map.distance(a.pos-v.sim.players[v.seat].keep)>10 or not keep._current_cell(v,a.pos) or a.hp<=0. or not v.units.has(a.id):continue
			var u:Node3D=v.units[a.id]
			if not is_instance_valid(u) or not u.is_visible_in_tree():continue
			var at:Vector3=u.global_position+Vector3.UP*.52
			if part.mesh.get_aabb().intersects_segment(part.to_local(at),part.to_local(at-ray*10.))!=null and not Precinct.occludes_anchor(base,at,ray):return false
	return true

func tick(v,keep)->bool:
	if not keep.current_visible_detail(v) or not keep._r263_current(v) or keep.r296_dressed.is_empty():hide();return false
	if is_instance_valid(holder):
		if last_tick!=v.sim.ticks or not last_camera.is_equal_approx(v.camera.global_transform) or not safe:
			last_tick=v.sim.ticks;last_camera=v.camera.global_transform
			safe=_live_safe(v,keep);holder.visible=safe
		return false
	if not error.is_empty():return false
	if not _source_support(keep):error="actual Tevy deck or portcullis partition held";return false
	r317_source_auth=_r317_auth_sources()
	if not r317_source_auth:error="exact native raw or actual web packed fort source held";return true
	var cap_pack:=ResourceLoader.load(CapSource,"PackedScene") as PackedScene
	if cap_pack==null:error="original curtain cap donor unavailable";return true
	var cap_tree:=cap_pack.instantiate() as Node3D
	if cap_tree==null:error="original curtain cap scene unavailable";return true
	caps=_extract(cap_tree,"modular_fort_01_wall_thin_straight_04","fort_curtain_Plane_017",574,529,Vector3(.87896156,7.02776384,-.000541758),Vector3(1.66027188,1.57777166,7.41023922))
	cap_tree.free()
	if caps==null:error="exact imported curtain cap trim role/mesh/index/bounds held";return true
	var packed:=ResourceLoader.load(Source,"PackedScene") as PackedScene
	if packed==null:error="original fort gate donor unavailable";return true
	var tree:=packed.instantiate() as Node3D
	if tree==null:error="original fort gate scene unavailable";return true
	gate=_extract(tree,"wall_thin_gate_01","fort_Plane_019",984,910,Vector3(-.122194104,-.010690598,-.000541281),Vector3(2.66142559,8.61622620,7.41023731))
	tree.free()
	if gate==null:error="exact imported fort gate trim role/mesh/index/bounds held";return true
	var prior:=caps.surface_get_material(0) as StandardMaterial3D
	material=prior.duplicate() as StandardMaterial3D
	var existing:StandardMaterial3D=keep.r296_dressed.material
	if material==null or existing==null:error="actual original ashlar material unavailable";return true
	# Share the exact currently bound verified original 2K ashlar trio.
	# No texture decode, enlargement, fake stone or second cache.
	material.albedo_texture=existing.albedo_texture
	material.normal_texture=existing.normal_texture;material.normal_enabled=true
	material.roughness_texture=existing.roughness_texture;material.ao_texture=existing.ao_texture;material.ao_enabled=true
	material.roughness_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_GREEN;material.ao_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_RED
	if material.albedo_texture.get_size()!=Vector2(2048,2048) or material.normal_texture.get_size()!=Vector2(2048,2048) or material.ao_texture.get_size()!=Vector2(2048,2048) or material.roughness_texture!=material.ao_texture:error="exact live original 2K ashlar identities held";return true
	material.albedo_color=existing.albedo_color;material.metallic=0.;material.metallic_texture=null;material.roughness=1.;material.normal_scale=.40
	material.uv1_triplanar=true;material.uv1_world_triplanar=true;material.uv1_scale=Vector3.ONE*.8
	material.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	holder=Node3D.new();holder.name="R306AuthenticCopingAndGateTrim";holder.hide();keep.donor.add_child(holder)
	for side:float in [-1.,1.]:
		# Entire footprint of this actual cap stays on proven dressed deck,
		# opposite the existing authored merlons. No widened wall or tower.
		_part(holder,caps,Vector3(1.65,1.68,7.90),Vector3(side*12.10,11.021,-1.55),PI*.5,"AuthenticInnerCopingLeft" if side<0 else "AuthenticInnerCopingRight",keep.original_layers)
	var arch:=_part(holder,gate,Vector3(2.55,8.60,7.80),Vector3(0.,.02,11.020),-PI*.5,"AuthenticGateArchTrim",keep.original_layers)
	if not _aperture_clear(arch):
		holder.hide();holder.queue_free();holder=null;parts.clear();error="exact source arch would obscure retained doorway aperture";return true
	last_tick=v.sim.ticks;last_camera=v.camera.global_transform
	safe=_live_safe(v,keep);holder.visible=safe
	return true

func receipt(v,keep)->Dictionary:
	var actual:Array=[]
	if safe and is_instance_valid(holder) and holder.is_visible_in_tree() and _live_safe(v,keep):
		for part:MeshInstance3D in parts:
			actual.append({"name":String(part.name),"actual_source_role":part.mesh.surface_get_material(0).resource_name,"actual_source_surface_triangles":Curtain.triangle_count(part.mesh),"actual_shared_2k_masonry":[material.albedo_texture.get_width(),material.normal_texture.get_width(),material.ao_texture.get_width()]})
	return {"schema":Profile,"actual_current_parts":actual,"actual_total_source_triangles":2132 if actual.size()==3 else 0,"actual_source_deck_support":deck_support if actual.size()==3 else [],"actual_retained_gate_aperture":gate_support if actual.size()==3 else {},"original_native_query_unchanged":actual.size()==3,"actual_source_fort_sha256":SourceSHA if actual.size()==3 else "","actual_source_curtain_cap_sha256":CapSourceSHA if actual.size()==3 else "","actual_exact_source_authenticated":r317_source_auth,"error":error,"actual_current_safe":safe,"actual_raster_verified":false,"phone_verified":false}
