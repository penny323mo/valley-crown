extends SceneTree
func _initialize()->void:call_deferred("mount")
func mount()->void:
 # --main-pack is the independently admitted actual R180 official Web pack,
 # not native stacked surrogate; no live game, world or remote I/O.
 var compiled:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("VC_R181_ROLE_PINS"))).actual_exact_shared_packed_resources
 for k:String in compiled:
  if FileAccess.get_sha256("res://"+k)!=compiled[k].sha256:push_error("actual role resource different "+k);quit(6);return
 print("R181 VERIFIED ACTUAL OFFICIAL PACK ROLE RESOURCES ",compiled.size())
 var source:=load(OS.get_environment("VC_R181_QA_SCRIPT")) as GDScript
 if source==null or not source.can_instantiate():quit(7);return
 set_script(source);call_deferred("run")
