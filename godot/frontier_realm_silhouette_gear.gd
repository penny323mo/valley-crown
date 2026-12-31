extends RefCounted
## R133 independently gated authentic field props; no model/physics/camera state.
const Wardrobe=preload("res://frontier_equipment.gd")
const SHIELD="res://art/frontier_donor/r133-authentic-shield.glb"
const SHIELD_TONES=["res://art/frontier_donor/r133-shield-wardens.png","res://art/frontier_donor/r133-shield-riders.png"]
const STRAW="res://art/settlement/stable_hay.jpg"
const WEATHERED_REED="res://art/frontier_donor/r133c-weathered-reed.png"
const STRAW_NORMAL="res://art/settlement/stable_hay_normal.jpg"
static var shields:Dictionary={}
static var grip_mesh:ArrayMesh
static var strap_mesh:ArrayMesh
static var basket_material:StandardMaterial3D
static var reed_material:StandardMaterial3D

static func shield(team:int)->Mesh:
	if shields.has(team):return shields[team]
	var p:=load(SHIELD) as PackedScene
	if p==null:return null
	var source:=p.instantiate()
	var mesh:Mesh
	if source is MeshInstance3D:mesh=source.mesh
	else:
		for child in source.find_children("*","MeshInstance3D",true,false):
			if str(child.name)=="AuthenticCurvedShield":mesh=child.mesh;break
	if mesh==null or mesh.get_surface_count()!=3:source.free();return null
	var result:=mesh.duplicate() as ArrayMesh
	source.free()
	if result==null:return null
	var face:=0
	for i in result.get_surface_count():
		var original:=result.surface_get_material(i) as StandardMaterial3D
		if original==null:return null
		var mat:=original.duplicate() as StandardMaterial3D
		var tag:=original.resource_name.to_lower()
		if tag=="shield_c":
			mat.albedo_texture=load(SHIELD_TONES[team]) as Texture2D
			if mat.albedo_texture==null:return null
			face+=1
		mat.rim_enabled=false;mat.roughness=.86 if tag!="plate" else .72
		mat.metallic_specular=.08
		mat.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		result.surface_set_material(i,mat)
	if face!=1:return null
	shields[team]=result
	return result

static func tri(st:SurfaceTool,a:Vector3,b:Vector3,c:Vector3,color:Color):
	for p in [a,b,c]:st.set_color(color);st.add_vertex(p)
static func quad(st:SurfaceTool,a:Vector3,b:Vector3,c:Vector3,d:Vector3,color:Color):
	tri(st,a,b,c,color);tri(st,a,c,d,color)
static func part(st:SurfaceTool,at:Vector3,size:Vector3,tint:Color):
	var box:=BoxMesh.new();box.size=size;var rows:Array=box.surface_get_arrays(0);var pts:PackedVector3Array=rows[Mesh.ARRAY_VERTEX]
	for i in rows[Mesh.ARRAY_INDEX]:st.set_color(tint);st.add_vertex(pts[i]+at)
static func finish(st:SurfaceTool)->ArrayMesh:
	st.generate_normals();var m:=StandardMaterial3D.new();m.vertex_color_use_as_albedo=true;m.vertex_color_is_srgb=true;m.roughness=.94;m.metallic_specular=.08;m.cull_mode=BaseMaterial3D.CULL_DISABLED;st.set_material(m);st.index();return st.commit()

static func grip()->ArrayMesh:
	if grip_mesh!=null:return grip_mesh
	# Exact original physical Quaternius heater-shield handle/struts from
	# FrontierGuard, not a pretend new donor strap. Authentic plate backs up
	# to the old grip and plays the same actual prop_bone animation.
	var st:=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES)
	part(st,Vector3(.077,-.039,.017),Vector3(.151,.029,.035),Color("#493324"))
	for x in [-.010,.164]:part(st,Vector3(x,-.039,.071),Vector3(.035,.058,.116),Color("#635445"))
	grip_mesh=finish(st);return grip_mesh

static func straps()->ArrayMesh:
	if strap_mesh!=null:return strap_mesh
	var st:=SurfaceTool.new();st.begin(Mesh.PRIMITIVE_TRIANGLES)
	# Native farmer carries in +Z. The actual pack is on rear -Z,
	# with leather harness continuous from its near body to the shoulders/front.
	for side in [-1.,1.]:
		var p:Array=[Vector3(side*.10,-.065,-.30),Vector3(side*.135,.09,-.27),Vector3(side*.135,.23,-.25),Vector3(side*.13,.205,-.108),Vector3(side*.13,.175,.016),Vector3(side*.145,.095,.115),Vector3(side*.14,-.16,.112)]
		for i in range(p.size()-1):
			var width:=Vector3(.024,0.,0.)
			quad(st,p[i]-width,p[i]+width,p[i+1]+width,p[i+1]-width,Color("#66513a").darkened(.04*(i%2)))
	strap_mesh=finish(st);return strap_mesh

static func attach_farmer_pack(actor:Node3D,weathered:bool=false)->bool:
	if not actor.has_meta("licensed_farmer") or not actor.has_meta("rig_mesh"):return false
	var rig:=actor.get_meta("rig_mesh") as Node3D
	var skeletons:=rig.find_children("*","Skeleton3D",true,false)
	if skeletons.size()!=1:return false
	var sk:=skeletons[0] as Skeleton3D;var index:=sk.find_bone("Chest")
	if index<0:return false
	var rest:=sk.get_bone_global_rest(index)
	# Verified vendor rest y1.223,z-.0149 (allow importer resampling tolerance).
	if absf(rest.origin.y-1.223)>.025 or absf(rest.origin.z+.0149)>.025:return false
	var mesh:=Wardrobe.pack("basket",Color("#6b5e43"))
	if mesh==null:return false
	if basket_material==null:
		basket_material=mesh.surface_get_material(0).duplicate() as StandardMaterial3D
		if basket_material==null:return false
		basket_material.albedo_texture=load(STRAW) as Texture2D
		basket_material.normal_texture=load(STRAW_NORMAL) as Texture2D
		if basket_material.albedo_texture==null or basket_material.normal_texture==null:basket_material=null;return false
		basket_material.uv1_triplanar=true;basket_material.uv1_world_triplanar=false;basket_material.uv1_scale=Vector3.ONE*2.4
		basket_material.albedo_color=Color(1.15,1.08,.96);basket_material.normal_enabled=true;basket_material.normal_scale=.16;basket_material.roughness=.96;basket_material.metallic_specular=.05;basket_material.rim_enabled=false
	var chosen:Mesh=mesh;var chosen_material:=basket_material
	if weathered:
		chosen=Wardrobe.pack("basket",Color("#6b5e43"),true)
		if chosen==null:return false
		if reed_material==null:
			reed_material=basket_material.duplicate() as StandardMaterial3D
			reed_material.albedo_texture=load(WEATHERED_REED) as Texture2D
			if reed_material.albedo_texture==null:reed_material=null;return false
			reed_material.albedo_color=Color(.98,.99,1.0)
		chosen_material=reed_material
	var socket:=BoneAttachment3D.new();socket.name="NativeFarmerFittedWorkPack";socket.bone_name="Chest";sk.add_child(socket)
	var rest_basis:=rest.basis.orthonormalized().inverse()
	var pack:=MeshInstance3D.new();pack.name="RoundedWovenWorkPack";pack.mesh=chosen;pack.material_override=chosen_material
	# Source and native carry_walk hands are +Z (.354–.358 m).
	# The old front-facing basket enclosed both. Rotate original rounded mesh
	# to -Z, lift the shorter basket clear of the bent building hips, retain
	# broad woven width. Actual original GLB skin source checked all 256
	# samples, no head/limb/body vertices inside the conservative envelope.
	var rear:=Basis(Vector3.UP,PI)
	pack.transform=Transform3D(rest_basis*rear*Basis.from_scale(Vector3(.84,.58,.85)),rest_basis*Vector3(0.,.14,-.155))
	socket.add_child(pack)
	var bands:=MeshInstance3D.new();bands.name="FittedChestPackStraps";bands.mesh=straps();bands.basis=rest_basis;socket.add_child(bands)
	actor.set_meta("silhouette_farmer_pack",true)
	if weathered:actor.set_meta("silhouette_weathered_reed",true)
	return true
