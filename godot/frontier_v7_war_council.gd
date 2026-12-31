extends RefCounted
## V7 human opening guidance, no simulation order, no save payload/state.
## Explicit modal uses the already existing match_menu_open clock guard.
const Model=preload("res://frontier_team_match.gd")
const HOME_R:=14
const TARGET:=2
static func visible(g,seat:int,cell:Vector2i,shown:Callable)->bool:
	return g._visible(seat,cell) and bool(shown.call(cell))
static func plan(g,seat:int,shown:Callable)->Dictionary:
	var r={"home":0,"spear":0,"bow":0,"home_spear":0,"home_bow":0,"troops":0,"queued":0,"q_spear":0,"q_bow":0,"threat":0,"horse_threat":0,"spear_threat":0,"barracks":-1,"building":false,"worker":-1,"guards":[],"reserve":[0,0,0]}
	if seat<0 or seat>=g.players.size() or not g._live(seat):return r
	var own:Dictionary=g.players[seat]
	var at:Vector2i=own.entry
	for a:Dictionary in g.people.values():
		if a.hp<=0:continue
		var home:bool=g.map.distance(a.pos-at)<=HOME_R
		if a.seat==seat:
			if a.kind=="worker":
				if visible(g,seat,a.pos,shown) and not a.mode in ["build","repair"] and (r.worker<0 or (g.people[r.worker].cargo>0 and a.cargo==0) or (g.people[r.worker].cargo==a.cargo and a.id<r.worker)):r.worker=a.id
				continue
			r.troops+=1
			if a.kind in ["spear","bow"]:r[a.kind]+=1
			if home:
				r.home+=1
				if a.kind in ["spear","bow"]:r["home_"+a.kind]+=1
				if visible(g,seat,a.pos,shown):r.guards.append(a.id)
		elif home and a.kind!="worker" and not g.allied(seat,a.seat) and g._live(a.seat) and visible(g,seat,a.pos,shown):
			r.threat+=1
			if a.kind=="horse":r.horse_threat+=1
			if a.kind=="spear":r.spear_threat+=1
	for s_id:int in g.sites.size():
		var s:Dictionary=g.sites[s_id]
		if s.owner!=seat or s.hp<=0 or s.kind!="barracks":continue
		if s.done:
			if visible(g,seat,s.pos,shown) and (r.barracks<0 or (s.queue.size()<g.sites[r.barracks].queue.size())):r.barracks=s_id
			for q:Dictionary in s.queue:
				r.queued+=1
				if q.kind in ["spear","bow"]:r["q_"+q.kind]+=1
		else:r.building=true
	r.guards.sort()
	var missing_s:int=maxi(0,TARGET-r.spear-r.q_spear)
	var missing_b:int=maxi(0,TARGET-r.bow-r.q_bow)
	var costs:Array=[0,0,0]
	for k:int in 3:costs[k]=missing_s*Model.UNIT.spear.cost[k]+missing_b*Model.UNIT.bow.cost[k]
	r.reserve=costs
	r.missing_s=missing_s;r.missing_b=missing_b
	r.stock=g.bank(seat);r.age=own.age;r.capacity=g.troop_cap(seat);r.keep_hp=own.hp
	r.age_after_reserve=range(3).all(func(k):return r.stock[k]>=Model.AGE2_COST[k]+costs[k])
	return r

static func advice(r:Dictionary)->String:
	if r.threat>0:
		if r.horse_threat>0:return "近城見敵騎兵：先集結槍兵，保護村民。"
		if r.spear_threat>0:return "近城見敵槍兵：用弓兵迎敵，別單獨追擊。"
		return "近城見敵兵：先集結守軍，保護村民。"
	if r.home_spear>=TARGET and r.home_bow>=TARGET:return "開局守軍目標已達，可規劃擴張及升時代。"
	if r.barracks<0:return "先完成兵營，再補守軍；不要只升時代。" if not r.building else "兵營建造中；完成後先招槍兵與弓兵。"
	if r.missing_s+r.missing_b>0:return "先補%d槍、%d弓；訓練完成後才算守軍。"%[r.missing_s,r.missing_b]
	if r.home<r.troops:return "已有部隊在外；集結回城，不必重複花費。"
	return "已排訓練；等部隊完成，先保護主城。"

static func enabled(v)->bool:
	return v.compact_v7_slot_active() and not v.staff_overview and not v.title_active and v.sim.winner<0 and v.sim._live(v.seat)
static func mount(v,root:Control)->Button:
	var b:=Button.new();v.locale.button(b);b.text="戰備"
	b.add_theme_stylebox_override("normal",v.hud_panel_skin(Color("#26372e"),Color("#b2a16d"),"normal"))
	b.name="V7WarCouncil";b.position=Vector2(16,92);b.size=Vector2(232,76)
	b.custom_minimum_size=Vector2(232,76);b.add_theme_font_size_override("font_size",22)
	# Own UI callback: this never emits a simulation order.
	b.pressed.connect(func():open(v))
	root.add_child(b);return b

static func refresh(v,b:Button):
	if not is_instance_valid(b):return
	b.visible=enabled(v)
	if not b.visible:return
	var tick:int=v.sim.ticks
	# UI-only cache; no sim event, no hidden state, bounded scans at most once
	# per 4 simulated ticks. Fresh current snapshot again when opening.
	if b.has_meta("war_tick") and tick-int(b.get_meta("war_tick"))<4:return
	b.set_meta("war_tick",tick)
	var r:=plan(v.sim,v.seat,v.visible_now)
	var hp:int=ceili(r.keep_hp)
	if b.has_meta("last_keep_hp") and hp<int(b.get_meta("last_keep_hp")):b.set_meta("damaged_until",tick+25)
	b.set_meta("last_keep_hp",hp)
	var recently_damaged:bool=tick<int(b.get_meta("damaged_until",-1))
	var current_status:String="見敵 %d｜戰備"%r.threat if r.threat>0 else ("主城受損" if recently_damaged else "戰備 %d/4"%(mini(TARGET,r.home_spear)+mini(TARGET,r.home_bow)))
	b.text="主城 %d/%d\n"%[hp,int(Model.HOME_HP)]+current_status
	b.add_theme_color_override("font_color",Color("#ffa990") if recently_damaged else (Color("#ffd6a0") if r.threat>0 else Color("#f0e4cb")))
	b.tooltip_text=advice(r)+"｜普通兵攻主城40%，攻城兵100%"

static func label(v,p:Control,name:String,t:String,pos:Vector2,sz:Vector2,font:int,color:Color)->Label:
	var l:=Label.new();l.name=name;v.locale.label(l,"title" if font>=31 else "body")
	l.text=t;l.position=pos;l.size=sz;l.mouse_filter=Control.MOUSE_FILTER_IGNORE
	l.add_theme_color_override("font_color",color);l.add_theme_font_size_override("font_size",font)
	l.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	p.add_child(l);return l
static func button(v,p:Control,name:String,t:String,x:float,y:float,w:float,cb:Callable,active:bool=true):
	var b:=Button.new();b.name=name;v.locale.button(b);b.text=t
	b.position=Vector2(x,y);b.custom_minimum_size=Vector2(w,76);b.size=Vector2(w,76)
	b.add_theme_font_size_override("font_size",23);b.add_theme_stylebox_override("normal",v.hud_panel_skin(Color("#303d29"),Color("#b2a16d"),"normal"))
	b.disabled=not active;b.pressed.connect(cb);p.add_child(b)

static func reserve_tail(r:Dictionary)->String:
	if r.age>=2:return "｜現有 %d/%d/%d"%[r.stock[0],r.stock[1],r.stock[2]]
	if r.reserve==[0,0,0]:return "｜可升II" if r.age_after_reserve else "｜未夠升II"
	return "｜可同時升II" if r.age_after_reserve else "｜先留補兵資源"

static func open(v):
	if not enabled(v) or v.transition_pending or v.match_paused or v.expanded_map_open() or v.match_menu_open() or not is_instance_valid(v.match_menu_root):return
	var r:=plan(v.sim,v.seat,v.visible_now)
	v.touch.reset();v.selection_box.hide()
	var overlay:=Control.new();overlay.name="V7WarCouncilOverlay";v.match_menu=overlay;v.match_menu_root.add_child(overlay)
	overlay.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT);overlay.mouse_filter=Control.MOUSE_FILTER_STOP
	var shade:=ColorRect.new();shade.color=Color("#13201eea");overlay.add_child(shade);shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT);shade.mouse_filter=Control.MOUSE_FILTER_IGNORE
	var p:=Panel.new();p.name="V7WarCouncilPanel";overlay.add_child(p);p.set_anchors_preset(Control.PRESET_CENTER)
	p.offset_left=-378.;p.offset_right=378.;p.offset_top=-220.;p.offset_bottom=220.
	p.add_theme_stylebox_override("panel",v.hud_panel_skin(Color("#202b27"),Color("#b49f6e"),"frame"))
	var gold:=Color("#efdbb0");var ink:=Color("#e2dfcd")
	label(v,p,"CouncilTitle","戰備規劃｜普通兵攻主城40% · 攻城兵100%",Vector2(24,12),Vector2(708,46),27,gold)
	label(v,p,"CouncilFreeze","主城 %d/%d｜暫停，不會自動下令"%[ceili(r.keep_hp),int(Model.HOME_HP)],Vector2(24,60),Vector2(708,35),22,ink)
	var danger:=Color("#ffa990") if r.threat>0 else gold
	label(v,p,"CouncilThreat","近城可見敵兵 %d｜我方近城 %d／全軍 %d"%[r.threat,r.home,r.troops],Vector2(24,103),Vector2(708,37),25,danger)
	label(v,p,"CouncilMix","開局目標：槍兵 %d/2　弓兵 %d/2　兵營隊列 %d"%[r.home_spear,r.home_bow,r.queued],Vector2(24,141),Vector2(708,37),23,ink)
	var cost:Array=r.reserve
	var tail:=reserve_tail(r)
	label(v,p,"CouncilReserve","補兵預留：%d糧 %d木 %d鐵"%cost+tail,Vector2(24,179),Vector2(708,37),23,ink)
	var line:=advice(r)
	label(v,p,"CouncilAdvice",line,Vector2(24,219),Vector2(708,43),25,danger)
	var unlocked:bool=v.pending.is_empty() and not v.rally_mode and v.construction_retreat_actor<0
	button(v,p,"CouncilProduction","選兵營" if r.barracks>=0 else "選村民建兵營",24,276,228,func():locate(v,"production"),unlocked and (r.barracks>=0 or (r.worker>=0 and not r.building)))
	button(v,p,"CouncilGuards","選近城守軍",264,276,228,func():locate(v,"guards"),unlocked and not r.guards.is_empty())
	button(v,p,"CouncilHome","返回主城",504,276,228,func():locate(v,"home"),unlocked)
	button(v,p,"CouncilResume","繼續對局",24,355,708,v.close_match_menu)

static func locate(v,kind:String):
	if not enabled(v) or not v.match_menu_open() or v.match_menu.name!="V7WarCouncilOverlay" or not v.pending.is_empty() or v.rally_mode or v.construction_retreat_actor>=0:return
	var r:=plan(v.sim,v.seat,v.visible_now)
	if kind=="production" and r.barracks<0 and (r.worker<0 or r.building):return
	if kind=="guards" and r.guards.is_empty():return
	v.close_match_menu()
	v.clear_resource_inspection()
	v.focus_home()
	match kind:
		"production":
			if r.barracks>=0:
				v.pan(v.where(v.sim.sites[r.barracks].pos)-v.focus)
				v.select_facility(r.barracks)
			else:
				v.pan(v.where(v.sim.people[r.worker].pos)-v.focus)
				v.selected_facility=-1;v.selected_group.clear();v.selected=r.worker
				v.status="已選村民，請建造兵營。";v.compact_grid_after_selection()
		"guards":
			v.selected_facility=-1;v.selected_group.assign(r.guards);v.selected=r.guards[0]
			v.status="已選近城守軍，點地面集結或點敵兵迎敵。";v.compact_grid_after_selection()
		"home":
			v.selected_facility=-1;v.selected_group.clear();v.selected=-1
			v.status="已選主城。";v.compact_grid_after_selection()
