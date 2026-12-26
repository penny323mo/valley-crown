extends SceneTree
func _initialize()->void:call_deferred("mount")
func mount()->void:
 var profile:String=ProjectSettings.globalize_path("user://").simplify_path()
 var data_home:String=OS.get_environment("XDG_DATA_HOME").simplify_path()
 if data_home.is_empty() or not profile.begins_with(data_home+"/"):quit(2);return
 var source:=load(OS.get_environment("VC_R184_QA_SCRIPT")) as GDScript
 if source==null or not source.can_instantiate():quit(7);return
 set_script(source);call_deferred("run")
