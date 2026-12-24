extends RefCounted
const MapPreview=preload("res://frontier_realm_lobby_map_preview.gd")
const Layout=preload("res://frontier_map_layout.gd")
const Valley=preload("res://frontier_realm_valley_layout.gd")
var layout_identity:=Layout.LEGACY_LAYOUT
func mirror_selected()->bool:return layout_identity in [Layout.MIRROR_FOUR_LAYOUT,Layout.MIRROR_SIX_LAYOUT]
func valley_selected()->bool:return Valley.is_identity(layout_identity)
func typed_selected()->bool:return mirror_selected() or valley_selected()
func valley_allowed()->bool:return Valley.PRODUCT_READY and players in [2,4,6] and landscape=="plain" and difficulty=="normal" and not charter and pattern==0 and not combat_profile and not depot_profile
func mirror_allowed()->bool:return view.MIRROR_UI_READY and Layout.MIRROR_LAYOUT_READY and players in [4,6] and landscape in ["plain","woodlands"] and difficulty in ["normal","practice"] and not charter and pattern==0 and not combat_profile and not depot_profile
## Local pre-match chooser. No model writes until explicit start.
var view
var layer:CanvasLayer
var panel:PanelContainer
var map_preview:Control
var players:=4
var landscape:="ponds"
var difficulty:="practice"
var charter:=false
var pattern:=0
var combat_profile:=false
var depot_profile:=false
var highland_prior_depot:=false
var rule_overlay:Control
var lobby_root:Control
var prior_pattern:=0
var highland_prior_pattern:=0
var highland_prior_combat:=false
var highland_prior_combat_pattern:=0
var combat_button:Button
var pattern_button:Button
var charter_button:Button
var size_buttons:Array[Button]=[]
var land_buttons:Array[Button]=[]
var difficulty_buttons:Array[Button]=[]
var info:Label
var start:Button
var cancel:Button
var resume_saved:Button
var previous_process:=true
func _title(value:String,size:int,color:Color)->Label:
	var label:=Label.new();label.text=value;view.locale.label(label)
	label.add_theme_font_size_override("font_size",size);label.add_theme_color_override("font_color",color)
	label.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER;label.mouse_filter=Control.MOUSE_FILTER_IGNORE
	return label
func _button(label:String)->Button:
	var b:=Button.new();view.locale.button(b);b.text=label
	b.custom_minimum_size=Vector2(132,76);b.add_theme_font_size_override("font_size",23)
	b.add_theme_color_override("font_color",Color("#f2dfb5"))
	b.add_theme_stylebox_override("normal",view.panel_skin(Color("#252d29"),Color("#8d8060")))
	b.add_theme_stylebox_override("hover",view.panel_skin(Color("#485346"),Color("#e9d29b")))
	b.add_theme_stylebox_override("pressed",view.panel_skin(Color("#516052"),Color("#e9d29b")))
	return b
func map_icon(n:int)->ImageTexture:
	var shape:="M5 6H43V42H5Z" if n!=6 else "M13 5H35L46 24 35 43H13L2 24Z"
	var pts:Array=[[10,24],[38,24]] if n==2 else ([[10,10],[38,10],[38,38],[10,38]] if n==4 else [[14,11],[34,11],[41,24],[34,37],[14,37],[7,24]])
	var marks:=""
	for i in pts.size():
		var q:Array=pts[i]
		marks+='<circle cx="%d" cy="%d" r="3.7" fill="%s" stroke="#dfd5b1" stroke-width=".8"/>'%[q[0],q[1],"#79a9af" if i<n/2 else "#c27c65"]
	var svg:='<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48"><path d="%s" fill="#455846" stroke="#c1b28a" stroke-width="1.6"/><path d="M24 15V33M15 24H33" stroke="#ab9870" stroke-width="2"/><circle cx="24" cy="24" r="2.8" fill="#ead1a1"/>%s</svg>'%[shape,marks]
	var image:=Image.new();image.load_svg_from_string(svg);return ImageTexture.create_from_image(image)
func show(v,preset:String=""):
	if is_instance_valid(layer):return
	view=v;previous_process=view.is_processing();view.set_process(false)
	var saved_slot:bool=view.has_method("has_realm_saved_slot") and (view.has_realm_saved_slot() or view.has_realm_saved_slot(true) or view.has_realm_saved_slot(false,true) or (view.HIGHLANDS_UI_READY and view.has_realm_saved_slot(false,false,true)) or view.has_depot_saved_slot() or (view.RECOVERY_UI_SAVE_READY and view.has_realm_saved_slot(false,false,false,false,true)))
	players=4 if v.title_active else clampi(v.sim.players.size(),2,6);landscape="ponds";difficulty=preset if preset in ["practice","normal"] else v.realm_difficulty;charter=false;pattern=0 if v.title_active else v.sim.map.resource_pattern;combat_profile=not v.title_active and v.sim.production_hall_combat_enabled() and v.HALL_COMBAT_UI_SAVE_READY;depot_profile=not v.title_active and v.sim.forward_depot_enabled();prior_pattern=pattern;highland_prior_pattern=pattern;highland_prior_combat=combat_profile;highland_prior_depot=depot_profile;highland_prior_combat_pattern=prior_pattern
	layout_identity=v.sim.map.mirror_layout_id if not v.title_active and v.MIRROR_UI_READY else Layout.LEGACY_LAYOUT
	if valley_selected() and not Valley.PRODUCT_READY:layout_identity=Layout.LEGACY_LAYOUT
	if typed_selected():landscape=v.sim.map.landscape_profile
	if difficulty=="recovery":landscape="plain";pattern=0;combat_profile=false;depot_profile=false;prior_pattern=0
	layer=CanvasLayer.new();layer.name="RealmMatchLobby";layer.layer=30;view.add_child(layer)
	var root:=Control.new();root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT);layer.add_child(root)
	root.mouse_filter=Control.MOUSE_FILTER_STOP;lobby_root=root
	var backdrop:=ColorRect.new();root.add_child(backdrop);backdrop.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	backdrop.color=Color("#101716b8");backdrop.mouse_filter=Control.MOUSE_FILTER_STOP
	var center:=CenterContainer.new();root.add_child(center);center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	panel=PanelContainer.new();panel.name="RealmLobbyPanel";panel.custom_minimum_size=Vector2(900,0);center.add_child(panel)
	var skin:StyleBoxFlat=view.panel_skin(Color("#1e2c2aeF"),Color("#c0a66d"));skin.set_border_width_all(2);skin.content_margin_left=20;skin.content_margin_right=20;skin.content_margin_top=10 if saved_slot else 12;skin.content_margin_bottom=10 if saved_slot else 12
	panel.add_theme_stylebox_override("panel",skin)
	var body:=HBoxContainer.new();body.add_theme_constant_override("separation",14);panel.add_child(body)
	map_preview=MapPreview.new();map_preview.name="RealmLobbyMapPreview";map_preview.font=view.locale.body
	map_preview.size_flags_vertical=Control.SIZE_EXPAND_FILL
	body.add_child(map_preview)
	var col:=VBoxContainer.new();col.add_theme_constant_override("separation",3 if saved_slot else 5);col.size_flags_horizontal=Control.SIZE_EXPAND_FILL;body.add_child(col)
	col.add_child(_title("霧谷王旗",31,Color("#eed19b")))
	col.add_child(_title("王國征服｜自訂對局",20,Color("#c5cbbb")))
	
	
	var size_row:=HBoxContainer.new();size_row.alignment=BoxContainer.ALIGNMENT_CENTER;size_row.add_theme_constant_override("separation",8);col.add_child(size_row)
	for n in [2,4,6]:
		var b:=_button("%d 人"%n);b.name="RealmLobbyPlayers%d"%n;b.icon=map_icon(n);b.expand_icon=true;b.add_theme_constant_override("icon_max_width",44);b.pressed.connect(choose_size.bind(n));size_row.add_child(b);size_buttons.append(b)
	
	var land_row:=HBoxContainer.new();land_row.alignment=BoxContainer.ALIGNMENT_CENTER;land_row.add_theme_constant_override("separation",6 if view.HIGHLANDS_UI_READY else 8);col.add_child(land_row)
	var lands:Array=[["村落水塘","ponds"],["開放平原","plain"],["遠端林帶","woodlands"],["環河渡口","river"]]
	if view.HIGHLANDS_UI_READY:lands.append(["岩脊高地","highlands"])
	for row in lands:
		var b:=_button(row[0]);b.name="RealmLobbyLand"+row[1];b.custom_minimum_size.x=100 if view.HIGHLANDS_UI_READY else 126
		if view.HIGHLANDS_UI_READY:b.add_theme_font_size_override("font_size",21)
		b.pressed.connect(choose_land.bind(row[1]));land_row.add_child(b);land_buttons.append(b)
	var difficulty_row:=HBoxContainer.new();difficulty_row.alignment=BoxContainer.ALIGNMENT_CENTER;difficulty_row.add_theme_constant_override("separation",8);col.add_child(difficulty_row)
	var difficulty_rows:Array=[["練習：慢節奏","practice"],["標準：征服","normal"]]
	if view.RECOVERY_UI_SAVE_READY:difficulty_rows=[["練習","practice"],["標準征服","normal"],["長局恢復 AI","recovery"]]
	for row in difficulty_rows:
		var b:=_button(row[0]);b.name="RealmLobbyDifficulty"+row[1];b.custom_minimum_size.x=(150 if row[1]=="recovery" else (132 if row[1]=="practice" else 112)) if view.RECOVERY_UI_SAVE_READY else 198;b.add_theme_font_size_override("font_size",20 if view.RECOVERY_UI_SAVE_READY else 23);b.pressed.connect(choose_difficulty.bind(row[1]));difficulty_row.add_child(b);difficulty_buttons.append(b)
	pattern_button=_button("配置：原");pattern_button.name="RealmLobbyPattern";pattern_button.custom_minimum_size.x=118 if view.RECOVERY_UI_SAVE_READY else 132;pattern_button.pressed.connect(cycle_pattern);difficulty_row.add_child(pattern_button)
	info=_title("",18,Color("#c6c9b5"));col.add_child(info)
	var footer:=HBoxContainer.new();footer.alignment=BoxContainer.ALIGNMENT_CENTER;footer.add_theme_constant_override("separation",12);col.add_child(footer)
	cancel=_button("返回");cancel.name="RealmLobbyCancel";footer.add_child(cancel);cancel.pressed.connect(close)
	charter_button=_button("章程：關");charter_button.name="RealmLobbyCharter";charter_button.custom_minimum_size.x=172
	footer.add_child(charter_button);charter_button.pressed.connect(toggle_charter)
	if view.HALL_COMBAT_UI_SAVE_READY:
		cancel.custom_minimum_size.x=112
		charter_button.custom_minimum_size.x=94
		combat_button=_button("標準");combat_button.name="RealmLobbyCombatHalls";combat_button.custom_minimum_size.x=104
		combat_button.tooltip_text="對局選擇：標準、攻城營、前線倉"
		combat_button.pressed.connect(open_rule_selector);footer.add_child(combat_button)
	start=_button("開始征服");start.name="RealmLobbyStart";start.custom_minimum_size.x=190 if view.HALL_COMBAT_UI_SAVE_READY else 214;footer.add_child(start);start.pressed.connect(launch)
	start.add_theme_stylebox_override("normal",view.panel_skin(Color("#a0884c"),Color("#f0d397")))
	start.add_theme_color_override("font_color",Color("#1b2723"))
	if saved_slot:
		resume_saved=_button("讀取已儲存對局");resume_saved.name="RealmLobbyResumeSaved"
		resume_saved.custom_minimum_size=Vector2(0,76)
		resume_saved.add_theme_font_size_override("font_size",24)
		resume_saved.pressed.connect(load_saved)
		col.add_child(resume_saved)
	refresh()
func load_saved():
	if typed_selected():return # dedicated typed title page only, never load old namespace
	var target=view;var resume_process:=previous_process
	close(false)
	target.queue_realm_saved_slot(resume_process,pattern>0,combat_profile,landscape=="highlands",depot_profile,difficulty=="recovery")
func choose_size(n:int):
	if mirror_selected() and n not in [4,6]:return
	players=n
	if mirror_selected():layout_identity=Layout.MIRROR_FOUR_LAYOUT if n==4 else Layout.MIRROR_SIX_LAYOUT
	if valley_selected():layout_identity=Valley.identity_for(n)
	refresh()
func choose_land(value:String):
	if mirror_selected() and value not in ["plain","woodlands"]:return
	if valley_selected() and value!="plain":return
	if difficulty=="recovery" and value!="plain":return
	if value=="highlands":
		if not view.HIGHLANDS_UI_READY:return
		if landscape!="highlands":
			highland_prior_pattern=pattern;highland_prior_combat=combat_profile;highland_prior_depot=depot_profile;highland_prior_combat_pattern=prior_pattern
			pattern=0;combat_profile=false;depot_profile=false
	elif landscape=="highlands":
		pattern=highland_prior_pattern;combat_profile=highland_prior_combat;depot_profile=highland_prior_depot;prior_pattern=highland_prior_combat_pattern
	landscape=value;refresh()
func recovery_allowed()->bool:return not typed_selected() and view.RECOVERY_UI_SAVE_READY and landscape=="plain" and pattern==0 and not charter and not combat_profile and not depot_profile
func choose_difficulty(value:String):
	if value not in ["practice","normal","recovery"] or (value=="recovery" and not recovery_allowed()) or (valley_selected() and value!="normal"):return
	difficulty=value;refresh()
func toggle_charter():
	if difficulty=="recovery" or typed_selected():return
	charter=not charter;refresh()
func open_rule_selector():
	if not view.HALL_COMBAT_UI_SAVE_READY or landscape=="highlands" or difficulty=="recovery" or is_instance_valid(rule_overlay):return
	rule_overlay=Control.new();rule_overlay.name="RealmRuleSelector";lobby_root.add_child(rule_overlay);rule_overlay.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT);rule_overlay.mouse_filter=Control.MOUSE_FILTER_STOP
	var dim:=ColorRect.new();rule_overlay.add_child(dim);dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT);dim.color=Color("#101716e8");dim.mouse_filter=Control.MOUSE_FILTER_STOP
	var center:=CenterContainer.new();rule_overlay.add_child(center);center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var card:=PanelContainer.new();card.custom_minimum_size=Vector2(520,0);center.add_child(card)
	var skin:StyleBoxFlat=view.panel_skin(Color("#1e2c2a"),Color("#c0a66d"));skin.set_border_width_all(2);skin.content_margin_left=18;skin.content_margin_right=18;skin.content_margin_top=12;skin.content_margin_bottom=12;card.add_theme_stylebox_override("panel",skin)
	var col:=VBoxContainer.new();col.add_theme_constant_override("separation",5);card.add_child(col)
	col.add_child(_title("對局選擇",30,Color("#eed19b")))
	var rules:Array=[["標準","standard","保留原配置及其他配置"],["攻城營","combat","兵營及馬廄可攻陷、維修及重建"],["前線倉","depot","時代III付木鐵建造、採集資源"]]
	if mirror_allowed():rules.append(["對稱試驗","mirror","四／六人原配置｜平原或遠端林帶｜可選｜原地圖保留"])
	var city_rule_visible:=valley_allowed()
	if city_rule_visible:rules.append(["城區擴大","valley","二／四／六人｜開放平原｜標準｜原地圖保留"])
	# The additional typed option must not force off-screen controls on
	# 568x320. Only this gate-open eligible route gets a two-column grid.
	var rule_parent:Container=col
	if city_rule_visible:
		card.custom_minimum_size.x=640
		var grid:=GridContainer.new();grid.name="RealmCityRuleGrid";grid.columns=2
		grid.add_theme_constant_override("h_separation",8);grid.add_theme_constant_override("v_separation",6)
		col.add_child(grid);rule_parent=grid
	for row in rules:
		if row[1]=="depot" and not view.DEPOT_UI_SAVE_READY:continue
		var b:=_button(row[0]);b.name="RealmRule"+row[1];b.custom_minimum_size=Vector2(0,76) if not city_rule_visible else Vector2(292,76);b.tooltip_text=row[2];b.pressed.connect(choose_rule.bind(row[1]));rule_parent.add_child(b)
		mark(b,(row[1]=="combat" and combat_profile) or (row[1]=="depot" and depot_profile) or (row[1]=="standard" and not combat_profile and not depot_profile and not typed_selected()) or (row[1]=="mirror" and mirror_selected()) or (row[1]=="valley" and valley_selected()))
	col.add_child(_title("前線倉只用原配置｜攻城營可選其他配置",18,Color("#c5cbbb")))
	var back:=_button("返回");back.name="RealmRuleCancel";back.custom_minimum_size=Vector2(0,76);back.pressed.connect(close_rule_selector);col.add_child(back)
func close_rule_selector():
	if is_instance_valid(rule_overlay):rule_overlay.queue_free()
	rule_overlay=null
func choose_rule(rule:String):
	if not is_instance_valid(rule_overlay) or difficulty=="recovery" or landscape=="highlands" or rule not in ["standard","combat","depot","mirror","valley"] or (rule=="depot" and not view.DEPOT_UI_SAVE_READY):return
	if rule=="mirror" and not mirror_allowed():return
	if rule=="valley" and not valley_allowed():return
	layout_identity=Valley.identity_for(players) if rule=="valley" else ((Layout.MIRROR_FOUR_LAYOUT if players==4 else Layout.MIRROR_SIX_LAYOUT) if rule=="mirror" else Layout.LEGACY_LAYOUT)
	if rule=="depot" and not depot_profile:prior_pattern=pattern;pattern=0
	elif rule!="depot" and depot_profile:pattern=prior_pattern
	combat_profile=rule=="combat";depot_profile=rule=="depot"
	close_rule_selector();refresh()
func cycle_pattern():
	if landscape=="highlands" or depot_profile or difficulty=="recovery" or typed_selected():return
	pattern=(pattern+1)%5;refresh()
func refresh():
	var ready:bool=is_instance_valid(map_preview) and map_preview.set_map(players,landscape,pattern,layout_identity)
	start.disabled=not ready or (difficulty=="recovery" and not recovery_allowed()) or (mirror_selected() and not mirror_allowed()) or (valley_selected() and not valley_allowed())
	pattern_button.text=["原配置","外移","內移","側翼","林帶"][pattern]
	pattern_button.disabled=landscape=="highlands" or depot_profile or difficulty=="recovery" or typed_selected()
	pattern_button.tooltip_text="岩脊高地採用原配置" if landscape=="highlands" else ("前線倉只用原配置" if depot_profile else ["原始配置","資源外移","資源內移","側翼分布","集中林帶"][pattern])
	if is_instance_valid(resume_saved):
		resume_saved.visible=not typed_selected() and (view.has_depot_saved_slot() if depot_profile else view.has_realm_saved_slot(pattern>0,combat_profile,landscape=="highlands",false,difficulty=="recovery"))
		resume_saved.text="讀取恢復存檔" if difficulty=="recovery" else ("讀取前線倉存檔" if depot_profile else ("讀取高地存檔" if landscape=="highlands" else ("讀取攻城營存檔" if combat_profile else ("讀取變體存檔" if pattern>0 else "讀取已儲存對局"))))
	for i in size_buttons.size():
		mark(size_buttons[i],players==[2,4,6][i]);size_buttons[i].disabled=mirror_selected() and i==0
	for i in land_buttons.size():
		mark(land_buttons[i],landscape==["ponds","plain","woodlands","river","highlands"][i])
		if view.RECOVERY_UI_SAVE_READY or typed_selected():land_buttons[i].disabled=(difficulty=="recovery" and i!=1) or (mirror_selected() and i not in [1,2]) or (valley_selected() and i!=1)
	for i in difficulty_buttons.size():
		mark(difficulty_buttons[i],difficulty==["practice","normal","recovery"][i])
		if i==0:difficulty_buttons[i].disabled=valley_selected()
		if i==2:difficulty_buttons[i].disabled=not recovery_allowed();difficulty_buttons[i].tooltip_text="原配置｜開放平原限定"
	charter_button.text="章程" if view.HALL_COMBAT_UI_SAVE_READY else ("章程：開" if charter else "章程：關")
	charter_button.tooltip_text="章程：開" if charter else "章程：關"
	mark(charter_button,charter)
	if view.RECOVERY_UI_SAVE_READY or typed_selected():charter_button.disabled=difficulty=="recovery" or typed_selected()
	if is_instance_valid(combat_button):
		combat_button.disabled=landscape=="highlands" or difficulty=="recovery"
		combat_button.text="城區" if valley_selected() else ("對稱" if mirror_selected() else ("前線倉" if depot_profile else ("攻城營" if combat_profile else "標準")))
		mark(combat_button,combat_profile or depot_profile or typed_selected())
		if valley_selected():combat_button.tooltip_text="城區擴大｜開放平原｜標準"
		elif mirror_selected():combat_button.tooltip_text="對稱試驗｜可選地圖"
		else:combat_button.tooltip_text="對局選擇：標準、攻城營、前線倉"
	info.text="長局恢復 AI｜木材不足時補充" if difficulty=="recovery" else ("前線倉｜時代III｜原配置" if depot_profile else (("岩脊不可建造｜章程接觸或較慢" if charter else "岩脊不可建造｜對稱渡口") if landscape=="highlands" else ("攻城營｜兵營220、馬廄190耐久" if combat_profile else ("章程試驗｜對手策略仍在驗證" if charter else "%d 對 %d｜對稱地圖｜攻陷敵方主城"%[players>>1,players>>1]))))
	if mirror_selected():info.text="%d 對 %d｜對稱試驗｜攻陷敵方主城"%[players>>1,players>>1]
	if valley_selected():info.text="%d 對 %d｜城區擴大｜建造空間"%[players>>1,players>>1]
func mark(b:Button,active:bool):
	b.add_theme_stylebox_override("normal",view.panel_skin(Color("#4c6656") if active else Color("#252d29"),Color("#efd097") if active else Color("#8d8060")))
func close(return_title:bool=true):
	if not is_instance_valid(layer):return
	close_rule_selector();layer.queue_free();layer=null;lobby_root=null
	size_buttons.clear();land_buttons.clear();difficulty_buttons.clear();map_preview=null;resume_saved=null;combat_button=null
	view.set_process(previous_process)
	if return_title and view.title_active:view.return_title_menu()
func launch():
	if start.disabled or (difficulty=="recovery" and not recovery_allowed()) or (mirror_selected() and not mirror_allowed()) or (valley_selected() and not valley_allowed()):return
	var n:=players;var land:=landscape;var mode:=difficulty;var enabled:=charter;close(false)
	view.start_realm_choice.call_deferred(n,land,mode,enabled,pattern,"production_halls_combat" if combat_profile else "classic","forward_depot" if depot_profile else "standard",layout_identity)
