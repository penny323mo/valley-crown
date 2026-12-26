extends SceneTree
func _initialize()->void:call_deferred("mount")
func mount()->void:
 var p:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("VC_R274_PINS")))
 for nm:String in p.actual_packed_resources:
  if FileAccess.get_sha256("res://"+nm)!=p.actual_packed_resources[nm].sha256:push_error("R274 immutable PCK resource mismatch "+nm);quit(3);return
 if not ProjectSettings.load_resource_pack(OS.get_environment("VC_R274_OVERLAY"),true):quit(4);return
 var nm:String="frontier_v15_civic_crossroads_product_landscape_view.gd"
 if FileAccess.file_exists("res://"+nm+".remap") or FileAccess.file_exists("res://"+nm+"c") or FileAccess.get_sha256("res://"+nm)!=p.candidate_source[nm]:quit(5);return
 for k:String in ["frontier_team_view.gdc","frontier_team_match.gdc","frontier_v21_crossroads_webgpu_bridge.gdc","frontier_v15_civic_crossroads_geometry.gdc",".godot/uid_cache.bin"]:
  if FileAccess.get_sha256("res://"+k)!=p.actual_packed_resources[k].sha256:quit(6);return
 var qa:String="qa_native_count_safe_map.gd"
 if FileAccess.get_sha256("res://"+qa)!=p.candidate_source[qa]:quit(7);return
 var q:=load("res://"+qa) as GDScript
 if q==null or not q.can_instantiate():quit(8);return
 set_script(q);call_deferred("run")
