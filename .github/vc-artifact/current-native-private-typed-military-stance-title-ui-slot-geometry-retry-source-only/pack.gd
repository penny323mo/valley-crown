extends SceneTree
func _initialize()->void:
 var a:=OS.get_cmdline_user_args()
 if a.size()!=2:quit(2);return
 var p:=PCKPacker.new()
 if p.pck_start(a[1])!=OK:quit(3);return
 for n:String in ["frontier_team_match.gd","frontier_v15_civic_crossroads_product_landscape_view.gd","frontier_v15_civic_crossroads_product_player_view.gd","frontier_v15_civic_crossroads_product_preview_view.gd","frontier_v15_civic_crossroads_product_tactical_view.gd","frontier_v15_civic_crossroads_product_title_view.gd","frontier_v19_civic_crossroads_product_geometry_scope.gd","frontier_v19_civic_crossroads_product_versions.gd","frontier_v19_timber_gate_forecourt.gd","frontier_v20_timber_garrison_compound.gd"]:
  if p.add_file_removal("res://"+n+".remap")!=OK or p.add_file_removal("res://"+n+"c")!=OK:quit(4);return
 for n:String in ["frontier_current_timber_military_stance_ai.gd","frontier_current_timber_military_stance_checkpoint.gd","frontier_current_timber_military_stance_match.gd","frontier_current_timber_military_stance_product_save_scope.gd","frontier_current_timber_military_stance_product_slot.gd","frontier_current_timber_military_stance_product_view_checkpoint.gd","frontier_current_timber_military_stance_route_gate.gd","frontier_current_timber_military_stance_session.gd","frontier_team_match.gd","frontier_v15_civic_crossroads_product_landscape_view.gd","frontier_v15_civic_crossroads_product_player_view.gd","frontier_v15_civic_crossroads_product_preview_view.gd","frontier_v15_civic_crossroads_product_tactical_view.gd","frontier_v15_civic_crossroads_product_title_view.gd","frontier_v19_civic_crossroads_product_geometry_scope.gd","frontier_v19_civic_crossroads_product_versions.gd","frontier_v19_timber_gate_forecourt.gd","frontier_v20_timber_garrison_compound.gd","qa_current_typed_stance.gd"]:
  if p.add_file("res://"+n,a[0].path_join(n))!=OK:quit(5);return
 if p.flush()!=OK:quit(6);return
 quit(0)
