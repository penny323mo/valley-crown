"""Targeted native portrait source overlay, no production runtime."""
import pathlib,hashlib,json
D=pathlib.Path(__file__).resolve().parent;W=D.parent;P=W/'vc-r92-four-contact-courtyard-aim-source/project'
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def replace(s,a,b):
 assert s.count(a)==1,a
 return s.replace(a,b)
base={'frontier_team_view.gd':'e85ca39cdc6df323a5f4a3184d7b2bac2fa8c144a3963d49fa8a28b201220046','frontier_r66_command_art_hud.gd':'e0d31730837711884fb4962136428478ced781f88d54ce89c66d33e72be407d2','frontier_v10_regional_command_folio.gd':'9b8a96ad3dff57e511ac2072dd42da0c66d58ef7befe112f64a0f835b1075051','frontier_v14_civic_field_dossier.gd':'f14d9bd8d9a171bfc767499cb150359abfe75c4f51c4cec11f53fc01ccb6539e','frontier_v15_civic_crossroads_field_dossier.gd':'c72c29e83031c481546bef4b787b34bfbede9a75b5db307e1cf7239ccd5db1ad','frontier_v17_crossroads_command_table.gd':'cd3a987950b8341b8ac6226255694937527c5240ba3543490bcf11197ddadd58'}
assert all(h(P/n)==sha for n,sha in base.items())
view=(P/'frontier_team_view.gd').read_text()
a='''func command_portrait(kind:String)->Texture2D:
	if kind.is_empty():return null
	if enable_art_portraits:
		var portrait_path:="res://ui/portraits/%s.png"%kind'''
b='''func command_portrait(kind:String)->Texture2D:
	if kind.is_empty():return null
	if enable_art_portraits:
		# R93 original studio renders of exact licensed source geometry.
		# Selected role and button artwork only, never a new native command.
		# Private exact 4P route only; other views and original assets unchanged.
		if get_script()!=null and get_script().resource_path=="res://frontier_r51_spacing_view.gd" and sim!=null and sim.players.size()==4 and seat==0 and int(get("lab_count"))==4 and kind in ["villager","archer"]:
			var detail_path:="res://ui/portraits/r93/%s.png"%kind
			if ResourceLoader.exists(detail_path,"Texture2D"):
				var cache_key:="r93:"+kind
				if not portrait_textures.has(cache_key):portrait_textures[cache_key]=load(detail_path) as Texture2D
				var detail:=portrait_textures[cache_key] as Texture2D
				if detail!=null and detail.get_size()==Vector2(512.,512.):return detail
		var portrait_path:="res://ui/portraits/%s.png"%kind'''
view=replace(view,a,b)
hud=(P/'frontier_r66_command_art_hud.gd').read_text()
# Only use old 512 atlas for actual old native 128 portrait path;
# do not accidentally atlas-crop newly loaded 512 studio portrait.
hud=replace(hud,'CROPS.get(key,Rect2()) if pic!=null and pic.resource_path.begins_with("res://ui/portraits/") else Rect2()','CROPS.get(key,Rect2()) if pic!=null and pic.resource_path.get_base_dir()=="res://ui/portraits" else Rect2()')
# Read-only helper for a future actual native receipt, not a command.
anchor='static func refresh_selection_badge(v):'
extra='''static func r93_actual_portrait_receipt(v)->Dictionary:
	var actual:Array=[]
	if not scope(v) or v.get_script().resource_path!="res://frontier_r51_spacing_view.gd":return {"schema":"vc-r93-native-command-portrait/1","actual_visible_roles":actual,"actual_raster_verified":false}
	for grid in [v.compact_action_grid,v.compact_grid_target_row]:
		if not is_instance_valid(grid):continue
		for candidate in grid.get_children():
			if not candidate is Button or not candidate.is_visible_in_tree():continue
			var face=candidate.get_node_or_null(FACE)
			var tile:=candidate.get_node_or_null("ArtPortrait") as TextureRect
			var tex:Texture2D
			var render_kind:=""
			if is_instance_valid(face) and face.is_visible_in_tree() and not face.data.is_empty() and not face.data.has("badge"):
				tex=face.data.get("pic")
				if not face.data.get("crop",Rect2()).has_area():render_kind="direct_face"
			elif is_instance_valid(tile) and tile.is_visible_in_tree():
				tex=tile.texture;render_kind="native_texture_rect"
			if tex==null or render_kind.is_empty() or not tex.resource_path.begins_with("res://ui/portraits/r93/") or tex.get_size()!=Vector2(512.,512.):continue
			actual.append({"role":tex.resource_path.get_file().get_basename(),"actual_source_pixels":[tex.get_width(),tex.get_height()],"actual_draw_kind":render_kind,"native_button_rect":[candidate.get_global_rect().position.x,candidate.get_global_rect().position.y,candidate.get_global_rect().size.x,candidate.get_global_rect().size.y],"native_button_disabled":candidate.disabled})
	return {"schema":"vc-r93-native-command-portrait/1","actual_visible_roles":actual,"actual_raster_verified":false}

'''
hud=replace(hud,anchor,extra+anchor)
(D/'overlay/frontier_team_view.gd').write_text(view);(D/'overlay/frontier_r66_command_art_hud.gd').write_text(hud)
# All atlas consumers must distinguish new direct source from old atlas
# tile; otherwise selection/mixed group or legacy fallback would silently
# draw the wrong old 512 atlas. Existing direct-path portraits unchanged.
for n,var in [('frontier_v10_regional_command_folio.gd','icon'),('frontier_v17_crossroads_command_table.gd','pic')]:
 t=(P/n).read_text()
 t=replace(t,f'{var}.resource_path.begins_with("res://ui/portraits/")',f'{var}.resource_path.get_base_dir()=="res://ui/portraits"')
 (D/'overlay'/n).write_text(t)
for n in ['frontier_v14_civic_field_dossier.gd','frontier_v15_civic_crossroads_field_dossier.gd']:
 t=(P/n).read_text()
 t=replace(t,'if pic==null or not pic.resource_path.begins_with("res://ui/portraits/") or not Folio.CROPS.has(key):return {}','if pic==null or not pic.resource_path.begins_with("res://ui/portraits/") or not Folio.CROPS.has(key):return {}\n\t\t\tvar is_r93:bool=pic.resource_path.get_base_dir()=="res://ui/portraits/r93" and pic.get_size()==Vector2(512.,512.)')
 t=replace(t,'"texture":Atlas,"crop":Folio.CROPS[key]', '"texture":pic if is_r93 else Atlas,"crop":Rect2() if is_r93 else Folio.CROPS[key]')
 (D/'overlay'/n).write_text(t)

receipt={'schema':'vc-r93-native-command-portrait-source-overlay/1','exact_base':base,'output':{str(q.relative_to(D/'overlay')):h(q) for q in (D/'overlay').rglob('*') if q.is_file()},'active_candidate_roles':['villager','archer'],'held_role':'spearman: old source board does not match native authentic curved shield; never substitute it','source_audit_sha256':h(D/'source-dimension-audit.json'),'studio_render_receipt_sha256':h(D/'render-receipt.json'),'studio_render_log_sha256':h(D/'render.log'),'actual_studio_asset_render_exit':int((D/'render.exit').read_text()),'actual_native_runtime':False,'actual_native_command_binding':False,'actual_game_screenshot':False,'actual_export':False,'public':False,'no_image_upscale':True}
f=D/'source-receipt.json';f.write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n');print(h(f))
