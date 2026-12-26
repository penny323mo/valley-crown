extends SceneTree
func _initialize()->void:call_deferred("mount")
func mount()->void:
 var p:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("VC_R198_PINS")))
 var arm:String=OS.get_environment("VC_R198_ARM")
 if arm not in ["old","new-optout","new"] or p.old_packed.size()!=4:quit(2);return
 for path:String in p.old_packed:
  if not FileAccess.file_exists("res://"+path) or FileAccess.get_sha256("res://"+path)!=p.old_packed[path].sha256:push_error("actual R236 private candidate packed path mismatch "+path);quit(3);return
 if arm!="old":
  if not ProjectSettings.load_resource_pack(OS.get_environment("VC_R198_PATCH"),true):quit(4);return
  for path:String in p.old_packed:
   if FileAccess.file_exists("res://"+path):push_error("old compiled path not privately removed "+path);quit(5);return
  for name:String in p.new_sources:
   if FileAccess.get_sha256("res://"+name)!=p.new_sources[name]:quit(6);return
   var loaded:=ResourceLoader.load("res://"+name,"GDScript") as GDScript
   if loaded==null or not loaded.can_instantiate() or not loaded.has_source_code() or loaded.source_code.sha256_text()!=p.new_sources[name]:push_error("actual preview candidate parse failed "+name);quit(7);return
 var qa:=load(OS.get_environment("VC_R198_QA")) as GDScript
 if qa==null or not qa.can_instantiate():quit(8);return
 set_script(qa);call_deferred("run")
