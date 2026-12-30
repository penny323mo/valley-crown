#!/usr/bin/env python3
"""Source-only mobile native six command rail, exact R336 materialized preimport."""
from pathlib import Path
import hashlib,json,difflib
D=Path(__file__).resolve().parent;W=D.parent;B=W/'vc-r336-integrated-private-source';P=B/'project'
def need(v,m):
 if not v:raise RuntimeError('HOLD '+m)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(p,h):
 need(sha(p)==h,'pin '+str(p));return json.loads(p.read_text())
def dump(p,o):p.write_text(json.dumps(o,sort_keys=True,indent=2)+'\n')
b=load(B/'source-receipt.json','30a623054dee42424487ce180eb234ae7e3cf355b2dad6dd779f123a4d4a0212')
need(b['actual_materialization'] and not b['actual_import'],'exact materialized R336 preimport')
src=load(B/'pre-import-source-files.json',b['source_files_sha256'])
imp=load(B/'pre-import-import-files.json',b['import_files_sha256'])
full=load(B/'pre-import-full-files.json',b['full_files_sha256'])
need(len(src)==2646 and len(imp)==810 and len(full)==3548,'exact R336 preimport counts')
targets=['frontier_r301_six_native_hud.gd','frontier_r301_six_field_skin.gd']
pins=targets+['frontier_r70_native_battle_hud_layout.gd','frontier_r126_native_field_skin.gd','frontier_team_view.gd','frontier_grand_controls.gd','frontier_r46_parallel_fronts_view.gd','frontier_locale.gd']
need(all(src[k]==sha(P/k) for k in pins),'exact actual critical source inputs')
hud=(P/targets[0]).read_text();skin=(P/targets[1]).read_text()
parent=(P/pins[2]).read_text();base_skin=(P/pins[3]).read_text();view=(P/pins[4]).read_text()
need('var min_height:float=maxf(target,art_h+text_h+fee_h+10.)' in hud and 'maxf(b.custom_minimum_size.x,target)' in hud and 'side*1.7' in base_skin and 'button(v.compact_grid_close,"close","收起")' in base_skin,'exact tall button/close source cause')
need('func _r137_fit_columns' in parent and 'root.set_meta("r70_hud_geometry_hold"' in parent and 'r126_field_skin.resize_dock(v,target)' in parent and 'compact_grid_target_button=candidate' in view,'actual native measured fit / genuine cancel preserved')
x=hud.index('func _r301_style_action(');z=hud.index('func reflow(v):',x)
replacement=r'''# R338 compact battlefield command rail. Actual native Button instances,
# current action identity, disabled/pressed style, genuine icon or portrait
# and original fee labels stay intact. No action renamed or invented.
# Use a side portrait and a short text/fee stack instead of portrait +
# text + fee stacked vertically as oversized mobile webpage cards.
func _r301_style_action(b:Button,target:float):
	var portrait:=b.get_node_or_null("ArtPortrait") as TextureRect
	var price:=b.get_node_or_null("CommandPrice") as HBoxContainer
	var pictured:bool=portrait!=null and portrait.visible and portrait.texture!=null
	var priced:bool=price!=null and price.visible
	var scale:float=maxf(.01,cached_css_scale)
	var font_size:int=ceili(maxf(15.,12./scale))
	var fee_font:int=ceili(maxf(13.,11./scale))
	var art:float=ceilf(maxf(28.,23./scale)) if pictured else 0.
	var icon_side:float=ceilf(maxf(22.,18./scale)) if not pictured and b.icon!=null else 0.
	var left:float=art+8. if pictured else 5.
	var fee_h:float=0.
	var fee_w:float=0.
	if priced:
		# The original CommandPrice label/symbol nodes remain the same,
		# including all three real resource amounts and enabled styles.
		for node:Node in price.find_children("*","Label",true,false):
			var label:=node as Label
			if label!=null and label.get_theme_font_size("font_size")!=fee_font:label.add_theme_font_size_override("font_size",fee_font)
		for node:Node in price.find_children("*","TextureRect",true,false):
			var icon:=node as TextureRect
			if icon==null:continue
			var symbol_size:=Vector2(ceilf(maxf(14.,12./scale)),ceilf(maxf(16.,12./scale)))
			if icon.custom_minimum_size!=symbol_size:icon.custom_minimum_size=symbol_size
		var fee_min:Vector2=price.get_combined_minimum_size()
		fee_h=ceilf(fee_min.y+2.)
		fee_w=ceilf(fee_min.x)
	var font:Font=b.get_theme_font("font")
	var sig:String="%s/%s/%s/%s/%s/%s/%s/%s"%[str(target),str(font_size),b.text,str(portrait.texture.get_instance_id() if pictured else -1),str(b.icon.get_instance_id() if icon_side>0. else -1),str(fee_w),str(fee_h),str(b.get_meta("compact_grid_style",""))]
	if b.get_meta("r301_compact_art_signature","")==sig and b.custom_minimum_size==b.get_meta("r301_last_min",Vector2.ZERO):return
	b.set_meta("r301_compact_art_signature",sig)
	b.add_theme_font_size_override("font_size",font_size)
	var line_h:float=font.get_height(font_size) if font!=null else float(font_size+5)
	var text_h:float=maxf(line_h,float(b.text.split("\n").size())*line_h)
	var width:float=0.
	if font!=null:
		for line:String in b.text.split("\n"):width=maxf(width,font.get_string_size(line,HORIZONTAL_ALIGNMENT_LEFT,-1,font_size).x)
	else:width=float(b.text.length()*font_size)
	var body_width:float=maxf(width,fee_w)
	if icon_side>0.:
		b.expand_icon=true
		b.icon_alignment=HORIZONTAL_ALIGNMENT_LEFT
		b.vertical_icon_alignment=VERTICAL_ALIGNMENT_CENTER
		b.add_theme_constant_override("icon_max_width",ceili(icon_side))
		b.add_theme_constant_override("h_separation",3)
		body_width+=icon_side+4.
	var min_height:float=maxf(target,maxf(art+6.,text_h+fee_h+7.))
	var wanted:=Vector2(ceilf(maxf(target,left+body_width+6.)),ceilf(min_height))
	b.custom_minimum_size=wanted
	b.set_meta("r301_last_min",wanted)
	b.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	b.alignment=HORIZONTAL_ALIGNMENT_CENTER
	if pictured:
		portrait.set_anchors_preset(Control.PRESET_CENTER_LEFT)
		portrait.offset_left=3.;portrait.offset_right=3.+art
		portrait.offset_top=-art*.5;portrait.offset_bottom=art*.5
		portrait.mouse_filter=Control.MOUSE_FILTER_IGNORE
	for state:String in ["normal","hover","pressed","disabled"]:
		var prior:StyleBox=b.get_theme_stylebox(state)
		if prior==null:continue
		var st:StyleBox=prior.duplicate()
		# Preserve actual paid/disabled/pressed coloration and art. Only
		# compact physical margins and flat rectangular segment shape.
		st.content_margin_left=left;st.content_margin_right=4.
		st.content_margin_top=3.;st.content_margin_bottom=fee_h+2. if priced else 3.
		if st is StyleBoxFlat:st.set_corner_radius_all(1)
		b.add_theme_stylebox_override(state,st)
	if priced:
		price.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
		price.offset_left=left+(icon_side+4. if icon_side>0. else 0.)
		price.offset_right=-4.;price.offset_top=-fee_h-1.;price.offset_bottom=-1.
		price.mouse_filter=Control.MOUSE_FILTER_IGNORE

func _r338_tab(b:Button,target:float):
	var font_size:int=ceili(maxf(16.,12./maxf(.01,cached_css_scale)))
	var font:Font=b.get_theme_font("font")
	var w:float=font.get_string_size(b.text,HORIZONTAL_ALIGNMENT_LEFT,-1,font_size).x if font!=null else float(font_size*b.text.length())
	var h:float=font.get_height(font_size) if font!=null else float(font_size+4)
	var wanted:=Vector2(ceilf(maxf(target,w+10.)),ceilf(maxf(target,h+8.)))
	if b.custom_minimum_size==wanted and b.get_meta("r338_tab_font",-1)==font_size:return
	b.custom_minimum_size=wanted;b.set_meta("r338_tab_font",font_size)
	b.add_theme_font_size_override("font_size",font_size)
	for state:String in ["normal","hover","pressed","disabled"]:
		var prior:StyleBox=b.get_theme_stylebox(state)
		if prior==null:continue
		var st:StyleBox=prior.duplicate();st.content_margin_left=4.;st.content_margin_right=4.;st.content_margin_top=3.;st.content_margin_bottom=3.
		if st is StyleBoxFlat:st.set_corner_radius_all(1)
		b.add_theme_stylebox_override(state,st)

func _r301_prepare_touch(v,target:float):
	# Retain the exact native retract/reopen/cancel flow; no custom UI
	# overlay, action replication, hidden disabled button or new animation.
	var grid:GridContainer=v.compact_action_grid
	if grid.get_theme_constant("h_separation")!=3:grid.add_theme_constant_override("h_separation",3)
	if grid.get_theme_constant("v_separation")!=3:grid.add_theme_constant_override("v_separation",3)
	if v.r102_command_row.get_theme_constant("separation")!=3:v.r102_command_row.add_theme_constant_override("separation",3)
	if not commands.has_meta("r338_dock_skin"):
		commands.add_theme_stylebox_override("panel",_panel(Color("#142219f2"),Color("#b09a68"),Vector4(3.,2.,3.,2.)))
		commands.set_meta("r338_dock_skin",true)
	for node:Node in grid.get_children():
		if node is Button:_r301_style_action(node,target)
	if is_instance_valid(v.compact_grid_target_button):_r301_style_action(v.compact_grid_target_button,target)
	if is_instance_valid(v.compact_grid_tabs):
		if v.compact_grid_tabs.get_theme_constant("separation")!=3:v.compact_grid_tabs.add_theme_constant_override("separation",3)
		for node:Node in v.compact_grid_tabs.get_children():
			if node is Button and node!=v.compact_grid_close:_r338_tab(node,target)
	if is_instance_valid(v.compact_grid_heading):
		var heading_size:int=ceili(maxf(15.,12./maxf(.01,cached_css_scale)))
		if v.compact_grid_heading.get_theme_font_size("font_size")!=heading_size:v.compact_grid_heading.add_theme_font_size_override("font_size",heading_size)
		if v.compact_grid_heading.tooltip_text!=v.compact_grid_heading.text:v.compact_grid_heading.tooltip_text=v.compact_grid_heading.text
	if is_instance_valid(v.compact_grid_target_label):
		var target_size:int=ceili(maxf(16.,12./maxf(.01,cached_css_scale)))
		if v.compact_grid_target_label.get_theme_font_size("font_size")!=target_size:v.compact_grid_target_label.add_theme_font_size_override("font_size",target_size)
	r126_field_skin.resize_compact_dock(v,target,cached_css_scale)
	for b:Button in _r301_buttons(v):
		var id:int=b.get_instance_id()
		if not r301_original_action_signals.has(id):r301_original_action_signals[id]=b.pressed.get_connections().duplicate()

'''
new_hud=hud[:x]+replacement+hud[z:]
# Receipt actual dock geometry measured from real native controls only.
needle='\treturn {"schema":"vc-r301-six-native-field-hud/1","actual_mounted":true,'
need(new_hud.count(needle)==1,'native receipt insertion')
new_hud=new_hud.replace(needle,'''	var command_rect:Rect2=commands.get_global_rect()
	var viewport_rect:Rect2=v.get_viewport().get_visible_rect()
	var clipped:Rect2=command_rect.intersection(viewport_rect)
	var share:float=clipped.get_area()/viewport_rect.get_area() if viewport_rect.get_area()>0. else 0.
	return {"schema":"vc-r301-six-native-field-hud/1","actual_mounted":true,"r338_real_command_dock_rect":[command_rect.position.x,command_rect.position.y,command_rect.size.x,command_rect.size.y],"r338_actual_visible_viewport_area_share":share,"r338_actual_command_dock_css_size":[clipped.size.x*cached_css_scale,clipped.size.y*cached_css_scale] if cached_css_measured else [],"r338_actual_close_native_icon_only":is_instance_valid(v.compact_grid_close) and v.compact_grid_close.text.is_empty() and v.compact_grid_close.icon!=null,"r338_actual_layout_variant":"side_portrait_measured_native_command_rail",''',1)
# Skin preserves exact native close signal and existing glyph texture.
new_skin=skin+'''
# R338 genuine command reopen/collapse controls; same original connected
# buttons. Icon-only close avoids the missing 起 glyph in current field font.
# Parent's later scale-driven resize calls this override again, never restores
# the former 110x76 close/card footprint. A real tooltip identifies the action.
var r338_dock_scale:float=1.
func resize_compact_dock(v,side:float,scale:float):
	r338_dock_scale=maxf(.01,scale)
	var font_size:int=ceili(maxf(15.,12./r338_dock_scale))
	var icon_side:int=ceili(maxf(22.,18./r338_dock_scale))
	if is_instance_valid(v.compact_grid_close):
		var close:Button=v.compact_grid_close
		if not close.text.is_empty():close.text=""
		if close.tooltip_text!="收起指令":close.tooltip_text="收起指令"
		if not close.has_meta("r338_icon_only_close"):
			close.icon_alignment=HORIZONTAL_ALIGNMENT_CENTER
			close.vertical_icon_alignment=VERTICAL_ALIGNMENT_CENTER
			close.alignment=HORIZONTAL_ALIGNMENT_CENTER
			close.set_meta("r338_icon_only_close",true)
		if close.get_theme_constant("icon_max_width")!=icon_side:close.add_theme_constant_override("icon_max_width",icon_side)
		var close_size:=Vector2(side,side)
		if close.custom_minimum_size!=close_size:close.custom_minimum_size=close_size
	if is_instance_valid(v.compact_grid_reopen):
		var reopen:Button=v.compact_grid_reopen
		if reopen.get_theme_font_size("font_size")!=font_size:reopen.add_theme_font_size_override("font_size",font_size)
		if reopen.get_theme_constant("icon_max_width")!=icon_side:reopen.add_theme_constant_override("icon_max_width",icon_side)
		var font:Font=reopen.get_theme_font("font")
		var text_w:float=font.get_string_size(reopen.text,HORIZONTAL_ALIGNMENT_LEFT,-1,font_size).x if font!=null else float(font_size*reopen.text.length())
		var open_size:=Vector2(ceilf(maxf(side,text_w+icon_side+16.)),side)
		if reopen.custom_minimum_size!=open_size:reopen.custom_minimum_size=open_size

func resize_dock(v,side:float):
	resize_compact_dock(v,side,r338_dock_scale)
'''
changes={}
for k,new,old in [(targets[0],new_hud,hud),(targets[1],new_skin,skin)]:
 f=D/k;f.write_text(new);changes[k]={'old':src[k],'new':sha(f)}
 (D/(k+'.patch')).write_text(''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='a/'+k,tofile='b/'+k)))
next_src=src|{k:v['new'] for k,v in changes.items()};next_full=full|{k:v['new'] for k,v in changes.items()}
dump(D/'expected-pre-import-source-files.json',next_src);dump(D/'expected-pre-import-full-files.json',next_full)
r330_path=W/'vc-r330-six-gameplay-first-browser-proof'/'receipt.json';r330=load(r330_path,'49d28f20158e4fbaa06db097164301bd0d5709ebce08a0cc8db23f0ccceb8050')
z=r330['actual_hud_opening_scope']['post'];buttons={row['name']:row for row in z['actual_native_buttons']}
need(z['actual_css_scale']>1.33 and buttons['CompactGridClose']['actual_rect'][3]==76 and buttons['GrandAction0']['actual_rect'][3]==107,'actual R330 oversized measured CSS geometry')
shot=r330_path.parent/'actual-r330-six-later-art-1280x720.png'
need(sha(shot)=='47b1ffa42c7cb9096b6c7a0493cd1166a2da8e12db12843bf851d85f903f494c','real before image pinned')
receipt={'schema':'vc-r338-r218-native-compact-command-rail-source-only/1','source_only':True,'actual_materialization':False,'actual_parser':False,'actual_import':False,'actual_runtime':False,'actual_r330_before_image':str(shot.relative_to(W)),'actual_r330_before_image_sha256':sha(shot),'actual_r330_receipt_sha256':sha(r330_path),'actual_r330_native_css_scale':z['actual_css_scale'],'actual_r330_visible_command_rect_approx_pixel':[680,445,584,259],'actual_r330_action_tab_measured_heights_logical':[76,107],'actual_r330_action_tab_measured_heights_css':[101.333333,142.666667],'actual_r330_previous_visible_coverage_approx':584*259/(1280*720),'actual_after_not_available':True,'base_materialized_preimport_source_receipt_sha256':sha(B/'source-receipt.json'),'base_materialized_preimport_source_files_sha256':b['source_files_sha256'],'base_materialized_preimport_import_files_sha256':b['import_files_sha256'],'base_materialized_preimport_full_files_sha256':b['full_files_sha256'],'base_actual_import_not_claimed':True,'critical_actual_pins':{k:src[k] for k in pins},'forward_existing_source_changes':changes,'inverse_existing_source_changes':{k:{'old':r['new'],'new':r['old']} for k,r in changes.items()},'expected_preimport_source_files_sha256':sha(D/'expected-pre-import-source-files.json'),'expected_preimport_full_files_sha256':sha(D/'expected-pre-import-full-files.json'),'expected_preimport_counts':{'source':2646,'imports':810,'full':3548,'new_uid':0},'mechanism':'Compact actual native buttons in a continuous bottom field rail: side portrait/icon, short text and original price row alongside, smaller tab/one real close/reopen icon, exact old signal/disabled/color/action semantics; actual cancel button in native target strip styled same. Existing fit columns/physical safe clip planner remains; scale text and fees from measured CSS, target max(54 logical,ceil(44/CSS)). Never hide original actions, reduce hit below target for fit or claim impossible viewport pass. Parent actual geometry hold if no fit. Old 4/2P untouched.','design_budget_not_measured':'At R330 CSS scale1.333 (logical960x540), measured target54 logical=>72CSS; nominal single action row <=64 logical + tab54 + gap3 + panel4 gives <=125logical/166.7CSS (~36% less height than approximate259px); measured font/minimum can require more, actual future receipt is authoritative. Portrait scene uses same safe inset and physical target with measured width rows via existing planner, no fixed landscape cards. No claim actual portrait/admission yet; non-fit reports HOLD.','evidence_new_receipt_fields':'actual command dock global rectangle, CSS clipped size, viewport coverage share, exact existing icon-only close actual state; original actual all-visible-44CSS and native pressed signals checks unchanged.','costs_and_dispatch':'No editing labels except native close icon-only with tooltip. Other action full text incl actual inline villager35F15W, prices and icons still original native children. Existing resource symbols enlarged only when physical requires. No action/signal/model/queue/gameplay or storage changes.','disjoint':'Only existing six HUD/field skin; R46/R293/R135/R142/V9 and R337 direct rally patch paths untouched. Existing R329 idle glyph fix retained. No new UID or activation.','qualification_next':'One actual same-camera R330 style before/after 1280x720 at opening+later art, actual rectangle area/height + each clipped hit >=44CSS, verify identical real action labels/fees/disabled/pressed signal and paid house path, exact armed cancel and both portrait/landscape safe controls. No actual runtime/import/export now.','recipe_sha256':sha(Path(__file__)),'patches':{k:sha(D/(k+'.patch')) for k in targets}}
dump(D/'source-receipt.json',receipt);print(sha(D/'source-receipt.json'),changes)
