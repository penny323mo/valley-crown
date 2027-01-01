extends RefCounted
## Native R51/R46 pause presentation only. Retains exact original modal,
## pause/save/quality/return/confirmation controls and connected signals.
## Actual frozen battlefield remains visible; no decoration masquerades as
## a screenshot or a second gameplay viewport. Uses the existing crest.
const HUD=preload("res://frontier_realm_hud_premium.gd")
const CREST="res://art/native-r76-title/royal-emblem.png"
const CREST_SHA="ccaea38fad542c1330f35a06c9468ca44cc8c520731ab6b5bed498c3d0995964"
const GOLD=Color("#e6c987")
const SOFT=Color("#ded5bd")
var owner
var panel:Panel
var title:Label
var crest:TextureRect
var separator:ColorRect
var audio_button:Button
var shade:ColorRect
var confirm_panel:Panel
var confirm_shade:ColorRect
var last_safe:=Rect2()
var hold:=false
var receipt_data:Dictionary={}
var original_rects:Dictionary={}
var themed:Dictionary={}

func mount(v):
	# Exact scene only, no old pocket route or current public Web changes.
	if OS.has_feature("web") or not is_instance_valid(v.overlay) or not is_instance_valid(v.resume_button) or not is_instance_valid(v.mode_label):return
	var actual_scene:Node=v.get_tree().current_scene
	if actual_scene==null or actual_scene.get_script()==null or actual_scene.get_script().resource_path not in ["res://frontier_r51_spacing_view.gd","res://frontier_r46_parallel_fronts_view.gd"]:return
	var candidate:=v.resume_button.get_parent() as Panel
	if candidate==null or v.mode_label.get_parent()!=candidate:return
	for n in candidate.get_children():
		if n is Label and n!=v.mode_label and n.text=="對局暫停":title=n;break
	if not is_instance_valid(title):return
	owner=v;panel=candidate
	if OS.get_cmdline_user_args().is_empty() and actual_scene.has_method("native_audio_cycle"):
		audio_button=Button.new();audio_button.name="NativeFeedbackCueLevel";audio_button.text="提示音：關閉"
		audio_button.tooltip_text="原創操作確認音｜非真實戰場錄音"
		audio_button.add_theme_font_override("font",owner.resume_button.get_theme_font("font"))
		panel.add_child(audio_button)
		audio_button.pressed.connect(func():
			if is_instance_valid(actual_scene):audio_button.text=actual_scene.native_audio_cycle())
		audio_button.hide()
	shade=v.overlay.get_child(0) as ColorRect if v.overlay.get_child_count()>0 else null
	if is_instance_valid(shade):shade.color=Color("#09130d84")
	panel.add_theme_stylebox_override("panel",HUD.frame())
	title.add_theme_color_override("font_color",GOLD)
	title.horizontal_alignment=HORIZONTAL_ALIGNMENT_LEFT
	owner.mode_label.add_theme_color_override("font_color",SOFT)
	owner.mode_label.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	owner.mode_label.horizontal_alignment=HORIZONTAL_ALIGNMENT_LEFT
	owner.mode_label.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
	owner.mode_label.add_theme_font_size_override("font_size",20)
	owner.mode_label.mouse_filter=Control.MOUSE_FILTER_IGNORE
	title.mouse_filter=Control.MOUSE_FILTER_IGNORE
	crest=TextureRect.new();crest.name="NativePauseCrest";crest.mouse_filter=Control.MOUSE_FILTER_IGNORE
	crest.expand_mode=TextureRect.EXPAND_IGNORE_SIZE;crest.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	if ResourceLoader.exists(CREST) and FileAccess.get_sha256(CREST)==CREST_SHA:
		var tex:=load(CREST) as Texture2D
		if tex!=null and tex.get_size()==Vector2(180,180):crest.texture=tex
	panel.add_child(crest)
	separator=ColorRect.new();separator.name="NativePauseDivider";separator.color=Color("#9c8556");separator.mouse_filter=Control.MOUSE_FILTER_IGNORE;panel.add_child(separator)
	if is_instance_valid(v.confirmation) and is_instance_valid(v.confirmed_button) and is_instance_valid(v.cancel_button):
		confirm_panel=v.confirmed_button.get_parent() as Panel
		if confirm_panel!=null and v.cancel_button.get_parent()==confirm_panel:
			confirm_panel.add_theme_stylebox_override("panel",HUD.frame())
			confirm_shade=v.confirmation.get_child(0) as ColorRect if v.confirmation.get_child_count()>0 else null
			if is_instance_valid(confirm_shade):confirm_shade.color=Color("#0b1511c9")
			v.confirm_text.add_theme_color_override("font_color",SOFT)
			v.confirmation.resized.connect(_layout,CONNECT_DEFERRED)
			v.confirmation.visibility_changed.connect(_layout,CONNECT_DEFERRED)
	v.overlay.resized.connect(_layout,CONNECT_DEFERRED)
	v.overlay.visibility_changed.connect(_layout,CONNECT_DEFERRED)
	# Subclasses create their ordinary named manual save button *after*
	# this mount. Pick it up when layout executes, never add a save button.
	_layout.call_deferred()

func _actual_controls()->Array[Button]:
	var rows:Array[Button]=[]
	if not is_instance_valid(owner) or not is_instance_valid(panel):return rows
	var resume:Button=owner.resume_button
	if is_instance_valid(resume) and resume.get_parent()==panel:rows.append(resume)
	for name:String in ["R118ManualSaveNew","NativeSixManualSaveNew"]:
		var b:=panel.get_node_or_null(name) as Button
		if is_instance_valid(b):rows.append(b)
	var quality:Button=owner.quality_button
	if is_instance_valid(quality) and quality.get_parent()==panel:rows.append(quality)
	if is_instance_valid(audio_button):rows.append(audio_button)
	var leave:=panel.get_node_or_null("ReturnPocketTitle") as Button
	if is_instance_valid(leave):rows.append(leave)
	return rows

func _target(bounds:Rect2)->float:
	# Headless is only a logical reference. A conservative portrait minimum
	# keeps the actual touch controls large on narrow phone proportions.
	var min_hit:=114. if bounds.size.y>bounds.size.x else 72.
	if DisplayServer.get_name()!="headless" and OS.get_name() in ["iOS","Android"]:
		var window:Window=owner.get_window()
		if is_instance_valid(window) and bounds.size.x>0. and bounds.size.y>0.:
			var scale:float=minf(float(window.size.x)/bounds.size.x,float(window.size.y)/bounds.size.y)
			if is_finite(scale) and scale>0.:min_hit=maxf(min_hit,ceilf(44./scale))
	return min_hit

func _safe()->Rect2:
	var bounds:Rect2=owner.overlay.get_global_rect()
	var safe:=bounds
	if DisplayServer.get_name()!="headless" and OS.get_name() in ["iOS","Android"]:
		var raw:=DisplayServer.get_display_safe_area()
		var inv:Transform2D=owner.get_viewport().get_screen_transform().affine_inverse()
		var a:Vector2=inv*Vector2(raw.position);var z:Vector2=inv*Vector2(raw.end)
		var actual:=Rect2(a,z-a)
		if actual.has_area() and safe.intersects(actual):safe=safe.intersection(actual)
	return safe

func _bar(fill:Color,edge:Color,primary:bool)->StyleBoxFlat:
	var s:=StyleBoxFlat.new();s.bg_color=fill;s.border_color=edge
	s.set_corner_radius_all(2);s.border_width_bottom=2 if primary else 1
	s.border_width_top=1 if primary else 0
	s.border_width_left=1 if primary else 0;s.border_width_right=s.border_width_left
	s.content_margin_left=12;s.content_margin_right=12;s.content_margin_top=4;s.content_margin_bottom=4
	return s

func _style(b:Button,kind:String):
	if themed.has(b.get_instance_id()):return
	themed[b.get_instance_id()]=kind
	var primary:bool=kind=="resume"
	var danger:bool=kind=="leave"
	var ink:=Color("#18221a") if primary else SOFT
	var normal:=Color("#cfb77c") if primary else (Color("#302723") if danger else Color("#23352c"))
	var hover:=Color("#e0ca91") if primary else (Color("#49352b") if danger else Color("#3a5140"))
	var pressed:=Color("#ae9154") if primary else (Color("#503929") if danger else Color("#17271e"))
	var edge:=Color("#f5dea4") if primary else (Color("#8f7156") if danger else Color("#7d8460"))
	for state:String in ["normal","hover","pressed","disabled"]:
		var fill:Color=normal if state=="normal" else (hover if state=="hover" else (pressed if state=="pressed" else Color("#252c26")))
		b.add_theme_stylebox_override(state,_bar(fill,edge if state!="disabled" else Color("#4d594c"),primary))
	b.add_theme_color_override("font_color",ink)
	b.add_theme_color_override("font_hover_color",ink if primary else Color("#fff0c3"))
	b.add_theme_color_override("font_pressed_color",ink if primary else GOLD)
	b.add_theme_color_override("font_disabled_color",Color("#8b9080"))
	b.add_theme_font_size_override("font_size",27 if primary else 22)

func _put(c:Control,r:Rect2):
	c.set_anchors_and_offsets_preset(Control.PRESET_TOP_LEFT)
	c.position=r.position;c.size=r.size

func _remember(controls:Array):
	for c:Control in controls:
		if is_instance_valid(c) and not original_rects.has(c.get_instance_id()):
			original_rects[c.get_instance_id()]={"node":c,"rect":Rect2(c.position,c.size),"minimum":c.custom_minimum_size}

func _restore():
	# Unexpected window where all original actions cannot fit: preserve the
	# original control layout instead of shrinking touch targets or hiding
	# an actual save/return action. Expose a truthful geometry hold.
	for row:Dictionary in original_rects.values():
		var c:Control=row.node
		if not is_instance_valid(c):continue
		c.custom_minimum_size=row.minimum
		_put(c,row.rect)
	crest.hide();separator.hide()

func _layout():
	if not is_instance_valid(owner) or not is_instance_valid(panel) or not is_instance_valid(owner.overlay):return
	var bounds:Rect2=owner.overlay.get_global_rect();var safe:=_safe()
	if not safe.has_area():return
	var buttons:=_actual_controls()
	if buttons.size()<3:return
	var local_safe:=Rect2(safe.position-bounds.position,safe.size)
	var portrait:bool=safe.size.y>safe.size.x
	var hit:=_target(bounds)
	var margin:=12.
	var width:=minf(safe.size.x-margin*2.,520. if portrait else clampf(safe.size.x*.40,360.,428.))
	var header_h:=132.
	var gap:=6.
	var height:=header_h+buttons.size()*hit+(buttons.size()-1)*gap+16.
	# Only tighten blank header space, never the actual touch target.
	if height>safe.size.y-margin*2.:
		header_h=106.;height=header_h+buttons.size()*hit+(buttons.size()-1)*gap+16.
	# Preserve all existing actions and touch sizes on a cramped device.
	if is_instance_valid(audio_button):
		var audio_fits:bool=width>=290. and height<=safe.size.y-margin*2.
		audio_button.visible=audio_fits
		if not audio_fits:
			buttons.erase(audio_button)
			header_h=132.;height=header_h+buttons.size()*hit+(buttons.size()-1)*gap+16.
			if height>safe.size.y-margin*2.:
				header_h=106.;height=header_h+buttons.size()*hit+(buttons.size()-1)*gap+16.
	_remember([panel,title,owner.mode_label]+buttons)
	hold=width<290. or height>safe.size.y-margin*2.
	if hold:
		_restore();receipt_data={"actual_hold":true,"safe":str(safe)};return
	var x:float=local_safe.get_center().x-width*.5 if portrait else local_safe.position.x+margin
	var y:float=local_safe.get_center().y-height*.5
	_put(panel,Rect2(x,y,width,height));panel.custom_minimum_size=Vector2.ZERO
	var pad:=16.
	var badge:=54. if header_h<120. else 62.
	crest.visible=crest.texture!=null
	_put(crest,Rect2(pad,12,badge,badge))
	var title_x:float=pad+badge+10. if crest.visible else pad
	_put(title,Rect2(title_x,15,width-title_x-pad,48.))
	title.add_theme_font_size_override("font_size",36)
	var mode_y:float=64. if header_h<120. else 78.
	_put(owner.mode_label,Rect2(pad,mode_y,width-pad*2.,header_h-mode_y-10.))
	separator.show();_put(separator,Rect2(pad,header_h-5.,width-pad*2.,2.))
	var button_width:=width-pad*2.
	for i:int in buttons.size():
		var b:Button=buttons[i]
		_style(b,"resume" if i==0 else ("leave" if b.name=="ReturnPocketTitle" else "secondary"))
		b.custom_minimum_size=Vector2(button_width,hit)
		_put(b,Rect2(pad,header_h+i*(hit+gap),button_width,hit))
	var confirm_ok:=_layout_confirmation(local_safe,hit)
	last_safe=safe
	var rects:Array=[]
	var controls_ok:=true
	for b:Button in buttons:
		var rect:=b.get_global_rect()
		controls_ok=controls_ok and safe.encloses(rect) and rects.all(func(r):return not r.intersects(rect))
		rects.append(rect)
	receipt_data={"actual_hold":not controls_ok or not confirm_ok,"actual_actions":buttons.map(func(b):return [String(b.name),b.pressed.get_connections().size(),str(b.get_global_rect())]),"actual_width":width,"actual_height":height,"actual_safe":str(safe),"actual_crest":crest.texture.resource_path if crest.texture!=null else "","actual_portrait":portrait,"actual_frozen_world_visible":is_instance_valid(shade) and shade.color.a<.65,"actual_confirmation_layout":confirm_ok,"actual_raster_verified":false}

func _layout_confirmation(safe:Rect2,hit:float)->bool:
	if not is_instance_valid(confirm_panel):return true
	var b1:Button=owner.cancel_button;var b2:Button=owner.confirmed_button
	var w:=minf(460.,safe.size.x-24.)
	var pad:=14.;var gap:=10.
	var bw:float=(w-pad*2.-gap)*.5
	var h:float=124.+hit+pad
	if bw<hit or h>safe.size.y-24.:return false
	_put(confirm_panel,Rect2(safe.get_center()-Vector2(w,h)*.5,Vector2(w,h)))
	_put(owner.confirm_text,Rect2(pad,12.,w-pad*2.,100.))
	owner.confirm_text.add_theme_font_size_override("font_size",23)
	_style(b1,"secondary");_style(b2,"leave")
	b1.custom_minimum_size=Vector2(bw,hit);b2.custom_minimum_size=Vector2(bw,hit)
	_put(b1,Rect2(pad,124.,bw,hit));_put(b2,Rect2(pad+bw+gap,124.,bw,hit))
	return true
