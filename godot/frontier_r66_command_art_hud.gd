extends Control
## Presentation-only face on an existing authoritative Button.
## No new command, event handler, selection, payment, input rect or model writes.
const Model=preload("res://frontier_team_match.gd")
const FACE="R66CommandArtFace"
const CREAM=Color("#fae8bd")
const LIGHT=Color("#d8ddce")
const GOLD=Color("#c5a266")
const RED=Color("#ffc2ac")
const GREEN=Color("#c4e9bb")
const CROPS={
	"archer":Rect2(29,3,70,122),"armour":Rect2(159,3,65,122),"barracks":Rect2(259,10,122,108),
	"cavalry":Rect2(408,3,79,122),"farm":Rect2(3,152,122,80),"house":Rect2(131,131,121,122),
	"market":Rect2(259,131,122,122),"siege_crew":Rect2(387,140,122,104),"siege_workshop":Rect2(3,277,122,85),
	"spearman":Rect2(137,259,110,122),"stable":Rect2(259,266,122,107),"villager":Rect2(404,259,88,122),
	"watchtower":Rect2(31,387,66,122),"woodlot":Rect2(133,406,118,83)}
const ATLAS=preload("res://ui/folios/command-folio-atlas.png")
var data:Dictionary={}
var body:Font
var css_scale:=Vector2.ONE

static func scope(v)->bool:
	if v==null or v.get_script()==null or v.title_active or v.staff_overview or v.match_paused or v.transition_pending or v.orientation_suspended or v.sim==null or v.sim.winner>=0 or v.seat!=0:return false
	var path:String=v.get_script().resource_path
	if path not in ["res://frontier_r51_spacing_view.gd","res://frontier_v37_food_access_view.gd"]:return false
	return v.sim.players.size()==(4 if path.ends_with("r51_spacing_view.gd") else 6) and v._lab_scope() and not v.match_menu_open() and not v.expanded_map_open()
static func site(v)->Dictionary:
	if v.selected_facility<0 or v.selected_facility>=v.sim.sites.size():return {}
	var s:Dictionary=v.sim.sites[v.selected_facility]
	return s if s.owner==v.seat and s.hp>0. and v.visible_now(s.pos) and v.sim._visible(v.seat,s.pos) else {}
static func descriptor(v,b:Button)->Dictionary:
	var g=v.sim;var seat:int=v.seat;var p:Dictionary=g.players[seat]
	var action:="";var mode:="";var kind:="";var title:="";var key:="";var cost:Array=[]
	var index:int=v.ordinary_build_buttons.find(b)
	if index>=0 and index<2:
		kind=["barracks","stable"][index];title=["兵營","馬廄"][index];key=kind;mode="build"
	index=v.training_buttons.find(b)
	if index>=0 and index<3:
		kind=["spear","bow","horse"][index];title=["長槍兵","弓兵","騎兵"][index];key=["spearman","archer","cavalry"][index];mode="train"
	if b==v.workshop_button:kind="siege_workshop";title="攻城工場";key=kind;mode="build"
	elif b==v.watchtower_button:kind="watchtower";title="瞭望塔";key=kind;mode="build"
	elif b==v.storehouse_button:kind="storehouse";title="倉庫";key=kind;mode="build"
	elif b==v.market_build_button:kind="market";title="市集";key=kind;mode="build"
	elif b==v.woodlot_button and g.woodlot_site(seat)<0:kind="woodlot";title="林場";key=kind;mode="build"
	elif b==v.rally_arm:mode="utility";key="rally";title="取消集結" if v.rally_mode else "設定集結"
	elif b==v.rally_clear:mode="utility";key="clear_rally";title="清除集結"
	if v.grand_controls!=null:
		index=v.grand_controls.buttons.find(b)
		if index>=0 and index<v.grand_controls.actions.size():
			action=v.grand_controls.actions[index]
			match action:
				"grand_house":kind="housing";title="民居";key="house";mode="build"
				"grand_farm":kind="farm";title="農田";key="farm";mode="build"
				"grand_armour":kind="armour";title="重甲兵";key=kind;mode="train"
				"grand_siege_crew":kind="siege_crew";title="攻城隊";key=kind;mode="train"
				"grand_keep":title="回主城";key="keep";mode="utility"
				"grand_hire":title="招募村民";key="villager";mode="hire";cost=Model.WORKER_COST.duplicate()
				"grand_age":title="時代 II";key="age";mode="age";cost=Model.AGE2_COST.duplicate()
				_:return {} # arbitrary market, retreat, research and replant keep original.
	if mode.is_empty():return {}
	var chosen:=site(v)
	var spec:Dictionary={}
	if mode=="build":spec=g._building_spec(kind)
	elif mode=="train":spec=g.unit_spec(kind)
	if mode in ["build","train"]:
		if spec.is_empty() or not spec.has("cost"):return {}
		cost=spec.cost.duplicate()
	var bank:Array=g.bank(seat);var shortage:Array=[]
	if not cost.is_empty():
		if cost.size()!=3:return {}
		for i in 3:shortage.append(bank[i]<cost[i])
	var status:=""
	var armed:bool=mode=="build" and v.pending==kind
	if armed:
		title="取消"+title;status="選擇空地";cost=[];shortage=[]
	elif mode=="hire":
		if p.worker_ready>0:
			status="招募中 %d秒"%ceili((p.worker_ready-g.ticks)*Model.DT);cost=[];shortage=[]
		elif g.worker_population(seat)>=g.worker_cap(seat):status="村民已滿"
		else:status="村民 %d/%d"%[g.worker_population(seat),g.worker_cap(seat)]
	elif mode=="age":
		if p.age!=1:return {} # native action becomes another contextual status.
		var age:Dictionary=g.guild_own_state(seat)
		if age.age_left>0:
			status="研究中 %d秒"%ceili(age.age_left*Model.DT);cost=[];shortage=[]
		elif not g.age2_available(seat):status="先完成兵營"
	elif mode=="train":
		if chosen.is_empty() or not chosen.done or chosen.kind!=spec.get("facility",""):return {} # distinct native disabled command stays unmodified.
		var queue:Array=chosen.queue
		var num:int=queue.size()
		status="隊列 %d/4"%num
		if num>0:status="%d/4 · %d秒"%[num,ceili(queue[0].left)] if queue[0].left>0. else "%d/4 · 待出兵"%num
		if num>=4:status="隊列已滿"
	elif mode=="utility":
		armed=key=="rally" and v.rally_mode
		status="點選地點" if armed else "取消標記" if key=="clear_rally" else "點選集結地" if key=="rally" else "返回主城"
	elif mode=="build":
		status="選地建造" if not b.disabled else "尚未開放"
		# Actual existing reasons when available; never infer a generic disabled reason.
		for token in ["需時代III","需時代II","先升時代II","上限","已有","建造中","原木未盡"]:
			if token in b.text:status=token;break
	if b.disabled and shortage.has(true) and (status in ["","選地建造","尚未開放","隊列 0/4"] or (mode=="train" and status!="隊列已滿")):status="資源不足"
	if b.disabled and status.is_empty():status="暫不可用"
	if status.is_empty():status="可研究" if mode=="age" else "可用"
	# Native command disabled is authoritative; never promise action if disabled.
	if b.disabled and mode=="hire" and status.begins_with("村民 ") and shortage.has(true):status="資源不足"
	var pic:Texture2D
	var portrait:=b.get_node_or_null("ArtPortrait") as TextureRect
	if portrait!=null and portrait.visible:pic=portrait.texture
	if pic==null:pic=b.icon
	if pic==null and not key in ["rally","clear_rally","keep","age"]:pic=v.command_portrait(key)
	if pic==null and not key in ["rally","clear_rally","keep","age"]:return {}
	var icons:Array=[]
	for i in cost.size():icons.append(v.command_resource_symbol(i))
	return {"title":title,"status":status,"key":key,"mode":mode,"cost":cost,"shortage":shortage,"icons":icons,"pic":pic,"crop":CROPS.get(key,Rect2()) if pic!=null and pic.resource_path.get_base_dir()=="res://ui/portraits" else Rect2(),"disabled":b.disabled,"pressed":b.is_pressed(),"focused":b.has_focus(),"hover":b.is_hovered(),"armed":armed}
static func r93_actual_portrait_receipt(v)->Dictionary:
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

static func refresh_selection_badge(v):
	if not is_instance_valid(v.realm_card_icon):return
	var icon:TextureRect=v.realm_card_icon
	var overlay=icon.get_node_or_null("R66SelectionCount")
	var count:=0
	if scope(v) and v.selected_facility<0 and icon.is_visible_in_tree():
		for id in v.picked_units():
			var a:Dictionary=v.sim._actor(v.seat,id)
			if not a.is_empty() and v.units.has(id) and v.units[id].visible and v.visible_now(a.pos):count+=1
	if count<2:
		if overlay!=null:overlay.hide()
		return
	if overlay==null:
		overlay=new();overlay.name="R66SelectionCount";icon.add_child(overlay)
		overlay.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		overlay.mouse_filter=Control.MOUSE_FILTER_IGNORE;overlay.focus_mode=Control.FOCUS_NONE;overlay.z_index=2
	overlay.configure({"badge":count},v.locale.body)
# R70 owns the measured actual CSS scale and safe bounds. In headless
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

# R430 exact normal native four command palette. Keep the actual Button,
# existing fee labels, actual descriptor and signal. Six/Web unchanged.
static func prepare_native_four(v,target:float,scale:float):
	if OS.has_feature("web") or not scope(v) or v.get_script().resource_path!="res://frontier_r51_spacing_view.gd" or v.sim.open_identity!="v17_civic_crossroads_timber_model_4p_v1" or v.realm_difficulty!="normal" or v.practice_guide!=null:return
	if not is_instance_valid(v.compact_action_grid) or not is_instance_valid(v.compact_grid_target_row):return
	scale=maxf(.01,scale)
	# Conservative actual-window estimate for headless fixture only;
	# R70 still reports its non-CSS logical reference.
	var physical_scale:float=scale
	if DisplayServer.get_name()=="headless":
		var bounds:Vector2=v.get_viewport().get_visible_rect().size
		var actual:Vector2=Vector2(v.get_window().size)
		if minf(bounds.x,bounds.y)>0. and minf(actual.x,actual.y)>0.:physical_scale=minf(actual.x/bounds.x,actual.y/bounds.y)
	var min_target:float=maxf(target,ceilf(44./maxf(.01,physical_scale)))
	var font_size:int=ceili(maxf(15.,12./scale))
	var fee_font:int=ceili(maxf(13.,11./scale))
	for group:Control in [v.compact_action_grid,v.compact_grid_target_row]:
		for child:Node in group.get_children():
			if not child is Button or not child.is_visible_in_tree():continue
			var b:=child as Button
			var font:Font=b.get_theme_font("font")
			if font==null:continue
			var portrait:=b.get_node_or_null("ArtPortrait") as TextureRect
			var price:=b.get_node_or_null("CommandPrice") as HBoxContainer
			var pictured:bool=portrait!=null and portrait.visible and portrait.texture!=null
			var priced:bool=price!=null and price.visible
			var d:=descriptor(v,b)
			var art:float=ceilf(maxf(44.,34./scale)) if pictured else 0.
			var icon_side:float=ceilf(maxf(22.,18./scale)) if not pictured and b.icon!=null else 0.
			var left:float=art+8. if pictured else 5.
			var fee_h:=0.;var fee_w:=0.
			if priced:
				for node:Node in price.find_children("*","Label",true,false):
					if node is Label and node.get_theme_font_size("font_size")!=fee_font:node.add_theme_font_size_override("font_size",fee_font)
				for node:Node in price.find_children("*","TextureRect",true,false):
					if node is TextureRect:
						var symbol:=Vector2(ceilf(maxf(14.,12./scale)),ceilf(maxf(16.,12./scale)))
						if node.custom_minimum_size!=symbol:node.custom_minimum_size=symbol
				var fee_min:Vector2=price.get_combined_minimum_size()
				fee_h=ceilf(fee_min.y+2.);fee_w=ceilf(fee_min.x)
			var line_h:float=font.get_height(font_size)
			var tw:=0.
			for raw:String in b.text.split("\n"):tw=maxf(tw,font.get_string_size(raw,HORIZONTAL_ALIGNMENT_LEFT,-1.,font_size).x)
			var native_text_h:float=line_h*float(b.text.split("\n").size())
			var wanted_w:float=left+maxf(tw,fee_w)+6.+(icon_side+4. if icon_side>0. else 0.)
			var wanted_h:float=maxf(art+6.,native_text_h+fee_h+7.)
			# Reserve actual readable reason, queue and price on the face.
			# Keep all amounts, not just a tooltip or unlabelled pictogram.
			if not d.is_empty():
				var face_art:float=ceilf(42./scale)
				var title_font:int=maxi(12,roundi(14./scale))
				var status_font:int=maxi(12,roundi(12./scale))
				var show_status:bool=d.status not in ["可用","選地建造","可研究"] or d.disabled or d.armed
				var face_font:Font=v.locale.body
				var face_body:float=face_font.get_string_size(d.title,HORIZONTAL_ALIGNMENT_LEFT,-1.,title_font).x
				if show_status:face_body=maxf(face_body,face_font.get_string_size(d.status,HORIZONTAL_ALIGNMENT_LEFT,-1.,status_font).x)
				var face_fee:=0.
				for amount:int in d.cost:
					if amount>0:face_fee+=17./scale+face_font.get_string_size(str(amount),HORIZONTAL_ALIGNMENT_LEFT,-1.,status_font).x
				face_body=maxf(face_body,face_fee)
				wanted_w=maxf(wanted_w,face_art+face_body+22./scale)
				wanted_h=maxf(wanted_h,(18.+(14. if show_status else 0.)+(15. if not d.cost.is_empty() else 0.)+10.)/scale)
			var wanted:=Vector2(ceilf(maxf(min_target,wanted_w)),ceilf(maxf(min_target,wanted_h)))
			var sig:String="%s/%s/%s/%s/%s/%s"%[str(wanted),str(font_size),str(fee_h),str(portrait.texture.get_instance_id() if pictured else -1),str(b.icon.get_instance_id() if icon_side>0. else -1),str(b.get_meta("compact_grid_style",""))]
			if b.get_meta("r430_palette_signature","")==sig and b.custom_minimum_size==wanted:continue
			b.set_meta("r430_palette_signature",sig)
			b.set_meta("r430_compact_native_four",true)
			b.custom_minimum_size=wanted
			b.add_theme_font_size_override("font_size",font_size)
			b.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
			b.alignment=HORIZONTAL_ALIGNMENT_CENTER
			if pictured:
				portrait.set_anchors_preset(Control.PRESET_CENTER_LEFT)
				portrait.offset_left=3.;portrait.offset_right=3.+art
				portrait.offset_top=-art*.5;portrait.offset_bottom=art*.5
				portrait.mouse_filter=Control.MOUSE_FILTER_IGNORE
			elif icon_side>0.:
				b.expand_icon=true;b.icon_alignment=HORIZONTAL_ALIGNMENT_LEFT;b.vertical_icon_alignment=VERTICAL_ALIGNMENT_CENTER
				b.add_theme_constant_override("icon_max_width",ceili(icon_side));b.add_theme_constant_override("h_separation",3)
			for state:String in ["normal","hover","pressed","disabled"]:
				var prior:StyleBox=b.get_theme_stylebox(state)
				if prior==null:continue
				var st:StyleBox=prior.duplicate()
				st.content_margin_left=left;st.content_margin_right=4.;st.content_margin_top=3.;st.content_margin_bottom=fee_h+2. if priced else 3.
				if st is StyleBoxFlat:st.set_corner_radius_all(1)
				b.add_theme_stylebox_override(state,st)
			if priced:
				price.set_anchors_preset(Control.PRESET_BOTTOM_WIDE)
				price.offset_left=left+(icon_side+4. if icon_side>0. else 0.)
				price.offset_right=-4.;price.offset_top=-fee_h-1.;price.offset_bottom=-1.
				price.mouse_filter=Control.MOUSE_FILTER_IGNORE

static func refresh(v):
	refresh_selection_badge(v)
	var four:bool=v.get_script().resource_path=="res://frontier_r51_spacing_view.gd"
	var measurement:=r100_four_scale(v) if four else {}
	# Only the existing visible grid and reparented target-row, no extra controls.
	for grid in [v.compact_action_grid,v.compact_grid_target_row]:
		if not is_instance_valid(grid):continue
		for candidate in grid.get_children():
			if not candidate is Button:continue
			var b:Button=candidate;var old=b.get_node_or_null(FACE)
			if not scope(v) or not b.is_visible_in_tree() or b.modulate.a<.95 or (four and measurement.is_empty()):
				if is_instance_valid(old):old.hide()
				continue
			var d:=descriptor(v,b)
			if d.is_empty():
				if is_instance_valid(old):old.hide()
				continue
			if old==null:
				old=new();old.name=FACE;b.add_child(old);old.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
				old.mouse_filter=Control.MOUSE_FILTER_IGNORE;old.focus_mode=Control.FOCUS_NONE;old.z_index=3
			d["r97_native_four"]=four
			d["r430_compact_native_four"]=four and not OS.has_feature("web") and bool(b.get_meta("r430_compact_native_four",false))
			if four:
				d["r100_scale_source"]=measurement.source
				d["r100_actual_css_scale"]=measurement.actual_css
				old.configure(d,v.locale.body,Vector2.ONE*float(measurement.factor))
			else:old.configure(d,v.locale.body)
func configure(d:Dictionary,font:Font,admitted_scale:Vector2=Vector2.ZERO):
	body=font
	var old_scale:=css_scale
	# Existing logical viewport to physical window. Do not change rect or minimums.
	var window_size:=Vector2(get_window().size);var viewport_size:=get_viewport_rect().size
	if admitted_scale.x>0. and admitted_scale.y>0.:css_scale=admitted_scale
	else:css_scale=window_size/viewport_size if minf(viewport_size.x,viewport_size.y)>0. else Vector2.ONE
	if body==null or css_scale.x<=0. or css_scale.y<=0. or (not d.has("badge") and not fits(d)) or (d.has("badge") and minf(size.x*css_scale.x,size.y*css_scale.y)<28.):hide();return
	if d!=data or not visible or old_scale!=css_scale:data=d;show();queue_redraw()
func fs(px:float)->int:return maxi(12,roundi(px/css_scale.y))
func width(t:String,px:float)->float:return body.get_string_size(t,HORIZONTAL_ALIGNMENT_LEFT,-1,fs(px)).x*css_scale.x
func fee_width(d:Dictionary)->float:
	var n:=0.
	for i in d.cost.size():
		if d.cost[i]>0:n+=13.+width(str(d.cost[i]),12.)+4.
	return n
func fits(d:Dictionary)->bool:
	var r:=size*css_scale
	if d.get("r430_compact_native_four",false):
		var show_status:bool=d.status not in ["可用","選地建造","可研究"] or d.disabled or d.armed
		var available:float=r.x-63.
		var needed:float=maxf(width(d.title,14.),fee_width(d))
		if show_status:needed=maxf(needed,width(d.status,12.))
		var rows:float=18.+(14. if show_status else 0.)+(15. if not d.cost.is_empty() else 0.)
		return r.y>=maxf(44.,rows+10.) and available>=needed and r.x>=78.
	# Leave smaller genuine hitboxes untouched rather than clipping a command.
	return r.x>=78. and r.y>=78. and width(d.title,14.)<r.x-8. and width(d.status,12.)<r.x-8. and fee_width(d)<r.x-8.
func line(t:String,r:Rect2,y:float,px:float,ink:Color):
	draw_set_transform(Vector2.ZERO,0.,Vector2.ONE)
	draw_string(body,Vector2(r.position.x+4.,y)/css_scale,t,HORIZONTAL_ALIGNMENT_CENTER,(r.size.x-8.)/css_scale.x,fs(px),ink)
	draw_set_transform(Vector2.ZERO,0.,Vector2.ONE/css_scale)
func glyph(key:String,r:Rect2,ink:Color):
	var c:=r.get_center();var z:=minf(r.size.x,r.size.y)*.38
	if key=="age":
		draw_colored_polygon(PackedVector2Array([c+Vector2(-z,z),c+Vector2(-z,-z*.5),c+Vector2(0,-z),c+Vector2(z,-z*.5),c+Vector2(z,z)]),ink)
		draw_line(c+Vector2(-z*.58,z*.1),c+Vector2(z*.58,z*.1),Color("#25312a"),2.)
	elif key=="keep":
		draw_rect(Rect2(c-Vector2(z,z*.55),Vector2(z*2,z*1.55)),ink)
		for x in [-1.,0.,1.]:draw_rect(Rect2(c+Vector2(x*z-z*.18,-z),Vector2(z*.36,z*.55)),ink)
		draw_rect(Rect2(c+Vector2(-z*.23,z*.35),Vector2(z*.46,z*.65)),Color("#25312a"))
	else:
		draw_line(c+Vector2(-z,z),c+Vector2(-z,-z),ink,2.)
		draw_colored_polygon(PackedVector2Array([c+Vector2(-z,-z),c+Vector2(z,-z*.7),c+Vector2(-z,z*.05)]),ink)
		if key=="clear_rally":
			draw_line(c+Vector2(-z,-z),c+Vector2(z,z),RED,3.)
			draw_line(c+Vector2(z,-z),c+Vector2(-z,z),RED,3.)
func _draw():
	if data.is_empty() or body==null:return
	var r:=Rect2(Vector2.ZERO,size*css_scale)
	draw_set_transform(Vector2.ZERO,0.,Vector2.ONE/css_scale)
	if data.has("badge"):
		var n:=str(data.badge);var w:=maxf(19.,width(n,12.)+8.)
		var x:=maxf(0.,r.size.x-w);var y:=r.size.y-18.
		draw_rect(Rect2(x,y,w,18.),Color("#17231d"))
		draw_rect(Rect2(x,y,w,18.),GOLD,false,1.25)
		line(n,Rect2(x,y,w,18.),y+13.,12.,CREAM)
		return
	if data.get("r97_native_four",false):
		draw_medallion(r)
		return
	var edge:=RED if data.disabled else GOLD
	var bg:=Color("#26332b") if not data.disabled else Color("#242b28")
	if data.armed:bg=Color("#3a4931");edge=GREEN
	elif data.pressed or data.hover:bg=Color("#414b37");edge=CREAM
	draw_rect(r,bg);draw_rect(r.grow(-1.),edge,false,1.5)
	draw_rect(Rect2(2.,2.,r.size.x-4.,3.),edge)
	var art_height:=r.size.y-43. if not data.cost.is_empty() else r.size.y-31.
	var icon_r:=Rect2(4.,6.,r.size.x-8.,maxf(25.,art_height-7.))
	var pic:Texture2D=data.pic
	if pic!=null:
		var source:=data.crop as Rect2
		var source_dim:Vector2=source.size if source.has_area() else pic.get_size()
		var scale:=minf(icon_r.size.x/source_dim.x,icon_r.size.y/source_dim.y)
		var fitted:=Rect2(icon_r.get_center()-source_dim*scale/2.,source_dim*scale)
		var tint:=Color(.7,.72,.68,1) if data.disabled else Color.WHITE
		if source.has_area():draw_texture_rect_region(ATLAS,fitted,source,tint)
		else:draw_texture_rect(pic,fitted,false,tint)
	else:glyph(data.key,icon_r,LIGHT if data.disabled else GOLD)
	line(data.title,r,art_height+10.,14.,CREAM if not data.disabled else LIGHT)
	line(data.status,r,art_height+24.,12.,RED if data.disabled else GREEN if data.armed else LIGHT)
	if not data.cost.is_empty():
		var y:=r.size.y-15.;var x:=(r.size.x-fee_width(data))*.5
		draw_rect(Rect2(2.,y-2.,r.size.x-4.,17.),Color("#171e1b"))
		for i in data.cost.size():
			if data.cost[i]<=0:continue
			var txt:=str(data.cost[i]);var ink:=RED if data.shortage[i] else CREAM
			if data.icons[i]!=null:draw_texture_rect(data.icons[i],Rect2(x,y,11.,11.),false,ink)
			draw_set_transform(Vector2.ZERO,0.,Vector2.ONE)
			draw_string(body,Vector2(x+13.,y+10.)/css_scale,txt,HORIZONTAL_ALIGNMENT_LEFT,-1,fs(12.),ink)
			draw_set_transform(Vector2.ZERO,0.,Vector2.ONE/css_scale)
			x+=13.+width(txt,12.)+4.

# A presentation-only engraved command medallion. Actual Button stays under
# it; no changes to descriptor cost/availability, signal, fit, or hit rect.
func draw_medallion(r:Rect2):
	# Only exact native four-seat medallion uses this coherent slate/brass
	# command language; underlying real portraits, costs and status remain.
	var edge:=Color("#7c8175") if data.disabled else (Color("#9bb8c4") if data.mode=="train" else Color("#ceb489"))
	var bg:=Color("#344139") if data.disabled else Color("#405449")
	if data.armed:edge=GREEN;bg=Color("#34452e")
	elif data.pressed or data.hover:edge=CREAM;bg=Color("#3b4632")
	draw_rect(r,Color("#2c3b33"))
	var w:float=r.size.x;var h:float=r.size.y
	var corners:=PackedVector2Array([Vector2(7,2),Vector2(w-7,2),Vector2(w-2,7),Vector2(w-2,h-7),Vector2(w-7,h-2),Vector2(7,h-2),Vector2(2,h-7),Vector2(2,7)])
	draw_colored_polygon(corners,bg)
	var rim:=corners.duplicate()
	rim.append(corners[0])
	draw_polyline(rim,edge,1.5,true)
	# Engraved top highlight and low-contrast inner bevel, not an
	# additional actual button/hitbox.
	draw_line(Vector2(8.,3.),Vector2(w-8.,3.),edge.lightened(.22),1.5,true)
	draw_line(Vector2(7.,h-4.),Vector2(w-7.,h-4.),Color("#25362e"),2.,true)
	if data.get("r430_compact_native_four",false):
		_draw_compact_content(r,edge)
		return
	# Keep every meaningful reason and queue count. Generic availability
	# duplicates the button's visual state; suppress only that exact copy.
	var show_status:bool=data.status not in ["可用","選地建造","可研究"] or data.disabled or data.armed
	var has_cost:bool=not data.cost.is_empty()
	var tail:float=14.+(14. if show_status else 0.)+(15. if has_cost else 0.)
	var art_h:float=h-tail-6.
	var art:=Rect2(5.,5.,w-10.,maxf(20.,art_h-1.))
	draw_rect(Rect2(5.,5.,w-10.,maxf(20.,art_h-1.)),Color("#31433980"))
	var pic:Texture2D=data.pic
	if pic!=null:
		var source:=data.crop as Rect2
		var dims:Vector2=source.size if source.has_area() else pic.get_size()
		var factor:=minf(art.size.x/dims.x,art.size.y/dims.y)
		var fitted:=Rect2(art.get_center()-dims*factor*.5,dims*factor)
		var tint:=Color(.68,.72,.69,1.) if data.disabled else Color.WHITE
		if source.has_area():draw_texture_rect_region(ATLAS,fitted,source,tint)
		else:draw_texture_rect(pic,fitted,false,tint)
	else:glyph(data.key,art,LIGHT if data.disabled else GOLD)
	var title_y:float=h-tail+10.
	draw_rect(Rect2(4.,h-tail-2.,w-8.,tail-2.),Color("#26392f"))
	line(data.title,r,title_y,14.,LIGHT if data.disabled else CREAM)
	if show_status:line(data.status,r,title_y+13.,12.,RED if data.disabled else GREEN if data.armed else LIGHT)
	if not has_cost:return
	var y:float=h-14.
	var x:float=(w-fee_width(data))*.5
	draw_line(Vector2(8,y-2.),Vector2(w-8,y-2.),Color("#776445"),.8,true)
	for i in data.cost.size():
		if data.cost[i]<=0:continue
		var txt:=str(data.cost[i])
		var ink:=RED if data.shortage[i] else CREAM
		if data.icons[i]!=null:draw_texture_rect(data.icons[i],Rect2(x,y,11.,11.),false,ink)
		draw_set_transform(Vector2.ZERO,0.,Vector2.ONE)
		draw_string(body,Vector2(x+13.,y+10.)/css_scale,txt,HORIZONTAL_ALIGNMENT_LEFT,-1,fs(12.),ink)
		draw_set_transform(Vector2.ZERO,0.,Vector2.ONE/css_scale)
		x+=13.+width(txt,12.)+4.

# Existing same native command face, now side art and true reason/fee stack.
# The real hit rectangle remains under this noninteractive canvas.
func _draw_compact_content(r:Rect2,edge:Color):
	var h:float=r.size.y
	var art:=Rect2(5.,4.,42.,h-8.)
	var body_rect:=Rect2(50.,4.,r.size.x-55.,h-8.)
	draw_rect(art,Color("#24382f"))
	draw_line(Vector2(48.,5.),Vector2(48.,h-5.),edge.darkened(.24),1.,true)
	var pic:Texture2D=data.pic
	if pic!=null:
		var crop:Rect2=data.crop
		var dims:Vector2=crop.size if crop.has_area() else pic.get_size()
		var factor:float=minf(art.size.x/dims.x,art.size.y/dims.y)
		var fitted:=Rect2(art.get_center()-dims*factor*.5,dims*factor)
		var tint:=Color(.68,.72,.69,1.) if data.disabled else Color.WHITE
		if crop.has_area():draw_texture_rect_region(ATLAS,fitted,crop,tint)
		else:draw_texture_rect(pic,fitted,false,tint)
	else:glyph(data.key,art,LIGHT if data.disabled else GOLD)
	var show_status:bool=data.status not in ["可用","選地建造","可研究"] or data.disabled or data.armed
	var has_cost:bool=not data.cost.is_empty()
	var lines:float=18.+(14. if show_status else 0.)+(15. if has_cost else 0.)
	var y:float=(h-lines)*.5+13.
	line(data.title,body_rect,y,14.,LIGHT if data.disabled else CREAM)
	if show_status:
		y+=14.
		line(data.status,body_rect,y,12.,RED if data.disabled else GREEN if data.armed else LIGHT)
	if not has_cost:return
	y+=4.
	var x:float=body_rect.get_center().x-fee_width(data)*.5
	draw_line(Vector2(body_rect.position.x+4.,y-1.),Vector2(body_rect.end.x-4.,y-1.),edge.darkened(.3),.8,true)
	for i in data.cost.size():
		if data.cost[i]<=0:continue
		var txt:=str(data.cost[i]);var ink:=RED if data.shortage[i] else CREAM
		if data.icons[i]!=null:draw_texture_rect(data.icons[i],Rect2(x,y+1.,11.,11.),false,ink)
		draw_set_transform(Vector2.ZERO,0.,Vector2.ONE)
		draw_string(body,Vector2(x+13.,y+11.)/css_scale,txt,HORIZONTAL_ALIGNMENT_LEFT,-1,fs(12.),ink)
		draw_set_transform(Vector2.ZERO,0.,Vector2.ONE/css_scale)
		x+=13.+width(txt,12.)+4.
