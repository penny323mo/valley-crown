from pathlib import Path
import hashlib,json
root=Path(__file__).resolve().parent
base=root.parent/'vc-r99-four-integrated-private-source/project'
sha=lambda b:hashlib.sha256(b).hexdigest()
rows=[]
def only(s,a,b):
 assert s.count(a)==1,(a,s.count(a));return s.replace(a,b)
def face(s):
 s=only(s,'static func refresh(v):','''# R70 owns the measured actual CSS scale and safe bounds. In headless
# its explicit logical reference is useful for native layout, never phone proof.
# No fallback to dummy window ratios for the exact four-player product route.
static func r100_four_scale(v)->Dictionary:
	if v.get_script().resource_path!="res://frontier_r51_spacing_view.gd":return {}
	var h=v.r70_battle_hud
	if h==null or not h.active(v):return {}
	var source:String=h.cached_scale_source
	if DisplayServer.get_name()=="headless":
		if source!="native_logical_reference_headless":return {}
		return {"factor":1.,"source":source,"actual_css":false}
	if OS.has_feature("web"):
		if not h.cached_css_measured or source!="actual_web_canvas_css":return {}
	elif source!="native_window_pixels":return {}
	var factor:float=h.cached_css_scale
	if not is_finite(factor) or factor<=0.:return {}
	return {"factor":factor,"source":source,"actual_css":OS.has_feature("web") and h.cached_css_measured}

static func refresh(v):''')
 s=only(s,'refresh_selection_badge(v)\n\t# Only','''refresh_selection_badge(v)
	var four:bool=v.get_script().resource_path=="res://frontier_r51_spacing_view.gd"
	var measurement:=r100_four_scale(v) if four else {}
	# Only''')
 s=only(s,'if not scope(v) or not b.is_visible_in_tree() or b.modulate.a<.95:','if not scope(v) or not b.is_visible_in_tree() or b.modulate.a<.95 or (four and measurement.is_empty()):')
 s=only(s,'d["r97_native_four"]=v.get_script().resource_path=="res://frontier_r51_spacing_view.gd"\n\t\t\told.configure(d,v.locale.body)','''d["r97_native_four"]=four
			if four:
				d["r100_scale_source"]=measurement.source
				d["r100_actual_css_scale"]=measurement.actual_css
				old.configure(d,v.locale.body,Vector2.ONE*float(measurement.factor))
			else:old.configure(d,v.locale.body)''')
 s=only(s,'func configure(d:Dictionary,font:Font):','func configure(d:Dictionary,font:Font,admitted_scale:Vector2=Vector2.ZERO):')
 s=only(s,'css_scale=window_size/viewport_size if minf(viewport_size.x,viewport_size.y)>0. else Vector2.ONE','''if admitted_scale.x>0. and admitted_scale.y>0.:css_scale=admitted_scale
	else:css_scale=window_size/viewport_size if minf(viewport_size.x,viewport_size.y)>0. else Vector2.ONE''')
 return s
def team(s):
 s=only(s,'func compact_grid_manual(open:bool):','''# Presentation-only deferred refresh after Container has laid out the actual
# native controls. Coalesced per current view, no new input or command path.
var r100_command_faces_pending:bool=false
func _r100_request_command_faces():
	if get_script().resource_path!="res://frontier_r51_spacing_view.gd" or r100_command_faces_pending:return
	r100_command_faces_pending=true
	call_deferred("_r100_refresh_command_faces")
func _r100_refresh_command_faces():
	r100_command_faces_pending=false
	if not is_inside_tree():return
	R66CommandArtHUD.refresh(self)

func compact_grid_manual(open:bool):''')
 s=only(s,'compact_grid_want_open=open\n\tcompact_grid_present()\n\t_r102_reflow()','compact_grid_want_open=open\n\tcompact_grid_present()\n\t_r102_reflow()\n\t_r100_request_command_faces()')
 s=only(s,'compact_grid_context(can_rally,market_context)\n\t_r102_reflow()\n\tif deck_art_state==deck_category:return','compact_grid_context(can_rally,market_context)\n\t_r102_reflow()\n\t_r100_request_command_faces()\n\tif deck_art_state==deck_category:return')
 return s
for name, fn in [('frontier_r66_command_art_hud.gd',face),('frontier_team_view.gd',team)]:
 p=base/name; raw=p.read_bytes(); data=fn(raw.decode()).encode();(root/'overlay'/name).write_bytes(data);rows.append({'path':name,'before':sha(raw),'after':sha(data)})
r={'schema':'vc-r100-native-command-face-scale-source/1','base_receipt_sha256':sha((base.parent/'source-receipt.json').read_bytes()),'actual_r99_failed_raw_sha256':sha((base.parent/'actual-native.log').read_bytes()),'files':rows,'actual_native_runtime':False,'actual_raster':False,'rules':'Exact 4P only. Real Web requires cached CSS measurement, unknown real scale holds fallback. Headless explicit logical reference. No 78 CSS fit or 44 touch geometry relaxation. Coalesced deferred current view refresh after manual deck open/reflow; no signals or input changes.'}
(root/'receipt.json').write_text(json.dumps(r,indent=2)+'\n')
