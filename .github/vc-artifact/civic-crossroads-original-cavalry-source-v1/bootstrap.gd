extends SceneTree
func _initialize()->void:call_deferred("mount")
func mount()->void:
 var p:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("VC_ORIGINAL_HORSE_PINS")))
 for nm:String in p.actual_packed_resources:
  if FileAccess.get_sha256("res://"+nm)!=p.actual_packed_resources[nm].sha256:push_error("actual original horse resource mismatch "+nm);quit(2);return
 if not ProjectSettings.load_resource_pack(OS.get_environment("VC_ORIGINAL_HORSE_OVERLAY"),true):quit(4);return
 var file:String="res://qa_original_horse_role_export.gd"
 if FileAccess.get_sha256(file)!=p.actual_fixture_sha256:quit(3);return
 var q:=load(file) as GDScript
 if q==null or not q.can_instantiate():quit(5);return
 set_script(q);call_deferred("run")
