extends SceneTree
func _initialize()->void:mount.call_deferred()
func mount()->void:
 var bridge:String="frontier_v21_crossroads_webgpu_bridge.gd"
 var p:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("VC_ROLE_SOURCE_PINS")))
 if p.is_empty():quit(2);return
 for nm:String in p.actual_packed_resources:
  if FileAccess.get_sha256("res://"+nm)!=p.actual_packed_resources[nm]:push_error("EXACT LIVE ARMOUR donor mismatch "+nm);quit(3);return
 if not ProjectSettings.load_resource_pack(OS.get_environment("VC_ROLE_OVERLAY"),true):quit(4);return
 if FileAccess.file_exists("res://"+bridge+".remap") or FileAccess.file_exists("res://"+bridge+"c"):quit(5);return
 for nm:String in p.research_sources:
  if FileAccess.get_sha256("res://"+nm)!=p.research_sources[nm]:push_error("EXACT LIVE ARMOUR source mismatch "+nm);quit(6);return
 var controller:=load("res://frontier_paid_village_opening.gd") as GDScript
 var candidate:=load("res://"+bridge) as GDScript
 var qa:=load("res://qa_paid_village_native_visible.gd") as GDScript
 if controller==null or candidate==null or qa==null or not controller.can_instantiate() or not candidate.can_instantiate() or not qa.can_instantiate():quit(7);return
 if candidate.source_code!=FileAccess.get_file_as_string("res://"+bridge):quit(8);return
 set_script(qa);call_deferred("run")
