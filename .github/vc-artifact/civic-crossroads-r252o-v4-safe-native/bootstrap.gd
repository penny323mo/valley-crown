extends SceneTree
func _initialize()->void:call_deferred("mount")
func mount()->void:
 var p:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("VC_R252O_PINS")))
 if OS.get_environment("VC_ARM")!="candidate":quit(2);return
 for nm:String in p.actual_packed_resources:
  if FileAccess.get_sha256("res://"+nm)!=p.actual_packed_resources[nm].sha256:push_error("R252O immutable actual PCK mismatch "+nm);quit(3);return
 if not ProjectSettings.load_resource_pack(OS.get_environment("VC_R252O_OVERLAY"),true):quit(4);return
 for nm:String in ["frontier_v15_civic_crossroads_product_landscape_view.gd","frontier_v21_crossroads_webgpu_bridge.gd"]:
  if FileAccess.file_exists("res://"+nm+".remap") or FileAccess.file_exists("res://"+nm+"c") or FileAccess.get_sha256("res://"+nm)!=p.research_sources[nm]:quit(5);return
 if FileAccess.get_sha256("res://.godot/uid_cache.bin")!=p.actual_packed_resources[".godot/uid_cache.bin"].sha256:quit(6);return
 if FileAccess.get_sha256("res://qa_native_v4_safe_recovery.gd")!=p.research_sources["qa_native_v4_safe_recovery.gd"]:quit(7);return
 var q:=load("res://qa_native_v4_safe_recovery.gd") as GDScript
 if q==null or not q.can_instantiate():quit(8);return
 set_script(q);call_deferred("run")
