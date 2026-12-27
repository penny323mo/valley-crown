extends SceneTree
func _initialize()->void:mount.call_deferred()
func mount()->void:
 var ids:Dictionary={"frontier_team_match.gd":["4ab01626a347b99d994019d5b35d48a0d9d8dbfb1bb62b39255a7c2586297440",OS.get_environment("VC_COMPILED_MOUNTED_MODEL_GDC_SHA")],"frontier_v21_crossroads_webgpu_bridge.gd":["1bdcb2eb300c665d379990de453fcc8e6f91e20098139dd218eceab3f2821e34",OS.get_environment("VC_COMPILED_MOUNTED_BRIDGE_GDC_SHA")]}
 for f:String in ids:
  if FileAccess.get_sha256("res://"+f+".remap")!=ids[f][0] or FileAccess.get_sha256("res://"+f+"c")!=ids[f][1] or FileAccess.file_exists("res://"+f):quit(2);return
 if not ProjectSettings.load_resource_pack(OS.get_environment("VC_ROLE_OVERLAY"),true):quit(3);return
 for f:String in ids:
  if FileAccess.get_sha256("res://"+f+".remap")!=ids[f][0] or FileAccess.get_sha256("res://"+f+"c")!=ids[f][1] or FileAccess.file_exists("res://"+f):quit(4);return
 if FileAccess.get_sha256("res://frontier_paid_village_opening.gd")!="fe9d777517fde247aad41276614de39f41753d60eb7c723b3656f72ddecd31d6" or FileAccess.get_sha256("res://qa_paid_village_native_visible.gd")!="70027a6d18716ee77db0710900068f18ca03d24c2afed286ae26f22c6841d654":quit(5);return
 var model:=load("res://frontier_team_match.gd") as GDScript
 var bridge:=load("res://frontier_v21_crossroads_webgpu_bridge.gd") as GDScript
 var qa:=load("res://qa_paid_village_native_visible.gd") as GDScript
 if model==null or bridge==null or qa==null or not model.can_instantiate() or not bridge.can_instantiate() or not qa.can_instantiate():quit(6);return
 set_script(qa);call_deferred("run")
