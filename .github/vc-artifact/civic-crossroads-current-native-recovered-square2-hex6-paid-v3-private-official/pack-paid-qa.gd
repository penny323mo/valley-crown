extends SceneTree
func _initialize()->void:
 var a:=OS.get_cmdline_user_args()
 if a.size()!=4:quit(2);return
 var p:=PCKPacker.new()
 if p.pck_start(a[1])!=OK:quit(3);return
 if a[3]=="source":
  for nm:String in ["frontier_v21_crossroads_webgpu_bridge.gd","frontier_v26_current_outpost_stock_presentation.gd"]:
   if p.add_file_removal("res://"+nm+".remap")!=OK or p.add_file_removal("res://"+nm+"c")!=OK:quit(4);return
   if p.add_file("res://"+nm,a[0].path_join(nm))!=OK:quit(5);return
 elif a[3]!="compiled":quit(8);return
 if p.add_file("res://frontier_paid_village_opening.gd",a[0].path_join("frontier_paid_village_opening.gd"))!=OK:quit(9);return
 if p.add_file("res://qa-native-count-paid-barracks.gd",a[0].path_join("qa-native-count"+a[2]+"-paid-barracks.gd"))!=OK:quit(6);return
 if p.flush()!=OK:quit(7);return
 quit(0)
