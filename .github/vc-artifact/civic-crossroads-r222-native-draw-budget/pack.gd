extends SceneTree
func _initialize()->void:
 var a:=OS.get_cmdline_user_args()
 if a.size()!=3:quit(2);return
 var root:String=a[0];var out:String=a[1];var arm:String=a[2]
 var p:=PCKPacker.new()
 if p.pck_start(out)!=OK:quit(3);return
 if p.add_file("res://qa_native_draw_budget_parity.gd",root.path_join("qa_native_draw_budget_parity.CANDIDATE.gd"))!=OK:quit(4);return
 if arm=="candidate":
  if p.add_file_removal("res://frontier_v21_crossroads_webgpu_bridge.gd.remap")!=OK or p.add_file_removal("res://frontier_v21_crossroads_webgpu_bridge.gdc")!=OK:quit(6);return
  if p.add_file("res://frontier_v21_crossroads_webgpu_bridge.gd",root.path_join("frontier_v21_crossroads_webgpu_bridge.CANDIDATE.gd"))!=OK:quit(7);return
  if p.add_file("res://frontier_v24_external_battle_draw_budget.gd",root.path_join("frontier_v24_external_battle_draw_budget.gd"))!=OK:quit(8);return
 elif arm!="official":quit(9);return
 if p.flush()!=OK:quit(5);return
 quit(0)
