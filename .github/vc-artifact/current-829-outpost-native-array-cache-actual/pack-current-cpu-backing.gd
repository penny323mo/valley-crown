extends SceneTree
const FILES=["frontier_spacious_civic_atlas.gd","frontier_v22_current_terrain_authority.gd","frontier_v21_crossroads_webgpu_bridge.gd","frontier_v26_current_outpost_stock_presentation.gd"]
const QA="qa-native-outpost-cache.gd"
func _initialize()->void:
 var a:=OS.get_cmdline_user_args()
 if a.size()!=2:quit(2);return
 var p:=PCKPacker.new()
 if p.pck_start(a[1])!=OK:quit(3);return
 for n:String in FILES:
  if p.add_file_removal("res://"+n+".remap")!=OK or p.add_file_removal("res://"+n+"c")!=OK:quit(4);return
  if p.add_file("res://"+n,a[0].path_join(n))!=OK:quit(5);return
 if p.add_file("res://"+QA,a[0].path_join(QA))!=OK:quit(6);return
 if p.flush()!=OK:quit(7);return
 quit(0)
