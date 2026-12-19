extends Node
# Export in QA copy ONLY. No mutations: returns camera projections and model state.
func _ready():
	if not OS.has_feature("web"):return
	var t=Timer.new();t.wait_time=0.15;add_child(t);t.timeout.connect(snapshot);t.start()
var last_touch=Vector2.INF
var first_seen={}
var previous_clock=-1.0
func _input(event:InputEvent):
	if event is InputEventScreenTouch and event.pressed:
		last_touch=event.position
func xy(p:Vector2)->Array:return [p.x,p.y]
func snapshot():
	var realm=get_tree().current_scene
	if realm==null or not ("deployed" in realm):return
	var v=realm.get_viewport().get_visible_rect().size
	var screen=realm.get_viewport().get_screen_transform()
	var s={"size":xy(v),"zoom":realm.zoom,"pan":xy(realm.pan),"deployed":realm.deployed,"buttons":{},"selected":realm.selected.duplicate(),"units":[],"plots":[],"cottages":realm.cottages.size(),"jobs":realm.building_jobs.size()}
	var active:Rect2=screen*realm.get_viewport().get_visible_rect()
	s.hitboxes={}
	s.active_rect=[active.position.x,active.position.y,active.size.x,active.size.y]
	if last_touch.is_finite():s.last_touch=xy(screen*last_touch)
	for n in realm.find_children("*","Button",true,false):
		if n.is_visible_in_tree() and not n.disabled:
			var key:String=n.get_meta("qa_action",n.text)
			s.buttons[key]=xy(screen*n.get_global_rect().get_center())
			var hit:Rect2=screen*n.get_global_rect()
			s.hitboxes[key]=[hit.position.x,hit.position.y,hit.size.x,hit.size.y]
	if is_instance_valid(realm.overview) and realm.overview.visible:
		var map=realm.overview
		var chart:Rect2=screen*Rect2(map.global_position+map.Chart.position,map.Chart.size)
		s.overview={"rect":[chart.position.x,chart.position.y,chart.size.x,chart.size.y],
			"frame":[map.camera_rect.position.x,map.camera_rect.position.y,map.camera_rect.size.x,map.camera_rect.size.y],
			"friendly_units":map.markers.filter(func(mark):return mark.team==0 and mark.kind=="unit").size(),
			"visible_enemy_units":map.markers.filter(func(mark):return mark.team==1 and mark.kind=="unit").size()}
	s.placement=realm.placement
	s.placement_kind=realm.placement_kind
	if not realm.deployed:
		first_seen.clear()
		previous_clock=-1.0
	if realm.deployed:
		s.bank=realm.m.bank(0)
		if realm.m.now+0.01<previous_clock:first_seen.clear()
		previous_clock=realm.m.now
		s.selected_site=realm.selected_site
		s.owners=realm.m.site_state.map(func(c):return c.owner)
		s.camps=[]
		s.holdings=s.bank.duplicate()
		for i in realm.m.site_state.size():
			var c:Dictionary=realm.m.site_state[i]
			var p:Vector2=realm.Match.SITES[i]
			var anchors=[]
			for k in 8:
				var neighbor=p+Vector2.from_angle(TAU*k/8.0)*39.0
				if realm.Match.FIELD.has_point(neighbor) and not realm.route_grid.is_water(neighbor):
					anchors.append({"board":xy(neighbor),"screen":xy(screen*realm.camera.unproject_position(realm.field(neighbor)))})
			s.camps.append({"board":xy(p),"screen":xy(screen*realm.camera.unproject_position(realm.field(p))),"visibility":realm.scout.state(p),"selection_anchors":anchors})
			if c.owner==0:
				for material in 3:s.holdings[material]+=c.stock[material]
		if realm.labor!=null:
			for worker in realm.labor.units:
				if worker.team==0:s.holdings[worker.carry_kind]+=worker.carry
		s.production_info={}
		for k in realm.facilities:
			s.production_info[k]=realm.facilities[k].map(func(p):return {"site":xy(realm.board(p)),"exit":xy(realm.board(p+Vector3(0,0,1.14)))})
		s.queue=realm.m.sides[0].queue.map(func(j):return {"kind":j.kind,"origin":xy(j.origin),"left":j.left})
		s.running=realm.m.active_production(0).map(func(j):return {"kind":j.kind,"origin":xy(j.origin),"left":j.left})
		s.feedback=realm.feedback.text
		s.build_candidates=[]
		s.production=realm.facilities.keys()
		s.construction=realm.building_jobs.map(func(j):return [j.kind,j.team])
		s.player_cottages=realm.extra_workers+realm.building_jobs.filter(func(j):return j.team==0 and j.kind=="cottage").size()
		s.player_foundations=realm.active_foundations.filter(func(j):return j.team==0).size()
		s.session_time=realm.m.now
		s.hint=realm.hint
		s.rally=xy(realm.m.sides[0].rally)
		s.outcome=realm.m.winner
		s.outcome_reason=realm.m.victory_reason
		s.results_visible=realm.results_menu.visible
		s.result_title=realm.results_title.text
		s.faction=realm.realm_faction
		for u in realm.m.troops:
			if u.team!=0:continue
			if not first_seen.has(u.id):first_seen[u.id]={"id":u.id,"kind":u.kind,"pos":xy(u.pos),"at":realm.m.now}
			s.units.append({"id":u.id,"kind":u.kind,"pos":xy(u.pos),"goal":xy(u.goal),"screen":xy(screen*realm.camera.unproject_position(realm.field(u.pos)))})
		s.troop_first=first_seen
		for x in range(-8,-2):
			for z in range(-3,4):
				var p=Vector3(x,0,z)
				var pp:Vector2=realm.camera.unproject_position(p)
				if realm.clear_plot(p) and (not ("scout" in realm) or realm.scout.state(realm.board(p))>0) and pp.x>60 and pp.x<v.x-80 and pp.y>120 and pp.y<v.y-140:
					s.plots.append(xy(screen*pp))
					s.build_candidates.append({"screen":xy(screen*pp),"board":xy(realm.board(p))})
	JavaScriptBridge.eval("window.__frontierQA="+JSON.stringify(s),true)
