extends Panel
## Native duel command strip: stable current-visible role selection, paid town
## recruitment, and actual tactical map. No host command or save transport.
const DuelScope=preload("res://frontier_r47_duel_scope.gd")
const CssMetrics=preload("res://frontier_v10_regional_product_css_metrics.gd")
const NativeMatch=preload("res://frontier_team_match.gd")
const PROFILE="vc-r53-duel-native-ops/1"
const BUTTON_IDS=["DuelPickWorker","DuelHireWorker","DuelTacticalMap"]
const PHYSICAL_SIZE=Vector2(282.,54.)
const PHYSICAL_MARGIN=8.
const WIDTHS=[84.,98.,84.]
const GAP=4.
const QUIET_PANEL_NAMES=["TeamHeader","RealmNavigationDock","CommandDeck","FieldFeedbackTray","TacticalLedgerFrame","TacticalCommandRail","TacticalContextStrip"]
var view
var cards:Array[Button]=[]
var busy:=false
var refresh_due:=0.
var action_seq:=0
var last_action:Dictionary={}
var plan:Dictionary={}
var current_candidates:Array[int]=[]
var seen_sight_revision:=-1
var known_cells:=0
var bound_model_id:=0

func _scope()->bool:
	return is_instance_valid(view) and is_inside_tree() and DuelScope.active_view(view) and view.sim.get_instance_id()==bound_model_id

func _ordinary_input()->bool:
	return _scope() and not view.orientation_suspended and not view.match_paused and view.sim.winner<0 and view.debrief==null and not view.match_menu_open() and not view.expanded_map_open() and view.pending.is_empty() and not view.rally_mode and view.construction_retreat_actor<0 and view.sim._can_order(view.seat)

static func shell(fill:Color,edge:Color,stroke:int=1)->StyleBoxFlat:
	var s:=StyleBoxFlat.new()
	s.bg_color=fill;s.border_color=edge;s.set_border_width_all(stroke);s.set_corner_radius_all(4)
	s.content_margin_left=3.;s.content_margin_right=3.;s.content_margin_top=2.;s.content_margin_bottom=2.
	return s

func mount_for(owner_view,root:Control)->bool:
	if not DuelScope.active_view(owner_view) or not is_instance_valid(root) or not cards.is_empty():return false
	view=owner_view;bound_model_id=view.sim.get_instance_id()
	name="DuelNativeOrders";mouse_filter=Control.MOUSE_FILTER_IGNORE;clip_contents=true
	add_theme_stylebox_override("panel",shell(Color("#1d251e"),Color("#8f794f"),2))
	hide();root.add_child(self)
	set_anchors_and_offsets_preset(Control.PRESET_TOP_LEFT)
	for i in 3:
		var b:=Button.new()
		b.name=BUTTON_IDS[i];b.focus_mode=Control.FOCUS_NONE;b.mouse_filter=Control.MOUSE_FILTER_STOP
		b.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS;view.locale.button(b)
		if i<2:
			# Reuse existing same-project native villager portrait, never synthetic art.
			b.icon=view.command_portrait("villager");b.expand_icon=true
			b.add_theme_constant_override("h_separation",3)
		b.add_theme_color_override("font_color",Color("#f5e9cb"));b.add_theme_color_override("font_disabled_color",Color("#aeb3a5"))
		b.add_theme_stylebox_override("normal",shell(Color("#414737"),Color("#aa9568")))
		b.add_theme_stylebox_override("hover",shell(Color("#655b3b"),Color("#ddc17c"),2))
		b.add_theme_stylebox_override("pressed",shell(Color("#544528"),Color("#e9c57a"),2))
		b.add_theme_stylebox_override("disabled",shell(Color("#292f27"),Color("#5f6354")))
		add_child(b);cards.append(b);b.disabled=true
		b.pressed.connect(_request.bind(i,b))
	_refresh.call_deferred()
	return true

func _process(delta:float):
	# Bounded layout/readback updates; no model stepping or per-frame fog scan.
	refresh_due-=delta
	if refresh_due>0.:return
	refresh_due=.33
	_refresh()

func _metrics()->Dictionary:
	var vp:=get_viewport()
	var bounds:=vp.get_visible_rect()
	var sc:=vp.get_stretch_transform().get_scale().abs()
	if OS.has_feature("web"):
		# Reuse exact full-canvas CSS/backing-size check already in the game;
		# the ordinary product helper intentionally rejects this separate route.
		var window:=get_window()
		if not is_instance_valid(window):return {}
		var measured:Dictionary=CssMetrics.validate_sample(sc,bounds,window.size,JavaScriptBridge.eval(CssMetrics.DOM_SAMPLE,true))
		if not measured.get("ok",false):return {}
		sc=measured.scale
	if not bounds.has_area() or not sc.is_finite() or minf(sc.x,sc.y)<=.01:return {}
	var inset:=Vector2.ONE*PHYSICAL_MARGIN/sc
	var safe:=Rect2(bounds.position+inset,bounds.size-inset*2.)
	if not safe.has_area() or safe.size.x*sc.x<515. or safe.size.y*sc.y<275.:return {}
	return {"scale":sc,"safe":safe,"bounds":bounds}

func _blockers()->Array[Rect2]:
	var blocked:Array[Rect2]=[]
	var root:=get_parent() as Control
	if not is_instance_valid(root):return blocked
	for n:Node in root.find_children("*","Control",true,false):
		var c:=n as Control
		if c==self or is_ancestor_of(c) or not c.is_visible_in_tree():continue
		if not c is Button and not String(c.name) in QUIET_PANEL_NAMES and not is_same(c,view.map_panel):continue
		var r:=c.get_global_rect()
		if r.has_area():blocked.append(r)
	return blocked

static func _clear(r:Rect2,safe:Rect2,scale:Vector2,blocked:Array[Rect2])->bool:
	if not safe.encloses(r):return false
	var pad:=Vector2.ONE*3./scale
	var padded:=Rect2(r.position-pad,r.size+pad*2.)
	return not blocked.any(func(b):return padded.intersects(b))

static func _plan(safe:Rect2,scale:Vector2,blocked:Array[Rect2])->Rect2:
	# The actual existing HUD rectangles own priority. Try one centered row,
	# nearest free top-band lane; only fallback to the next shallow row.
	var dims:=PHYSICAL_SIZE/scale
	var available:=safe.size.x-dims.x
	if available<0.:return Rect2()
	var mid:=safe.position.x+available*.5
	var step:=12./scale.x
	var slots:Array[float]=[mid]
	for i in range(1,ceili(available/step)+1):
		var x0:=mid-float(i)*step;var x1:=mid+float(i)*step
		if x0>=safe.position.x:slots.append(x0)
		if x1<=safe.end.x-dims.x:slots.append(x1)
	slots.append(safe.position.x);slots.append(safe.end.x-dims.x)
	for row:int in [0,1]:
		var y:=safe.position.y+float(row)*(PHYSICAL_SIZE.y+6.)/scale.y
		for x:float in slots:
			var r:=Rect2(Vector2(x,y),dims)
			if _clear(r,safe,scale,blocked):return r
	return Rect2()

func _layout()->bool:
	plan={}
	var m:=_metrics()
	if m.is_empty():return false
	var root:=get_parent() as Control
	var blockers:=_blockers()
	var sc:Vector2=m.scale;var safe:Rect2=m.safe
	var r:=_plan(safe,sc,blockers)
	if not r.has_area() or not root.get_global_rect().encloses(r):return false
	position=r.position-root.get_global_rect().position;size=r.size
	var x:=GAP
	for i in 3:
		var b:=cards[i]
		var dims:Vector2=Vector2(float(WIDTHS[i]),PHYSICAL_SIZE.y-2.*GAP)/sc
		b.custom_minimum_size=dims;b.position=Vector2(x,GAP)/sc;b.size=dims
		# Actual logical font size corresponds to 13 CSS pixels in Web lane.
		b.add_theme_font_size_override("font_size",maxi(14,roundi(13./sc.y)))
		if i<2 and b.icon!=null:b.add_theme_constant_override("icon_max_width",maxi(17,roundi(17./sc.x)))
		x+=float(WIDTHS[i])+GAP
	plan={"scale":sc,"safe":safe,"rect":r}
	if not _actual_fit():plan={};return false
	return true

func _actual_fit()->bool:
	# Actual Control minima can exceed requested dimensions, even after a
	# live caption change. Refuse overflow; do not squeeze touch targets.
	if plan.is_empty():return false
	var sc:Vector2=plan.scale;var r:Rect2=plan.rect
	if not get_global_rect().is_equal_approx(r):return false
	for b:Button in cards:
		if not get_global_rect().encloses(b.get_global_rect()) or minf(b.size.x*sc.x,b.size.y*sc.y)<44.:return false
		var need:=b.get_combined_minimum_size()
		if need.x>b.size.x+.01 or need.y>b.size.y+.01:return false
	for i in cards.size():
		for j in range(i+1,cards.size()):
			if cards[i].get_global_rect().intersects(cards[j].get_global_rect()):return false
	return true

func _eligible_workers()->Array[int]:
	# Choose only current, on-screen, native-rendered owned workers; an
	# explicit ID shortcut avoids raw touch overlap, not relaxed world hit tests.
	var out:Array[int]=[]
	if not _ordinary_input() or not is_instance_valid(view.camera):return out
	var safe:Rect2=plan.get("safe",Rect2())
	if not safe.has_area():return out
	var blocked:=_blockers()
	if visible:blocked.append(get_global_rect())
	for id:int in view.sim.players[view.seat].worker_ids:
		var a:Dictionary=view.sim._actor(view.seat,id,true)
		if a.is_empty() or not view.visible_now(a.pos) or not view.sim._visible(view.seat,a.pos) or not view.units.has(id):continue
		var n:Node3D=view.units[id]
		if not is_instance_valid(n) or not n.is_visible_in_tree():continue
		var p:=n.global_position+Vector3.UP*.52
		if view.camera.is_position_behind(p):continue
		var screen:Vector2=view.camera.unproject_position(p)
		if not safe.has_point(screen) or blocked.any(func(r):return r.has_point(screen)):continue
		out.append(id)
	out.sort()
	return out

func _hire_eligible()->bool:
	if not _ordinary_input() or not view.sim.grand_economy():return false
	var g=view.sim;var seat:int=view.seat
	var p:Dictionary=g.players[seat]
	var bank:Array=g.bank(seat)
	return p.hp>0. and view.visible_now(p.keep) and g._visible(seat,p.keep) and p.worker_ready<=0 and g.worker_population(seat)<g.worker_cap(seat) and range(3).all(func(k):return bank[k]>=NativeMatch.WORKER_COST[k])

func _map_eligible()->bool:
	return _ordinary_input() and is_instance_valid(view.expanded_map) and is_instance_valid(view.map_panel)

func _refresh():
	# Map domain is exact square 197x197, with a one-cell off-map rim. Only
	# authorized explored bytes (128) are counted, revised by native sight.
	if _scope() and view.dirty_sight.revision!=seen_sight_revision:
		seen_sight_revision=view.dirty_sight.revision
		known_cells=view.sight_then.count(128)
	if not _ordinary_input():
		hide();plan={};current_candidates.clear()
		return
	var g=view.sim;var p:Dictionary=g.players[view.seat]
	var remain:=maxi(0,int(p.worker_ready)-int(g.ticks))
	# Use actual paid training time; never infer recruitment from bank change.
	var hire_text:="招募村民\n%d糧 %d木"%[NativeMatch.WORKER_COST[0],NativeMatch.WORKER_COST[1]]
	if remain>0:hire_text="招募中\n%d秒"%ceili(remain*NativeMatch.DT)
	cards[1].text=hire_text
	cards[2].text="地圖\n已探 %.1f%%"%(100.*float(known_cells)/float((2*g.map.radius-1)*(2*g.map.radius-1)))
	# Layout needs the current real text minima, before enabling any button.
	cards[0].text="揀村民 00\n待命 00"
	if not _layout():
		hide();current_candidates.clear();return
	show()
	current_candidates=_eligible_workers()
	var idle:=0
	for id:int in current_candidates:
		var a:Dictionary=g._actor(view.seat,id,true)
		if a.mode=="idle" and a.cargo==0:idle+=1
	cards[0].text="揀村民 %d\n待命 %d"%[current_candidates.size(),idle]
	# Recheck actual dimensions after the live caption, without a second
	# DOM measurement or layout search.
	if not _actual_fit():
		hide();plan={};current_candidates.clear();return
	cards[0].disabled=busy or current_candidates.is_empty()
	cards[1].disabled=busy or not _hire_eligible()
	cards[2].disabled=busy or not _map_eligible()

func _request(i:int,b:Button):
	if busy or not _ordinary_input() or not visible or not is_instance_valid(b) or b.disabled or not is_same(cards[i],b):return
	busy=true
	# Native press only. Never pass JS event or re-dispatch a world pointer.
	_commit.call_deferred(i,b,bound_model_id)

func _record(action:String,details:Dictionary):
	action_seq+=1
	last_action={"seq":action_seq,"action":action,"tick":view.sim.ticks,"owner":view.seat}
	last_action.merge(details,true)

func _commit(i:int,b:Button,model_id:int):
	if not busy:return
	busy=false
	# All context/eligibility is recomputed after the genuine release.
	if not _ordinary_input() or model_id!=bound_model_id or not visible or not is_instance_valid(b) or not is_same(cards[i],b) or not _layout():
		_refresh();return
	match i:
		0:
			var ids:=_eligible_workers()
			if not ids.is_empty():
				# Prefer idle initially, then cycle current IDs deterministically.
				var selected_before:Array=view.picked_units().duplicate()
				var prior:=ids.find(int(selected_before[0])) if selected_before.size()==1 else -1
				var chosen:int=ids[(prior+1)%ids.size()]
				if prior<0:
					for id:int in ids:
						var a:Dictionary=view.sim._actor(view.seat,id,true)
						if a.mode=="idle" and a.cargo==0:chosen=id;break
				var actor:Dictionary=view.sim._actor(view.seat,chosen,true)
				# Actual existing selection effects; no movement, resource order,
				# new fog, world click retarget or camera pan.
				view.depot_abandon_confirm=false;view.clear_resource_inspection()
				if view.placement_ui_active():view.placement_ui_feedback.clear()
				view.selected_facility=-1;view.selected=chosen;view.selected_group.clear()
				view.status="已選取村民 #%d"%chosen;view.compact_grid_after_selection()
				_record("select_worker",{"actor":chosen,"cell":[actor.pos.x,actor.pos.y],"mode":actor.mode,"current_visible":true,"before_selection":selected_before,"after_selection":view.picked_units().duplicate()})
				view.refresh(0.)
		1:
			if _hire_eligible():
				var g=view.sim;var owner:int=view.seat;var p:Dictionary=g.players[owner]
				var before:Array=g.bank(owner);var selection:Array=view.picked_units().duplicate()
				# Genuine town-center recruitment action, same Model API/cost
				# as GrandControls.issue("grand_hire"); shortcut may keep the
				# selected unit rather than requiring a second input to clear it.
				if g.hire_worker(owner):
					view.grand_controls.hire_snapshot=p.worker_ids.size()
					view.status="主城招募中。"
					_record("hire_worker",{"bank_before":before,"bank_after":g.bank(owner),"worker_ready":int(p.worker_ready),"expected_cost":NativeMatch.WORKER_COST.duplicate(),"selection_before":selection,"selection_after":view.picked_units().duplicate(),"population":g.worker_population(owner)})
		2:
			if _map_eligible():
				view.open_expanded_map()
				if view.expanded_map_open():_record("open_map",{"opened":true,"known_cells":known_cells})
	_refresh()

func readback()->Dictionary:
	if not _scope():return {"schema":PROFILE,"active":false}
	var g=view.sim;var buttons:Array=[]
	var vp:Rect2=get_viewport().get_visible_rect()
	if visible and not plan.is_empty():
		for b:Button in cards:
			if not b.is_visible_in_tree():continue
			var rect:=b.get_global_rect();var clip:=rect.intersection(vp)
			buttons.append({"name":String(b.name),"enabled":not b.disabled,"rect":[rect.position.x,rect.position.y,rect.size.x,rect.size.y],"clip":[clip.position.x,clip.position.y,clip.size.x,clip.size.y]})
	var actual_workers:Array=[]
	for id:int in view.picked_units():
		var a:Dictionary=g._actor(view.seat,id,true)
		if not a.is_empty() and view.visible_now(a.pos) and g._visible(view.seat,a.pos):
			actual_workers.append({"id":id,"cell":[a.pos.x,a.pos.y],"mode":a.mode})
	return {"schema":PROFILE,"active":true,"native_only":true,"visible":visible and not plan.is_empty(),"tick":g.ticks,"owner":view.seat,"buttons":buttons,"selected":view.picked_units().duplicate(),"actual_selected_workers":actual_workers,"facility":view.selected_facility,"bank":g.bank(view.seat),"worker_population":g.worker_population(view.seat),"worker_cap":g.worker_cap(view.seat),"worker_ready":int(g.players[view.seat].worker_ready),"map_open":view.expanded_map_open(),"known_cells":known_cells,"domain_cells":int((2*g.map.radius-1)*(2*g.map.radius-1)),"candidate_count":current_candidates.size(),"last_action":last_action.duplicate(true),"action_seq":action_seq}
