extends SceneTree
func _initialize()->void:mount.call_deferred()
func mount()->void:
 var b:String="frontier_v21_crossroads_webgpu_bridge.gd"
 var q:String="qa-native-count-paid-barracks.gd"
 var mode:=OS.get_environment("VC_PAID_MODE")
 var before:=FileAccess.get_sha256("res://"+b+"c")
 if FileAccess.get_sha256("res://"+b+".remap")!="1bdcb2eb300c665d379990de453fcc8e6f91e20098139dd218eceab3f2821e34":quit(3);return
 if mode=="source" or mode=="baseline":
  if before!="47440aebdeb560c291e64aab430039dfadda59da1326a2f89db4e2a0504701f9":quit(3);return
 elif mode=="candidate":
  if before.is_empty() or before=="47440aebdeb560c291e64aab430039dfadda59da1326a2f89db4e2a0504701f9":quit(3);return
 else:quit(3);return
 if not ProjectSettings.load_resource_pack(OS.get_environment("VC_COUNT2_PAID_OVERLAY"),true):quit(4);return
 if mode=="source":
  if FileAccess.file_exists("res://"+b+".remap") or FileAccess.file_exists("res://"+b+"c") or FileAccess.get_sha256("res://"+b)!="66d928354089653f8cb447ab68781afb5ec4a62c261af0fc359f4ddb43bb770d":quit(5);return
  var h:="frontier_v26_current_outpost_stock_presentation.gd"
  if FileAccess.get_sha256("res://"+h)!="cb73af2e8b205c2dee30074f91f806506081312762f530f9114aef6643b1b59f":quit(9);return
  var helper:=load("res://"+h) as GDScript
  if helper==null or not helper.can_instantiate():quit(10);return
 elif FileAccess.get_sha256("res://"+b+"c")!=before:quit(5);return
 if FileAccess.get_sha256("res://"+q)!=OS.get_environment("VC_PAID_QA_SHA"):quit(6);return
 var x:=load("res://"+b) as GDScript
 if x==null or not x.can_instantiate():quit(7);return
 if mode=="source" and x.source_code!=FileAccess.get_file_as_string("res://"+b):quit(7);return
 var script_:=load("res://"+q) as GDScript
 if script_==null or not script_.can_instantiate():quit(8);return
 set_script(script_);call_deferred("run")
