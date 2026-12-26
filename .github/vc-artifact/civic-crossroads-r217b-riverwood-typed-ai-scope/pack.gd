extends SceneTree
func _initialize()->void:
 var a:=OS.get_cmdline_user_args()
 if a.size()!=2:quit(2);return
 var root:String=a[0];var out:String=a[1]
 var p:=PCKPacker.new()
 if p.pck_start(out)!=OK:quit(3);return
 for f:String in ["frontier_riverwood_geometry_v1.gd","frontier_riverwood_geometry_2p_v1.gd","frontier_riverwood_geometry_4p_v1.gd","frontier_riverwood_geometry_6p_v1.gd","frontier_v23_crossroads_riverwood_match.gd","frontier_v23_crossroads_riverwood_initial.gd","frontier_v23_crossroads_riverwood_match_checkpoint.gd","frontier_v23_crossroads_riverwood_ai.gd","frontier_v23_crossroads_riverwood_session.gd","qa_riverwood_typed_session_actual.gd"]:
  if p.add_file("res://"+f,root.path_join(f))!=OK:quit(4);return
 if p.flush()!=OK:quit(5);return
 quit(0)
