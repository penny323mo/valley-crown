extends SceneTree
func _initialize()->void:mount.call_deferred()
func exact(ids:Dictionary)->bool:
 for n:String in ids:
  if FileAccess.file_exists("res://"+n) or FileAccess.get_sha256("res://"+n+".remap")!=ids[n][0] or FileAccess.get_sha256("res://"+n+"c")!=ids[n][1]:return false
 return true
func mount()->void:
 var ids:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("VC_STANCE_COMPILED_IDENTITY")))
 if ids.size()!=26 or ids.get("frontier_v21_crossroads_webgpu_bridge.gd",[]).size()!=2 or ids["frontier_v21_crossroads_webgpu_bridge.gd"][1]!="a9f191b168d808094c05caf61a10d162b3a3db92753fb52d3ab9c6fc274e6ad7" or not exact(ids):quit(2);return
 if FileAccess.file_exists("res://qa_current_typed_stance.gd") or FileAccess.file_exists("res://qa_current_typed_stance.gdc") or FileAccess.file_exists("res://qa_current_typed_stance.gd.remap"):quit(3);return
 if not ProjectSettings.load_resource_pack(OS.get_environment("VC_ROLE_OVERLAY"),true):quit(4);return
 if not exact(ids) or FileAccess.get_sha256("res://qa_current_typed_stance.gd")!="996b43e08c1dbc1e3bf77de6884d54701c8c78312f81906a00de6f4ac50d9a73":quit(5);return
 for n:String in ids:
  var sc:=load("res://"+n) as GDScript
  if sc==null or not sc.can_instantiate():push_error("actual compiled stance script "+n);quit(6);return
 var qa:=load("res://qa_current_typed_stance.gd") as GDScript
 if qa==null or not qa.can_instantiate():quit(7);return
 set_script(qa);call_deferred("run")
