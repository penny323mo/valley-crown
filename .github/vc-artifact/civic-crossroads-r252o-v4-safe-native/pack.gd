extends SceneTree
func _initialize()->void:
 var a:=OS.get_cmdline_user_args()
 if a.size()!=2:quit(2);return
 var p:=PCKPacker.new()
 if p.pck_start(a[1])!=OK:quit(3);return
 for n:String in ["frontier_v15_civic_crossroads_product_landscape_view.gd","frontier_v21_crossroads_webgpu_bridge.gd"]:
  if p.add_file_removal("res://"+n+".remap")!=OK or p.add_file_removal("res://"+n+"c")!=OK:quit(4);return
  if p.add_file("res://"+n,a[0].path_join(n))!=OK:quit(5);return
 if p.add_file("res://qa_native_v4_safe_recovery.gd",a[0].path_join("qa_native_v4_safe_recovery.gd"))!=OK:quit(6);return
 if p.flush()!=OK:quit(7);return
 quit(0)
