extends SceneTree
## One actual current 4P opening only. No input, paid commands or raster claim.
const Scene=preload("res://frontier_r51_spacing_view.tscn")
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const GROUND_SHA="39b3c3ad798434ef6976a302261fdb4c50ade6ee8d57ad2ff923d1417433a237"
const GROUND_NORMAL=["df0cf0ce96e653f033e5b934d5b12995464bda027aa53bd12e329be889aa9f45","e25c3e4574021fafb3737c56a2b7373c84f1f0b9bce99b94c2b565b8cd7fd55e"]
const GROUND_DIFF=["8e1c6d21365d4b89bc5a35ab664da98a78dbc3ab9ba6100474881c8619a5b113","e6b353085d0fc0062832e70cfdf1b77f8b886a1fbb303541479e4f99a3b3ee79"]
var v
var failures:Array[String]=[]
var evidence:Dictionary={}
func _initialize():call_deferred("run")
func check(ok:bool,label:String)->bool:
 if not ok:failures.append(label);printerr("FAIL ",label)
 return ok
func finish():
 evidence.merge({"schema":"vc-r131-native-ground-depth-opening/1","pass":failures.is_empty(),"failures":failures,"actual_raster":false,"phone":false,"public":false,"paid_commands_exercised":false})
 print("R131_NATIVE_GROUND_DEPTH_OPENING_PROOF "+JSON.stringify(evidence))
 if is_instance_valid(v) and v.is_inside_tree():root.remove_child(v);v.queue_free()
 quit(0 if failures.is_empty() else 1)
func native_state()->Dictionary:
 var g=v.sim
 return {"model":g.get_instance_id(),"people":g.people.duplicate(true),"stock":g.stock.duplicate(true),"players":g.players.duplicate(true),"sites":g.sites.duplicate(true),"blockers":g.blockers.duplicate(true),"stock_mask":g.map.stock_mask.duplicate(true),"stock_cover":g.map.stock_cover.duplicate(true),"ticks":g.ticks,"sight_now":v.sight_now.duplicate(),"sight_then":v.sight_then.duplicate(),"sight_texture":v.sight_texture,"camera_id":v.camera.get_instance_id(),"camera_transform":v.camera.global_transform,"camera_size":v.camera.size,"pending":v.pending,"selection":v.picked_units().duplicate()}
func run():
 v=Scene.instantiate();root.add_child(v);await process_frame
 if not check(v.start_lab(4,true),"actual native current 4P opening"):finish();return
 v.set_process(false)
 if not check(Scope.active_view(v),"exact current 4P scope"):finish();return
 v.sim.advance_ticks(26)
 v.refresh(0.)
 var stable:=native_state()
 if not check(v.r53_refresh_actual_landscape(),"actual R53 native landscape refresh"):finish();return
 check(native_state()==stable,"real native refresh preserves exact model/stock/sites/actors/fog/camera/input")
 var ground:Dictionary=v.r89_courtyard._ground(v,true)
 if not check(not ground.is_empty(),"exact actual current shader and all native authority masks"):finish();return
 var r:Dictionary=v.r70_native_hd_receipt()
 var env:Dictionary=v.r82_native_environment_receipt()
 var mat:ShaderMaterial=ground.material
 var actual={"native_ground_actual_bound":r.native_ground_actual_bound,"source_pixels":r.ground_source_pixels,"source_sha":r.ground_source_sha256,"actual_shader_sha256":mat.shader.code.sha256_text(),"actual_normal_maps_bound":env.actual_normal_maps_bound,"ground_material_profile":env.ground_material_profile,"ground_boundary_profile":env.ground_boundary_profile,"ground_photo_response_profile":env.ground_photo_response_profile,"normal_source_pixels":env.normal_source_pixels,"normal_source_sha256":env.normal_source_sha256}
 check(r.native_ground_actual_bound and r.ground_source_pixels==[2048,2048] and r.ground_source_sha256==GROUND_DIFF and actual.actual_shader_sha256==GROUND_SHA and env.actual_normal_maps_bound and env.normal_source_pixels==[2048,2048] and env.normal_source_sha256==GROUND_NORMAL and env.ground_photo_response_profile=="vc-r130-authentic-biome-material-footprint/1" and env.ground_boundary_profile=="vc-r101-continuous-broad-legal-decor/1","actual original 2K diffuse/normal and new R130 source shader/profile")
 var land=v.product_landscape
 var map_identity:bool=mat.get_shader_parameter("sight_cells")==v.sight_texture and mat.get_shader_parameter("paid_court_atlas")==land.texture and mat.get_shader_parameter("paid_court_authority")==land.authority and mat.get_shader_parameter("timber_gate_mask")==land.apron_texture and mat.get_shader_parameter("timber_gate_authority")==land.apron_authority and land.layout==v.sim.map
 var texture_identity:bool=mat.get_shader_parameter("meadow_photo")==v.r70_native_hd.textures.meadow_diff and mat.get_shader_parameter("track_photo")==v.r70_native_hd.textures.earth_diff and mat.get_shader_parameter("r82_leaf_normal")==v.r82_environment.normals.r82_leaf_normal and mat.get_shader_parameter("r82_track_normal")==v.r82_environment.normals.r82_track_normal
 check(map_identity and texture_identity,"same actual native fog/court/gate masks and original 2K Texture2D identities")
 actual["actual_native_mask_identity"]=map_identity
 actual["actual_native_texture_identity"]=texture_identity
 evidence["actual_ground_source"]=actual
 var light:Dictionary=v._r130_current_lighting_receipt()
 var sun_count:=0
 var env_count:=0
 for n:Node in v.world.get_children():
  if n is DirectionalLight3D:sun_count+=1
  if n is WorldEnvironment:env_count+=1
 check(light.actual_current_light_properties_bound and light.actual_model_instance==str(v.sim.get_instance_id()) and sun_count==1 and env_count==1 and light.added_light_count==0 and not light.changed_native_visibility_or_caster_set,"actual one original world sun/environment, changed native properties only")
 var d:Array=light.actual_ground_shadow_projection_per_world_height_logical_px
 check(d.size()==2 and d[0]<-10. and absf(d[1])<absf(d[0])*.25,"real native camera projects lateral ground shadow, math only")
 light["actual_world_directional_count"]=sun_count
 light["actual_world_environment_count"]=env_count
 evidence["actual_lighting"]=light
 var trace:Dictionary=v.r123_command_trace.receipt(v)
 check(trace.observation_only and trace.model_instance==str(v.sim.get_instance_id()) and trace.serial==0 and trace.rows.is_empty() and trace.native_command_dispatch_unchanged and not trace.synthetic_input,"real native passive command trace remains idle")
 evidence["actual_idle_trace"]=trace
 check(native_state()==stable,"all visual/readback proof calls preserve native state and fog/camera")
 evidence["actual_same_model_camera_fog"]=native_state()==stable
 evidence["actual_native_tick"]=v.sim.ticks
 finish()
