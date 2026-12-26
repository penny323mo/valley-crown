extends SceneTree
func _initialize()->void:
 var args:=OS.get_cmdline_user_args()
 if args.size()!=2:quit(2);return
 var p:=PCKPacker.new()
 if p.pck_start(args[0])!=OK:quit(3);return
 for name in ["frontier_team_match","frontier_v21_crossroads_webgpu_bridge"]:
  if p.add_file_removal("res://"+name+".gd.remap")!=OK or p.add_file_removal("res://"+name+".gdc")!=OK:quit(4);return
  if p.add_file("res://"+name+".gd",args[1].path_join(name+".gd"))!=OK:quit(5);return
 if p.flush()!=OK:quit(6);return
 quit(0)
