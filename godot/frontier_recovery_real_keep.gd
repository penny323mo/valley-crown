extends RefCounted
## Licensed complete authentic castle models, not procedural blocks.
## Vinish.Dev CC BY 4.0; Blender derived LOD and fitted in-world proportions.
const StoneForecourt=preload("res://frontier_realm_stone_forecourt.gd")
const TownCourt=preload("res://frontier_realm_town_court.gd")
const FILES=["res://art/strongholds/castle-keep-lod.glb","res://art/strongholds/desert-fortress-lod.glb"]
const ENSEMBLE_ENABLED:=true
const ENSEMBLE_MODULE_MASONRY:=true
const COMPOUND_LAYOUT_ENABLED:=true
const COMPOUND_LAYOUT:="res://art/strongholds/stone-keep-compound.glb"
const ENSEMBLE:="res://art/strongholds/stone-keep-ensemble.glb"
static var meshes:Dictionary={}
static var materials:Dictionary={}
static func attach(holder:Node3D,tint:Color,target_width:float=0.0,weathered:bool=false,stone_forecourt:bool=false,town_court:bool=false,town_budget_mode:String="off",facade:bool=false)->bool:
	var team:=1 if tint.r>tint.b else 0
	var candidate:=ENSEMBLE_ENABLED and team==0 and weathered and stone_forecourt
	var cache_key:=str(team)+ (":compound" if COMPOUND_LAYOUT_ENABLED else ":ensemble") if candidate else str(team)
	if town_court and candidate:
		if not TownCourt.build_cached(town_budget_mode):return false
		cache_key+=":authentic-town-court"
		if town_budget_mode!="off":cache_key+=":"+town_budget_mode
		meshes[cache_key]=TownCourt.result_mesh
	if not meshes.has(cache_key):
		var packed:=load((COMPOUND_LAYOUT if COMPOUND_LAYOUT_ENABLED else ENSEMBLE) if candidate else FILES[team]) as PackedScene
		if packed==null:return false
		var donor:=packed.instantiate()
		for node in donor.find_children("*","MeshInstance3D",true,false):
			if node.mesh!=null:meshes[cache_key]=node.mesh;break
		donor.free()
		if not meshes.has(cache_key):return false
	var mesh:Mesh=meshes[cache_key]
	var facade_active:bool=facade and candidate and town_court
	if candidate:
		if mesh.get_surface_count()<7:return false
		if mesh.surface_get_material(0)==null or mesh.surface_get_material(1)==null:return false
		if mesh.surface_get_material(0).resource_name!="Stone" or mesh.surface_get_material(1).resource_name!="Stone_Trim":return false
	var b:=mesh.get_aabb()
	var fitted:=Vector3(2.36,2.50,2.36) if team==0 else Vector3(2.28,2.12,2.28)
	if target_width>0.0:fitted*=target_width/fitted.x
	var scale_by:Vector3=fitted/b.size
	var center:=Vector3(b.get_center().x,b.position.y,b.get_center().z)
	var basis:=Basis.from_scale(scale_by)
	var real:=MeshInstance3D.new();real.name="LicensedCompleteCastle";real.mesh=mesh;real.transform=Transform3D(Basis.IDENTITY,Vector3.ZERO) if candidate else Transform3D(basis,-(basis*center))
	for i in mesh.get_surface_count():
		var original:=mesh.surface_get_material(i)
		if candidate and i>=7:
			if not ENSEMBLE_MODULE_MASONRY or not original is StandardMaterial3D or original.resource_name not in ["Castle_Stone","Castle_Dark"]:continue
			# Donor UVs retain their authored geometry; the raw source tiles repeat
			# 16–32x over compact modules and turn to averaged flat grey under mip.
			# Use the same actual qualified stone PBR as the main wall, calibrated to
			# the small module scale. Preserve iron, slate, dark openings untouched.
			var module_key:=cache_key+":module:"+original.resource_name+(":coherent-facade" if facade_active else "")
			if not materials.has(module_key):
				var masonry:=original.duplicate() as StandardMaterial3D
				if not StoneForecourt.stone_wall(masonry):real.free();return false
				masonry.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
				masonry.uv1_scale=Vector3.ONE*.8 # 1.25m physical tile, not source 16–32 microscopic repeats
				masonry.normal_scale=.27
				masonry.roughness=1.0;masonry.metallic_specular=.055
				if original.resource_name=="Castle_Dark":masonry.albedo_color=Color(.86,.82,.75)
				if facade_active and not StoneForecourt.facade_detail(masonry):real.free();return false
				materials[module_key]=masonry
			real.set_surface_override_material(i,materials[module_key])
			continue
		if original is StandardMaterial3D:
			var key:=cache_key+":"+str(i)+(":weathered" if weathered else "")+(":r102" if stone_forecourt else "")+(":coherent-facade" if facade_active and i==0 else "")
			if not materials.has(key):
				var m:=original.duplicate() as StandardMaterial3D
				m.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
				m.normal_scale=.24
				m.roughness_texture=null
				m.roughness=.90;m.metallic_specular=.08
				if weathered and i in [0,1]:
					var folder:="res://art/fort/textures/modular_fort_01_"
					var role:="wall" if i==0 else "trim"
					m.albedo_texture=load(folder+role+"_diff_1k.jpg")
					m.normal_enabled=true;m.normal_texture=load(folder+role+"_nor_gl_1k.jpg")
					m.normal_scale=.20
					m.albedo_color=(Color(1.24,1.22,1.16) if i==0 else Color(1.42,1.38,1.28)) if team==0 else (Color(1.41,1.20,.94) if i==0 else Color(1.49,1.33,1.06))
					m.uv1_triplanar=true;m.uv1_world_triplanar=true
					m.uv1_scale=Vector3.ONE*.30;m.uv1_triplanar_sharpness=5.
					m.roughness=.93;m.metallic_specular=.055
				# Preserve separate Ash sandstone, all trim/roof/wood surfaces and geometry.
				if stone_forecourt and weathered and team==0 and i==0:
					if not StoneForecourt.stone_wall(m):
						real.free();return false
				if facade_active and i==0 and not StoneForecourt.facade_detail(m):real.free();return false
				materials[key]=m
			real.set_surface_override_material(i,materials[key])
	holder.add_child(real)
	if facade_active:holder.set_meta("authentic_town_coherent_facade",true)
	if town_court and candidate:
		holder.set_meta("authentic_town_court_geometry",true)
		if town_budget_mode!="off":holder.set_meta("authentic_town_budget_mode",town_budget_mode)
	return true
