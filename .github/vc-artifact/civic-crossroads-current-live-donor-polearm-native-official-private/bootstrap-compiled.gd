extends SceneTree
func _initialize()->void:mount.call_deferred()
func mount()->void:
 var bridge:String="frontier_v21_crossroads_webgpu_bridge.gd"
 if FileAccess.get_sha256("res://"+bridge+".remap")!="1bdcb2eb300c665d379990de453fcc8e6f91e20098139dd218eceab3f2821e34" or FileAccess.get_sha256("res://"+bridge+"c")!=OS.get_environment("VC_COMPILED_ARMOUR_GDC_SHA") or FileAccess.file_exists("res://"+bridge):quit(2);return
 if not ProjectSettings.load_resource_pack(OS.get_environment("VC_ROLE_OVERLAY"),true):quit(3);return
 if FileAccess.get_sha256("res://"+bridge+"c")!=OS.get_environment("VC_COMPILED_ARMOUR_GDC_SHA") or FileAccess.file_exists("res://"+bridge):quit(4);return
 if FileAccess.get_sha256("res://frontier_paid_village_opening.gd")!="fe9d777517fde247aad41276614de39f41753d60eb7c723b3656f72ddecd31d6" or FileAccess.get_sha256("res://qa_paid_village_native_visible.gd")!="7e75a218a70a3482a1139b0f8934ed3faf9ff58e464a3bc013bc96e04e483e5d":quit(5);return
 var candidate:=load("res://"+bridge) as GDScript
 var qa:=load("res://qa_paid_village_native_visible.gd") as GDScript
 if candidate==null or qa==null or not candidate.can_instantiate() or not qa.can_instantiate():quit(6);return
 set_script(qa);call_deferred("run")
