extends RefCounted
## 4P native ground visual-only: replace actual 512 gate paving with
## original matching Poly Haven 2K source maps; exact legal masks untouched.
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const TownStone=preload("res://frontier_realm_stone_forecourt.gd")
const ROOT="res://art/native-r106-cobblestone/"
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
var model_id:=0
var last_frame:=-1
var attempted:=false
var reason:=""

func reset():
 if is_instance_valid(material):
  for role:String in PARAM:
   if original.has(role) and material.get_shader_parameter(PARAM[role])==textures.get(role):
    material.set_shader_parameter(PARAM[role],original[role])
 material=null;shader=null
 textures.clear();original.clear();authority.clear()
 model_id=0;last_frame=-1;attempted=false;reason=""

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

func _bind(v,g:Dictionary)->bool:
 var m:=g.material as ShaderMaterial
 if m==null or m.shader==null:return false
 var old:Dictionary={}
 for role:String in PARAM:
  var t:=m.get_shader_parameter(PARAM[role]) as Texture2D
  if t==null or t.get_width()!=512 or t.get_height()!=512 or t.resource_path!=OLD[role]:return false
  old[role]=t
 var prior_authority:=_authority(m)
 var prior_shader:=m.shader
 # Only three visual texture uniforms. No mesh, transform, legal mask,
 # path, terrain UV, fog, ownership, resources or any model state writes.
 for role:String in PARAM:m.set_shader_parameter(PARAM[role],textures[role])
 var live:=_actual_current(v)
 var valid:bool=not live.is_empty() and live.material==m and _authority(m)==prior_authority and m.shader==prior_shader
 for role:String in PARAM:valid=valid and m.get_shader_parameter(PARAM[role])==textures[role]
 if not valid:
  for role:String in PARAM:m.set_shader_parameter(PARAM[role],old[role])
  return false
 material=m;shader=prior_shader;original=old;authority=prior_authority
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
 if not _bind(v,g):reason="exact prior 512 source identity, current material or authority mismatch"

func receipt(v)->Dictionary:
 var g:=_actual_current(v)
 var active:bool=not g.is_empty() and is_instance_valid(material) and material==g.material and material.shader==shader and _authority(material)==authority and model_id==v.sim.get_instance_id()
 var rows:Dictionary={}
 if active:
  for role:String in PARAM:
   var t:=material.get_shader_parameter(PARAM[role]) as Texture2D
   if t==null or t!=textures.get(role) or t.get_width()!=2048 or t.get_height()!=2048:
    active=false;break
   rows[role]={"actual_uniform":PARAM[role],"actual_pixels":[2048,2048],"original_512_path":OLD[role],"source_sha256":PINS[role].sha}
 return {"schema":"vc-r106-original-native-cobblestone-2k/1","actual_bound":active,"source":"Poly Haven Cobblestone Floor 001 CC0-1.0","actual_rows":rows if active else {},"same_material_shader_and_legal_masks":active,"old_512_source_preserved":true,"reason":reason,"loading_keys":textures.keys(),"actual_raster":false,"physical_phone":false}
