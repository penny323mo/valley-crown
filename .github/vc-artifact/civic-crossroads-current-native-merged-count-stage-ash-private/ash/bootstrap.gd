extends SceneTree
func _initialize()->void:call_deferred("mount")
func mount()->void:
 var p:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("VC_R210_PINS")))
 for nm:String in p.actual_packed_resources:
  if FileAccess.get_sha256("res://"+nm)!=p.actual_packed_resources[nm].sha256:push_error("ASH immutable actual native source mismatch "+nm);quit(2);return
 var out:String=OS.get_environment("VC_ACTUAL_CLOSE_DIR").path_join("native-notices")
 if DirAccess.make_dir_recursive_absolute(out)!=OK:quit(3);return
 for nm:String in p.actual_notice_paths:
  var name_:String=nm.replace("/","__")
  var bytes:=FileAccess.get_file_as_bytes("res://"+nm)
  var f:=FileAccess.open(out.path_join(name_),FileAccess.WRITE)
  if f==null or bytes.size()!=p.actual_packed_resources[nm].bytes:quit(4);return
  f.store_buffer(bytes);f.close()
  if FileAccess.get_sha256(out.path_join(name_))!=p.actual_packed_resources[nm].sha256:quit(5);return
 if FileAccess.file_exists("res://frontier_v21_crossroads_webgpu_bridge.gd") or not FileAccess.file_exists("res://frontier_v21_crossroads_webgpu_bridge.gd.remap"):quit(9);return
 if not ProjectSettings.load_resource_pack(OS.get_environment("VC_R210_OVERLAY"),true):quit(6);return
 if FileAccess.file_exists("res://frontier_v21_crossroads_webgpu_bridge.gd.remap") or FileAccess.file_exists("res://frontier_v15_civic_crossroads_product_landscape_view.gd.remap") or FileAccess.file_exists("res://frontier_v15_civic_crossroads_product_landscape_view.gdc"):quit(10);return
 for nm:String in p.actual_packed_resources:
  if nm in ["frontier_v21_crossroads_webgpu_bridge.gd.remap","frontier_v15_civic_crossroads_product_landscape_view.gd.remap","frontier_v15_civic_crossroads_product_landscape_view.gdc"]:continue
  if FileAccess.get_sha256("res://"+nm)!=p.actual_packed_resources[nm].sha256:quit(11);return
 for nm:String in p.research_sources:
  if FileAccess.get_sha256("res://"+nm)!=p.research_sources[nm]:quit(7);return
 var bridge:=load("res://frontier_v21_crossroads_webgpu_bridge.gd") as GDScript
 if bridge==null or bridge.source_code!=FileAccess.get_file_as_string("res://frontier_v21_crossroads_webgpu_bridge.gd") or bridge.reload()!=OK or not bridge.can_instantiate():quit(12);return
 var auth:=load("res://frontier_v25_current_ash_settlement_authority.gd") as GDScript
 if auth==null or auth.source_code!=FileAccess.get_file_as_string("res://frontier_v25_current_ash_settlement_authority.gd") or not auth.can_instantiate():quit(13);return
 var landscape:=load("res://frontier_v15_civic_crossroads_product_landscape_view.gd") as GDScript
 if landscape==null or landscape.source_code!=FileAccess.get_file_as_string("res://frontier_v15_civic_crossroads_product_landscape_view.gd") or landscape.reload()!=OK or not landscape.can_instantiate():quit(14);return
 var q:=load("res://qa_paid_village_native_visible.gd") as GDScript
 if q==null or not q.can_instantiate():quit(8);return
 if OS.get_environment("VC_ASH_PARSE_ONLY")=="1":print("ASH_V25_EXACT_PARSER_OK");quit(0);return
 set_script(q);call_deferred("run")
