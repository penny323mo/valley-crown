extends SceneTree
func _initialize()->void:
 var a:=OS.get_cmdline_user_args()
 if a.size()!=2:quit(2);return
 var p:=PCKPacker.new()
 if p.pck_start(a[1])!=OK:quit(3);return
 var f:String="frontier_team_match.gd"
 if p.add_file_removal("res://"+f+".remap")!=OK or p.add_file_removal("res://"+f+"c")!=OK:quit(4);return
 for n:String in [f,"frontier_paid_village_opening.gd","qa_paid_village_native_visible.gd"]:
  if p.add_file("res://"+n,a[0].path_join(n))!=OK:quit(5);return
 if p.flush()!=OK:quit(6);return
 quit(0)
