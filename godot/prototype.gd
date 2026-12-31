extends Node2D
const Match=preload("res://skirmish.gd")
const PALETTE=[Color("71d6c4"),Color("ee886e")]
var match_state=Match.new()
var chosen=[]
var press=Vector2.INF
var cursor=Vector2.ZERO
var active_site=-1
var acc=0.0
var status:Label
var scores:Label
var detail:Label
var worker:OptionButton
var withdrawal:CheckButton
var horse_button:Button
var camp_button:Button
var faction_button:OptionButton
var caption="Train units, then take 2 camps for 120s or destroy the rival keep."
func _ready():
	var top=Label.new()
	top.text="VALLEY CROWN  /  REBUILD PROTOTYPE"
	top.position=Vector2(24,11);top.add_theme_font_size_override("font_size",21);add_child(top)
	scores=Label.new();scores.position=Vector2(25,47);add_child(scores)
	detail=Label.new();detail.position=Vector2(24,435);add_child(detail)
	status=Label.new();status.position=Vector2(24,465);add_child(status)
	var bar=HBoxContainer.new();bar.position=Vector2(24,494);bar.add_theme_constant_override("separation",6);add_child(bar)
	for pair in [["Spear 30F 20W","spear"],["Bow 20F 38W","bow"],["Horse 52F 10W 18I","horse"]]:
		var kind:String=pair[1]
		var b=add_button(bar,pair[0],func():msg("Training "+kind if match_state.enqueue(0,kind) else "Unavailable: check cost, age or capacity."))
		if kind=="horse":horse_button=b
	add_button(bar,"Age II 65F 40W 20I",func():msg("Age II reached. Cavalry unlocked." if match_state.age_up(0) else "Age II unavailable."))
	camp_button=add_button(bar,"Camp",func():msg("Camp secured." if match_state.expand(0,active_site) else "Select a camp with a friendly unit nearby and no enemy."))
	worker=OptionButton.new();bar.add_child(worker)
	for name in ["Balanced","Food focus","Wood focus","Iron focus"]:worker.add_item(name)
	worker.item_selected.connect(func(i):match_state.set_workers(0,[[2,2,1],[4,1,0],[1,4,0],[2,0,3]][i]))
	var match_controls=HBoxContainer.new();match_controls.position=Vector2(671,28);add_child(match_controls)
	withdrawal=CheckButton.new();withdrawal.text="Withdraw";bar.add_child(withdrawal)
	withdrawal.tooltip_text="Selected troops move without stopping to attack."
	faction_button=OptionButton.new();match_controls.add_child(faction_button)
	faction_button.add_item("Stoneward")
	faction_button.add_item("Ash Riders")
	add_button(match_controls,"New Match",restart)
	refresh_costs()
func restart():
	match_state=Match.new("wardens" if faction_button.selected==0 else "riders")
	chosen.clear();active_site=-1;acc=0.0;withdrawal.button_pressed=false
	refresh_costs()
	msg("Cheaper, tougher camps." if faction_button.selected==0 else "Train fast cavalry in Age I.")
func refresh_costs():
	var cost=match_state.unit_cost(0,"horse")
	horse_button.text="Horse %dF %dW %dI" % cost
	var camp=match_state.faction(0).camp
	camp_button.text="Camp %dF %dW" % [camp[0],camp[1]]
func add_button(parent:Control,title:String,fn:Callable)->Button:
	var b=Button.new();b.text=title;b.custom_minimum_size.y=36;b.pressed.connect(fn);parent.add_child(b)
	return b
func msg(text:String):caption=text
func _process(delta:float):
	acc=minf(acc+delta,0.25)
	while acc>=0.05:
		match_state.step(0.05)
		acc-=0.05
	var living=match_state.troops.map(func(u):return u.id)
	chosen=chosen.filter(func(id):return id in living)
	var a=match_state.sides[0]
	var enemy=match_state.sides[1]
	scores.text="FOOD %d    WOOD %d    IRON %d     |     AGE %d     |     HOME %d / ENEMY %d" % [a.bank[0],a.bank[1],a.bank[2],a.age,a.hp,enemy.hp]
	var q=a.queue
	detail.text="%s   |   %d selected   |   Queue: %s   |   Hold 2 camps: %d/120s (%d/120s rival)" % [match_state.faction(0).name,chosen.size(),"%s (%.0fs)"%[q[0].kind,q[0].left] if not q.is_empty() else "none",match_state.territory_hold[0],match_state.territory_hold[1]]
	status.text=("Enemy troops are returning to defend the keep." if match_state.enemy_home_defense else caption) if match_state.winner<0 else (("VICTORY" if match_state.winner==0 else "DEFEAT")+"  /  "+("Frontier controlled" if match_state.victory_reason=="territory" else "Keep fell"))
	queue_redraw()
func _unhandled_input(e:InputEvent):
	if e is InputEventMouseMotion:
		cursor=e.position
	if e is InputEventMouseButton and e.button_index==MOUSE_BUTTON_LEFT:
		if e.pressed and Match.FIELD.has_point(e.position):
			press=e.position;cursor=e.position
		elif not e.pressed and press.is_finite():
			var end:Vector2=e.position
			if press.distance_to(end)>12:
				var area=Rect2(press,end-press).abs()
				chosen=match_state.troops.filter(func(u):return u.team==0 and area.has_point(u.pos)).map(func(u):return u.id)
			elif Match.FIELD.has_point(end):
				var ours=match_state.troops.filter(func(u):return u.team==0 and u.pos.distance_to(end)<14)
				if not ours.is_empty():
					chosen=[ours[0].id]
				else:
					active_site=-1
					for i in range(1,4):
						if Match.SITES[i].distance_to(end)<31:active_site=i
					var retreat=withdrawal.button_pressed
					if retreat and chosen.is_empty():
						msg("Select your troops to withdraw.")
					else:
						match_state.order(0,end,chosen,retreat)
						withdrawal.button_pressed=false
						msg("Selected troops withdrawing." if retreat else ("Move order." if active_site<0 else "Camp marked. Move units near it, then build Camp."))
			press=Vector2.INF
func _draw():
	draw_rect(Rect2(0,0,960,540),Color("131c1b"))
	draw_rect(Match.FIELD,Color("293b32"))
	for x in range(30,930,28):
		for y in range(96,417,28):draw_circle(Vector2(x,y),1,Color("35483b"))
	for i in range(1,Match.SITES.size()):
		draw_dashed_line(Match.SITES[i-1],Match.SITES[i],Color("72624c"),5,12)
	for i in Match.SITES.size():
		var p:Vector2=Match.SITES[i]
		var site=match_state.site_state[i]
		var col:Color=PALETTE[site.owner] if site.owner>=0 else Color("d4ba80")
		draw_circle(p,28,Color("202924"))
		draw_arc(p,28,0,TAU,25,col,3 if i==active_site else 1)
		var msg_text=["HOME","NORTH","FORD","RIDGE","RIVAL"][i]
		draw_string(ThemeDB.fallback_font,p+Vector2(-23,5),msg_text,HORIZONTAL_ALIGNMENT_LEFT,-1,13,col)
		draw_string(ThemeDB.fallback_font,p+Vector2(-36,49),"%d / %d / %d"%site.stock,HORIZONTAL_ALIGNMENT_LEFT,-1,12,col)
	for u in match_state.troops:
		if u.id in chosen:draw_arc(u.pos,13,0,TAU,20,Color.WHITE,2)
		draw_circle(u.pos,10,PALETTE[u.team])
		draw_string(ThemeDB.fallback_font,u.pos+Vector2(-4,4),u.kind.left(1).to_upper(),HORIZONTAL_ALIGNMENT_LEFT,-1,12,Color("1d2523"))
		draw_line(u.pos+Vector2(-10,-14),u.pos+Vector2(-10+20.0*u.hp/Match.TYPES[u.kind].hp,-14),PALETTE[u.team],2)
	if press.is_finite() and cursor.distance_to(press)>12:draw_rect(Rect2(press,cursor-press).abs(),Color.WHITE,false,1)
