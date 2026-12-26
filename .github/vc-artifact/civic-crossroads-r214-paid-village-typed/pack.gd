extends SceneTree
func _initialize()->void:
 var a:=OS.get_cmdline_user_args()
 if a.size()!=2:quit(2);return
 var root:String=a[0];var out:String=a[1]
 var p:=PCKPacker.new()
 if p.pck_start(out)!=OK:quit(3);return
 for f:String in ["frontier_paid_village_opening.gd","frontier_paid_village_proofs_v1.gd","frontier_v24_crossroads_paid_village_match.gd","frontier_v24_crossroads_paid_village_initial.gd","frontier_v24_crossroads_paid_village_match_checkpoint.gd","frontier_v24_crossroads_paid_village_session.gd","frontier_v24_crossroads_paid_village_ai.gd","qa_paid_village_typed_actual.gd"]:
  if p.add_file("res://"+f,root.path_join(f))!=OK:quit(4);return
 if p.flush()!=OK:quit(5);return
 quit(0)
