extends SceneTree
func _initialize()->void:mount.call_deferred()
func mount()->void:
 var prior:Dictionary={"frontier_team_match.gd.remap":"4ab01626a347b99d994019d5b35d48a0d9d8dbfb1bb62b39255a7c2586297440","frontier_team_match.gdc":"c0fcd1a843d628f3bc4269b3bcb1b58d2f59b0ca61d9c7ac80dad98bfb5732ea","frontier_v21_crossroads_webgpu_bridge.gd.remap":"1bdcb2eb300c665d379990de453fcc8e6f91e20098139dd218eceab3f2821e34","frontier_v21_crossroads_webgpu_bridge.gdc":"8143e0785cd9db7e099370c5846a9f3388743e5d722bd27306f3ecff76f40554"}
 for f:String in prior:
  if FileAccess.get_sha256("res://"+f)!=prior[f]:push_error("exact actual 831 donor resource mismatch "+f);quit(2);return
 if FileAccess.file_exists("res://frontier_team_match.gd") or FileAccess.file_exists("res://frontier_v21_crossroads_webgpu_bridge.gd"):quit(3);return
 if not ProjectSettings.load_resource_pack(OS.get_environment("VC_ROLE_OVERLAY"),true):quit(4);return
 for f:String in prior:
  if FileAccess.file_exists("res://"+f):quit(5);return
 var sources:Dictionary={"frontier_team_match.gd":"99d5308d622873ec554fba8ec2a5ecba9ac896e86f7474a0d84fdaa7e1483751","frontier_v21_crossroads_webgpu_bridge.gd":"e66a22d2bb0bde82658a88a099dba58cc1dc38d974530509fd3d13b4c550cc12","frontier_paid_village_opening.gd":"fe9d777517fde247aad41276614de39f41753d60eb7c723b3656f72ddecd31d6","qa_paid_village_native_visible.gd":"70027a6d18716ee77db0710900068f18ca03d24c2afed286ae26f22c6841d654"}
 for f:String in sources:
  if FileAccess.get_sha256("res://"+f)!=sources[f]:push_error("exact candidate source mismatch "+f);quit(6);return
 var model:=load("res://frontier_team_match.gd") as GDScript
 var bridge:=load("res://frontier_v21_crossroads_webgpu_bridge.gd") as GDScript
 var controller:=load("res://frontier_paid_village_opening.gd") as GDScript
 var qa:=load("res://qa_paid_village_native_visible.gd") as GDScript
 for script:GDScript in [model,bridge,controller,qa]:
  if script==null or not script.can_instantiate():quit(7);return
  if script.source_code!=FileAccess.get_file_as_string(script.resource_path):quit(8);return
 set_script(qa);call_deferred("run")
