extends SceneTree
func _initialize()->void:call_deferred("mount")
func mount()->void:
 var p:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("VC_R238_PINS")))
 for nm:String in p.actual_packed_resources:
  if FileAccess.get_sha256("res://"+nm)!=p.actual_packed_resources[nm].sha256:push_error("R238 immutable actual source mismatch "+nm);quit(2);return
 if not ProjectSettings.load_resource_pack(OS.get_environment("VC_R238_OVERLAY"),true):quit(3);return
 for f:String in p.replacements:
  if FileAccess.file_exists("res://"+f+".remap") or FileAccess.file_exists("res://"+f.trim_suffix(".gd")+".gdc"):quit(6);return
 for nm:String in p.research_sources:
  if FileAccess.get_sha256("res://"+nm)!=p.research_sources[nm]:quit(4);return
 var q:=load("res://qa_riverwood_product_noargs.gd") as GDScript
 if q==null or not q.can_instantiate():quit(5);return
 set_script(q);call_deferred("run")
