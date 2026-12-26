extends SceneTree
func _initialize()->void:call_deferred("mount")
func mount()->void:
 var p:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("VC_R191_SOURCE_PINS")))
 for k:String in p.actual_packed_resource_pins:
  if FileAccess.get_sha256("res://"+k)!=p.actual_packed_resource_pins[k].sha256:push_error("actual R191 official native packet source different "+k);quit(6);return
 var source:=load(OS.get_environment("VC_R191_QA_SCRIPT")) as GDScript
 if source==null or not source.can_instantiate():quit(7);return
 set_script(source);call_deferred("run")
