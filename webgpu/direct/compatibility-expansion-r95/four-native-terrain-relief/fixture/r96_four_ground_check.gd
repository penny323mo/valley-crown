extends RefCounted
## Fixture-only helper. Call after actual current R96 four-player world and
## deferred photo-grove promotion settle; no actor/payment/geometry write.
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const SHADER:="9c0254640dd202ad2be9d65cfca917a7ec32f6a1603db7d30d3258bc5eea05fa"
const NORMAL_SHAS=["df0cf0ce96e653f033e5b934d5b12995464bda027aa53bd12e329be889aa9f45","e25c3e4574021fafb3737c56a2b7373c84f1f0b9bce99b94c2b565b8cd7fd55e"]
const DIFF_SHAS=["8e1c6d21365d4b89bc5a35ab664da98a78dbc3ab9ba6100474881c8619a5b113","e6b353085d0fc0062832e70cfdf1b77f8b886a1fbb303541479e4f99a3b3ee79"]
const MAP_KEYS=["sight_cells","civic_atlas","civic_legal","mature_road_atlas","projected_wheel_atlas","paid_court_atlas","paid_court_authority","timber_gate_mask","timber_gate_authority"]
const FLAGS_ON=["r82_native_detail","realm_meadow_photo","realm_landcover","realm_mature_roads","realm_worn_route_profile","district_landscape","district_contact_enabled","civic_landscape","fog_enabled"]
const FLAGS_OFF=["staff_overview","water","decor"]

static func _state(v)->Array:
 var g=v.sim;var p=v.product_landscape
 return [g.get_instance_id(),g.ticks,g.bank(0),hash(g.people),hash(g.sites),hash(g.stock),hash(g.map.artery_cells),hash(v.sight_now),hash(v.sight_then),hash(p.combined_authority),hash(p.shade),hash(p.apron_bytes),hash(p.apron_cells),p.uploads,p.authority_uploads,p.apron_uploads]

static func _bad(r:Dictionary,reason:String)->Dictionary:
 r["error"]=reason
 return r

static func verify(v)->Dictionary:
 var r:Dictionary={"schema":"vc-r96-four-native-ground-binding/1","pass":false,"actual_raster":false,"phone":false}
 if not Scope.active_view(v) or not is_instance_valid(v.product_landscape):return _bad(r,"exact current native four-player scope missing")
 var p=v.product_landscape;var atlas=v.terrain_art.civic_atlas
 var land:=v.world.find_child("ContinuousLandscape",true,false) as MeshInstance3D
 var m:ShaderMaterial=p.material
 if land==null or m==null or land.material_override!=m or m.shader==null or m.shader.code.sha256_text()!=SHADER:return _bad(r,"exact actual R95 forecourt shader not mounted")
 r["actual_shader_sha256"]=m.shader.code.sha256_text()
 var flags:Dictionary={}
 for k:String in FLAGS_ON+FLAGS_OFF:flags[k]=m.get_shader_parameter(k)
 r["actual_uniform_flags"]=flags
 for k:String in FLAGS_ON:
  if flags[k]!=true:return _bad(r,"required current native relief flag "+k)
 for k:String in FLAGS_OFF:
  if flags[k]!=false:return _bad(r,"required disabled flag "+k)
 var expected:Array=[v.sight_texture,atlas.atlas,atlas.legal_mask,atlas.mature_atlas,atlas.projected_wheel_atlas,p.texture,p.authority,p.apron_texture,p.apron_authority]
 for i:int in MAP_KEYS.size():
  if expected[i]==null or m.get_shader_parameter(MAP_KEYS[i])!=expected[i]:return _bad(r,"actual authoritative texture binding "+MAP_KEYS[i])
 var env:Dictionary=v.r82_environment.receipt(v)
 r["actual_native_environment"]=env
 if not env.get("actual_normal_maps_bound",false) or env.get("ground_material_profile","")!="vc-r95-original-photo-relief-2k/1" or env.get("normal_source_pixels",[])!=[2048,2048] or env.get("normal_source_sha256",[])!=NORMAL_SHAS:return _bad(r,"actual original normal receipt not exact")
 var slots:Array=["r82_leaf_normal","r82_track_normal","meadow_photo","track_photo"]
 var textures:Array=[v.r82_environment.normals.get("r82_leaf_normal"),v.r82_environment.normals.get("r82_track_normal"),v.r70_native_hd.textures.get("meadow_diff"),v.r70_native_hd.textures.get("earth_diff")]
 var paths:Array=["res://art/native-r82-environment/leafy_grass_nor_gl_2k.jpg.bin","res://art/native-r82-environment/grass_path_2_nor_gl_2k.jpg.bin","res://art/native-r70-hd/leafy_grass_diff_2k.jpg.bin","res://art/native-r70-hd/grass_path_2_diff_2k.jpg.bin"]
 var shas:Array=NORMAL_SHAS+DIFF_SHAS
 var rows:Array=[]
 for i:int in slots.size():
  var tx:Texture2D=textures[i]
  if tx==null or m.get_shader_parameter(slots[i])!=tx or tx.get_width()!=2048 or tx.get_height()!=2048 or FileAccess.get_sha256(paths[i])!=shas[i]:return _bad(r,"actual material/source binding "+slots[i])
  var image:Image=tx.get_image()
  if image==null or image.get_mipmap_count()!=11:return _bad(r,"actual original 2K mip chain "+slots[i])
  rows.append({"slot":slots[i],"pixels":[tx.get_width(),tx.get_height()],"source_sha256":shas[i],"actual_mips":image.get_mipmap_count()})
 r["actual_original_ground_textures"]=rows
 # Compare same existing visible grove material receipt to R94 independently
 # proven genuine bark2048² and leaf836×1708 source dimensions/filter.
 var groves:Array=env.get("actual_prior_native_photo_groves",[])
 var grove_ok:bool=not groves.is_empty()
 for row:Dictionary in groves:
  var surface:Array=row.get("actual_current_bound_surface_dimensions",[])
  grove_ok=grove_ok and surface.size()==2 and surface.all(func(s):return s.get("actual_image_texture",false) and s.get("texture_filter",-1)==BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC) and surface.any(func(s):return s.slot==0 and s.pixels==[2048,2048]) and surface.any(func(s):return s.slot==1 and s.pixels==[836,1708])
 r["actual_current_grove_dimensions"]=groves
 r["grove_status"]="PASS" if grove_ok else ("HOLD no current visible deferred grove" if groves.is_empty() else "HOLD current grove dimensions differ")
 var before:Array=_state(v);var body:Mesh=land.mesh
 # Only transient presentation flag changes; no physics/render command or
 # advance tick. Re-enable before returning even on failed verification.
 m.set_shader_parameter("r82_native_detail",false)
 var off:Dictionary=v.r82_environment.receipt(v)
 m.set_shader_parameter("r82_native_detail",true)
 var on:Dictionary=v.r82_environment.receipt(v)
 var authority_same:bool=body==land.mesh and before==_state(v)
 for i:int in MAP_KEYS.size():authority_same=authority_same and m.get_shader_parameter(MAP_KEYS[i])==expected[i]
 r["actual_authority_unchanged"]=authority_same
 r["actual_fallback_rebind"]=not off.actual_normal_maps_bound and on.actual_normal_maps_bound and off.get("actual_prior_native_photo_groves",[])==groves and on.get("actual_prior_native_photo_groves",[])==groves
 r["pass"]=authority_same and r.actual_fallback_rebind and grove_ok
 if not r.pass:r["error"]="authority/fallback or current grove evidence HOLD"
 return r
