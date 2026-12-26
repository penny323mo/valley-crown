extends SceneTree
func _initialize()->void:
 var a:=OS.get_cmdline_user_args()
 if a.size()!=3 or a[2] not in ["baseline","candidate"]:quit(2);return
 var p:=PCKPacker.new()
 if p.pck_start(a[1])!=OK:quit(3);return
 var n:String="frontier_v15_civic_crossroads_product_landscape_view.gd"
 if a[2]=="candidate":
  if p.add_file_removal("res://"+n+".remap")!=OK or p.add_file_removal("res://"+n+"c")!=OK:quit(4);return
  if p.add_file("res://"+n,a[0].path_join(n))!=OK:quit(5);return
  var b:String="frontier_v21_crossroads_webgpu_bridge.gd"
  if p.add_file_removal("res://"+b+".remap")!=OK or p.add_file("res://"+b,a[0].path_join(b))!=OK:quit(9);return
  var ash:String="frontier_v25_current_ash_settlement_authority.gd"
  if p.add_file("res://"+ash,a[0].path_join(ash))!=OK:quit(10);return
 var qa:String="qa-native-count-rebase-parity.gd"
 if p.add_file("res://"+qa,a[0].path_join(qa))!=OK:quit(6);return
 if p.flush()!=OK:quit(7);return
 quit(0)
