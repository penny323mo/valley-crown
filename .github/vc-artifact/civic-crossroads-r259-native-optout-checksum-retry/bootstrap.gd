extends SceneTree
func _initialize()->void:call_deferred("mount")
func mount()->void:
 var p:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("VC_R198_PINS")))
 var arm:String=OS.get_environment("VC_R198_ARM")
 if arm not in ["old","new-optout","new"]:quit(2);return
 var rows:Dictionary=p.old_packed if arm=="old" else p.new_packed
 if rows.size()!=8:quit(3);return
 for path:String in rows:
  if not FileAccess.file_exists("res://"+path) or FileAccess.get_sha256("res://"+path)!=rows[path].sha256:push_error("actual official PCK compiled path mismatch "+path);quit(4);return
 var qa:=load(OS.get_environment("VC_R198_QA")) as GDScript
 if qa==null or not qa.can_instantiate():quit(5);return
 set_script(qa);call_deferred("run")
