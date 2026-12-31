extends RefCounted
## Isolated mature role art. No state, selection, camera, scale or simulation writes.
const FARMER_BASE_SHA:="45199bfe7fe34e0847c921698d35415921acc4023f01a95b58af4a4dd2fc0c56"
const CLOTH_PATHS:=["res://art/frontier_donor/wardens-cloth-albedo.png","res://art/frontier_donor/riders-cloth-albedo.png"]
const FIELD_TONE:=[Color("#547989"),Color("#9b5847")]
static var mats:Dictionary={}
static var atlas_ok:Dictionary={}
static var drapes:Dictionary={}

static func raw_sha(bytes:PackedByteArray)->String:
	var hash:=HashingContext.new()
	hash.start(HashingContext.HASH_SHA256)
	hash.update(bytes)
	return hash.finish().hex_encode()

static func exact_farmer(t:Texture2D)->bool:
	if t==null:return false
	var key:=t.get_instance_id()
	if atlas_ok.has(key):return bool(atlas_ok[key])
	var img:=t.get_image()
	var valid:=false
	if img!=null and img.get_size()==Vector2i(512,512):
		if not img.is_compressed() or img.decompress()==OK:
			img.clear_mipmaps()
			img.convert(Image.FORMAT_RGBA8)
			valid=raw_sha(img.get_data())==FARMER_BASE_SHA
	atlas_ok[key]=valid
	return valid

static func new_finish(previous:StandardMaterial3D,team:int,style:String)->StandardMaterial3D:
	var key:Array=[previous.get_instance_id(),team,style]
	if mats.has(key):return mats[key]
	var m:=previous.duplicate() as StandardMaterial3D
	# Universal white rim over pale field fabric is replaced by quiet role
	# material; steel retains a restrained edge, not glowing plastic outlines.
	m.rim_enabled=previous.metallic>=0.22
	m.rim=0.12 if m.rim_enabled else 0.0
	m.rim_tint=0.12
	if style=="heraldry":m.albedo_color=FIELD_TONE[team]
	elif style=="farmer":
		var atlas:=load(CLOTH_PATHS[team]) as Texture2D
		if atlas==null:return previous
		m.albedo_texture=atlas
	mats[key]=m
	return m

static func apply(actor:Node3D,role:String,team:int):
	if actor.has_meta("compact_role_art"):return
	if role not in ["worker","spear","bow","horse"] or team not in [0,1]:return
	if not actor.has_meta("rig_mesh") and not actor.has_meta("mount_body"):return
	var heraldry:=0
	var farmer:=0
	var finishes:=0
	for render in actor.find_children("*","MeshInstance3D",true,false):
		var mesh:=render as MeshInstance3D
		if mesh.mesh==null or mesh.mesh is TorusMesh:continue
		if mesh.material_override!=null:
			var old:=mesh.material_override as StandardMaterial3D
			if old!=null and old.shading_mode!=BaseMaterial3D.SHADING_MODE_UNSHADED and old.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED:
				mesh.material_override=new_finish(old,team,"quiet")
				finishes+=1
			continue
		for i in mesh.mesh.get_surface_count():
			var old:=mesh.get_active_material(i) as StandardMaterial3D
			if old==null or old.shading_mode==BaseMaterial3D.SHADING_MODE_UNSHADED or old.transparency!=BaseMaterial3D.TRANSPARENCY_DISABLED:continue
			var style:="quiet"
			if actor.has_meta("licensed_farmer") and mesh.skin!=null and i==0 and exact_farmer(old.albedo_texture):style="farmer"
			elif role in ["spear","bow"] and mesh.skin!=null and old.albedo_texture==null and (old.resource_name=="team_blue" or Vector3(old.albedo_color.r-.058,old.albedo_color.g-.110,old.albedo_color.b-.150).length()<.015):style="heraldry"
			var mat:=new_finish(old,team,style)
			if mat!=old:
				mesh.set_surface_override_material(i,mat)
				finishes+=1
				if style=="heraldry":heraldry+=1
				if style=="farmer":farmer+=1
	if role=="horse":add_drape(actor,team)
	actor.set_meta("compact_role_art",true)
	actor.set_meta("role_art_heraldic_surfaces",heraldry)
	actor.set_meta("role_art_farmer_surfaces",farmer)
	actor.set_meta("role_art_finish_surfaces",finishes)
	# The farmer proof is intentionally fail-closed if native texture bytes are not identical.
	# Existing material is retained; QA treats that as a failed open-art qualification.
	if actor.has_meta("licensed_farmer") and farmer!=1:push_warning("R131 wool atlas held: native source pixel identity not proven")

static func drape_quad(st:SurfaceTool,a:Vector3,b:Vector3,c:Vector3,d:Vector3,tone:Color):
	for p in [a,b,c,a,c,d]:
		st.set_color(tone)
		st.add_vertex(p)

static func drape(team:int)->Mesh:
	if drapes.has(team):return drapes[team]
	var st:=SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var cloth:Color=FIELD_TONE[team].darkened(.23)
	for side in [-1.0,1.0]:
		# Real folded saddle cloth follows existing chestnut rib cage. Upper
		# row lies underneath saddle; lower hem never exceeds existing .253
		# saddle width or approaches leg/hoof space.
		var rows:Array=[
			[Vector3(side*.095,.87,-.12),Vector3(side*.135,.87,.08),Vector3(side*.095,.855,.27)],
			[Vector3(side*.201,.78,-.115),Vector3(side*.221,.79,.075),Vector3(side*.205,.775,.26)],
			[Vector3(side*.239,.685,-.09),Vector3(side*.249,.67,.077),Vector3(side*.234,.695,.25)]]
		for j in 2:
			drape_quad(st,rows[0][j],rows[0][j+1],rows[1][j+1],rows[1][j],cloth.lightened(.035*j))
			var a:Vector3=rows[2][j]
			var b:Vector3=rows[2][j+1]
			var aa:=a+Vector3(0,.026,0)
			var bb:=b+Vector3(0,.026,0)
			drape_quad(st,rows[1][j],rows[1][j+1],bb,aa,cloth.darkened(.04*j))
			drape_quad(st,aa,bb,b,a,Color("#ab9874").lerp(cloth,.42))
	st.generate_normals()
	var mat:=StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo=true
	mat.vertex_color_is_srgb=true
	mat.roughness=.95
	mat.metallic_specular=.09
	mat.cull_mode=BaseMaterial3D.CULL_DISABLED
	st.set_material(mat)
	st.index()
	var result:=st.commit()
	drapes[team]=result
	return result

static func add_drape(actor:Node3D,team:int):
	var mount:=actor.get_meta("mount_body") as Node3D
	if mount==null:return
	var cloth:=MeshInstance3D.new()
	cloth.name="CompactFieldSaddleCloth"
	cloth.mesh=drape(team)
	mount.add_child(cloth)
