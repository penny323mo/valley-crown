extends SceneTree
func _initialize()->void:
 var a:=OS.get_cmdline_user_args()
 if a.size()!=2:quit(2);return
 var p:=PCKPacker.new()
 if p.pck_start(a[1])!=OK:quit(3);return
 var files:Array[String]=["frontier_team_match.gd","frontier_v21_crossroads_webgpu_bridge.gd"]
 for f:String in files:
  if p.add_file_removal("res://"+f+".remap")!=OK or p.add_file_removal("res://"+f+"c")!=OK:quit(4);return
 files.append_array(["frontier_paid_village_opening.gd","qa_paid_village_native_visible.gd"])
 for f:String in files:
  if p.add_file("res://"+f,a[0].path_join(f))!=OK:quit(5);return
 if p.flush()!=OK:quit(6);return
 quit(0)
