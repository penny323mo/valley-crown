extends SceneTree
func _initialize()->void:
 var a:=OS.get_cmdline_user_args()
 if a.size()!=3 or a[2] not in ["baseline","candidate"]:quit(2);return
 var p:=PCKPacker.new()
 if p.pck_start(a[1])!=OK:quit(3);return
 if a[2]=="candidate":
  if p.add_file_removal("res://frontier_v21_crossroads_webgpu_bridge.gd.remap")!=OK or p.add_file_removal("res://frontier_v21_crossroads_webgpu_bridge.gdc")!=OK:quit(4);return
  if p.add_file("res://frontier_v21_crossroads_webgpu_bridge.gd",a[0].path_join("frontier_v21_crossroads_webgpu_bridge.gd"))!=OK:quit(5);return
 if p.add_file("res://qa_v4_string_guard_native.gd",a[0].path_join("qa_v4_string_guard_native.gd"))!=OK:quit(6);return
 if p.flush()!=OK:quit(7);return
 quit(0)
