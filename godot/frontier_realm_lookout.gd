extends RefCounted
## Original whole Vinish.Dev RTS Watchtower CC BY4 (licensed donor, exact
## original GLB); exclude only display dirt/grass, not structure. Uniform
## fit to the paid 1.70m physical role; no collider, vision or gameplay.
const FILE="res://art/settlement/realm-lookout.glb"
const SCALE:=0.296
const BASE_Y:=0.25
const SLATE="res://art/strongholds/castle-keep-lod_slate.jpg"
const SLATE_NORMAL="res://art/strongholds/castle-keep-lod_slate_normal.jpg"
const CLAY="res://art/settlement/barracks_tiles.jpg"
const CLAY_NORMAL="res://art/settlement/barracks_tiles_normal.jpg"
const TINTS=[Color("#71a8bb"),Color("#ca7266")]
static var retained: ArrayMesh
static var material_names:Array[String]=[]
static var surface_faces:Array[Dictionary]=[]
static var finish_cache:Dictionary={}
static var texture_cache:Dictionary={}

static func prepare()->bool:
	if retained!=null:return true
	var packed:=load(FILE) as PackedScene
	if packed==null:return false
	var root:=packed.instantiate()
	var source:Mesh=null
	for node in root.find_children("*","MeshInstance3D",true,false):
		if node.mesh!=null:source=node.mesh;break
	if root is MeshInstance3D:source=root.mesh
	if source==null:root.free();return false
	var body:=ArrayMesh.new()
	for i in source.get_surface_count():
		var mat:=source.surface_get_material(i) as StandardMaterial3D
		if mat==null:root.free();return false
		var name:String=mat.resource_name
		if name in ["Ground_Dirt","Grass"]:continue
		var arr:Array=source.surface_get_arrays(i)
		body.add_surface_from_arrays(source.surface_get_primitive_type(i),arr)
		body.surface_set_material(body.get_surface_count()-1,mat)
		material_names.append(name)
		var verts:PackedVector3Array=arr[Mesh.ARRAY_VERTEX]
		var inds:PackedInt32Array=arr[Mesh.ARRAY_INDEX]
		var faces:=PackedVector3Array();var bounds:=AABB(verts[0],Vector3.ZERO)
		for a:Vector3 in verts:bounds=bounds.expand(a)
		if inds.is_empty():faces=verts
		else:
			for j:int in inds:faces.append(verts[j])
		surface_faces.append({"bounds":bounds,"faces":faces})
	root.free()
	if material_names.size()!=10 or not material_names.has("Masonry") or not material_names.has("Roof_Team") or not material_names.has("Team_Blue"):
		material_names.clear();surface_faces.clear();return false
	retained=body
	return true

## Existing clay donor texture was imported without mipmaps; use an isolated
## generated copy for this new art only, never mutate another building's
## shared imported CPU image. Geometry and base-level texels unchanged.
static func local_mipped(texture:Texture2D,normal:bool=false)->Texture2D:
	if texture==null:return null
	var im:Image=texture.get_image()
	if im.has_mipmaps():return texture
	var key:=texture.resource_path+str(normal)
	if texture_cache.has(key):return texture_cache[key]
	var copy:=im.duplicate() as Image
	if copy.generate_mipmaps(normal)!=OK:return null
	var derived:=ImageTexture.create_from_image(copy);derived.set_meta("realm_source",texture.resource_path)
	texture_cache[key]=derived
	return derived

static func texture_source(texture:Texture2D)->String:
	return str(texture.get_meta("realm_source",texture.resource_path)) if texture!=null else ""

static func attach(holder:Node3D,team:int)->bool:
	if holder==null or team not in [0,1] or not prepare():return false
	var real:=MeshInstance3D.new();real.name="LicensedLookoutBody";real.mesh=retained
	real.scale=Vector3.ONE*SCALE;real.position.y=-BASE_Y*SCALE
	for i in retained.get_surface_count():
		var key:=str(team)+":"+str(i)
		if not finish_cache.has(key):
			var m:=retained.surface_get_material(i).duplicate() as StandardMaterial3D
			m.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
			m.metallic_specular=.08;m.normal_scale=.28
			var material_name:=material_names[i]
			if material_name=="Roof_Team":
				m.albedo_texture=local_mipped(load(SLATE if team==0 else CLAY) as Texture2D)
				m.normal_texture=local_mipped(load(SLATE_NORMAL if team==0 else CLAY_NORMAL) as Texture2D,true)
				if m.albedo_texture==null or m.normal_texture==null:real.free();return false
				m.albedo_color=Color(.78,.86,.91) if team==0 else Color(.87,.78,.65)
				m.normal_enabled=true;m.roughness=.91;m.metallic=0.;m.metallic_specular=.06
			elif material_name=="Team_Blue":
				m.albedo_color=TINTS[team]*.78;m.albedo_color.a=1.
			elif material_name=="Masonry":
				m.albedo_color=Color(.91,.93,.94) if team==0 else Color(1.,.88,.73)
			finish_cache[key]=m
		real.set_surface_override_material(i,finish_cache[key])
	holder.add_child(real)
	return true

static func mesh_node(holder:Node3D)->MeshInstance3D:
	if holder==null:return null
	return holder.get_node_or_null("LicensedLookoutBody") as MeshInstance3D

## Exact retained structure triangles: do not treat open ladder/braces as
## an opaque full AABB. Only caller-visible paid towers may be queried.
static func segment_hit(holder:Node3D,a:Vector3,b:Vector3)->bool:
	var m:=mesh_node(holder)
	if m==null or not holder.visible or not m.visible:return false
	var lo:=m.to_local(a);var hi:=m.to_local(b)
	if m.mesh.get_aabb().intersects_segment(lo,hi)==null:return false
	for record:Dictionary in surface_faces:
		var bound:AABB=record.bounds
		if bound.grow(.0001).intersects_segment(lo,hi)==null:continue
		var triangles:PackedVector3Array=record.faces
		for i in range(0,triangles.size(),3):
			if Geometry3D.segment_intersects_triangle(lo,hi,triangles[i],triangles[i+1],triangles[i+2])!=null:return true
	return false

static func hit(holder:Node3D,ground:Vector3,ray:Vector3)->bool:
	return segment_hit(holder,ground-ray*10.,ground)

static func occludes(holder:Node3D,head:Vector3,ray:Vector3)->bool:
	return segment_hit(holder,head,head-ray*10.)
