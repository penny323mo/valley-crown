extends RefCounted
## 4P native ground visual-only: replace actual 512 gate paving with
## original matching Poly Haven 2K source maps; exact legal masks untouched.
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const TownStone=preload("res://frontier_realm_stone_forecourt.gd")
const ROOT="res://art/native-r106-cobblestone/"
const PBR_SHADER_SHA="d7de2efd0233b43754741c7c28cde36613cac5831e4e9b6caaef9e65d91416e0"
const PBR_FLAG="r109_cobble_full_pbr"
const PINS={
 "diff":{"file":"cobblestone_floor_001_diff_2k.jpg.bin","bytes":2394580,"sha":"cb290db525b86cb9ce398fc42b5547ee79943b68fa2e35c9cf2c4ad3abd3f3bc"},
 "normal":{"file":"cobblestone_floor_001_nor_gl_2k.jpg.bin","bytes":3683849,"sha":"f4a33714608a5ebf0895084a3821d64619f3e565f8840716177cd5be9655f50b"},
 "arm":{"file":"cobblestone_floor_001_arm_2k.jpg.bin","bytes":769599,"sha":"933b01765a5eb4851ce00eec7d657e005a89a0e5d45ab562cac999f36b16875a"}}
const PARAM={"diff":"town_pavers","normal":"town_pavers_normal","arm":"town_pavers_arm"}
const OLD={"diff":TownStone.COURT_DIFF,"normal":TownStone.COURT_NORMAL,"arm":TownStone.COURT_ARM}
var textures:Dictionary={}
var original:Dictionary={}
var material:ShaderMaterial
var shader:Shader
var authority:Dictionary={}
var prior_rows:Dictionary={}
var prior_route:Dictionary={}
var original_pbr_flag:Variant=null
var model_id:=0
var last_frame:=-1
var attempted:=false
var reason:=""

func reset():
 if is_instance_valid(material):
  if material.get_shader_parameter(PBR_FLAG)==true:material.set_shader_parameter(PBR_FLAG,original_pbr_flag)
  for role:String in PARAM:
   if original.has(role) and material.get_shader_parameter(PARAM[role])==textures.get(role):
    material.set_shader_parameter(PARAM[role],original[role])
 material=null;shader=null
 textures.clear();original.clear();authority.clear();prior_rows.clear();prior_route.clear()
 model_id=0;last_frame=-1;attempted=false;reason="";original_pbr_flag=null

func _actual_current(v)->Dictionary:
 if not Scope.active_view(v) or v.staff_overview:return {}
 # This existing audited read-only predicate checks actual ContinuousLandscape,
 # exact route shader/hash/terrain model, live sight map, paid court texture
 # and authority, timber apron texture and authority, actual 2K meadow/track.
 return v.r89_courtyard._ground(v,true)

func _authority(m:ShaderMaterial)->Dictionary:
 var out:Dictionary={}
 for key:String in ["sight_cells","paid_court_atlas","paid_court_authority","timber_gate_mask","timber_gate_authority","civic_legal","civic_atlas","mature_road_atlas","projected_wheel_atlas"]:
  out[key]=m.get_shader_parameter(key)
 return out

func _load(role:String)->bool:
 var pin:Dictionary=PINS[role]
 var path:String=ROOT+pin.file
 var raw:=FileAccess.get_file_as_bytes(path)
 if raw.size()!=pin.bytes or FileAccess.get_sha256(path)!=pin.sha:return false
 var image:=Image.new()
 if image.load_jpg_from_buffer(raw)!=OK or image.get_width()!=2048 or image.get_height()!=2048:return false
 if image.generate_mipmaps(role=="normal")!=OK:return false
 var tex:=ImageTexture.create_from_image(image)
 if tex==null or tex.get_width()!=2048 or tex.get_height()!=2048:return false
 tex.resource_name="R106 original cobblestone "+role+" "+str(pin.sha)
 textures[role]=tex
 return true

# Godot 4.6.3 returns null for an unset ShaderMaterial parameter even
# when its exact pinned shader declaration defaults to false. Only null
# and strictly typed false qualify; numbers/strings and true do not.
func _default_false(raw:Variant)->bool:
 return raw==null or (typeof(raw)==TYPE_BOOL and raw==false)

func _bind(v,g:Dictionary)->bool:
 var m:=g.material as ShaderMaterial
 if m==null or m.shader==null or m.shader.code.sha256_text()!=PBR_SHADER_SHA:return false
 var prior_pbr:Variant=m.get_shader_parameter(PBR_FLAG)
 if not _default_false(prior_pbr):reason="prior PBR flag is not exact unset/default false or explicit false";return false
 # Exact R51 paid-only path intentionally never loaded prior normal/ARM:
 # terrain build(town_court=false,paid_court=true) and subsequent district
 # mounts copy only non-null sampler values. Do not admit arbitrary missing
 # textures or change the exact old diffuse/source/authority gate.
 var terrain=v.terrain_art
 if terrain==null or terrain.get_script().resource_path!="res://frontier_v15_civic_crossroads_product_terrain.gd":
  reason="exact prior regional terrain source mismatch";return false
 var base_textures:Dictionary={"diff":terrain.town_pavers,"normal":terrain.town_pavers_normal,"arm":terrain.town_pavers_arm}
 var paid_enabled:bool=terrain.paid_court_enabled and m.get_shader_parameter("realm_paid_workcourt")==true
 var prior_town:Variant=m.get_shader_parameter("realm_town_court")
 var no_town_court:bool=not terrain.town_court_ground_enabled and _default_false(prior_town)
 var exact_paid_only:bool=paid_enabled and no_town_court and base_textures.normal==null and base_textures.arm==null
 prior_route={"source":terrain.get_script().resource_path,"actual_paid_court_enabled":paid_enabled,"actual_town_court_disabled":no_town_court,"native_base_aux_null":base_textures.normal==null and base_textures.arm==null,"exact_paid_only":exact_paid_only,"actual_shader_sha256":m.shader.code.sha256_text(),"prior_pbr_flag":prior_pbr,"prior_pbr_flag_type":typeof(prior_pbr),"prior_town_court_flag":prior_town,"prior_town_court_flag_type":typeof(prior_town),"active_district_contact":m.get_shader_parameter("district_contact_enabled")==true}
 var old:Dictionary={}
 prior_rows.clear()
 for role:String in PARAM:
  var raw:Variant=m.get_shader_parameter(PARAM[role])
  var t:=raw as Texture2D
  var prior_path:String=t.resource_path if t!=null else ""
  var prior_dims:Array=[t.get_width(),t.get_height()] if t!=null else []
  var exact_512:bool=t!=null and prior_dims==[512,512] and prior_path==OLD[role] and t==base_textures[role]
  var exact_absent:bool=role!="diff" and exact_paid_only and raw==null and base_textures[role]==null
  prior_rows[role]={"uniform":PARAM[role],"actual_prior_null":raw==null,"actual_prior_path":prior_path,"actual_prior_dims":prior_dims,"actual_native_base_identity":raw==base_textures[role],"verified_original_512":exact_512,"verified_exact_paid_only_missing_aux":exact_absent}
  if not exact_512 and not exact_absent:
   reason="prior "+role+" is neither exact native original512 nor exact paid-only absent auxiliary";return false
  old[role]=raw
 # Paid-only route requires both old aux genuinely absent. Never mix an
 # unusual partial binding with the known diffuse-only route.
 if exact_paid_only and (old.normal!=null or old.arm!=null):
  reason="paid-only auxiliary route not exactly absent";return false
 var prior_authority:=_authority(m)
 var prior_shader:=m.shader
 # Only three visual texture uniforms. No mesh, transform, legal mask,
 # path, terrain UV, fog, ownership, resources or any model state writes.
 for role:String in PARAM:m.set_shader_parameter(PARAM[role],textures[role])
 m.set_shader_parameter(PBR_FLAG,true)
 var live:=_actual_current(v)
 var valid:bool=not live.is_empty() and live.material==m and _authority(m)==prior_authority and m.shader==prior_shader and m.get_shader_parameter(PBR_FLAG)==true
 for role:String in PARAM:valid=valid and m.get_shader_parameter(PARAM[role])==textures[role]
 if not valid:
  for role:String in PARAM:m.set_shader_parameter(PARAM[role],old[role])
  m.set_shader_parameter(PBR_FLAG,prior_pbr)
  reason="post-swap exact current material/authority guard failed; originals restored"
  return false
 material=m;shader=prior_shader;original=old;authority=prior_authority;original_pbr_flag=prior_pbr
 return true

func tick(v):
 if not Scope.active_view(v):
  if is_instance_valid(material):reset()
  return
 if model_id!=v.sim.get_instance_id():reset();model_id=v.sim.get_instance_id()
 if attempted:return
 if v.sim.ticks<4:return
 var g:=_actual_current(v)
 if g.is_empty():return
 var frame:int=Engine.get_process_frames()
 if last_frame==frame:return
 last_frame=frame
 for role:String in ["diff","normal","arm"]:
  if textures.has(role):continue
  if not _load(role):attempted=true;reason="exact original source load failed "+role
  return
 attempted=true
 if not _bind(v,g) and reason.is_empty():reason="exact prior 512 source identity, current material or authority mismatch"

func receipt(v)->Dictionary:
 var g:=_actual_current(v)
 var active:bool=not g.is_empty() and is_instance_valid(material) and material==g.material and material.shader==shader and _authority(material)==authority and model_id==v.sim.get_instance_id() and material.shader.code.sha256_text()==PBR_SHADER_SHA and material.get_shader_parameter(PBR_FLAG)==true
 var rows:Dictionary={}
 if active:
  for role:String in PARAM:
   var t:=material.get_shader_parameter(PARAM[role]) as Texture2D
   if t==null or t!=textures.get(role) or t.get_width()!=2048 or t.get_height()!=2048:
    active=false;break
   rows[role]={"actual_uniform":PARAM[role],"actual_pixels":[2048,2048],"original_512_path":OLD[role] if prior_rows.get(role,{}).get("verified_original_512",false) else null,"actual_prior":prior_rows.get(role,{}),"source_sha256":PINS[role].sha}
 return {"schema":"vc-r111-original-native-cobblestone-authorized-pbr/1","actual_bound":active,"source":"Poly Haven Cobblestone Floor 001 CC0-1.0","actual_rows":rows if active else {},"same_material_shader_and_legal_masks":active,"actual_prior_uniforms":prior_rows.duplicate(true),"actual_prior_route":prior_route.duplicate(true),"actual_aux_bound":active,"actual_authorized_aux_shader_enabled":active,"shader_source_sha256":PBR_SHADER_SHA if active else "","actual_effective_current_district_material":"original 2K diffuse/GL normal/ARM, matching aux sampling enabled only for existing current authorized stone pixels; raster unverified" if active else "", "old_512_source_preserved":true,"reason":reason,"loading_keys":textures.keys(),"actual_raster":false,"physical_phone":false}
