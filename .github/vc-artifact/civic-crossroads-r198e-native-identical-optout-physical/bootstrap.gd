extends SceneTree
func _initialize()->void:call_deferred("mount")
func mount()->void:
 var p:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("VC_R198_PINS")))
 var arm:String=OS.get_environment("VC_R198_ARM")
 if arm not in ["old","new-optout","new"] or p.old_packed.size()!=2:quit(2);return
 for path:String in p.old_packed:
  if not FileAccess.file_exists("res://"+path) or FileAccess.get_sha256("res://"+path)!=p.old_packed[path].sha256:push_error("actual R190 old official packed path mismatch "+path);quit(3);return
 if arm!="old":
  if not ProjectSettings.load_resource_pack(OS.get_environment("VC_R198_PATCH"),true):quit(4);return
  for path:String in p.old_packed:
   if FileAccess.file_exists("res://"+path):push_error("old compiled path not privately removed "+path);quit(5);return
  if FileAccess.get_sha256("res://frontier_v21_crossroads_webgpu_bridge.gd")!=p.new_bridge_sha256:quit(6);return
  var bridge:=ResourceLoader.load("res://frontier_v21_crossroads_webgpu_bridge.gd","GDScript") as GDScript
  if bridge==null or not bridge.can_instantiate() or not bridge.has_source_code() or bridge.source_code.sha256_text()!=p.new_bridge_sha256:push_error("actual R198 candidate parse failed");quit(7);return
 var qa:=load(OS.get_environment("VC_R198_QA")) as GDScript
 if qa==null or not qa.can_instantiate():quit(8);return
 set_script(qa);call_deferred("run")
