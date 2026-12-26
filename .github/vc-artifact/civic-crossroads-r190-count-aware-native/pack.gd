extends SceneTree
func _initialize()->void:
 var args:=OS.get_cmdline_user_args()
 if args.size()!=2:quit(2);return
 var destination:String=args[0];var source:String=args[1]
 var names:Array=["frontier_v21_crossroads_webgpu_bridge.gd","frontier_v22_current_terrain_authority.gd","frontier_v22_tevy_settlement_authority.gd","frontier_v22_current_stock_art_authority.gd","qa_lifecycle_native.gd"]
 var p:=PCKPacker.new()
 if p.pck_start(destination)!=OK:quit(3);return
 for f:String in names:
  if f!="qa_lifecycle_native.gd":
   # The direct actual official artifact has exact existing GDC/remap.
   # Remove only those four paired compiled paths from this private overlay.
   if p.add_file_removal("res://"+f+".remap")!=OK or p.add_file_removal("res://"+f.get_basename()+".gdc")!=OK:quit(4);return
  if p.add_file("res://"+f,source.path_join(f))!=OK:quit(5);return
 if p.flush()!=OK:quit(6);return
 quit(0)
