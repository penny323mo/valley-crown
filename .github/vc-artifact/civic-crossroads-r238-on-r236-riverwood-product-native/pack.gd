extends SceneTree
func _initialize()->void:
 var a:=OS.get_cmdline_user_args()
 if a.size()!=2:quit(2);return
 var root:String=a[0];var out:String=a[1]
 var p:=PCKPacker.new()
 if p.pck_start(out)!=OK:quit(3);return
 if p.add_file_removal("res://frontier_v15_civic_crossroads_product_landscape_view.gd.remap")!=OK or p.add_file_removal("res://frontier_v15_civic_crossroads_product_landscape_view.gdc")!=OK:quit(6);return
 if p.add_file_removal("res://frontier_v15_civic_crossroads_product_player_view.gd.remap")!=OK or p.add_file_removal("res://frontier_v15_civic_crossroads_product_player_view.gdc")!=OK:quit(6);return
 if p.add_file_removal("res://frontier_v15_civic_crossroads_product_preview_view.gd.remap")!=OK or p.add_file_removal("res://frontier_v15_civic_crossroads_product_preview_view.gdc")!=OK:quit(6);return
 if p.add_file_removal("res://frontier_v15_civic_crossroads_product_title_view.gd.remap")!=OK or p.add_file_removal("res://frontier_v15_civic_crossroads_product_title_view.gdc")!=OK:quit(6);return
 if p.add_file_removal("res://frontier_v15_crossroads_ridge.gd.remap")!=OK or p.add_file_removal("res://frontier_v15_crossroads_ridge.gdc")!=OK:quit(6);return
 if p.add_file_removal("res://frontier_v19_civic_crossroads_product_geometry_scope.gd.remap")!=OK or p.add_file_removal("res://frontier_v19_civic_crossroads_product_geometry_scope.gdc")!=OK:quit(6);return
 if p.add_file_removal("res://frontier_v19_civic_crossroads_product_versions.gd.remap")!=OK or p.add_file_removal("res://frontier_v19_civic_crossroads_product_versions.gdc")!=OK:quit(6);return
 if p.add_file_removal("res://frontier_v19_timber_gate_forecourt.gd.remap")!=OK or p.add_file_removal("res://frontier_v19_timber_gate_forecourt.gdc")!=OK:quit(6);return
 if p.add_file_removal("res://frontier_v21_crossroads_webgpu_bridge.gd.remap")!=OK or p.add_file_removal("res://frontier_v21_crossroads_webgpu_bridge.gdc")!=OK:quit(6);return
 for f:String in ["frontier_riverwood_geometry_2p_v1.gd", "frontier_riverwood_geometry_4p_v1.gd", "frontier_riverwood_geometry_6p_v1.gd", "frontier_riverwood_geometry_v1.gd", "frontier_v15_civic_crossroads_product_landscape_view.gd", "frontier_v15_civic_crossroads_product_player_view.gd", "frontier_v15_civic_crossroads_product_preview_view.gd", "frontier_v15_civic_crossroads_product_title_view.gd", "frontier_v15_crossroads_ridge.gd", "frontier_v19_civic_crossroads_product_geometry_scope.gd", "frontier_v19_civic_crossroads_product_versions.gd", "frontier_v19_timber_gate_forecourt.gd", "frontier_v21_crossroads_webgpu_bridge.gd", "frontier_v23_crossroads_riverwood_ai.gd", "frontier_v23_crossroads_riverwood_initial.gd", "frontier_v23_crossroads_riverwood_match.gd", "frontier_v23_crossroads_riverwood_match_checkpoint.gd", "frontier_v23_crossroads_riverwood_product_save_scope.gd", "frontier_v23_crossroads_riverwood_product_slot.gd", "frontier_v23_crossroads_riverwood_product_view_checkpoint.gd", "frontier_v23_crossroads_riverwood_session.gd", "qa_riverwood_product_noargs.gd"]:
  if p.add_file("res://"+f,root.path_join(f))!=OK:quit(4);return
 for f:String in ["frontier_riverwood_geometry_2p_v1.gd.uid", "frontier_riverwood_geometry_4p_v1.gd.uid", "frontier_riverwood_geometry_6p_v1.gd.uid", "frontier_riverwood_geometry_v1.gd.uid", "frontier_v23_crossroads_riverwood_ai.gd.uid", "frontier_v23_crossroads_riverwood_initial.gd.uid", "frontier_v23_crossroads_riverwood_match.gd.uid", "frontier_v23_crossroads_riverwood_match_checkpoint.gd.uid", "frontier_v23_crossroads_riverwood_product_save_scope.gd.uid", "frontier_v23_crossroads_riverwood_product_slot.gd.uid", "frontier_v23_crossroads_riverwood_product_view_checkpoint.gd.uid", "frontier_v23_crossroads_riverwood_session.gd.uid"]:
  if p.add_file("res://"+f,root.path_join(f))!=OK:quit(8);return
 if p.flush()!=OK:quit(5);return
 quit(0)
