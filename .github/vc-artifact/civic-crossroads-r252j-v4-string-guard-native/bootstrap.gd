extends SceneTree
func _initialize()->void:call_deferred("mount")
func mount()->void:
 var p:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("VC_R252J_PINS")))
 var mode:=OS.get_environment("VC_ARM")
 if mode not in ["baseline","candidate"]:quit(2);return
 for nm:String in p.actual_packed_resources:
  if FileAccess.get_sha256("res://"+nm)!=p.actual_packed_resources[nm].sha256:push_error("R252J immutable actual PCK mismatch "+nm);quit(3);return
 if not ProjectSettings.load_resource_pack(OS.get_environment("VC_R252J_OVERLAY"),true):quit(4);return
 if mode=="candidate":
  if FileAccess.file_exists("res://frontier_v21_crossroads_webgpu_bridge.gd.remap") or FileAccess.file_exists("res://frontier_v21_crossroads_webgpu_bridge.gdc") or FileAccess.get_sha256("res://frontier_v21_crossroads_webgpu_bridge.gd")!=p.research_sources["frontier_v21_crossroads_webgpu_bridge.gd"]:quit(5);return
 else:
  for nm:String in p.actual_packed_resources:
   if FileAccess.get_sha256("res://"+nm)!=p.actual_packed_resources[nm].sha256:quit(6);return
 if FileAccess.get_sha256("res://qa_v4_string_guard_native.gd")!=p.research_sources["qa_v4_string_guard_native.gd"]:quit(7);return
 var q:=load("res://qa_v4_string_guard_native.gd") as GDScript
 if q==null or not q.can_instantiate():quit(8);return
 set_script(q);call_deferred("run")
