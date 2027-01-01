extends PanelContainer
## Fresh native 4P / R102 6P opening path. Read-only actual model receipts.
## No order issuance, save/checkpoint state, counters, hidden information,
## automatic progress from untouched harvest, or blocking modal.
const HUD=preload("res://frontier_realm_hud_premium.gd")
var view
var model
var hud
var row:HBoxContainer
var icon:TextureRect
var title:Label
var hint:Label
var dismiss:Button
var dismissed:=false
var finished:=false
var gathered:=false
var gather_orders:Dictionary={}
var initial_sites:=0
var initial_troops:Array=[]
var hall:=-1
var queued_kinds:Dictionary={}
var born:=-1
var move_actor:=-1
var move_target:=Vector2i.ZERO
var progress:=1
var last_tick:=-1
var last_target:=0.
var safe_rect:=Rect2()
var rect_ok:=false
var deposit_receipt:Dictionary={}

func mount(v,h):
	view=v;hud=h;model=v.sim
	initial_sites=model.sites.size()
	initial_troops=model.players[v.seat].troop_ids.duplicate()
	name="NativeOpeningGuide"
	mouse_filter=Control.MOUSE_FILTER_IGNORE
	add_theme_stylebox_override("panel",HUD.frame())
	h.root.add_child(self)
	row=HBoxContainer.new();row.mouse_filter=Control.MOUSE_FILTER_IGNORE
	row.add_theme_constant_override("separation",6);add_child(row)
	icon=TextureRect.new();icon.custom_minimum_size=Vector2(38,38)
	icon.expand_mode=TextureRect.EXPAND_IGNORE_SIZE;icon.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED;icon.mouse_filter=Control.MOUSE_FILTER_IGNORE;row.add_child(icon)
	var copy:=VBoxContainer.new();copy.mouse_filter=Control.MOUSE_FILTER_IGNORE;copy.size_flags_horizontal=Control.SIZE_EXPAND_FILL;copy.add_theme_constant_override("separation",0);row.add_child(copy)
	title=Label.new();title.mouse_filter=Control.MOUSE_FILTER_IGNORE;view.locale.label(title,"title");title.add_theme_font_size_override("font_size",22);title.add_theme_color_override("font_color",Color("#e6c987"));copy.add_child(title)
	hint=Label.new();hint.mouse_filter=Control.MOUSE_FILTER_IGNORE;view.locale.label(hint);hint.add_theme_font_size_override("font_size",18);hint.add_theme_color_override("font_color",Color("#ddd4bd"));copy.add_child(hint)
	dismiss=Button.new();dismiss.name="OpeningGuideDismiss";dismiss.text="×";view.locale.button(dismiss);dismiss.add_theme_font_size_override("font_size",28);HUD.decorate(dismiss);dismiss.custom_minimum_size=Vector2(64,64);row.add_child(dismiss)
	dismiss.pressed.connect(_dismiss)
	model.resource_deposited.connect(_deposit)
	tree_exiting.connect(_detach,CONNECT_ONE_SHOT)
	hide();_content()

func _detach():
	if model!=null and model.resource_deposited.is_connected(_deposit):model.resource_deposited.disconnect(_deposit)
	model=null;view=null;hud=null

func _dismiss():
	dismissed=true;hide()

func _current()->bool:
	return is_instance_valid(view) and model!=null and view.sim==model and model.winner<0 and model._live(view.seat) and not view.title_active and not view.transition_pending and not view.staff_overview

func note_gather(id:int,node:int):
	if not _current() or dismissed or finished or gathered or node<0 or node>=model.stock.size():return
	var a:Dictionary=model._actor(view.seat,id,true)
	var s:Dictionary=model.stock[node]
	if a.is_empty() or a.mode!="gather" or a.job!=node or not view.visible_now(s.pos) or not model._visible(view.seat,s.pos):return
	gather_orders[id]=int(s.kind)

func _deposit(owner:int,id:int,kind:int,amount:int,_crop:int):
	if not _current() or dismissed or finished or gathered or owner!=view.seat or amount<=0 or gather_orders.get(id,-1)!=kind:return
	gathered=true;deposit_receipt={"actor":id,"kind":kind,"amount":amount,"tick":model.ticks}
	_content()

func note_move(id:int,to:Vector2i):
	if not _current() or dismissed or finished or id!=born:return
	var a:Dictionary=model._actor(view.seat,id)
	if a.is_empty() or a.kind=="worker" or a.pos==to:return
	move_actor=id;move_target=to

func _observe():
	if not _current() or dismissed or finished:return
	# Observe actual newly paid site + paid queue; initial or AI/ally sites
	# never count. Player may act out of order; no forced tutorial rules.
	if hall<0 or hall>=model.sites.size() or model.sites[hall].hp<=0.:
		hall=-1
		for id:int in range(initial_sites,model.sites.size()):
			var s:Dictionary=model.sites[id]
			if s.owner==view.seat and s.kind=="barracks" and s.done and s.hp>0. and not s.get("ruined",false):
				hall=id;break
	if hall>=0:
		for item:Dictionary in model.sites[hall].queue:
			if item.get("kind","") in ["spear","bow"]:queued_kinds[item.kind]=true
	if born>=0 and model._actor(view.seat,born).is_empty():born=-1;move_actor=-1
	if born<0 and not queued_kinds.is_empty():
		for id:int in model.players[view.seat].troop_ids:
			var a:Dictionary=model._actor(view.seat,id)
			if not a.is_empty() and id not in initial_troops and queued_kinds.has(a.kind):
				born=id;break
	if gathered and hall>=0 and born>=0 and move_actor==born and model.people[born].pos==move_target:
		finished=true;progress=5;hide();return
	_content()

func _content():
	if not is_instance_valid(title):return
	var next:=1 if not gathered else (2 if hall<0 else (3 if born<0 else 4))
	if next==progress and not title.text.is_empty():return
	progress=next
	title.text=["1/4  採集","2/4  建造","3/4  訓練","4/4  行軍"][next-1]
	hint.text=["選村民，點資源","選村民，建兵營","選兵營，訓練士兵","選新兵，點空地"][next-1]
	icon.texture=view.command_resource_symbol(0) if next==1 else load("res://ui/portraits/barracks.png" if next==2 else "res://ui/portraits/spearman.png")

func _process(_delta:float):
	if not _current() or dismissed or finished:
		hide();return
	if model.ticks!=last_tick:
		last_tick=model.ticks;_observe()
	if finished:return
	if view.match_paused or view.orientation_suspended or view.debrief!=null or view.match_menu_open() or view.expanded_map_open() or not view.pending.is_empty() or view.rally_mode or not view.touch.positions.is_empty():
		hide();return
	if rect_ok:show()

func layout(safe:Rect2,target:float,obstacles:Array):
	# Use only existing native safe metrics. Never resize/reparent existing
	# controls; no available slot means temporary hide, not cover commands.
	safe_rect=safe;rect_ok=false
	if not _current() or dismissed or finished or view.match_paused or view.orientation_suspended or view.debrief!=null or view.match_menu_open() or view.expanded_map_open() or not view.pending.is_empty() or view.rally_mode or not view.touch.positions.is_empty():
		hide();return
	var hit:=maxf(64.,target)
	# Native headless is a logical reference only; preserve a conservative
	# narrow portrait target rather than fitting a tiny dismissal button.
	if safe.size.y>safe.size.x:hit=maxf(hit,114.)
	if not is_equal_approx(last_target,hit):
		last_target=hit;dismiss.custom_minimum_size=Vector2(hit,hit)
	var minimum:=get_combined_minimum_size()
	var want:=Vector2(maxf(260.,minimum.x),maxf(hit+10.,minimum.y))
	var candidates:Array[Vector2]=[]
	# Tuck beneath top instruments; prefer edge positions, never over an
	# existing native button/dock. Only explicit dismiss accepts input.
	var top:float=safe.position.y
	for r:Rect2 in obstacles:
		if r.position.y<safe.position.y+120.:top=maxf(top,r.end.y+6.)
	candidates.append(Vector2(safe.position.x,top))
	candidates.append(Vector2(safe.end.x-want.x,top))
	for where:Vector2 in candidates:
		var rect:=Rect2(where,want)
		if not safe.encloses(rect) or obstacles.any(func(r):return r.intersects(rect)):continue
		position=where;size=want;rect_ok=true;show();return
	hide()

func receipt()->Dictionary:
	return {"stage":progress,"gathered":gathered,"deposit":deposit_receipt,"hall":hall,"queued":queued_kinds.keys(),"born":born,"move_actor":move_actor,"finished":finished,"dismissed":dismissed,"visible":is_visible_in_tree(),"safe":rect_ok,"source_identity":model.open_identity if model!=null else "","button_rect":str(dismiss.get_global_rect()) if is_instance_valid(dismiss) else ""}
