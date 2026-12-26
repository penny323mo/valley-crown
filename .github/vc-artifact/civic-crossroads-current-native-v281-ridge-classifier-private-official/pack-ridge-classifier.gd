extends SceneTree
func _initialize()->void:
 var a:=OS.get_cmdline_user_args()
 if a.size()!=2:quit(2);return
 var p:=PCKPacker.new()
 if p.pck_start(a[1])!=OK:quit(3);return
 for nm:String in ["frontier_v21_crossroads_webgpu_bridge.gd","frontier_v26_current_outpost_stock_presentation.gd"]:
  if p.add_file_removal("res://"+nm+".remap")!=OK or p.add_file_removal("res://"+nm+"c")!=OK:quit(4);return
  if p.add_file("res://"+nm,a[0].path_join(nm))!=OK:quit(5);return
 for qa:String in ["qa-native-current-ridge-scout.gd","qa-r281-wire.gd"]:
  if p.add_file("res://"+qa,a[0].path_join(qa))!=OK:quit(6);return
 if p.flush()!=OK:quit(7);return
 quit(0)
