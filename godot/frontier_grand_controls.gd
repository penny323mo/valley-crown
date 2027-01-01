extends RefCounted
## Independent Grand UI panel. Qualification remains explicitly closed.
const QUALIFIED=true
const FORESTRY_QUALIFIED=true
# Isolated candidate only; root adopts after actual UI/art gates.
const REALM_FORESTRY_UI_ENABLED=true
const CASTLE_MILITARY_QUALIFIED=true
const Model=preload("res://frontier_team_match.gd")
var panel:PanelContainer
var caption:Label
var buttons:Array[Button]=[]
var actions:Array[String]=["",""]
var view
var compact_grid_mode:=false
var compact_grid_visible:=false
# Qualification-only switch. No production launch path sets it.
var preview_fold_enabled:=false
var economy_toggle:Button
var fold_open:=false
var fold_last_context:=""
var fold_forced:=false
var fold_compact_active:=false
var unified_header_active:=false
var unified_original_right:=0.0
var unified_resource_right:=0.0
var r109_original_bottom:=0.
var unified_header:PanelContainer
var unified_original_column:VBoxContainer
var hire_snapshot:=-1
var age_pending:=false
var guild_pending:=false
var build_site:=-1
var replant_worker:=-1
var replant_target:=-1
var replant_pending_site:=-1
var replant_generation:=-1
var woodlot_gather_site:=-1
var charter_mode:=false
var charter_pending_snapshot:=""
var market_source:=0
var market_paid_site:=-1
var market_target:=-1
var market_amount:=0
const RESOURCE_NAMES=["糧","木","鐵"]
static func assets_ready()->bool:
	return ResourceLoader.exists("res://art/settlement/cottage.glb") and ResourceLoader.exists("res://art/settlement/rider-cottage.glb") and ResourceLoader.exists("res://ui/farm.svg")
static func forestry_assets_ready()->bool:
	return assets_ready() and ResourceLoader.exists("res://ui/woodlot.svg") and ResourceLoader.exists("res://art/landscape/pine_atlas.png") and ResourceLoader.exists("res://art/landscape/pine_bark.jpg") and ResourceLoader.exists("res://art/landscape/forest.jpg")
func forestry_active()->bool:
	return FORESTRY_QUALIFIED and view.sim.forestry_enabled() and (not view.sim.realm_forestry_enabled() or REALM_FORESTRY_UI_ENABLED)
func woodlot_selected()->bool:
	var g=view.sim;var id:int=view.selected_facility
	if not forestry_active() or id<0 or id>=g.sites.size():return false
	var s:Dictionary=g.sites[id]
	return s.kind=="woodlot" and s.owner==view.seat and s.hp>0.0 and view.visible_now(s.pos) and g._visible(view.seat,s.pos)
func capture_woodlot_worker(index:int):
	replant_worker=-1;replant_target=-1
	if not forestry_active() or not view.sim.woodlot_replant_available(view.seat,index):return
	for id:int in view.picked_units():
		var a:Dictionary=view.sim._actor(view.seat,id,true)
		if not a.is_empty() and a.mode!="build" and a.cargo==0 and view.visible_now(a.pos):
			replant_worker=id;replant_target=index;return
func replant_worker_valid()->bool:
	if not woodlot_selected() or replant_target!=view.selected_facility or replant_worker<0:return false
	var a:Dictionary=view.sim._actor(view.seat,replant_worker,true)
	return not a.is_empty() and a.mode!="build" and a.cargo==0 and view.visible_now(a.pos)
# One measured two-line status+population+context-toggle; never both
# old prototype standalone status dock and fold button. Existing live title
# and score labels remain referenced and updating even while hidden below
# the button. Fail closed to original header/side on geometry or text issues.
func _restore_unified_header():
	if not unified_header_active:return
	if is_instance_valid(unified_header):
		unified_header.offset_right=unified_original_right
		unified_header.offset_bottom=r109_original_bottom
	if is_instance_valid(unified_original_column):unified_original_column.show()
	unified_header_active=false
	unified_header=null
	unified_original_column=null

func _unified_text(open:bool)->String:
	if not is_instance_valid(view.realm_hud_title) or not is_instance_valid(view.score_value):return ""
	# Caption era duplicates exact live title era; all population numbers and
	# score/player/difficulty/era remain on the same two-line surface.
	var parts:=caption.text.rsplit(" ",false,1)
	if parts.size()!=2:return ""
	var pop:=parts[0].strip_edges()
	return view.realm_hud_title.text+"  "+view.score_value.text+"\n"+pop+"  城務"+("-" if open else "+")

func _set_toggle_text(open:bool):
	var next:=_unified_text(open)
	if economy_toggle.text!=next:economy_toggle.text=next

func _fold_space()->bool:
	if not preview_fold_enabled or view.staff_overview or view.sim.winner>=0:return false
	if view.sim.economy_profile not in ["grand_estates_realm","grand_estates_realm_charter"] or view.realm_difficulty not in ["normal","practice"]:return false
	if not is_instance_valid(economy_toggle) or not is_instance_valid(view.realm_hud_title) or not is_instance_valid(view.score_value):return false
	if is_instance_valid(view.find_child("RealmMatchStatusDock",true,false)):return false
	var upper:=view.find_child("TeamHeader",true,false) as PanelContainer
	var nav:=view.find_child("RealmNavigationDock",true,false) as PanelContainer
	var ledger:=view.find_child("RealmResourceLedger",true,false) as HBoxContainer
	var column:=view.find_child("RealmMatchStatusColumn",true,false) as VBoxContainer
	if not is_instance_valid(upper) or not is_instance_valid(nav) or not is_instance_valid(ledger) or not is_instance_valid(column) or column.get_parent()!=ledger or ledger.get_child_count()!=4:return false
	if not upper.is_visible_in_tree() or not nav.is_visible_in_tree():return false
	if not unified_header_active and not column.is_visible_in_tree():return false
	var a:=upper.get_global_rect();var b:=nav.get_global_rect()
	var target_right:float=unified_resource_right
	if not unified_header_active:
		target_right=a.position.x
		for child:Node in ledger.get_children():
			if child==column:continue
			if not child is Control:return false
			target_right=maxf(target_right,child.get_global_rect().end.x)
		target_right+=upper.get_theme_stylebox("panel").get_content_margin(SIDE_RIGHT)
		if target_right<=a.position.x or target_right>=a.end.x-24.:return false
	else:
		# Current resource amounts can grow; never overlap actual resource
		# geometry or move the ledger into the world to keep our feature.
		target_right=maxf(target_right,a.end.x)
	var left:=target_right+4.;var right:=b.position.x-4.
	var width:=minf(228. if view.r109_command_folio() else 260.,right-left)
	var top:=maxf(a.position.y,b.position.y)
	var height:=maxf(76.,a.size.y) if view.r109_command_folio() else a.size.y
	var viewport:Rect2=view.get_viewport().get_visible_rect()
	var scale:Vector2=view.get_viewport().get_stretch_transform().get_scale()
	var rect:=Rect2(Vector2(right-width,top),Vector2(width,height))
	var shrunk:=Rect2(a.position,Vector2(target_right-a.position.x,a.size.y))
	var required:=economy_toggle.get_combined_minimum_size()
	if economy_toggle.text.is_empty() or required.x>width or required.y>height or width<220. or width*scale.x<44. or height*scale.y<44. or not viewport.encloses(rect) or rect.intersects(shrunk) or rect.intersects(b):return false
	if not unified_header_active:
		unified_original_right=upper.offset_right
		r109_original_bottom=upper.offset_bottom
		unified_resource_right=target_right
		unified_header=upper
		unified_original_column=column
		column.hide()
		upper.offset_right=target_right
		if view.r109_command_folio():upper.offset_bottom=upper.offset_top+40.
		unified_header_active=true
	economy_toggle.position=rect.position
	economy_toggle.size=rect.size
	return true

func _fold_context()->String:
	# Keep direct worker selection clear of side chrome. A deliberately
	# selected completed/visible own production/market/farm/woodlot opens
	# its existing action surface once. An explicit actual keep click also
	# reveals hire/age, preserving the ordinary practice instruction.
	if view.selected_facility>=0:
		return "site:%d"%view.selected_facility
	if view.status=="已選主城。":return "keep"
	if compact_grid_mode and worker_selected():return "worker"
	return "field"

func _fold_busy(p:Dictionary)->bool:
	# Never hide the only cancel or a committed progress surface. Model
	# predicates/visibility remain authoritative; no new order is emitted.
	return view.pending in ["housing","farm","woodlot","market"] or view.construction_retreat_worker()>=0 or p.worker_ready>0 or age_pending or guild_pending or build_site>=0 or replant_pending_site>=0 or market_paid_site>=0 or charter_pending_snapshot!=""

func _toggle_fold():
	if not fold_compact_active or fold_forced or not economy_toggle.is_visible_in_tree() or economy_toggle.disabled:return
	fold_open=not fold_open
	refresh()

func _actions_open()->bool:
	return compact_grid_visible if compact_grid_mode else panel.visible

func _present_actions(show:bool):
	if not compact_grid_mode:
		panel.visible=show
		return
	# The existing panel remains the owner of caption/status calculation
	# but no longer draws or blocks the world. Reuse its exact Button nodes
	# in the common tray: no clone/callback duplicate or hidden side island.
	compact_grid_visible=show
	panel.hide()
	for i:int in buttons.size():
		var wanted:=show and not actions[i].is_empty()
		if buttons[i].visible!=wanted:buttons[i].visible=wanted

func _apply_fold(applicable:bool,p:Dictionary={},blocked_by_category:bool=false):
	if is_instance_valid(economy_toggle) and applicable:_set_toggle_text(_actions_open())
	fold_compact_active=applicable and _fold_space()
	if not is_instance_valid(economy_toggle):
		_present_actions(applicable and not blocked_by_category)
		return
	economy_toggle.visible=fold_compact_active
	if not fold_compact_active:
		_restore_unified_header()
		fold_last_context=""
		fold_open=false
		fold_forced=false
		_present_actions(applicable and not blocked_by_category)
		return
	var context:=_fold_context()
	if context!=fold_last_context:
		if context!="field":fold_open=true
		elif fold_last_context!="":fold_open=false
		fold_last_context=context
	fold_forced=_fold_busy(p)
	# Existing train/worker narrow rule still governs unrelated side actions;
	# an actual armed side command or retreat remains reachable.
	_present_actions((fold_open or fold_forced) and (not blocked_by_category or fold_forced))
	_set_toggle_text(_actions_open())
	economy_toggle.disabled=fold_forced or blocked_by_category
	economy_toggle.tooltip_text="已付款或指令未完" if fold_forced else ("軍事指令中" if blocked_by_category else "城務")

func mount(v,root:Control):
	view=v;hire_snapshot=-1
	compact_grid_mode=is_instance_valid(view.compact_action_grid)
	panel=PanelContainer.new();panel.name="GrandEconomyPanel";root.add_child(panel)
	panel.set_anchors_preset(Control.PRESET_TOP_RIGHT);panel.offset_left=-226.;panel.offset_right=-16.;panel.offset_top=252.;panel.offset_bottom=442.
	var condensed:bool=view.r109_command_folio()
	if condensed:
		panel.offset_left=-316.;panel.offset_top=215.;panel.offset_bottom=309.;panel.grow_horizontal=Control.GROW_DIRECTION_BEGIN
	var skin:StyleBox=v.hud_tile("side") if v.premium_realm_hud() else v.panel_skin(Color("#182421ef"),Color("#a59264"))
	skin.content_margin_top=3.;skin.content_margin_bottom=3.
	if condensed:skin.content_margin_left=4.;skin.content_margin_right=4.;skin.content_margin_top=2.;skin.content_margin_bottom=2.
	panel.add_theme_stylebox_override("panel",skin)
	var column:=VBoxContainer.new();column.add_theme_constant_override("separation",3);panel.add_child(column)
	caption=Label.new();caption.name="GrandPopulation";v.locale.label(caption);caption.add_theme_font_size_override("font_size",18);caption.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER;column.add_child(caption)
	if v.premium_realm_hud():caption.add_theme_color_override("font_color",Color("#efdbb0") if v.r99_ironwork_hud() else Color("#e0c98e"))
	var action_parent:Control=column
	if condensed:
		var actions_row:=HBoxContainer.new();actions_row.add_theme_constant_override("separation",4);column.add_child(actions_row);action_parent=actions_row
	for i:int in 2:
		var b:Button=v.order_button("","grand_noop")
		for link in b.pressed.get_connections():b.pressed.disconnect(link.callable)
		b.name="GrandAction%d"%i;b.custom_minimum_size=Vector2(144 if condensed else 188,76);b.add_theme_font_size_override("font_size",20)
		b.pressed.connect(_invoke.bind(i))
		if compact_grid_mode:
			view.compact_action_grid.add_child(b)
			view.compact_grid_tile(b,true)
		else:action_parent.add_child(b)
		buttons.append(b)
	economy_toggle=Button.new();economy_toggle.name="GrandContextToggle"
	v.locale.button(economy_toggle)
	economy_toggle.custom_minimum_size=Vector2(220,76)
	economy_toggle.add_theme_font_size_override("font_size",19 if condensed else 21)
	economy_toggle.add_theme_stylebox_override("normal",skin.duplicate())
	economy_toggle.add_theme_stylebox_override("pressed",v.hud_panel_skin(Color("#485b55"),Color("#e6ca87"),"pressed"))
	economy_toggle.add_theme_stylebox_override("disabled",v.hud_panel_skin(Color("#342c25"),Color("#8b704b"),"disabled"))
	root.add_child(economy_toggle)
	economy_toggle.hide()
	economy_toggle.pressed.connect(_toggle_fold)
	refresh()
func _invoke(i:int):
	if i<0 or i>=actions.size() or not _actions_open() or not buttons[i].is_visible_in_tree() or buttons[i].disabled:return
	view.command(actions[i])
func _set_slot(i:int,action:String,label:String,enabled:bool=true,icon:String=""):
	actions[i]=action;var b:Button=buttons[i];b.text=label;b.disabled=not enabled
	b.visible=not action.is_empty() and (not compact_grid_mode or compact_grid_visible)
	var k:String="villager" if action=="grand_hire" else icon
	if icon=="armour" and not view.set_portrait_tile(b,k,true):
		view.set_portrait_tile(b,"",true)
		b.icon=load("res://ui/armour.png");b.expand_icon=true;b.add_theme_constant_override("icon_max_width",32)
	elif icon=="siege_crew" and not view.set_portrait_tile(b,k,true):
		view.set_portrait_tile(b,"",true)
		b.icon=load("res://ui/siege_crew.svg");b.expand_icon=true;b.add_theme_constant_override("icon_max_width",32)
	elif not view.set_portrait_tile(b,k,true):
		b.icon=view.command_portrait(icon) if not icon.is_empty() else null
	if compact_grid_mode:view.compact_grid_tile(b,true)
	b.tooltip_text=label
func _afford(cost:Array)->bool:
	return range(3).all(func(k):return view.sim.bank(view.seat)[k]>=cost[k])
func worker_selected()->bool:
	return view.picked_units().any(func(id):var a:Dictionary=view.sim._actor(view.seat,id,true);return not a.is_empty() and view.visible_now(a.pos))
func farm_selected()->bool:
	var g=view.sim;var id:int=view.selected_facility
	if not g.guild_enabled() or id<0 or id>=g.sites.size():return false
	var s:Dictionary=g.sites[id]
	return s.owner==view.seat and s.kind=="farm" and s.done and s.hp>0.0 and view.visible_now(s.pos) and g._visible(view.seat,s.pos)
# Exact local human 4P/default 6P technology navigation. The ordinary
# guild payment still takes place on an explicitly selected completed farm.
func native_age3_navigation_scope()->bool:
	if OS.has_feature("web") or view==null or not view.has_method("_r334_exact_native_product_count"):return false
	var g=view.sim
	if g==null or int(view.call("_r334_exact_native_product_count")) not in [4,6] or g.get("open_identity") not in ["v17_civic_crossroads_timber_model_4p_v1","v102_parallel_fronts_equal_neutral_model_v1"]:return false
	return g.guild_enabled() and not view.title_active and not view.staff_overview and not view.match_paused and not view.orientation_suspended and not view.transition_pending and view.debrief==null and not view.match_menu_open() and not view.expanded_map_open() and view.is_processing_unhandled_input() and not view.get_viewport().gui_disable_input and g._can_order(view.seat)

func native_age3_farm_target()->int:
	if not native_age3_navigation_scope():return -1
	var g=view.sim
	var p:Dictionary=g.players[view.seat]
	if p.age!=2:return -1
	var state:Dictionary=g.guild_own_state(view.seat)
	var best:=-1
	var distance:=2147483647
	for id:int in g.sites.size():
		var site:Dictionary=g.sites[id]
		if site.owner!=view.seat or site.kind!="farm" or not site.done or site.hp<=0. or not view.visible_now(site.pos) or not g._visible(view.seat,site.pos):continue
		if state.guild_left>0:
			if id==state.guild_site:return id
			continue
		var dist:int=g.map.distance(site.pos-p.keep)
		if dist<distance:best=id;distance=dist
	return best

func native_age3_progress_label(state:Dictionary)->String:
	if state.age==3:return "時代III完成\n耕作6秒"
	if state.guild_left>0:return "時代III\n研發%d秒"%ceili(state.guild_left*Model.DT)
	if state.crop_delivered<Model.GUILD_FOOD_REQUIRED:return "時代III\n農田交貨%d/%d"%[state.crop_delivered,Model.GUILD_FOOD_REQUIRED]
	return "時代III\n%d鐵｜%d秒"%[Model.GUILD_COST[2],roundi(Model.GUILD_TICKS*Model.DT)]

func military_selected(kind:String)->bool:
	var g=view.sim;var id:int=view.selected_facility
	if not CASTLE_MILITARY_QUALIFIED or not g.armory_enabled() or id<0 or id>=g.sites.size():return false
	var site:Dictionary=g.sites[id]
	return site.kind==kind and site.owner==view.seat and site.done and site.get("hp",1.0)>0.0 and view.visible_now(site.pos) and g._visible(view.seat,site.pos)

func market_selected()->bool:
	var g=view.sim;var id:int=view.selected_facility
	if not g.market_enabled() or id<0 or id>=g.sites.size():return false
	var site:Dictionary=g.sites[id]
	return site.kind=="market" and site.owner==view.seat and site.done and site.hp>0.0 and view.visible_now(site.pos) and g._visible(view.seat,site.pos)

func refresh_charter():
	var g=view.sim
	var st:Dictionary=g.charter_own_state(view.seat)
	if st.choice!="":
		_set_slot(0,"grand_charter_done","經濟章程
每趟10糧" if st.choice=="economy" else "軍事章程
訓練快20%",false,"charter")
		_set_slot(1,"grand_charter_done","已完成
不可重選",false)
	elif st.pending!="":
		_set_slot(0,"grand_charter_wait","研發 %d秒"%ceili(st.left*Model.DT),false,"charter")
		_set_slot(1,"grand_charter_wait","已付款
不能交易",false)
	else:
		var ready:bool=g.charter_available(view.seat,view.selected_facility) and _afford(Model.CHARTER_COST)
		_set_slot(0,"grand_charter_economy","經濟章程
每趟10糧",ready,"farm")
		_set_slot(1,"grand_charter_military","軍事章程
訓練快20%",ready,"armour")
		buttons[0].tooltip_text="50糧30木20鐵；20秒研究。農田每趟10糧。"
		buttons[1].tooltip_text="50糧30木20鐵；20秒研究。新造兵時間減少20%。"
func refresh_market():
	var g=view.sim
	var site:Dictionary=g.sites[view.selected_facility]
	if g.charter_enabled() and (charter_mode or g.charter_own_state(view.seat).pending!=""):
		charter_mode=true
		refresh_charter();return
	if not site.market_order.is_empty():
		var order:Dictionary=site.market_order
		var sec:=ceili((order.ready-g.ticks)*Model.DT)
		_set_slot(0,"grand_market_wait","已付%d%s\n交易%d秒"%[order.paid,RESOURCE_NAMES[order.from],sec],false)
		_set_slot(1,"grand_market_wait","將收%d%s\n已付款"%[order.amount,RESOURCE_NAMES[order.to]],false)
		buttons[0].icon=view.command_resource_symbol(order.from);buttons[1].icon=view.command_resource_symbol(order.to)
		return
	var i:=0
	for target:int in [0,1,2]:
		if target==market_source:continue
		var quote:Dictionary=g.market_quote(market_source,target)
		var fee:=[0,0,0];fee[market_source]=quote.paid
		_set_slot(i,"grand_market_trade%d"%target,"%d%s換%d%s\n8秒"%[quote.paid,RESOURCE_NAMES[market_source],quote.amount,RESOURCE_NAMES[target]],_afford(fee))
		buttons[i].icon=view.command_resource_symbol(target);buttons[i].expand_icon=true;buttons[i].add_theme_constant_override("icon_max_width",24)
		buttons[i].tooltip_text="即時支付%d%s；8秒後收到%d%s。已付款不可取消，市集被摧毀不退款。"%[quote.paid,RESOURCE_NAMES[market_source],quote.amount,RESOURCE_NAMES[target]]
		i+=1

func refresh():
	if not is_instance_valid(panel):return
	var g=view.sim;var seat:int=view.seat
	var applicable:bool=g.grand_economy() and not view.staff_overview and g.winner<0
	if not applicable:
		_apply_fold(false)
		return
	if g.charter_enabled():
		var ch:Dictionary=g.charter_own_state(seat)
		if charter_pending_snapshot!="" and ch.pending=="" and view.status=="已付款，章程研發中。":
			view.status="章程研發完成。" if ch.choice==charter_pending_snapshot else "章程取消，已付資源不退款。"
		charter_pending_snapshot=ch.pending
	var p:Dictionary=g.players[seat]
	var troops:int=p.troop_ids.filter(func(id):return g.people[id].hp>0.0).size()
	var age:int=p.get("age",1)
	caption.text="村%d/%d 兵%d/%d  %s"%[g.worker_population(seat),g.worker_cap(seat),troops,g.troop_cap(seat),["I","II","III"][age-1]]
	if hire_snapshot>=0 and p.worker_ready<=0:
		if view.status=="主城招募中。":view.status="主城招募完成。" if p.worker_ids.size()>hire_snapshot else "主城招募取消。"
		hire_snapshot=-1
	if g.guild_enabled():
		var current:Dictionary=g.guild_own_state(seat)
		if age_pending and current.age_left==0 and view.status=="時代II研發中。":view.status="時代II完成。" if current.age>=2 else "時代研發取消。"
		if guild_pending and current.guild_left==0 and view.status=="行會研發中。":view.status="行會完成。" if current.age==3 else "行會研發取消。"
		age_pending=current.age_left>0;guild_pending=current.guild_left>0
	if build_site>=0:
		var actual:Dictionary=g.sites[build_site]
		if view.visible_now(actual.pos) and g._visible(seat,actual.pos) and (actual.done or actual.get("hp",1.0)<=0.0):
			var name:String=view.facility_name(actual.kind)
			if view.status in ["已付款，村民出發建造%s。"%name,"已付款，村民交貨後建造%s。"%name]:
				view.status=("%s建造完成。"%name if not g.realm_forestry_enabled() or actual.kind!="woodlot" else "林場建造完成，可採集木材。") if actual.get("hp",1.0)>0.0 else "已失去%s。"%name
			build_site=-1
	if forestry_active() and replant_pending_site>=0:
		var site:Dictionary=g.sites[replant_pending_site]
		if view.visible_now(site.pos) and g._visible(seat,site.pos):
			if site.hp<=0.0 or (site.done and g.stock[site.timber].generation>replant_generation):
				if view.status=="已付款，村民補種林場。":view.status=("林場補種完成，可採集木材。" if g.realm_forestry_enabled() else "林場補種完成。") if site.hp>0.0 else "已失去林場。"
				replant_pending_site=-1;replant_generation=-1
	if g.realm_forestry_enabled() and woodlot_gather_site>=0 and woodlot_gather_site<g.sites.size():
		var lot:Dictionary=g.sites[woodlot_gather_site]
		if lot.owner==seat and view.visible_now(lot.pos) and g._visible(seat,lot.pos):
			if view.status=="村民已出發採集林場木材。" or view.status=="村民正在採集林場木材。":
				if lot.hp<=0.0:view.status="已失去林場。";woodlot_gather_site=-1
				elif lot.has("timber") and g.stock[lot.timber].left==0:
					var carried:bool=p.worker_ids.any(func(w):return g.people[w].hp>0 and g.people[w].cargo>0 and g.people[w].get("woodlot_origin",-1)==lot.timber)
					view.status="林場已採完，木材交貨中。" if carried else "林場已採完，選空手村民補種。"
			elif view.status=="林場已採完，木材交貨中。" and lot.has("timber"):
				if not p.worker_ids.any(func(w):return g.people[w].hp>0 and g.people[w].cargo>0 and g.people[w].get("woodlot_origin",-1)==lot.timber):
					view.status="林場已採完，選空手村民補種。";woodlot_gather_site=-1
	if market_paid_site>=0 and market_paid_site<g.sites.size():
		var paid:Dictionary=g.sites[market_paid_site]
		if paid.owner==seat and view.visible_now(paid.pos) and g._visible(seat,paid.pos) and paid.market_order.is_empty():
			if view.status=="市集交易中。":view.status=("交易完成，收到%d%s。"%[market_amount,RESOURCE_NAMES[market_target]]) if paid.hp>0.0 else "市集已摧毀，已付資源不退款。"
			market_paid_site=-1
	var retreat_worker:int=view.construction_retreat_worker()
	if retreat_worker>=0:
		_set_slot(0,"construction_retreat","取消暫停" if view.construction_retreat_actor==retreat_worker else "暫停工程",true)
		_set_slot(1,"","",false)
		_apply_fold(applicable,p)
		return
	if view.construction_retreat_actor>=0:view.construction_retreat_actor=-1
	if market_selected():
		refresh_market()
	elif military_selected("barracks"):
		var st:Dictionary=g.sites[view.selected_facility]
		var ready:bool=age>=2 and _afford(Model.ARMOUR_SPEC.cost) and st.queue.size()<4 and troops<g.troop_cap(seat)
		_set_slot(0,"grand_armour","重甲兵 55糧\n18木32鐵" if age>=2 else "重甲兵\n需時代II",ready,"armour")
		var capacity:Dictionary=view.native_selected_train_capacity() if view.has_method("native_selected_train_capacity") else {}
		if not capacity.get("reason","").is_empty():
			buttons[0].text=view.unit_name("armour")+"\n"+capacity.reason
			buttons[0].disabled=true
			buttons[0].tooltip_text+="｜"+capacity.reason+"｜現役%d、已付排隊%d、兵額%d/%d"%[capacity.alive,capacity.queued,capacity.reserved,capacity.cap]
		_set_slot(1,"grand_keep","回主城",true)
	elif military_selected("siege_workshop"):
		var st:Dictionary=g.sites[view.selected_facility]
		var ready:bool=age==3 and _afford(Model.SIEGE_CREW_SPEC.cost) and st.queue.size()<4 and troops<g.troop_cap(seat)
		_set_slot(0,"grand_siege_crew","攻城隊 45糧\n65木30鐵",ready,"siege_crew")
		var capacity:Dictionary=view.native_selected_train_capacity() if view.has_method("native_selected_train_capacity") else {}
		if not capacity.get("reason","").is_empty():
			buttons[0].text=view.unit_name("siege_crew")+"\n"+capacity.reason
			buttons[0].disabled=true
			buttons[0].tooltip_text+="｜"+capacity.reason+"｜現役%d、已付排隊%d、兵額%d/%d"%[capacity.alive,capacity.queued,capacity.reserved,capacity.cap]
		_set_slot(1,"grand_keep","回主城",true)
	elif woodlot_selected():
		var st:Dictionary=g.woodlot_own_state(seat)
		if not st.done:
			_set_slot(0,"grand_replant","補種工程\n%d秒"%ceili(st.plant_left) if g.sites[st.site].get("replanting",false) else "林場建造\n%d秒"%ceili(st.plant_left),false,"woodlot")
		elif st.remaining>0:
			if g.realm_forestry_enabled():
				var id:int=g.sites[st.site].timber
				var workers:int=p.worker_ids.filter(func(w):return g.people[w].hp>0 and g.people[w].mode=="gather" and g.people[w].job==id).size()
				_set_slot(0,"grand_replant","木材 %d/32\n村民 %d/1"%[st.remaining,workers],false,"woodlot")
				buttons[0].tooltip_text="每%d秒採8木；選村民再點林場。"%int(g.woodlot_load(seat))
			else:_set_slot(0,"grand_replant","林場 %d/32木\n每%d秒採8木"%[st.remaining,int(g.woodlot_load(seat))],false,"woodlot")
		else:
			_set_slot(0,"grand_replant","補種\n20糧4鐵" if replant_worker_valid() else "補種\n先選空手村民",replant_worker_valid() and st.replant_available and _afford(Model.WOODLOT_REPLANT_COST),"woodlot")
		_set_slot(1,"grand_keep","回主城",true)
	elif farm_selected():
		var s:Dictionary=g.guild_own_state(seat)
		var complete:bool=s.age==3;var pending:bool=s.guild_left>0
		var text:String="行會完成\n耕作6秒" if complete else ("行會 %d秒"%ceili(s.guild_left*Model.DT) if pending else ("行會 40鐵\n24秒" if s.crop_delivered>=Model.GUILD_FOOD_REQUIRED else "農田交貨\n%d/24糧"%s.crop_delivered))
		if native_age3_navigation_scope():text=native_age3_progress_label(s)
		_set_slot(0,"grand_guild",text,g.guild_available(seat,view.selected_facility) and _afford(Model.GUILD_COST),"farm")
		if native_age3_navigation_scope():buttons[0].tooltip_text="時代III：完成農田、實際交貨%d糧、%d鐵、%d秒。已付款研究須保持原農田存活。"%[Model.GUILD_FOOD_REQUIRED,Model.GUILD_COST[2],roundi(Model.GUILD_TICKS*Model.DT)]
		_set_slot(1,"grand_keep","回主城",true)
	elif compact_grid_mode and not view.r348_military_command_context().is_empty():
		# Keep existing committed hire/age progress, but no unrelated new
		# payment actions in the selected combat-unit command context.
		if p.worker_ready>0:_set_slot(0,"grand_hire","招募 %d秒"%ceili((p.worker_ready-g.ticks)*Model.DT),false)
		else:_set_slot(0,"","",false)
		var progress:Dictionary=g.guild_own_state(seat)
		if int(progress.get("age_left",0))>0:_set_slot(1,"grand_age","時代II %d秒"%ceili(progress.age_left*Model.DT),false)
		else:_set_slot(1,"","",false)
	elif worker_selected() or view.pending in ["housing","farm","woodlot","market"]:
		_set_slot(0,"grand_house","取消民居" if view.pending=="housing" else "民居 45木\n+3村 +6兵",view.pending=="housing" or (g.housing_count(seat)<Model.GRAND_MAX_HOUSES and _afford(Model.GRAND_HOUSE.cost)),"house")
		if view.pending.is_empty() and view.has_method("native_housing_funds_shortfall") and g.housing_count(seat)<Model.GRAND_MAX_HOUSES:
			var shortfall:int=int(view.call("native_housing_funds_shortfall"))
			if shortfall>0:
				# Same model cost and disabled state. The tile returns to the
				# original enabled paid command on a genuine wood delivery.
				buttons[0].text="民居 %d木\n欠%d木"%[g._building_spec("housing").cost[1],shortfall]
				buttons[0].tooltip_text="資源不足，欠%d木；並非地點不可建。民居增加3村民及6兵額。"%shortfall
		if g.guild_enabled():_set_slot(1,"grand_farm","取消農田" if view.pending=="farm" else (("農田 100木\n可耕作2人" if g.estate_enabled() else "農田 50木") if age>=2 else "農田\n先升時代II"),view.pending=="farm" or (age>=2 and g.farm_count(seat)<Model.MAX_FARMS and _afford(g._building_spec("farm").cost)),"farm")
		else:_set_slot(1,"grand_keep","回主城",true)
	else:
		_set_slot(0,"grand_hire","招募 %d秒"%ceili((p.worker_ready-g.ticks)*Model.DT) if p.worker_ready>0 else "村民 35糧15木",p.worker_ready<=0 and g.worker_population(seat)<g.worker_cap(seat) and _afford(Model.WORKER_COST))
		if g.guild_enabled():
			var s:Dictionary=g.guild_own_state(seat)
			var label:String="時代II %d秒"%ceili(s.age_left*Model.DT) if s.age_left>0 else ("先完成兵營" if age==1 and not g.age2_available(seat) else ("時代II\n80糧60木30鐵" if age==1 else "時代%s\n選農田研發"%["I","II","III"][age-1]))
			if native_age3_navigation_scope() and age==2:
				var target:=native_age3_farm_target()
				var progress:=native_age3_progress_label(s)
				if target<0 and s.guild_left==0:progress="時代III\n先建可見農田"
				elif target>=0:progress=progress.replace("時代III\n","時代III → 農田\n")
				# Navigation only, even if the research is still locked.
				_set_slot(1,"grand_age3_farm",progress,target>=0,"farm")
				buttons[1].tooltip_text="前往農田；交貨%d糧後從農田研發時代III（%d鐵／%d秒）。此按鈕不付款。"%[Model.GUILD_FOOD_REQUIRED,Model.GUILD_COST[2],roundi(Model.GUILD_TICKS*Model.DT)]
			elif native_age3_navigation_scope() and age==3:
				_set_slot(1,"grand_age", "時代III完成",false,"farm")
			else:_set_slot(1,"grand_age",label,g.age2_available(seat) and _afford(Model.AGE2_COST))
		else:_set_slot(1,"grand_keep","回主城",true)
	# Military construction has its own visible command deck. With a worker
	# selected, the side economy actions are unrelated to that category;
	# hiding them preserves the whole 44px targets on narrow phones.
	var blocked:bool=g.realm_forestry_enabled() and view.deck_category=="train" and worker_selected()
	_apply_fold(applicable,p,blocked)
func issue(action:String)->bool:
	var g=view.sim;var seat:int=view.seat
	if not g.grand_economy() or not g._can_order(seat) or view.staff_overview:return false
	if action=="grand_charter_tab":
		if not g.charter_enabled() or not market_selected():return false
		if g.charter_own_state(seat).pending!="":return false
		charter_mode=not charter_mode
		if charter_mode:view.status="章程：50糧30木20鐵，20秒；只選一項。"
		else:view.status="揀交換資源，未付款。"
		return true
	if action in ["grand_charter_economy","grand_charter_military"]:
		if not g.charter_enabled() or not charter_mode or not market_selected():return false
		if g.begin_charter(seat,view.selected_facility,"economy" if action=="grand_charter_economy" else "military"):
			view.status="已付款，章程研發中。";return true
		return false
	if action=="grand_market_build":
		if not g.market_enabled():return false
		if view.pending=="market":view.pending="";view.status="已取消建造。";return true
		if not worker_selected() or g.players[seat].age<2 or g.market_count(seat)>=1 or not _afford(Model.MARKET_SPEC.cost):return false
		view.selected_facility=-1;view.pending="market";view.status="點可見空地，未付款。";return true
	if action.begins_with("grand_market_source"):
		if not market_selected() or not view.pending.is_empty() or not g.sites[view.selected_facility].market_order.is_empty():return false
		var kind:=action.trim_prefix("grand_market_source").to_int()
		if kind not in [0,1,2] or action!="grand_market_source%d"%kind:return false
		market_source=kind;view.status="揀交換資源，未付款。";return true
	if action.begins_with("grand_market_trade"):
		if not market_selected() or not view.pending.is_empty():return false
		var target:=action.trim_prefix("grand_market_trade").to_int()
		if target not in [0,1,2] or action!="grand_market_trade%d"%target:return false
		var id:int=view.selected_facility
		if g.market_trade(seat,id,market_source,target):
			market_paid_site=id;market_target=target;market_amount=g.sites[id].market_order.amount
			view.status="市集交易中。";return true
		return false
	if action=="grand_keep":
		view.selected=-1;view.selected_group.clear();view.selected_facility=-1;view.pending="";view.focus_home();view.status="已選主城。";return true
	if action in ["grand_armour","grand_siege_crew"]:
		var kind:String="armour" if action=="grand_armour" else "siege_crew"
		if not military_selected("barracks" if kind=="armour" else "siege_workshop"):return false
		if g.train(seat,view.selected_facility,kind):view.status="已排入訓練。";return true
		return false
	if action=="grand_workshop":
		if not g.siege_enabled():return false
		if view.pending=="siege_workshop":view.pending="";view.status="已取消建造。";return true
		if not worker_selected() or not g.siege_workshop_available(seat) or not _afford(Model.SIEGE_WORKSHOP_SPEC.cost):return false
		view.selected_facility=-1;view.pending="siege_workshop";view.status="點可見空地，未付款。";return true
	if action=="grand_hire":
		if worker_selected() or farm_selected() or woodlot_selected() or market_selected() or not view.pending.is_empty():return false
		if g.hire_worker(seat):hire_snapshot=g.players[seat].worker_ids.size();view.status="主城招募中。";return true
		return false
	if action=="grand_age3_farm":
		# Re-evaluate the model and selection on every actual press.
		if not native_age3_navigation_scope() or not _actions_open() or actions[1]!=action or buttons[1].disabled or not buttons[1].is_visible_in_tree() or not view.pending.is_empty() or not view.picked_units().is_empty() or view.selected_facility>=0 or view.selected_resource>=0:return false
		var target:=native_age3_farm_target()
		if target<0:return false
		view.focus=view.where(g.sites[target].pos);view.pan(Vector3.ZERO)
		return view.select_facility(target)
	if action=="grand_age":
		if worker_selected() or farm_selected() or woodlot_selected() or market_selected() or not view.pending.is_empty():return false
		if g.begin_age2(seat):age_pending=true;view.status="時代II研發中。";return true
		return false
	if action=="grand_guild":
		if farm_selected() and view.pending.is_empty() and g.begin_guild(seat,view.selected_facility):guild_pending=true;view.status="行會研發中。";return true
		return false
	if action=="grand_replant":
		if not forestry_active() or not woodlot_selected() or not replant_worker_valid() or not view.pending.is_empty():return false
		var site:int=view.selected_facility
		if g.replant_woodlot(seat,replant_worker,site):
			replant_pending_site=site;replant_generation=g.stock[g.sites[site].timber].generation;replant_worker=-1;replant_target=-1
			view.status="已付款，村民補種林場。";return true
		return false
	if action=="grand_woodlot":
		if not forestry_active():return false
		if view.pending=="woodlot":view.pending="";view.status="已取消建造。";return true
		if not worker_selected() or not g.woodlot_available(seat) or not _afford(Model.WOODLOT_SPEC.cost):return false
		view.selected_facility=-1;view.pending="woodlot";view.status="點可見空地，未付款。";return true
	if action in ["grand_house","grand_farm"]:
		var kind:String="housing" if action=="grand_house" else "farm"
		if view.pending==kind:view.pending="";view.status="已取消建造。";return true
		if not worker_selected():return false
		if kind=="farm" and (not g.guild_enabled() or g.players[seat].age<2):return false
		if kind=="housing" and (g.housing_count(seat)>=Model.GRAND_MAX_HOUSES or not _afford(Model.GRAND_HOUSE.cost)):return false
		if kind=="farm" and (g.farm_count(seat)>=Model.MAX_FARMS or not _afford(g._building_spec("farm").cost)):return false
		view.selected_facility=-1;view.pending=kind;view.status="點可見空地，未付款。";return true
	return false
