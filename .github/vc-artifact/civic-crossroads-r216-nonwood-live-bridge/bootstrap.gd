extends SceneTree
func _initialize()->void:call_deferred("mount")
func mount()->void:
 var p:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("VC_R216_PINS")))
 for nm:String in p.actual_packed_resources:
  if FileAccess.get_sha256("res://"+nm)!=p.actual_packed_resources[nm].sha256:push_error("R211b immutable actual source mismatch "+nm);quit(2);return
 if not ProjectSettings.load_resource_pack(OS.get_environment("VC_R216_OVERLAY"),true):quit(3);return
 var arm:String=OS.get_environment("VC_R216_ARM")
 if arm not in ["original","candidate"]:quit(6);return
 if arm=="candidate":
  if FileAccess.file_exists("res://frontier_v21_crossroads_webgpu_bridge.gd.remap") or FileAccess.file_exists("res://frontier_v21_crossroads_webgpu_bridge.gdc"):quit(7);return
  if FileAccess.get_sha256("res://frontier_v21_crossroads_webgpu_bridge.gd")!=p.candidate_bridge_sha256:quit(8);return
  var bridge:=load("res://frontier_v21_crossroads_webgpu_bridge.gd") as GDScript
  if bridge==null or not bridge.can_instantiate() or not bridge.has_source_code() or bridge.source_code.sha256_text()!=p.candidate_bridge_sha256:quit(9);return
 for nm:String in p.research_sources:
  if FileAccess.get_sha256("res://"+nm)!=p.research_sources[nm]:quit(4);return
 var q:=load("res://qa_nonwood_stock_actual.gd") as GDScript
 if q==null or not q.can_instantiate():quit(5);return
 set_script(q);call_deferred("run")
