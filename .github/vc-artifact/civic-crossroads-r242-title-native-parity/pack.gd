extends SceneTree
func _initialize():
 var a:=OS.get_cmdline_user_args()
 if a.size()!=3:quit(2);return
 var d:String=a[0];var output:String=a[1];var arm:String=a[2]
 var p:=PCKPacker.new()
 if p.pck_start(output)!=OK:quit(3);return
 if p.add_file("res://qa_native_nonweb_title_parity.gd",d.path_join("qa_native_nonweb_title_parity.gd"))!=OK:quit(4);return
 if arm=="candidate":
  for name_:String in ["frontier_realm_launch","frontier_v15_civic_crossroads_product_landscape_view"]:
   if p.add_file_removal("res://"+name_+".gd.remap")!=OK or p.add_file_removal("res://"+name_+".gdc")!=OK:quit(6);return
  for name_:String in ["frontier_realm_launch.gd","frontier_v15_civic_crossroads_product_landscape_view.gd","frontier_v23_crossroads_entry_title_bridge.gd","frontier_v23_crossroads_title_bridge.gd"]:
   if p.add_file("res://"+name_,d.path_join("native").path_join(name_))!=OK:quit(7);return
 elif arm!="legacy":quit(8);return
 if p.flush()!=OK:quit(5);return
 quit(0)
