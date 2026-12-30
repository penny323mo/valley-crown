extends RefCounted
## Exact original pine-card fallback only (R218 six native). Preserve
## actual native resource mesh, pose, query, fog, source top alpha,
## and original photo material fallback. No MSAA/alpha-to-coverage claim.
const Pine=preload("res://frontier_recovery_pine_grove.gd")
const Detail=preload("res://frontier_r93_pine_photo_detail.gd")
const SOURCE="res://art/native-r82-environment/pine_source4k_crop_tinted_rgba.png.bin"
const SOURCE_SHA="2f8455855c0583af659154c0770aa25c124af76aeff97f4d69f90958b0e2a4f4"
const DERIVED="res://art/native-r82-environment/r332-pine-4k-crop-alpha-aware-full-mips.bin"
const DERIVED_SHA="a597c33c593fff8aa2233e60ff4ac59909c9e18c34ede9165051eb0c9cfb5b11"
const DERIVED_BYTES:=1593316
const RAW_SHA="d4391d3378ed304d600cf6827a074e453cf8533e79755606e77c5f9fa80d84d0"
const RAW_BYTES:=7614332
const SIZE=Vector2i(836,1708)
const MIPS:=10
const CAP:=2
var stage:="compressed"
var error:=""
var compressed:=PackedByteArray()
var tex:ImageTexture
var material:StandardMaterial3D
var bound:Dictionary={}
var source_verified:=false
func _restore(id:int):
 var row:Dictionary=bound[id]
 var n:MeshInstance3D=row.piece
 # The inherited fog route may already have switched the native mesh.
 # A same-node slot override is cleared only if it is still ours.
 if is_instance_valid(n) and n.get_surface_override_material_count()>1 and n.get_surface_override_material(1)==material:
  n.set_surface_override_material(1,row.old_override)
 bound.erase(id)
func reset():
 for id:int in bound.keys():_restore(id)
 stage="compressed";error="";compressed.clear();tex=null;material=null;source_verified=false
func _eligible(owner,v,id:int)->MeshInstance3D:
 var n:MeshInstance3D=owner._r293_stock(v,id)
 if n==null or n.layers==0 or n.material_override!=null or n.mesh.get_surface_count()!=2:return null
 # Actual native fallback pine-card mesh and existing source material,
 # never a terrain/fog shader, actual authored beech, or another route.
 var m:=n.mesh.surface_get_material(1) as StandardMaterial3D
 if m==null or m!=Pine.green_finish or m.albedo_texture==null or m.albedo_texture.get_size()!=Vector2(SIZE) or m.transparency!=BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR or not is_equal_approx(m.alpha_scissor_threshold,.19) or m.albedo_texture!=Detail.tinted() or m.emission_texture!=m.albedo_texture:return null
 if bound.has(id):
  var row:Dictionary=bound[id]
  if row.piece!=n or row.mesh!=n.mesh or row.pose!=n.transform or row.layers!=n.layers or n.get_active_material(1)!=material:return null
 elif n.get_surface_override_material(1)!=null:return null
 return n
func step(owner,v)->bool:
 if not owner._r293_scope(v):
  if not bound.is_empty():reset()
  return false
 for id:int in bound.keys():
  if _eligible(owner,v,id)==null:_restore(id)
 if not error.is_empty():return false
 var ids:Array=[]
 for id:int in v.sim.players[v.seat].stocks:
  if _eligible(owner,v,id)!=null:ids.append(id)
 if ids.is_empty():return false
 var screen:Vector2=v.get_viewport().get_visible_rect().get_center()
 ids.sort_custom(func(a,b):return v.camera.unproject_position(v.where(v.sim.stock[a].pos)).distance_squared_to(screen)<v.camera.unproject_position(v.where(v.sim.stock[b].pos)).distance_squared_to(screen))
 ids=ids.slice(0,CAP)
 for id:int in bound.keys():
  if id not in ids:_restore(id)
 if v.match_paused or v.debrief!=null or v.match_menu_open() or not v.touch.positions.is_empty() or not v.pending.is_empty():return false
 if stage=="compressed":
  var started:int=owner._r113_begin_work()
  if started<0:return false
  source_verified=FileAccess.get_sha256(SOURCE)==SOURCE_SHA
  compressed=FileAccess.get_file_as_bytes(DERIVED)
  var ok:bool=source_verified and compressed.size()==DERIVED_BYTES and owner._r113_hash_matches(compressed,DERIVED_SHA)
  owner._r113_record_work(v,"six_pine_alpha_source",started,ok)
  if not ok:error="exact original pine alpha derivative source held";compressed.clear()
  else:stage="upload"
  return true
 if stage=="upload":
  var started:int=owner._r113_begin_work()
  if started<0:return false
  var raw:=compressed.decompress(RAW_BYTES,FileAccess.COMPRESSION_ZSTD)
  compressed.clear()
  var ok:bool=raw.size()==RAW_BYTES and owner._r113_hash_matches(raw,RAW_SHA)
  if ok:
   var im:=Image.create_from_data(SIZE.x,SIZE.y,true,Image.FORMAT_RGBA8,raw)
   ok=im!=null and im.has_mipmaps() and im.get_mipmap_count()==MIPS and im.get_size()==SIZE
   if ok:tex=ImageTexture.create_from_image(im)
   ok=ok and tex!=null and tex.get_size()==Vector2(SIZE)
  raw.clear()
  if ok:
   var first:=_eligible(owner,v,ids[0])
   if first!=null:
    material=(first.mesh.surface_get_material(1) as StandardMaterial3D).duplicate() as StandardMaterial3D
    ok=material!=null
    if ok:
     material.albedo_texture=tex;material.emission_texture=tex
     ok=material.albedo_texture==tex and material.emission_texture==tex and is_equal_approx(material.alpha_scissor_threshold,.19) and material.texture_filter==BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
   else:ok=false
  owner._r113_record_work(v,"six_pine_alpha_derived_mips",started,ok)
  if not ok:error="exact original pine alpha mip upload held";tex=null;material=null;return true
  stage="ready"
  # Authenticated same-node assignments can share this one upload job.
  for id:int in ids:
   var n:=_eligible(owner,v,id)
   if n!=null:_bind(id,n)
  return true
 if stage!="ready":return false
 # No repeat upload or duplicated source. The existing authored beech
 # loader resumes after these bounded two jobs.
 for id:int in ids:
  if bound.has(id):continue
  var n:=_eligible(owner,v,id)
  if n!=null:_bind(id,n)
 return false
func _bind(id:int,n:MeshInstance3D):
 if material==null or bound.has(id):return
 var old:=n.get_surface_override_material(1)
 var row:Dictionary={"piece":n,"mesh":n.mesh,"pose":n.transform,"layers":n.layers,"old_override":old}
 n.set_surface_override_material(1,material)
 if n.get_active_material(1)!=material or n.mesh!=row.mesh or n.transform!=row.pose or n.layers!=row.layers:
  n.set_surface_override_material(1,old);return
 bound[id]=row
func receipt(owner,v)->Dictionary:
 var rows:Array=[]
 if owner._r293_scope(v) and source_verified and material!=null and tex!=null and material.albedo_texture==tex and material.emission_texture==tex:
  for id:int in bound:
   var n:=_eligible(owner,v,id)
   if n!=null and n.is_visible_in_tree() and n.get_active_material(1)==material:
    rows.append({"stock":id,"actual_same_native_mesh_pose_layers":true,"actual_source_crop_dimensions":[836,1708],"actual_derived_mip_levels":11,"actual_existing_alpha_threshold":material.alpha_scissor_threshold})
 return {"schema":"vc-r332-six-original-pine-alpha-aware-fallback/1","state":stage,"error":error,"actual_exact_original_source_verified":source_verified,"actual_current_fallback_rows":rows,"actual_raw_source_sha256":SOURCE_SHA,"actual_derived_mip_sha256":DERIVED_SHA,"source_crop_from_4k_no_upscale":true,"2k_fallback_claim":false,"native_alpha_to_coverage_claim":false,"actual_raster_verified":false}
