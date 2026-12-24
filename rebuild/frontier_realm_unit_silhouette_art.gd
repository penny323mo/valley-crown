extends RefCounted
## Independent visual role refinement. Exact user model/state/scale and fog unchanged.
const Gear=preload("res://frontier_realm_silhouette_gear.gd")
const R131=preload("res://frontier_realm_unit_role_art.gd")
const WOOL=["res://art/frontier_donor/r133-neutral-wool-wardens.png","res://art/frontier_donor/r133-neutral-wool-riders.png"]
const ACCENT=[Color("#596c70"),Color("#80533b")]
static var materials:Dictionary={}
static func quiet(src:StandardMaterial3D,team:int,style:String)->StandardMaterial3D:
	var key:Array=[src.get_instance_id(),team,style]
	if materials.has(key):return materials[key]
	var m:=src.duplicate() as StandardMaterial3D
	m.rim_enabled=src.metallic>=.22;m.rim=.10 if m.rim_enabled else 0.;m.rim_tint=.10
	if style=="wool":
		m.albedo_texture=load(WOOL[team]) as Texture2D
		if m.albedo_texture==null:return src
	elif style=="accent":m.albedo_color=ACCENT[team]
	materials[key]=m;return m
static func apply(actor:Node3D,role:String,team:int,weathered:bool=false):
	if role not in ["worker","spear","bow","horse"] or actor.has_meta("compact_silhouette_art"):return
	if not actor.has_meta("rig_mesh") and not actor.has_meta("mount_body"):return
	var wool:=0
	for child in actor.find_children("*","MeshInstance3D",true,false):
		var render:=child as MeshInstance3D
		if render.mesh==null or render.mesh is TorusMesh:continue
		if render.material_override!=null:
			var mat:=render.material_override as StandardMaterial3D
			if mat!=null and mat.shading_mode!=BaseMaterial3D.SHADING_MODE_UNSHADED and mat.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED:render.material_override=quiet(mat,team,"quiet")
			continue
		for i in render.mesh.get_surface_count():
			var mat:=render.get_active_material(i) as StandardMaterial3D
			if mat==null or mat.shading_mode==BaseMaterial3D.SHADING_MODE_UNSHADED or mat.transparency!=BaseMaterial3D.TRANSPARENCY_DISABLED:continue
			var style:="quiet"
			if role=="worker" and actor.has_meta("licensed_farmer") and render.skin!=null and i==0 and R131.exact_farmer(mat.albedo_texture):style="wool"
			elif role in ["spear","bow"] and render.skin!=null and mat.albedo_texture==null and (mat.resource_name=="team_blue" or Vector3(mat.albedo_color.r-.058,mat.albedo_color.g-.110,mat.albedo_color.b-.150).length()<.015):style="accent"
			var result:=quiet(mat,team,style)
			if result!=mat:
				render.set_surface_override_material(i,result)
				if style=="wool":wool+=1
	if role=="worker":
		if wool!=1 or not Gear.attach_farmer_pack(actor,weathered):push_warning("R133 true native wool/pack fit not fully available")
	if role=="horse":R131.add_drape(actor,team)
	actor.set_meta("silhouette_wool_surfaces",wool)
	actor.set_meta("compact_silhouette_art",true)
	if weathered:actor.set_meta("compact_weathered_role",true)
