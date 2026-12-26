extends SceneTree
func _initialize()->void:
 var a:=OS.get_cmdline_user_args()
 if a.size()!=2:quit(2);return
 var root:String=a[0];var out:String=a[1]
 var p:=PCKPacker.new()
 if p.pck_start(out)!=OK:quit(3);return
 for f:String in ["frontier_paid_village_opening.gd","qa_paid_village_native_visible.gd"]:
  if p.add_file("res://"+f,root.path_join(f))!=OK:quit(4);return
 if p.add_file_removal("res://frontier_v21_crossroads_webgpu_bridge.gd.remap")!=OK or p.add_file_removal("res://frontier_v21_crossroads_webgpu_bridge.gdc")!=OK:quit(6);return
 if p.add_file("res://frontier_v21_crossroads_webgpu_bridge.gd",root.path_join("frontier_v21_crossroads_webgpu_bridge.CANDIDATE.gd"))!=OK:quit(7);return
 if p.flush()!=OK:quit(5);return
 quit(0)
