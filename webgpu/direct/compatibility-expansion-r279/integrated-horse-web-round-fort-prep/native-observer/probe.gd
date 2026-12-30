extends SceneTree
var v
func _initialize():call_deferred("run")
func run():
 var candidate_path:String=OS.get_environment("VC_R278_CANDIDATE")
 var expected:String="0f9a80c37089c6f2646e050a2c121b89d91e3cd3db6efe59fedda3ce522c72c7"
 var target:="res://frontier_r78_native_detailed_keep.gd"
 if FileAccess.get_sha256(candidate_path)!=expected or ResourceLoader.has_cached(target):
  print("R278_OBSERVER_HOLD identity prerequisite");quit(2);return
 var candidate:=GDScript.new()
 candidate.source_code=FileAccess.get_file_as_string(candidate_path)
 var err:=candidate.reload()
 if err!=OK:
  print("R278_OBSERVER_HOLD exact candidate reload "+str(err));quit(2);return
 candidate.take_over_path(target)
 if ResourceLoader.load(target)!=candidate:
  print("R278_OBSERVER_HOLD exact identity");quit(2);return
 var scene:=load("res://frontier_r51_spacing_view.tscn") as PackedScene
 v=scene.instantiate();root.add_child(v);await process_frame
 if v.r78_detailed_keep.get_script()!=candidate or not v.start_lab(4,true):
  print("R278_OBSERVER_HOLD actual scene identity/open");quit(2);return
 var started:=Time.get_ticks_msec()
 var rows:Array=[]
 var last:=-1
 var report:Dictionary={}
 while Time.get_ticks_msec()-started<35000:
  await process_frame
  if v.sim.ticks==last:continue
  last=v.sim.ticks
  if last<40:continue
  report=v.r78_detailed_keep_receipt()
  var r:Dictionary=report.get("r278_authentic_round_shoulders",{})
  if not r.is_empty() and (r.actual_current_count==2 or not r.error.is_empty() or is_instance_valid(v.r78_detailed_keep.r278_holder)): 
   rows.append({"native_tick":last,"r278":r,"r263_current":report.r263_original_fort_masonry.actual_current_bound,"same_script":v.r78_detailed_keep.get_script()==candidate,"holder_visible":is_instance_valid(v.r78_detailed_keep.r278_holder) and v.r78_detailed_keep.r278_holder.is_visible_in_tree(),"native_footprint_count":v.sim.civic_keep_footprint(v.seat).size()})
   if rows.size()>=3 or not r.error.is_empty():break
 var ok:bool=not rows.is_empty() and rows[-1].r278.actual_current_count==2
 print("R278_OBSERVER_RESULT "+JSON.stringify({"schema":"vc-r278-exact-external-native-observation/1","exact_candidate_sha":expected,"pass":ok,"source_resource_override_only":true,"actual_imported_base":"R270","base_source_mutation":false,"native_tick":last,"observations":rows,"elapsed_ms":Time.get_ticks_msec()-started,"actual_raster":false,"actor_occlusion_transition_witnessed":false,"public":false}))
 root.remove_child(v);v.queue_free()
 quit(0 if ok else 2)
