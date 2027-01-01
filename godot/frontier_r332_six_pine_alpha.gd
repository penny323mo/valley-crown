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
const R343_LEGACY_FILL_ENERGY:=.18
const R343_NON_EMISSIVE_ENERGY:=0.0
var stage:="compressed"
var error:=""
var compressed:=PackedByteArray()
var tex:ImageTexture
var material:StandardMaterial3D
var bound:Dictionary={}
var source_verified:=false
var r343_non_emissive_ready:=false
var shared_initial_mips:=false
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
 stage="compressed";error="";compressed.clear();tex=null;material=null;source_verified=false;r343_non_emissive_ready=false;shared_initial_mips=false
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
# R343 is a one-parameter material correction for the authenticated
# legacy pine-card clone only. The recovered alpha-aware mip already
# restores genuine needle colour; pine is not an emissive surface.
# Keep the known texture-multiplied emission setup (and its texture)
# but zero its radiance multiplier. No hue/texture/geometry/light
# modification. If the old exact fill is not present, retain R332.
func _r343_legacy_fill_exact(m:StandardMaterial3D)->bool:
 return m!=null and m==Pine.green_finish and m.emission_enabled and m.emission_operator==BaseMaterial3D.EMISSION_OP_MULTIPLY and m.emission_texture==m.albedo_texture and m.emission.is_equal_approx(Color(.72,.82,.62)) and is_equal_approx(m.emission_energy_multiplier,R343_LEGACY_FILL_ENERGY) and m.albedo_color.is_equal_approx(Color.WHITE)
func _r343_non_emissive_exact(clone:StandardMaterial3D,original:StandardMaterial3D)->bool:
 if clone==null or clone==original or not _r343_legacy_fill_exact(original):return false
 return clone.albedo_texture==tex and clone.emission_texture==tex and clone.emission_enabled==original.emission_enabled and clone.emission_operator==original.emission_operator and clone.emission.is_equal_approx(original.emission) and is_zero_approx(clone.emission_energy_multiplier) and clone.albedo_color.is_equal_approx(original.albedo_color) and clone.shading_mode==original.shading_mode and clone.transparency==original.transparency and is_equal_approx(clone.alpha_scissor_threshold,original.alpha_scissor_threshold) and clone.cull_mode==original.cull_mode and clone.texture_filter==original.texture_filter and is_equal_approx(clone.roughness,original.roughness) and is_equal_approx(clone.metallic,original.metallic) and is_equal_approx(clone.metallic_specular,original.metallic_specular) and clone.normal_enabled==original.normal_enabled and clone.normal_texture==original.normal_texture and is_equal_approx(clone.normal_scale,original.normal_scale)
func _r343_try_non_emissive(original:StandardMaterial3D)->bool:
 if not _r343_legacy_fill_exact(original) or material==null or material==original:return false
 material.emission_energy_multiplier=R343_NON_EMISSIVE_ENERGY
 if _r343_non_emissive_exact(material,original):return true
 # Failure never forfeits the existing R332 mip correction.
 material.emission_energy_multiplier=original.emission_energy_multiplier
 return false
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
  # The shared opening material can already carry the exact R332 mip
  # chain. Reuse the verified texture, preserving the staged recovery
  # path below for older/failing sources and never upload it twice.
  var initial:=_eligible(owner,v,ids[0])
  if initial!=null:
   var original:=initial.mesh.surface_get_material(1) as StandardMaterial3D
   if Detail.actual_alpha_aware(original.albedo_texture) and is_zero_approx(original.emission_energy_multiplier):
    tex=original.albedo_texture as ImageTexture
    material=original
    source_verified=true;shared_initial_mips=true;stage="ready"
    for id:int in ids:
     var n:=_eligible(owner,v,id)
     if n!=null:_bind(id,n)
    return false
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
    var original:=first.mesh.surface_get_material(1) as StandardMaterial3D
    material=original.duplicate() as StandardMaterial3D
    ok=material!=null and material!=original
    if ok:
     material.albedo_texture=tex;material.emission_texture=tex
     ok=material.albedo_texture==tex and material.emission_texture==tex and is_equal_approx(material.alpha_scissor_threshold,.19) and material.texture_filter==BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
     if ok:r343_non_emissive_ready=_r343_try_non_emissive(original)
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
 var r343_rows:Array=[]
 if owner._r293_scope(v) and source_verified and material!=null and tex!=null and material.albedo_texture==tex and material.emission_texture==tex:
  for id:int in bound:
   var n:=_eligible(owner,v,id)
   if n!=null and n.is_visible_in_tree() and n.get_active_material(1)==material:
    rows.append({"stock":id,"actual_same_native_mesh_pose_layers":true,"actual_source_crop_dimensions":[836,1708],"actual_derived_mip_levels":11,"actual_existing_alpha_threshold":material.alpha_scissor_threshold})
    var original:=n.mesh.surface_get_material(1) as StandardMaterial3D
    if r343_non_emissive_ready and _r343_non_emissive_exact(material,original):
     r343_rows.append({"stock":id,"actual_same_native_mesh_pose_layers":true,"actual_original_emission_energy":original.emission_energy_multiplier,"actual_clone_emission_energy":material.emission_energy_multiplier,"actual_same_albedo_color_and_shading_properties":true,"actual_same_original_alpha_threshold":material.alpha_scissor_threshold})
 return {"schema":"vc-r332-six-original-pine-alpha-aware-fallback/1","state":stage,"error":error,"actual_exact_original_source_verified":source_verified,"actual_current_fallback_rows":rows,"actual_shared_initial_mips_no_extra_upload":shared_initial_mips,"actual_raw_source_sha256":SOURCE_SHA,"actual_derived_mip_sha256":DERIVED_SHA,"source_crop_from_4k_no_upscale":true,"2k_fallback_claim":false,"native_alpha_to_coverage_claim":false,"actual_raster_verified":false,"r343_non_emissive":{"configured_original_energy":R343_LEGACY_FILL_ENERGY,"configured_clone_energy":R343_NON_EMISSIVE_ENERGY,"candidate_ready":r343_non_emissive_ready,"actual_current_rows":r343_rows,"actual_raster_verified":false,"original_shared_material_unchanged":not shared_initial_mips,"actual_initial_material_uses_verified_mips":shared_initial_mips,"actual_initial_emission_energy":material.emission_energy_multiplier if shared_initial_mips and material!=null else null}}
