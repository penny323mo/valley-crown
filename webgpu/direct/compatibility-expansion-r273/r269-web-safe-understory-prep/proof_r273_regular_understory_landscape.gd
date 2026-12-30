extends SceneTree
## Passive normal 4P start. No altered gameplay, map, camera or actor placement.
func _initialize():call_deferred("run")
func run():
 root.size=Vector2i(960,540)
 root.content_scale_size=Vector2i(960,540)
 await process_frame
 var v=(load("res://frontier_r51_spacing_view.tscn") as PackedScene).instantiate()
 root.add_child(v);await process_frame
 if not v.start_lab(4,true):quit(1);return
 var model:int=v.sim.get_instance_id()
 var began:=Time.get_ticks_msec()
 var r:Dictionary={}
 var seen:Array=[]
 var last_count:int=-1
 while Time.get_ticks_msec()-began<30000 and v.sim.ticks<=115:
  await process_frame
  if v.sim.get_instance_id()!=model:break
  r=v.r178_meadow.receipt(v)
  var pool:Dictionary=r.r272_safe_understory.actual_regular_pool
  var count:int=pool.get("actual_regular_mesh_instances",0)
  if count>0 and count!=last_count and count==r.actual_current_cluster_count:
   seen.append({"actual_tick":v.sim.ticks,"actual_receipt":r})
   last_count=count
  if seen.size()>=2 and v.sim.ticks>=60:break
 v.set_process(false)
 var pass_now:bool=seen.size()>0 and v.sim.get_instance_id()==model and OS.get_cmdline_user_args().has("--r272-native-safe-understory-private")
 for s:Dictionary in seen:
  var x:Dictionary=s.actual_receipt
  var p:Dictionary=x.r272_safe_understory.actual_regular_pool
  pass_now=pass_now and x.r272_safe_understory.actual_safe_path and p.actual_multimesh_not_used and p.actual_unused_pool_hidden and p.actual_same_shared_mesh and x.actual_current_only_legal_authority and p.actual_regular_mesh_instances>0 and p.actual_regular_mesh_instances<=24 and p.actual_regular_mesh_instances==x.actual_current_cluster_count and x.actual_source_maps_bound and x.r207_actual_opening_composition.actual_genuine_existing_2k_ground_bound
 print("R273_NATIVE_UNDERSTORY "+JSON.stringify({"schema":"vc-r273-actual-native-regular-understory/1","pass":pass_now,"actual_receipts":seen,"last_receipt":r,"actual_root_size":[root.size.x,root.size.y],"actual_model_same":v.sim.get_instance_id()==model,"actual_ticks":v.sim.ticks,"actual_elapsed_ms":Time.get_ticks_msec()-began,"current_camera_size":v.camera.size,"current_logical_view":[root.get_visible_rect().size.x,root.get_visible_rect().size.y],"actual_raster":false,"actual_gpu_cause_proven":false,"actual_fixture_authority_changes":false,"public":false}))
 root.remove_child(v);v.queue_free()
 quit(0 if pass_now else 1)
