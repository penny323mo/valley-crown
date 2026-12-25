extends RefCounted
## Local guarded/Openlands presentation only. Every action remains the same
## existing Button with its original signal, disabled state, price and callback.
const INK:=Color("#14201d")
const GOLD:=Color("#c9ad75")
const IVORY:=Color("#f2e6cb")
const MUTE:=Color("#c3cfc2")
const PocketPause=preload("res://frontier_v9_pocket_player_pause.gd")
static func panel_skin(fill:Color,edge:Color,width:int=1)->StyleBoxFlat:
	var s:=StyleBoxFlat.new();s.bg_color=fill;s.border_color=edge;s.set_border_width_all(width);s.set_corner_radius_all(5)
	s.shadow_color=Color("#00000055");s.shadow_size=3;s.shadow_offset=Vector2(0,2)
	s.content_margin_left=10.;s.content_margin_right=10.;s.content_margin_top=4.;s.content_margin_bottom=4.
	return s
static func direct_panel(parent:Control)->Panel:
	for n:Node in parent.get_children():
		if n is Panel:return n
	return null
static func direct_shade(parent:Control)->ColorRect:
	for n:Node in parent.get_children():
		if n is ColorRect:return n
	return null
static func place(c:Control,at:Vector2,dims:Vector2):
	c.set_anchors_and_offsets_preset(Control.PRESET_TOP_LEFT)
	c.position=at;c.size=dims
static func style_action(b:Button,role:String):
	if not is_instance_valid(b):return
	b.add_theme_color_override("font_color",IVORY);b.add_theme_color_override("font_hover_color",Color("#fff5dc"));b.add_theme_color_override("font_disabled_color",Color("#a7b4aa"))
	var normal:=Color("#23342d");var edge:=Color("#786b50");var width:=1
	if role=="primary":normal=Color("#3d5541");edge=GOLD;width=2
	elif role=="save":normal=Color("#293c32");edge=Color("#b39a65")
	elif role=="leave":normal=Color("#302c26");edge=Color("#9b8162")
	b.add_theme_stylebox_override("normal",panel_skin(normal,edge,width))
	b.add_theme_stylebox_override("hover",panel_skin(normal.lightened(.13),GOLD,2))
	b.add_theme_stylebox_override("pressed",panel_skin(normal.lightened(.22),GOLD,2))
	b.add_theme_stylebox_override("disabled",panel_skin(Color("#232b27"),Color("#515c55")))
static func fit_button(b:Button,at:Vector2,dims:Vector2,role:String):
	b.custom_minimum_size=dims;b.add_theme_font_size_override("font_size",25)
	style_action(b,role);b.reset_size();place(b,at,dims)
static func safe_rect(view,origin:Vector2,bounds:Rect2,scale:Vector2)->Rect2:
	# Minimum 8 physical px margin, conservative logical margin. Native
	# mobile additionally intersects actual OS safe area. Web uses its
	# measured viewport; physical iPhone notch/fold acceptance is separate.
	var inset:=Vector2(maxf(16.,ceilf(8./scale.x)),maxf(12.,ceilf(8./scale.y)))
	var usable:=Rect2(bounds.position+inset,bounds.size-inset*2.)
	if DisplayServer.get_name()!="headless" and OS.get_name() in ["iOS","Android"]:
		var native:=DisplayServer.get_display_safe_area();var inv:Transform2D=view.get_viewport().get_screen_transform().affine_inverse()
		var a:Vector2=inv*Vector2(native.position)-origin;var z:Vector2=inv*Vector2(native.end)-origin
		var os_safe:=Rect2(a,z-a)
		if os_safe.has_area() and usable.intersects(os_safe):usable=usable.intersection(os_safe)
	return usable
static func layout_pause(view,scale_override:Vector2=Vector2.ZERO)->Dictionary:
	var pause=view.pause_ui
	# During cold reconstruction the inherited legacy HUD exists briefly.
	# Only the exact pocket pause owns the confirmation controls.
	if not is_instance_valid(pause) or pause.get_script()!=PocketPause:return {"ok":false,"why":"not_pocket_pause"}
	if not is_instance_valid(pause.overlay) or not is_instance_valid(pause.confirmation):return {"ok":false,"why":"not_mounted"}
	var panel:=direct_panel(pause.overlay);var shade:=direct_shade(pause.overlay)
	var confirm_panel:=direct_panel(pause.confirmation);var confirm_shade:=direct_shade(pause.confirmation)
	var leave:=pause.find_child("ReturnPocketTitle",true,false) as Button
	if not is_instance_valid(panel) or not is_instance_valid(shade) or not is_instance_valid(confirm_panel) or not is_instance_valid(confirm_shade) or not is_instance_valid(leave):return {"ok":false,"why":"actual_modal_structure"}
	for b:Button in [pause.resume_button,pause.save_button,pause.quality_button,leave]:
		if not is_instance_valid(b) or b.get_parent()!=panel:return {"ok":false,"why":"actual_action_parent"}
	var title:Label
	for n:Node in panel.get_children():
		if n is Label and n!=pause.mode_label and n.text=="對局暫停":title=n;break
	if not is_instance_valid(title):return {"ok":false,"why":"actual_title"}
	var bounds:=Rect2(Vector2.ZERO,pause.overlay.size)
	var scale:Vector2=view.get_viewport().get_stretch_transform().get_scale().abs()
	if scale_override!=Vector2.ZERO:scale=scale_override
	if not bounds.has_area() or scale.x<=0. or scale.y<=0.:return {"ok":false,"why":"viewport_pending"}
	var origin:Vector2=pause.overlay.get_global_rect().position
	var resources:Array[Rect2]=[];var top:=0.
	for k:int in range(3):
		var tile:=view.find_child("ResourceLedger"+str(k),true,false) as Control
		if not is_instance_valid(tile) or not tile.is_visible_in_tree():return {"ok":false,"why":"actual_resource_missing"}
		var r:=tile.get_global_rect();r.position-=origin
		if not r.has_area() or not bounds.encloses(r):return {"ok":false,"why":"resource_layout_pending"}
		resources.append(r);top=maxf(top,r.end.y)
	var safe:=safe_rect(view,origin,bounds,scale)
	var free_top:=maxf(safe.position.y,ceilf(top+8.))
	var space:=Rect2(Vector2(safe.position.x,free_top),Vector2(safe.size.x,safe.end.y-free_top))
	var w:=minf(536.,floorf(space.size.x));var bh:=maxf(76.,ceilf(44./scale.y)+2.);var bw:float=(w-44.)/2.
	# Two actual independent 76+ logical touch rows; no action hidden or
	# squeezed. Keep the full-screen input blocker, only move visual shade.
	var h:=152.+2.*bh;var ch:=144.+bh
	if not space.has_area() or w<448. or bw*scale.x<44. or h>space.size.y or ch>space.size.y:return {"ok":false,"why":"safe_modal_space","space":space}
	var at:=Vector2(space.get_center().x-w*.5,space.get_center().y-h*.5)
	var cat:=Vector2(space.get_center().x-w*.5,space.get_center().y-ch*.5)
	shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT);shade.offset_top=ceilf(top+4.);shade.color=Color("#10181599")
	confirm_shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT);confirm_shade.offset_top=ceilf(top+4.);confirm_shade.color=Color("#111b18d6")
	place(panel,at,Vector2(w,h));panel.add_theme_stylebox_override("panel",panel_skin(INK,GOLD,2))
	place(title,Vector2(16,9),Vector2(w-32,50));title.add_theme_font_size_override("font_size",32);title.add_theme_color_override("font_color",IVORY)
	place(pause.mode_label,Vector2(16,62),Vector2(w-32,39));pause.mode_label.add_theme_font_size_override("font_size",24);pause.mode_label.add_theme_color_override("font_color",MUTE)
	# Normalize inherited long captions before calculating actual minimum sizes.
	# The original return warning remains explicit in footer and confirmation.
	pause.quality_button.text="畫質：平滑" if view.realm_high_quality else "畫質：標準"
	leave.text="返回主選單"
	# Preserve each existing pressed target and signal. Original Save/Resume
	# order left/right remains; Quality/Return get their own equally sized row.
	fit_button(pause.save_button,Vector2(16,113),Vector2(bw,bh),"save")
	fit_button(pause.resume_button,Vector2(28+bw,113),Vector2(bw,bh),"primary")
	fit_button(pause.quality_button,Vector2(16,123+bh),Vector2(bw,bh),"secondary")
	fit_button(leave,Vector2(28+bw,123+bh),Vector2(bw,bh),"leave")
	var note:=panel.get_node_or_null("GuardedManualSaveNote") as Label
	if not is_instance_valid(note):
		note=Label.new();note.name="GuardedManualSaveNote";view.locale.label(note);note.mouse_filter=Control.MOUSE_FILTER_IGNORE;panel.add_child(note)
		note.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER;note.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
	note.text="離開不會自動儲存｜平滑畫質較耗電";note.add_theme_font_size_override("font_size",20);note.add_theme_color_override("font_color",MUTE)
	place(note,Vector2(16,124+2.*bh),Vector2(w-32,27))
	place(confirm_panel,cat,Vector2(w,ch));confirm_panel.add_theme_stylebox_override("panel",panel_skin(INK,GOLD,2))
	place(pause.confirm_text,Vector2(16,14),Vector2(w-32,105));pause.confirm_text.add_theme_font_size_override("font_size",25);pause.confirm_text.add_theme_color_override("font_color",IVORY)
	fit_button(pause.cancel_button,Vector2(16,126),Vector2(bw,bh),"secondary")
	fit_button(pause.confirmed_button,Vector2(28+bw,126),Vector2(bw,bh),"primary")
	return {"ok":true,"resource_rects":resources,"safe":safe,"pause_plan":Rect2(at,Vector2(w,h)),"confirm_plan":Rect2(cat,Vector2(w,ch)),"minimum_physical_hit":Vector2(bw*scale.x,bh*scale.y),"shade_top":shade.offset_top}
static func style_field(view):
	# Same three actual bank labels, existing resource symbols and actual
	# inspector. Improve contrast, keep layout/command semantics untouched.
	for k:int in range(3):
		var tile:=view.find_child("ResourceLedger"+str(k),true,false) as PanelContainer
		if not is_instance_valid(tile):continue
		var label:=tile.find_child("ResourceName",true,false) as Label
		if is_instance_valid(label):label.add_theme_font_size_override("font_size",20);label.add_theme_color_override("font_color",IVORY)
		var icon:=tile.find_child("ResourceSymbol",true,false) as TextureRect
		if is_instance_valid(icon):icon.custom_minimum_size=Vector2(26,24)
	if is_instance_valid(view.realm_card_title):view.realm_card_title.add_theme_font_size_override("font_size",22);view.realm_card_title.add_theme_color_override("font_color",IVORY)
	if is_instance_valid(view.realm_card_hint):view.realm_card_hint.add_theme_color_override("font_color",Color("#d1ddca"))
	if is_instance_valid(view.compact_grid_heading):view.compact_grid_heading.add_theme_color_override("font_color",IVORY)
	if is_instance_valid(view.compact_grid_target_label):view.compact_grid_target_label.add_theme_color_override("font_color",GOLD.lightened(.16))
static func style_command(button:Button):
	# Preserve real art, title and actual cost row. The same 116px logical
	# tile keeps its existing height and hitbox; widen only the portrait
	# within it, never create a fake action or duplicate the paid price.
	var portrait:=button.get_node_or_null("ArtPortrait") as TextureRect
	if is_instance_valid(portrait) and portrait.visible and portrait.texture!=null:
		portrait.offset_left=-34.;portrait.offset_right=34.
		portrait.mouse_filter=Control.MOUSE_FILTER_IGNORE
