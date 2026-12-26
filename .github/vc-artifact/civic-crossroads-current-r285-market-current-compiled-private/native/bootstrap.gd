extends SceneTree
func _initialize()->void:mount.call_deferred()
func mount()->void:
 var b:String="frontier_v21_crossroads_webgpu_bridge.gd"
 var h:String="frontier_v26_current_outpost_stock_presentation.gd"
 var c:String="frontier_paid_village_opening.gd"
 var q:String="qa-r285-paid-market.gd"
 if FileAccess.get_sha256("res://"+b+".remap")!="1bdcb2eb300c665d379990de453fcc8e6f91e20098139dd218eceab3f2821e34" or FileAccess.get_sha256("res://"+b+"c")!="e3638e14f8797005a00cecd8d1d3680f01ff97975a45b260b9848a751a8ba887" or FileAccess.get_sha256("res://"+h+"c")!="c683cae72caf2372dde737f3f28e3ff0482b1bf694c2d9cbbd8466d194d5fe4a" or FileAccess.file_exists("res://"+c) or FileAccess.file_exists("res://"+q):quit(3);return
 if not ProjectSettings.load_resource_pack(OS.get_environment("VC_R285_OVERLAY"),true):quit(4);return
 if FileAccess.get_sha256("res://"+b+"c")!="e3638e14f8797005a00cecd8d1d3680f01ff97975a45b260b9848a751a8ba887" or FileAccess.get_sha256("res://"+h+"c")!="c683cae72caf2372dde737f3f28e3ff0482b1bf694c2d9cbbd8466d194d5fe4a":quit(5);return
 if FileAccess.get_sha256("res://"+c)!="fe9d777517fde247aad41276614de39f41753d60eb7c723b3656f72ddecd31d6" or FileAccess.get_sha256("res://"+q)!="a8a0d4938c02106ceb4d89c710dcc8540a9eb91d4f16de73ed59465478106858":quit(6);return
 var x:=load("res://"+q) as GDScript
 if x==null or not x.can_instantiate():quit(7);return
 set_script(x);call_deferred("run")
