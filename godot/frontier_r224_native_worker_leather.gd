extends RefCounted
## R224 private exact original worker leather material. No geometry,
## actor, tool, skin, pose, clip, bind, selection or economy replacement.
const ShaderSource=preload("res://frontier_r224_worker_leather.gdshader")
const SHADER_SHA="f1a25dd88b66f95bc7d30a1a8ac84512dbc5fa45f606596e75fed1027010ebc3"
const PINS=[
	{"key":"color","path":"res://art/native-r115-worker-clothing/brown_leather_albedo_2k.jpg.bin","sha":"b0de2403a31efa31e501b0028c0bd8e504d5bd6318f4a5ce90c550c3067f96d8","bytes":2137518},
	{"key":"normal","path":"res://art/native-r133-actor-leather/brown_leather_nor_gl_2k.jpg.bin","sha":"3386277290af50b4d464dc9a9f195bbf8dd6f137b9ae0274552397d2f0135c98","bytes":3030702},
	{"key":"rough","path":"res://art/native-r133-actor-leather/brown_leather_rough_2k.jpg.bin","sha":"8a47afca2630310849034fe40ca9497db0956c67c0d933e6efd49d3cd2befe83","bytes":2801956}]
const ROLE="Leather_Brown"
const TRIANGLES=1128
const MIN_PROJECTED=18.
const EXPECTED_REPEAT=8.490931510925293
const SCALE=.29443177074073046
const EXPECTED_DEGENERATE=8
var textures:Dictionary={}
var source_material:StandardMaterial3D
var material:ShaderMaterial
var error:=""
var cache_mode:="none"
var actual_rest_repeat:float=0.
func enabled()->bool:return "--r224-worker-leather-2k-pilot" in OS.get_cmdline_user_args()
func reset()->void:
	textures.clear();source_material=null;material=null;error="";cache_mode="none";actual_rest_repeat=0.
func owns_role()->bool:return enabled() and error.is_empty()
func _same_texture(tex:Texture2D,pin:Dictionary)->bool:
	return tex!=null and tex.get_width()==2048 and tex.get_height()==2048 and tex.resource_name.contains(pin.sha)
func _load(pin:Dictionary)->bool:
	var data:=FileAccess.get_file_as_bytes(pin.path)
	if data.size()!=pin.bytes or FileAccess.get_sha256(pin.path)!=pin.sha:return false
	var im:=Image.new()
	if im.load_jpg_from_buffer(data)!=OK or im.get_size()!=Vector2i(2048,2048) or im.generate_mipmaps(pin.key=="normal")!=OK:return false
	var tex:=ImageTexture.create_from_image(im)
	if tex==null or tex.get_size()!=Vector2(2048.,2048.):return false
	tex.resource_name="R224 exact original leather "+pin.key+" "+pin.sha
	textures[pin.key]=tex
	return true
func restore(row:Dictionary):
	if not row.has("r224_leather"):return
	var b:MeshInstance3D=row.body
	var binding:Dictionary=row.r224_leather
	if is_instance_valid(b) and b.get_active_material(binding.slot)==binding.material:b.set_surface_override_material(binding.slot,binding.original_override)
	row.erase("r224_leather")
func _hold(owner,why:String)->void:
	for row:Dictionary in owner.bound.values():restore(row)
	error=why
func _prepare(owner,slot:int)->bool:
	if material!=null:return true
	if slot<0 or owner.body_material_slots[slot]!=ROLE or owner._triangles(owner.detail_mesh,slot)!=TRIANGLES or ShaderSource.code.sha256_text()!=SHADER_SHA:return false
	var src:=owner.detail_mesh.surface_get_material(slot) as StandardMaterial3D
	if src==null or src.resource_name!=ROLE or src.albedo_texture==null or src.normal_texture==null or src.albedo_texture.get_size()!=Vector2(256.,256.) or src.normal_texture.get_size()!=Vector2(256.,256.) or not src.normal_enabled or src.uv1_triplanar or not src.uv1_scale.is_equal_approx(Vector3.ONE) or absf(src.roughness-.55)>.01 or src.metallic!=0. or src.cull_mode!=BaseMaterial3D.CULL_BACK or src.transparency!=BaseMaterial3D.TRANSPARENCY_DISABLED:return false
	var a:Array=owner.detail_mesh.surface_get_arrays(slot)
	var pos:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
	var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV]
	var tang:PackedFloat32Array=a[Mesh.ARRAY_TANGENT]
	var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX]
	if uv.size()!=pos.size() or tang.size()!=pos.size()*4 or ix.size()!=TRIANGLES*3:return false
	var repeat:float=owner._r115_rest_repeat(slot)
	if absf(repeat-EXPECTED_REPEAT)>.03 or absf(repeat*SCALE-2.5)>.01:return false
	var degenerate:int=0
	for i:int in range(0,ix.size(),3):
		var e:Vector2=uv[ix[i+1]]-uv[ix[i]];var f:Vector2=uv[ix[i+2]]-uv[ix[i]]
		if absf(e.cross(f))*.5<=1.e-10:degenerate+=1
	if degenerate!=EXPECTED_DEGENERATE:return false
	var m:=ShaderMaterial.new();m.shader=ShaderSource
	var bindings:Dictionary={"original_color":src.albedo_texture,"original_normal":src.normal_texture,"leather_color":textures.color,"leather_normal":textures.normal,"leather_rough":textures.rough,"source_tint":Vector3(src.albedo_color.r,src.albedo_color.g,src.albedo_color.b),"source_roughness":src.roughness,"source_normal_scale":src.normal_scale,"source_specular":src.metallic_specular,"physical_scale":SCALE}
	for k:String in bindings:m.set_shader_parameter(k,bindings[k])
	for k:String in bindings:
		if m.get_shader_parameter(k)!=bindings[k]:return false
	source_material=src;material=m;actual_rest_repeat=repeat
	return true
func current(owner,row:Dictionary,height:float)->Dictionary:
	if height<MIN_PROJECTED or not row.has("r224_leather") or not owner._r115_current_body(row,row.body):return {}
	var binding:Dictionary=row.r224_leather
	var b:MeshInstance3D=row.body
	if material==null or source_material==null or b.get_active_material(binding.slot)!=material or binding.material!=material or owner.detail_mesh.surface_get_material(binding.slot)!=source_material:return {}
	if material.shader!=ShaderSource or material.get_shader_parameter("original_color")!=source_material.albedo_texture or material.get_shader_parameter("original_normal")!=source_material.normal_texture or material.get_shader_parameter("source_tint")!=Vector3(source_material.albedo_color.r,source_material.albedo_color.g,source_material.albedo_color.b) or absf(float(material.get_shader_parameter("physical_scale"))-SCALE)>.00001:return {}
	for pin:Dictionary in PINS:
		if not _same_texture(textures.get(pin.key),pin) or material.get_shader_parameter("leather_"+pin.key)!=textures[pin.key]:return {}
	return {"role":ROLE,"actual_source_triangles":TRIANGLES,"actual_original_role_tint":source_material.albedo_color.to_html(false),"actual_original_color_normal_dimensions":[256,256],"actual_original_2k_photo_color_normal_rough":[2048,2048,2048],"actual_source_sha256":PINS.map(func(pin):return pin.sha),"actual_source_uv_same":true,"actual_source_rest_repeats":actual_rest_repeat,"actual_native_physical_uv_scale":SCALE,"actual_original_uv_degenerate_normal_gated":EXPECTED_DEGENERATE,"actual_same_native_body_skin_animation_tools":true,"actual_cache_mode":cache_mode,"actual_projected_height":height}
func step(v,owner,chosen:Array,frame:int)->bool:
	if not owns_role():return false
	var eligible:Array=[]
	for a:Dictionary in chosen:
		if not owner.bound.has(a.id):continue
		var row:Dictionary=owner.bound[a.id]
		if a.body!=row.body or not owner._r115_current_body(row,row.body):continue
		if a.height<MIN_PROJECTED:
			restore(row);continue
		eligible.append(a)
	if eligible.is_empty():return false
	# Share same exact live R133 provider + frame lock like R193 wool. No
	# duplicate map uploads to the same model, and no altered R133 source
	# body/geometry/partition. Standalone only if R133 is disabled.
	var spear=v.r130_armored_spear
	var provider=spear.r133_leather
	var shared:bool=provider.enabled()
	if shared and spear.model_id!=v.sim.get_instance_id():return false
	cache_mode="shared_exact_R133" if shared else "standalone_exact_worker"
	for pin:Dictionary in PINS:
		if textures.has(pin.key):continue
		if shared:
			var exact:Dictionary={}
			for p:Dictionary in provider.PINS:
				if p.key==pin.key:exact=p
			if exact.is_empty() or exact.path!=pin.path or exact.sha!=pin.sha or exact.bytes!=pin.bytes:
				_hold(owner,"shared exact original leather source pin mismatch");return false
			if provider.textures.has(pin.key):
				var existing:Texture2D=provider.textures[pin.key]
				if not _same_texture(existing,pin):
					_hold(owner,"shared actual source identity mismatch");return false
				textures[pin.key]=existing
				continue
			if not provider.failure.is_empty():
				_hold(owner,"shared original leather source held");return false
			if provider.last_frame==frame:return false
			provider.last_frame=frame
			if not provider._load_pin(exact):
				_hold(owner,"shared original source load held");return true
			var loaded:Texture2D=provider.textures.get(pin.key)
			if not _same_texture(loaded,pin):
				_hold(owner,"shared actual source upload identity held");return true
			textures[pin.key]=loaded
			return true
		if not _load(pin):_hold(owner,"exact original 2K worker leather map held "+pin.key)
		return true
	var slot:int=owner.body_material_slots.find(ROLE)
	if not _prepare(owner,slot):
		_hold(owner,"actual authored leather role/tint/UV closure held");return false
	for a:Dictionary in eligible:
		var row:Dictionary=owner.bound[a.id]
		var b:MeshInstance3D=row.body
		if not current(owner,row,a.height).is_empty():continue
		if b.get_active_material(slot)!=source_material:
			_hold(owner,"actual current original leather role override held");return false
		var previous:Material=b.get_surface_override_material(slot)
		row["r224_leather"]={"slot":slot,"material":material,"original_override":previous}
		b.set_surface_override_material(slot,material)
		if current(owner,row,a.height).is_empty():
			restore(row);_hold(owner,"actual native leather assignment held")
		return true
	return false
