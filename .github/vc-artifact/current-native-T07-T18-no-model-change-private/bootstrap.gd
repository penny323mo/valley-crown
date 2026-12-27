extends SceneTree
func _initialize()->void:mount.call_deferred()
func mount()->void:
 var ids:Dictionary={"frontier_team_match.gd":["4ab01626a347b99d994019d5b35d48a0d9d8dbfb1bb62b39255a7c2586297440","c0fcd1a843d628f3bc4269b3bcb1b58d2f59b0ca61d9c7ac80dad98bfb5732ea"],"frontier_v21_crossroads_webgpu_bridge.gd":["1bdcb2eb300c665d379990de453fcc8e6f91e20098139dd218eceab3f2821e34","8605f8acdf7cd226c4ea874942a5516b3d3a2d3014241bd413f79c332cb623e8"]}
 for f:String in ids:
  if FileAccess.get_sha256("res://"+f+".remap")!=ids[f][0] or FileAccess.get_sha256("res://"+f+"c")!=ids[f][1] or FileAccess.file_exists("res://"+f):quit(2);return
 if not ProjectSettings.load_resource_pack(OS.get_environment("VC_ROLE_OVERLAY"),true):quit(3);return
 for f:String in ids:
  if FileAccess.get_sha256("res://"+f+".remap")!=ids[f][0] or FileAccess.get_sha256("res://"+f+"c")!=ids[f][1] or FileAccess.file_exists("res://"+f):quit(4);return
 if FileAccess.get_sha256("res://frontier_paid_village_opening.gd")!="fe9d777517fde247aad41276614de39f41753d60eb7c723b3656f72ddecd31d6" or FileAccess.get_sha256("res://qa_paid_village_native_visible.gd")!="efd274c11f4560af8f5bb5b7bb3711570b5808f6a8140aebcbb77f43d29280b1":quit(5);return
 var model:=load("res://frontier_team_match.gd") as GDScript
 var bridge:=load("res://frontier_v21_crossroads_webgpu_bridge.gd") as GDScript
 var qa:=load("res://qa_paid_village_native_visible.gd") as GDScript
 if model==null or bridge==null or qa==null or not model.can_instantiate() or not bridge.can_instantiate() or not qa.can_instantiate():quit(6);return
 if OS.get_environment("VC_T07_T18_PARSE_ONLY")=="1":quit(0);return
 set_script(qa);call_deferred("run")
