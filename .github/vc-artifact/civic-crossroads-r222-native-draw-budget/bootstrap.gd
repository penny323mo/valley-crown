extends SceneTree
func _initialize()->void:call_deferred("mount")
func mount()->void:
 var p:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("VC_R222_PINS")))
 for nm:String in p.actual_packed_resources:
  if FileAccess.get_sha256("res://"+nm)!=p.actual_packed_resources[nm].sha256:push_error("R222 immutable actual source mismatch "+nm);quit(2);return
 if not ProjectSettings.load_resource_pack(OS.get_environment("VC_R222_OVERLAY"),true):quit(3);return
 var impl:String=OS.get_environment("VC_R222_IMPL")
 if impl not in ["official","candidate"]:quit(6);return
 if impl=="candidate":
  if FileAccess.file_exists("res://frontier_v21_crossroads_webgpu_bridge.gd.remap") or FileAccess.file_exists("res://frontier_v21_crossroads_webgpu_bridge.gdc"):quit(7);return
  for nm:String in p.candidate_sources:
   if FileAccess.get_sha256("res://"+nm)!=p.candidate_sources[nm]:quit(8);return
  var bridge:=load("res://frontier_v21_crossroads_webgpu_bridge.gd") as GDScript
  if bridge==null or not bridge.can_instantiate() or not bridge.has_source_code() or bridge.source_code.sha256_text()!=p.candidate_sources["frontier_v21_crossroads_webgpu_bridge.gd"]:quit(9);return
 else:
  if FileAccess.get_sha256("res://frontier_v21_crossroads_webgpu_bridge.gdc")!=p.actual_packed_resources["frontier_v21_crossroads_webgpu_bridge.gdc"].sha256 or FileAccess.file_exists("res://frontier_v24_external_battle_draw_budget.gd"):quit(10);return
 for nm:String in p.research_sources:
  if FileAccess.get_sha256("res://"+nm)!=p.research_sources[nm]:quit(4);return
 var q:=load("res://qa_native_draw_budget_parity.gd") as GDScript
 if q==null or not q.can_instantiate():quit(5);return
 set_script(q);call_deferred("run")
