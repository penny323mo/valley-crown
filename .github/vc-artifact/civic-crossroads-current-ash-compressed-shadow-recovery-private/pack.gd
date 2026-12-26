extends SceneTree
func _initialize()->void:
 var a:=OS.get_cmdline_user_args()
 if a.size()!=2:quit(2);return
 var p:=PCKPacker.new()
 if p.pck_start(a[1])!=OK:quit(3);return
 for f:String in ["frontier_paid_village_opening.gd","qa_paid_village_native_visible.gd","ash-current-authority.gd","ash-native-geometry-source.gd"]:
  if p.add_file("res://"+f,a[0].path_join(f))!=OK:quit(4);return
 if p.flush()!=OK:quit(5);return
 quit(0)
