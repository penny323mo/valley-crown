extends SceneTree
func _initialize()->void:call_deferred("mount")
func mount()->void:
 var pins:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("VC_R190_PACK_PINS")))
 if pins.old_packed.size()!=8 or pins.new_sources.size()!=5:quit(2);return
 for path:String in pins.old_packed:
  if not FileAccess.file_exists("res://"+path) or FileAccess.get_sha256("res://"+path)!=pins.old_packed[path].sha256:push_error("actual old official packed path mismatch "+path);quit(3);return
 if not ProjectSettings.load_resource_pack(OS.get_environment("VC_R190_PATCH"),true):quit(4);return
 for path:String in pins.old_packed:
  if FileAccess.file_exists("res://"+path):push_error("old compiled path not privately removed "+path);quit(5);return
 for path:String in pins.new_sources:
  if FileAccess.get_sha256("res://"+path)!=pins.new_sources[path].sha256:push_error("actual new source hash mismatch "+path);quit(6);return
 for path:String in ["frontier_v22_current_terrain_authority.gd","frontier_v22_tevy_settlement_authority.gd","frontier_v22_current_stock_art_authority.gd","frontier_v21_crossroads_webgpu_bridge.gd"]:
  var source:=ResourceLoader.load("res://"+path,"GDScript") as GDScript
  if source==null or not source.can_instantiate() or not source.has_source_code() or source.source_code.sha256_text()!=pins.new_sources[path].sha256:push_error("actual candidate parse "+path);quit(7);return
 print("R190 ACTUAL DIRECT OFFICIAL PCK exact eight compiled paths removed only in private overlay, five source paths verified")
 var qa:=load("res://qa_lifecycle_native.gd") as GDScript
 if qa==null or not qa.can_instantiate():quit(8);return
 set_script(qa);call_deferred("run")
