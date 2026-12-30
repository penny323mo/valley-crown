extends SceneTree
## R125 single real early opening witness only; no paid forge replay.
const Scene=preload("res://frontier_r51_spacing_view.tscn")
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const Inspection=preload("res://frontier_realm_resource_inspection.gd")
const ORE_SHA="26c8a07cc5ff2f9d9bbb9776df04a0324a8dde9a4fa6f53f25a768f1135a0d74"
const ORE_MAPS={"diff":"90bbaa17c1fe0254d2b0b6e5148264fa834953a72724d566f14af029eebe3ca3","normal":"0810cf6e89d89bb6eb065b4d2e2855288f5dcbd2c15c6e40ab90d462021b50aa","arm":"c57187c5746b6be913fa53846cb44ff78743e7ca5000f131c9627b99563c2b87"}
const GROUND_SHA="0c0bad0630f282aa9590ddc8fe1b913f5d198da714cee7e10fcfc6769e2f06c9"
const GROUND_NORMAL=["df0cf0ce96e653f033e5b934d5b12995464bda027aa53bd12e329be889aa9f45","e25c3e4574021fafb3737c56a2b7373c84f1f0b9bce99b94c2b565b8cd7fd55e"]
const GROUND_DIFF=["8e1c6d21365d4b89bc5a35ab664da98a78dbc3ab9ba6100474881c8619a5b113","e6b353085d0fc0062832e70cfdf1b77f8b886a1fbb303541479e4f99a3b3ee79"]
var v
var failures:Array[String]=[]
var evidence:Dictionary={"fixture_bank":false,"fixture_positions":false,"fixture_age":false,"opening_only":true}
func _initialize():call_deferred("run")
func xy(p:Vector2i)->Array:return [p.x,p.y]
func check(ok:bool,label:String)->bool:
 if not ok:failures.append(label);printerr("FAIL ",label)
 return ok
func finish():
 evidence.merge({"schema":"vc-r125-native-opening-ore-ground/1","pass":failures.is_empty(),"failures":failures,"actual_raster":false,"phone":false,"public":false})
 print("R125_NATIVE_OPENING_ORE_GROUND_PROOF "+JSON.stringify(evidence))
 if is_instance_valid(v) and v.is_inside_tree():root.remove_child(v);v.queue_free()
 quit(0 if failures.is_empty() else 1)
func run():
 v=Scene.instantiate();root.add_child(v);await process_frame
 if not check(v.start_lab(4,true),"actual native current 4P opening"):finish();return
 v.set_process(false)
 if not check(Scope.active_view(v),"exact current 4P scope"):finish();return
 var g=v.sim
 g.advance_ticks(26)
 var stable:=native_state(g)
 await prove_opening_ore(g)
 check(native_state(g)==stable,"actual original native state unchanged during opening visual proof")
 finish()
func prove_ground()->bool:
 var r:Dictionary=v.r70_native_hd_receipt()
 var env:Dictionary=v.r82_native_environment_receipt()
 var ground:Dictionary=v.r89_courtyard._ground(v,true)
 if not check(not ground.is_empty(),"exact actual current photo-forward ground, original authority masks"):return false
 var mat:ShaderMaterial=ground.material
 var actual={"native_ground_actual_bound":r.native_ground_actual_bound,"source_pixels":r.ground_source_pixels,"source_sha":r.ground_source_sha256,"actual_shader_sha256":mat.shader.code.sha256_text(),"actual_normal_maps_bound":env.actual_normal_maps_bound,"ground_material_profile":env.ground_material_profile,"ground_boundary_profile":env.ground_boundary_profile,"ground_photo_response_profile":env.ground_photo_response_profile,"normal_source_pixels":env.normal_source_pixels,"normal_source_sha256":env.normal_source_sha256}
 evidence["actual_ground_source"]=actual
 if not check(r.native_ground_actual_bound and r.ground_source_pixels==[2048,2048] and r.ground_source_sha256==GROUND_DIFF and mat.shader.code.sha256_text()==GROUND_SHA and env.actual_normal_maps_bound and env.normal_source_pixels==[2048,2048] and env.normal_source_sha256==GROUND_NORMAL and env.ground_photo_response_profile=="vc-r125-original-photo-forward/1" and env.ground_boundary_profile=="vc-r101-continuous-broad-legal-decor/1","actual exact original 2K meadow/track and matched2K relief on current R125 source-forward shader, same original masks"):return false
 if not check(mat.get_shader_parameter("meadow_photo")==v.r70_native_hd.textures.meadow_diff and mat.get_shader_parameter("track_photo")==v.r70_native_hd.textures.earth_diff and mat.get_shader_parameter("r82_leaf_normal")==v.r82_environment.normals.r82_leaf_normal and mat.get_shader_parameter("r82_track_normal")==v.r82_environment.normals.r82_track_normal,"actual original 2K ground diffuse/normal texture object bindings"):return false
 print("R125_NATIVE_GROUND_SOURCE_WITNESS "+JSON.stringify(actual))
 return true

func native_state(g)->Dictionary:
 return {"people":g.people.duplicate(true),"stock":g.stock.duplicate(true),"players":g.players.duplicate(true),"sites":g.sites.duplicate(true),"blockers":g.blockers.duplicate(true),"stock_mask":g.map.stock_mask.duplicate(true),"stock_cover":g.map.stock_cover.duplicate(true),"ticks":g.ticks}

func ore_check(ok:bool,label:String)->bool:
 if not ok:failures.append(label);printerr("FAIL ",label)
 return ok

func projected_query_rect(n:MeshInstance3D,pose:Transform3D)->Rect2:
 var box:=n.mesh.get_aabb()
 var rect:=Rect2()
 for i:int in range(8):
  var p:Vector3=pose*box.get_endpoint(i)
  var q:Vector2=v.camera.unproject_position(p)
  rect=Rect2(q,Vector2.ZERO) if i==0 else rect.expand(q)
 return rect

func query_samples(n:MeshInstance3D,rect:Rect2)->Array:
 var points:Array=[rect.get_center(),rect.position+Vector2.ONE,rect.end-Vector2.ONE,Vector2(rect.position.x-2.,rect.get_center().y),Vector2(rect.end.x+2.,rect.get_center().y),Vector2(rect.get_center().x,rect.position.y-2.),Vector2(rect.get_center().x,rect.end.y+2.)]
 var result:Array=[]
 for p:Vector2 in points:result.append(Inspection.projected_mesh_contains(v,n,p))
 return result

func prove_opening_ore(g):
 # This is early real opening tick26, no paid gameplay. Camera only
 # navigates to actual current home stock; never move
 # stock, actor, camera-independent fog or model state.
 var id:=-1
 for key:int in g.players[0].stocks:
  var s:Dictionary=g.stock[key]
  var mask:Array=g.map.stock_mask.get(s.pos,[])
  if s.kind==2 and s.owner==0 and s.left>0 and s.source<0 and mask.size()==9 and mask.all(func(c):return g._visible(0,c)):
   id=key;break
 if not ore_check(id>=0,"actual early opening own current 9-cell iron stock"):return
 var stock:Dictionary=g.stock[id]
 var stable:=native_state(g)
 v.pan(v.where(stock.pos)-v.focus)
 v.refresh(0.)
 if not ore_check(native_state(g)==stable and v.resource_views.has(id),"actual existing home ore visual and no model mutation"):return
 var holder:Node3D=v.resource_views[id][0]
 var n:=holder.get_meta("realm_stock_photo",null) as MeshInstance3D
 var fallback:=holder.get_meta("realm_stock_original",null) as MeshInstance3D
 if not ore_check(is_instance_valid(n) and n.is_visible_in_tree() and is_instance_valid(fallback) and not fallback.is_visible_in_tree() and n.mesh!=null and n.mesh.get_surface_count()==1 and not n.has_meta("r122_original_ore_inspection_pose"),"actual original visible photographic ore baseline with hidden fallback"):return
 var mesh:=n.mesh;var old_pose:=n.transform;var old_material:=n.material_override
 var arr:Array=mesh.surface_get_arrays(0)
 if not ore_check(arr[Mesh.ARRAY_VERTEX].size()==2520 and arr[Mesh.ARRAY_INDEX].size()==6120 and arr[Mesh.ARRAY_TEX_UV].size()==2520,"actual original 2040tri/2520vertex ore geometry"):return
 var original_rect:=projected_query_rect(n,n.global_transform)
 var old_query:=query_samples(n,original_rect)
 var sight_now:PackedByteArray=v.sight_now.duplicate()
 var sight_then:PackedByteArray=v.sight_then.duplicate()
 evidence["ore_initial"]={"id":id,"pos":xy(stock.pos),"left":stock.left,"actual_tick":g.ticks,"actual_original_query_rect":[original_rect.position.x,original_rect.position.y,original_rect.size.x,original_rect.size.y],"actual_original_query_samples":old_query}
 evidence["ore_initial"]["original_meta_absent"]=not n.has_meta("r122_original_ore_inspection_pose")
 if not ore_check(old_query==[true,true,true,false,false,false,false],"actual original ore missing-meta query has exact expected inside/outside hits"):return
 print("R125_OPENING_ORE_BASELINE "+JSON.stringify(evidence.ore_initial))
 var receipt:Dictionary={}
 for k:int in range(12):
  await process_frame
  v.refresh(0.)
  if not ore_check(native_state(g)==stable and v.sight_now==sight_now and v.sight_then==sight_then,"actual ore material frame state and fog unchanged"):return
  receipt=v.r122_ore.receipt(v)
  if receipt.actual_current_ore_rows.any(func(row):return row.id==id) or not receipt.error.is_empty():break
 evidence["actual_opening_ore"]=receipt
 var found:Array=receipt.get("actual_current_ore_rows",[]).filter(func(row):return row.id==id)
 if not ore_check(found.size()==1,"actual opening own ore source map witness: "+str(receipt.get("error",""))):return
 var row:Dictionary=found[0]
 var mat:=n.material_override as StandardMaterial3D
 if not ore_check(row.source_glb_sha256==ORE_SHA and row.same_actual_mesh and row.actual_triangles==2040 and row.original_query_pose_retained and row.original_fallback_retained and row.actual_native_current_mask.size()==9 and row.actual_diffuse_pixels==2048 and row.actual_normal_pixels==1024 and row.actual_arm_pixels==1024 and n.mesh==mesh and n.has_meta("r122_original_ore_inspection_pose") and n.get_meta("r122_original_ore_inspection_pose",null)==old_pose and mat!=null and mat.albedo_texture==v.r122_ore.textures.diff and mat.normal_texture==v.r122_ore.textures.normal and mat.ao_texture==v.r122_ore.textures.arm and mat.roughness_texture==v.r122_ore.textures.arm,"actual same original ore mesh/native query with exact 2K diffuse and matched1K PBR bindings"):return
 for k:String in ORE_MAPS:
  if not ore_check(row.source_pins[k].sha==ORE_MAPS[k] and v.r122_ore.textures[k].resource_name.contains(ORE_MAPS[k]),"actual original ore source SHA "+k):return
 var after_query:=query_samples(n,original_rect)
 var actual_original_rect:Array=row.actual_crop_witness.actual_projected_original_query_rect
 if not ore_check(actual_original_rect.size()==4 and absf(actual_original_rect[0]-original_rect.position.x)<.01 and absf(actual_original_rect[1]-original_rect.position.y)<.01 and absf(actual_original_rect[2]-original_rect.size.x)<.01 and absf(actual_original_rect[3]-original_rect.size.y)<.01 and row.actual_crop_witness.actual_projected_visual_in_viewport and after_query==old_query,"actual original projected ore inspection query unchanged and new visual fits current viewport"):return
 evidence["ore_actual_after_query"]=after_query
 # Keep actual material witness in evidence independent of later paid
 # progression. Exact reset restores native old query pose and material.
 prove_ground()
 v.r122_ore.reset()
 if not ore_check(n.mesh==mesh and n.transform==old_pose and n.material_override==old_material and not n.has_meta("r122_original_ore_inspection_pose") and native_state(g)==stable and v.sight_now==sight_now and v.sight_then==sight_then,"actual ore exact original visual/query reset and native model/fog unchanged"):return
 evidence["actual_ore_reset"]=true
 print("R125_OPENING_ORE_NATIVE_WITNESS "+JSON.stringify({"row":row,"reset":true}))

