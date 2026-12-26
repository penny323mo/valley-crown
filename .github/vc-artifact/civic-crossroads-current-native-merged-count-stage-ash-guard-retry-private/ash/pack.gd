extends SceneTree
func _initialize()->void:
 var a:=OS.get_cmdline_user_args()
 if a.size()!=2:quit(2);return
 var p:=PCKPacker.new()
 if p.pck_start(a[1])!=OK:quit(3);return
 for f:String in ["frontier_paid_village_opening.gd","qa_paid_village_native_visible.gd","frontier_v25_current_ash_settlement_authority.gd","ash-native-geometry-source.gd","frontier_v21_crossroads_webgpu_bridge.gd","frontier_v15_civic_crossroads_product_landscape_view.gd"]:
  if p.add_file("res://"+f,a[0].path_join(f))!=OK:quit(4);return
 if p.add_file_removal("res://frontier_v21_crossroads_webgpu_bridge.gd.remap")!=OK:quit(5);return
 if p.add_file_removal("res://frontier_v15_civic_crossroads_product_landscape_view.gd.remap")!=OK or p.add_file_removal("res://frontier_v15_civic_crossroads_product_landscape_view.gdc")!=OK:quit(6);return
 if p.flush()!=OK:quit(5);return
 quit(0)
