extends RefCounted
## Existing genuine 2K source reused for native actual high-detail worker
## tunic and cap. Does not create geometry, skeleton, actor, motion or input.
const ShaderSource=preload("res://frontier_r193_worker_wool.gdshader")
const SHADER_SHA="2f895b6d2e7d46565d05f3bfedb3dd21f7723eaa3b1cdd93c037551783500868"
const ROOT="res://art/native-r145-woven/"
const PINS=[
 {"key":"color","name":"Fabric019_2K-JPG_Color.jpg.bin","sha":"03ffdd6452d75298d3df48a0e48254ca45c29b80879200a6fcc939eb0a9f1d8f","bytes":1872742},
 {"key":"normal","name":"Fabric019_2K-JPG_NormalGL.jpg.bin","sha":"0b74a2ddefc1c19fdb8c24abced8d3607a263a282af99bbcff9d340c67586666","bytes":8118019},
 {"key":"rough","name":"Fabric019_2K-JPG_Roughness.jpg.bin","sha":"da5f6b02805c5193079bcdce8d5c58ba3809259c5a7fb9e76099d7d309b0b02f","bytes":1492264}]
const ROLES={"Wool_Green":{"triangles":1304,"repeat":12.6946210861,"scale":.4923345149,"degenerate":0},"Wool_Cream":{"triangles":4828,"repeat":16.0450286865,"scale":.3895287514,"degenerate":228}}
# Actual R188 opening worker heights 20.09 pixels; existing R115 threshold24
# only admits zoomed workers. Maintain original max4 high-geometry cap.
const MIN_PROJECTED=18.
var textures:Dictionary={}
var materials:Dictionary={}
var error:=""
var default_native_four_admitted:bool=false
func enabled()->bool:return default_native_four_admitted or "--r193-worker-wool-pilot" in OS.get_cmdline_user_args()
func reset():
 default_native_four_admitted=false;textures.clear();materials.clear();error=""
func _load(pin:Dictionary)->bool:
 var path:String=ROOT+pin.name
 var raw:=FileAccess.get_file_as_bytes(path)
 if raw.size()!=pin.bytes or FileAccess.get_sha256(path)!=pin.sha:return false
 var im:=Image.new()
 if im.load_jpg_from_buffer(raw)!=OK or im.get_size()!=Vector2i(2048,2048) or im.generate_mipmaps(pin.key=="normal")!=OK:return false
 var tex:=ImageTexture.create_from_image(im)
 if tex==null or tex.get_width()!=2048 or tex.get_height()!=2048:return false
 tex.resource_name="R193 exact original woven wool "+pin.key+" "+pin.sha
 textures[pin.key]=tex
 return true
func _same_texture(tex:Texture2D,pin:Dictionary)->bool:
 return tex!=null and tex.get_width()==2048 and tex.get_height()==2048 and tex.resource_name.contains(pin.sha)
func _material(owner,row:Dictionary,slot:int)->ShaderMaterial:
 var role:String=owner.body_material_slots[slot]
 if not ROLES.has(role):return null
 var spec:Dictionary=ROLES[role]
 var old:StandardMaterial3D=row.cloth[slot]
 var authored:=owner.detail_mesh.surface_get_material(slot) as StandardMaterial3D
 if authored==null or authored.resource_name!=role or owner._triangles(owner.detail_mesh,slot)!=spec.triangles or authored.albedo_texture==null or authored.albedo_texture.get_size()!=Vector2(256,256):return null
 if old==null or old.albedo_texture!=owner.cloth_textures.diff or old.normal_texture!=owner.cloth_textures.normal or not old.normal_enabled or old.metallic!=0. or old.cull_mode!=BaseMaterial3D.CULL_BACK or old.transparency!=BaseMaterial3D.TRANSPARENCY_DISABLED:return null
 var a:Array=owner.detail_mesh.surface_get_arrays(slot)
 var positions:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV];var tangent:PackedFloat32Array=a[Mesh.ARRAY_TANGENT];var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX]
 if uv.size()!=positions.size() or tangent.size()!=positions.size()*4:return null
 var repeat:float=owner._r115_rest_repeat(slot)
 if absf(repeat-float(spec.repeat))>.03:return null
 var degenerate:=0
 for j:int in range(0,ix.size(),3):
  var e:Vector2=uv[ix[j+1]]-uv[ix[j]];var f:Vector2=uv[ix[j+2]]-uv[ix[j]]
  if absf(e.cross(f))*.5<=1.e-10:degenerate+=1
 if degenerate!=spec.degenerate:return null
 var key:Array=[old.get_instance_id(),slot]
 if materials.has(key):return materials[key]
 if ShaderSource.code.sha256_text()!=SHADER_SHA:return null
 var m:=ShaderMaterial.new();m.shader=ShaderSource
 var mapping:Dictionary={"wool_color":textures.color,"wool_normal":textures.normal,"wool_rough":textures.rough,"faction_dye":Vector3(old.albedo_color.r,old.albedo_color.g,old.albedo_color.b),"physical_scale":float(spec.scale),"source_specular":old.metallic_specular}
 for k:String in mapping:m.set_shader_parameter(k,mapping[k])
 for k:String in mapping:
  if m.get_shader_parameter(k)!=mapping[k]:return null
 materials[key]=m
 return m
func restore(row:Dictionary):
 if not row.has("r193_cloth"):return
 var body:MeshInstance3D=row.body
 if is_instance_valid(body):
  for slot:int in row.r193_cloth:
   if body.get_active_material(slot)==row.r193_cloth[slot]:body.set_surface_override_material(slot,row.cloth[slot])
 row.r193_cloth.clear()
func current(owner,row:Dictionary,height:float)->Array:
 var out:Array=[]
 if height<MIN_PROJECTED or not row.has("r193_cloth") or row.r193_cloth.size()!=2 or not owner._r115_current_body(row,row.body):return out
 for slot:int in row.r193_cloth:
  var body:MeshInstance3D=row.body;var m:ShaderMaterial=row.r193_cloth[slot];var role:String=owner.body_material_slots[slot];var prior:StandardMaterial3D=row.cloth[slot]
  if not ROLES.has(role) or body.get_active_material(slot)!=m or m.shader!=ShaderSource:return []
  var dye:=Vector3(prior.albedo_color.r,prior.albedo_color.g,prior.albedo_color.b)
  if m.get_shader_parameter("faction_dye")!=dye or absf(float(m.get_shader_parameter("physical_scale"))-float(ROLES[role].scale))>.00001:return []
  for pin:Dictionary in PINS:
   if not _same_texture(textures.get(pin.key),pin) or m.get_shader_parameter("wool_"+pin.key)!=textures[pin.key]:return []
  out.append({"role":role,"triangles":ROLES[role].triangles,"original_non_degenerate_source_uv_triangles":ROLES[role].triangles-ROLES[role].degenerate,"original_uv_degenerate_normal_gated":ROLES[role].degenerate,"actual_original_2k_color_normal_rough_pixels":[2048,2048,2048],"original_faction_dye":prior.albedo_color.to_html(false),"actual_original_role_source_uv_tangent":true,"actual_same_native_body_skin_work_anim_tools":true,"actual_physical_design_uv_scale":ROLES[role].scale})
 return out
# Returns true only when one real action was done this process frame.
func step(v,owner,chosen:Array,frame:int)->bool:
 if not enabled() or not error.is_empty():return false
 var eligible:Array=[]
 for a:Dictionary in chosen:
  if not owner.bound.has(a.id):continue
  var row:Dictionary=owner.bound[a.id]
  if a.body!=row.body or not owner._r115_current_body(row,row.body):continue
  if a.height<MIN_PROJECTED:
   restore(row);continue
  eligible.append(a)
 if eligible.is_empty():return false
 # Share the exact source GPU texture cache of the native R145 actor
 # pilot whenever it is actually admitted for this same live model. If that
 # pilot isn't enabled, the worker private pilot is independently usable.
 var spear=v.r130_armored_spear
 var provider=spear.r145_woven
 var shared:bool=provider.enabled()
 if shared and spear.model_id!=v.sim.get_instance_id():return false
 if shared and not provider.failure.is_empty():error="shared original wool held by existing source gate";return false
 for pin:Dictionary in PINS:
  if textures.has(pin.key):continue
  if shared:
   var exact:Dictionary={}
   for x:Dictionary in provider.PINS:
    if x.key==pin.key:exact=x
   if exact.is_empty() or exact.path!=ROOT+pin.name or exact.sha!=pin.sha or exact.bytes!=pin.bytes:error="exact shared original wool source pin mismatch";return false
   if provider.textures.has(pin.key):
    var existing:Texture2D=provider.textures[pin.key]
    if not _same_texture(existing,pin):error="shared source texture identity held";return false
    textures[pin.key]=existing
    continue
   if provider.last_frame==frame:return false
   provider.last_frame=frame
   if not provider._load_pin(exact):error="shared exact original wool map held";return true
   var uploaded:Texture2D=provider.textures.get(pin.key)
   if not _same_texture(uploaded,pin):error="shared exact original uploaded map identity held";return true
   textures[pin.key]=uploaded
   return true
  if not _load(pin):error="exact original 2K worker wool map held "+pin.key
  return true
 for a:Dictionary in eligible:
  var row:Dictionary=owner.bound[a.id];var body:MeshInstance3D=row.body
  if not current(owner,row,a.height).is_empty():continue
  var replacements:Dictionary={}
  for slot:int in row.cloth:
   if body.get_active_material(slot)!=row.cloth[slot]:error="exact prior current cloth material held";return false
   var m:=_material(owner,row,slot)
   if m==null:error="exact original authored cloth role/material/UV held";return false
   replacements[slot]=m
  if replacements.size()!=2:error="exact two current authored roles missing";return false
  row["r193_cloth"]=replacements
  for slot:int in replacements:body.set_surface_override_material(slot,replacements[slot])
  if current(owner,row,a.height).size()!=2:restore(row);error="current exact new wool assignment held"
  return true
 return false
