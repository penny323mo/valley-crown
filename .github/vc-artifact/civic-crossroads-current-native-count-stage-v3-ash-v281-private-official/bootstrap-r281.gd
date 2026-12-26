extends SceneTree
func _initialize()->void:mount.call_deferred()
func mount()->void:
 var b:String="frontier_v21_crossroads_webgpu_bridge.gd"
 var h:String="frontier_v26_current_outpost_stock_presentation.gd"
 var q:String="qa-r281-wire.gd"
 if FileAccess.get_sha256("res://"+b+".remap")!="1bdcb2eb300c665d379990de453fcc8e6f91e20098139dd218eceab3f2821e34" or FileAccess.get_sha256("res://"+b+"c")!="470facfe2e7fcde74955d708adae4d22384acd6e5df063eceb165518aafadffb":quit(3);return
 if not ProjectSettings.load_resource_pack(OS.get_environment("VC_R281_OVERLAY"),true):quit(4);return
 if FileAccess.file_exists("res://"+b+".remap") or FileAccess.file_exists("res://"+b+"c") or FileAccess.get_sha256("res://"+b)!="1159604a499d6437b043a40c02bdc8524e2a58325a00d3434f7a376ef04ee38a":quit(5);return
 if FileAccess.get_sha256("res://"+h)!=OS.get_environment("VC_R281_HELPER_SHA") or FileAccess.get_sha256("res://"+q)!="48d3b77f4098e162b51874ec0ba86a1611884359989a84cc4176607a10b582cc":quit(6);return
 for p:String in [h,b]:
  var x:=load("res://"+p) as GDScript
  if x==null or not x.can_instantiate() or x.source_code!=FileAccess.get_file_as_string("res://"+p):quit(7);return
 var script_:=load("res://"+q) as GDScript
 if script_==null or not script_.can_instantiate():quit(8);return
 set_script(script_);call_deferred("run")
