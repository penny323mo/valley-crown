extends SceneTree
func _initialize()->void:call_deferred("mount")
func mount()->void:
 var p:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("VC_R219_PINS")))
 for nm:String in p.actual_packed_resources:
  if FileAccess.get_sha256("res://"+nm)!=p.actual_packed_resources[nm].sha256:push_error("R210 immutable actual source mismatch "+nm);quit(2);return
 if not ProjectSettings.load_resource_pack(OS.get_environment("VC_R219_OVERLAY"),true):quit(3);return
 if FileAccess.file_exists("res://frontier_v19_civic_crossroads_product_versions.gd.remap") or FileAccess.file_exists("res://frontier_v19_civic_crossroads_product_versions.gdc"):quit(6);return
 if FileAccess.file_exists("res://frontier_v15_crossroads_ridge.gd.remap") or FileAccess.file_exists("res://frontier_v15_crossroads_ridge.gdc"):quit(7);return
 if FileAccess.file_exists("res://frontier_v19_civic_crossroads_product_geometry_scope.gd.remap") or FileAccess.file_exists("res://frontier_v19_civic_crossroads_product_geometry_scope.gdc"):quit(8);return
 if FileAccess.file_exists("res://frontier_v15_civic_crossroads_product_landscape_view.gd.remap") or FileAccess.file_exists("res://frontier_v15_civic_crossroads_product_landscape_view.gdc"):quit(9);return
 if FileAccess.file_exists("res://frontier_v19_timber_gate_forecourt.gd.remap") or FileAccess.file_exists("res://frontier_v19_timber_gate_forecourt.gdc"):quit(9);return
 for nm:String in p.research_sources:
  if FileAccess.get_sha256("res://"+nm)!=p.research_sources[nm]:quit(4);return
 var q:=load("res://qa_riverwood_native_current_visible.gd") as GDScript
 if q==null or not q.can_instantiate():quit(5);return
 set_script(q);call_deferred("run")
