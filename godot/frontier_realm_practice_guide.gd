extends RefCounted
## Optional private progress display; never submits a command or mutates a match.
const Model=preload("res://frontier_team_match.gd")
var view
var root:Control
var toggle:Button
var message:Label
var backing:Panel
var expanded:=true
var selected_worker:=false
var direct_move:=false
var direct_gather:=false
var own_drop:=false
var tracked_gather:Dictionary={}
var actual_trade:=false
var step:=1

func mount(v,host:Control):
	view=v
	root=Control.new();root.name="PracticeGuide";host.add_child(root)
	root.set_anchors_preset(Control.PRESET_TOP_LEFT)
	root.position=Vector2(16,100);root.size=Vector2(488,76)
	root.mouse_filter=Control.MOUSE_FILTER_IGNORE
	toggle=Button.new();toggle.name="PracticeGuideToggle";view.locale.button(toggle)
	toggle.text="練習 -"
	toggle.custom_minimum_size=Vector2(84,76);toggle.position=Vector2.ZERO;toggle.size=Vector2(84,76)
	toggle.add_theme_font_size_override("font_size",23)
	toggle.add_theme_stylebox_override("normal",view.hud_panel_skin(Color("#293629"),Color("#ac9760"),"normal"))
	root.add_child(toggle)
	toggle.pressed.connect(toggle_display)
	backing=Panel.new();backing.position=Vector2(90,0);backing.size=Vector2(398,76)
	backing.mouse_filter=Control.MOUSE_FILTER_IGNORE
	backing.add_theme_stylebox_override("panel",view.hud_panel_skin(Color("#172322df"),Color("#776b46"),"side"))
	root.add_child(backing)
	message=Label.new();message.name="PracticeGuideObjective";view.locale.label(message)
	message.add_theme_font_size_override("font_size",22)
	message.add_theme_color_override("font_color",Color("#f5e8ce") if view.r99_ironwork_hud() else Color("#f0d6a1"))
	message.position=Vector2(9,0);message.size=Vector2(380,76)
	message.vertical_alignment=VERTICAL_ALIGNMENT_CENTER
	message.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	message.mouse_filter=Control.MOUSE_FILTER_IGNORE
	backing.add_child(message)
	view.sim.resource_deposited.connect(note_deposit)
	view.sim.market_delivered.connect(note_trade)
	refresh()

func dispose():
	if view!=null:
		if view.sim.resource_deposited.is_connected(note_deposit):view.sim.resource_deposited.disconnect(note_deposit)
		if view.sim.market_delivered.is_connected(note_trade):view.sim.market_delivered.disconnect(note_trade)
	view=null

func toggle_display():
	expanded=not expanded
	toggle.text="練習 -" if expanded else "練習 +"
	backing.visible=expanded

func own_worker(id:int)->bool:
	if view==null:return false
	var a:Dictionary=view.sim._actor(view.seat,id,true)
	return not a.is_empty() and view.visible_now(a.pos)

func note_move(id:int):
	if own_worker(id):
		selected_worker=true;direct_move=true
		tracked_gather.erase(id)

func note_gather(id:int,node:int):
	if not own_worker(id) or node<0 or node>=view.sim.stock.size():return
	var stock:Dictionary=view.sim.stock[node]
	if stock.owner!=view.seat or not view.visible_now(stock.pos):return
	selected_worker=true;direct_gather=true
	tracked_gather[id]=int(stock.kind)

func note_deposit(owner:int,id:int,kind:int,amount:int,_crop:int):
	if view==null or owner!=view.seat or amount<=0:return
	if tracked_gather.get(id,-1)==kind:own_drop=true

func note_trade(owner:int,_site:int,_from:int,_to:int,amount:int):
	if view!=null and owner==view.seat and amount>0:actual_trade=true

func live_site(kind:String,done:bool)->bool:
	return view.sim.sites.any(func(s):
		return s.owner==view.seat and s.kind==kind and s.get("hp",1.0)>0.0 and s.done==done and view.visible_now(s.pos))

func content()->String:
	var g=view.sim
	var own:int=view.seat
	if not own_drop:
		if not selected_worker:step=1;return "1/7  點一下村民"
		step=2
		if not direct_gather:
			if not view.picked_units().any(func(id):return own_worker(id)):return "2/7  點一下村民"
			return "2/7  點資源採集" if direct_move else "2/7  點空地或資源"
		var active:bool=tracked_gather.keys().any(func(id):
			var actor:Dictionary=g.people.get(id,{})
			return not actor.is_empty() and actor.seat==own and actor.hp>0.0 and (actor.mode=="gather" or actor.cargo>0))
		if active:return "2/7  採集交貨中"
		return "2/7  點資源採集" if view.picked_units().any(func(id):return own_worker(id)) else "2/7  點一下村民"
	var state:Dictionary=g.guild_own_state(own)
	if state.age<2 and state.age_left==0 and not live_site("barracks",true):
		step=3;return "3/7  兵營建造中" if live_site("barracks",false) else "3/7  選村民建造兵營"
	if state.age<2:
		step=4;return "4/7  時代II研發中" if state.age_left>0 else "4/7  點主城升時代II"
	if state.age<3 and state.guild_left==0 and not live_site("farm",true):
		step=5;return "5/7  農田建造中" if live_site("farm",false) else "5/7  選村民建造農田"
	if state.crop_delivered<Model.GUILD_FOOD_REQUIRED:
		step=6;return "6/7  農田交糧 %d/%d"%[state.crop_delivered,Model.GUILD_FOOD_REQUIRED]
	if state.age<3:
		step=7;return "7/7  時代III研發中" if state.guild_left>0 else "7/7  選農田升時代III"
	step=8
	if actual_trade:return "7/7  完成 · 市集交易完成"
	if live_site("market",true):return "7/7  完成 · 選市集交易"
	return "7/7  完成 · 可建市集"

func refresh():
	if view==null or not is_instance_valid(root):return
	root.visible=not view.staff_overview and view.sim.winner<0 and view.sim._live(view.seat)
	if not root.visible:return
	for id:int in view.picked_units():
		if own_worker(id):selected_worker=true;break
	var next:=content()
	if message.text!=next:
		message.text=next
		var font:Font=message.get_theme_font("font")
		var measured:=font.get_string_size(next,HORIZONTAL_ALIGNMENT_LEFT,-1,message.get_theme_font_size("font_size")).x
		backing.size.x=clampf(ceilf(measured)+22.,180.,398.)
		message.size.x=backing.size.x-18.
	backing.visible=expanded
