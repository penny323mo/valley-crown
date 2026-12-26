extends SceneTree
func _initialize()->void:
 var a:=OS.get_cmdline_user_args()
 if a.size()!=2:quit(2);return
 var p:=PCKPacker.new()
 if p.pck_start(a[1])!=OK:quit(3);return
 if p.add_file("res://qa_original_horse_role_export.gd",String(a[0]))!=OK:quit(4);return
 if p.flush()!=OK:quit(5);return
 quit(0)
