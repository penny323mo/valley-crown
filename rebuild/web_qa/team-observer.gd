extends Node
## Read-only observer in separate QA-only Web export. Never enables options or issues orders.
var serial:=0

func _ready():
	if not OS.has_feature("web"):return
	var timer:=Timer.new()
	timer.wait_time=0.35
	add_child(timer)
	timer.timeout.connect(snapshot)
	timer.start()

func xy(p:Vector2)->Array:return [p.x,p.y]

func snapshot():
	var view=get_tree().current_scene
	if view==null or not ("yard_nodes" in view) or not is_instance_valid(view.camera):return
	var viewport:Viewport=view.get_viewport()
	var screen:Transform2D=viewport.get_screen_transform()
	var active:Rect2=screen*viewport.get_visible_rect()
	serial+=1
	var blockers:Array=[]
	for name in ["TeamHeader","CommandDeck","TacticalMap"]:
		var control=view.find_child(name,true,false) as Control
		if is_instance_valid(control) and control.is_visible_in_tree():
			var hit:Rect2=screen*control.get_global_rect()
			blockers.append([hit.position.x,hit.position.y,hit.size.x,hit.size.y])
	var buttons={}
	var worker_candidates:Array=[]
	var pads:Array=[]
	var sites:Array=[]
	for n in view.find_children("*","Button",true,false):
		if n.is_visible_in_tree() and not n.disabled:
			var hit:Rect2=screen*n.get_global_rect()
			buttons[n.text]=[hit.position.x,hit.position.y,hit.size.x,hit.size.y]
	for a in view.sim.people.values():
		if a.seat!=0 or a.kind!="worker" or a.hp<=0:continue
		var node:Node3D=view.units.get(a.id)
		if is_instance_valid(node) and node.visible and not view.camera.is_position_behind(node.position+Vector3.UP*0.52):
			worker_candidates.append({"id":a.id,"at":xy(screen*view.camera.unproject_position(node.position+Vector3.UP*0.52)),
				"mode":a.mode,"cargo":a.cargo,"can_resume":a.mode!="build" and a.cargo==0})
	for pad in view.sim.map.seats[0].yards:
		pads.append(xy(screen*view.camera.unproject_position(view.where(pad))))

	# World cells exercised by the separate native open-ground contract.
	# Read only: project points and record spacing; never place buildings.
	var free_plot:Dictionary={}
	var count:int=view.sim.players.size()
	if count in [4,6]:
		var cell:=Vector2i(40 if count==4 else 52,7)
		var clearance:=999
		for pad in view.sim.map.seats[0].yards:
			clearance=mini(clearance,view.sim.map.distance(pad-cell))
		var footprint:Array=view.sim.map.area(cell,view.sim.map.yard_radius)
		var occupied:int=0
		for actor in view.sim.people.values():
			if actor.hp>0 and actor.pos in footprint:occupied+=1
		free_plot={"cell":[cell.x,cell.y],"at":xy(screen*view.camera.unproject_position(view.where(cell))),
			"clearance":clearance,"yard_radius":view.sim.map.yard_radius,"visible":view.visible_now(cell),"occupied":occupied}
	for site in view.sim.sites:
		if site.owner!=0:continue
		var builder:Dictionary=view.sim.people.get(site.builder,{})
		sites.append({"kind":site.kind,"done":site.done,"builder":site.builder,
			"cell":[site.pos.x,site.pos.y],"pad_index":view.sim.map.seats[0].yards.find(site.pos),
			"at":xy(screen*view.camera.unproject_position(view.where(site.pos))),"remaining":site.remaining,"path_left":maxi(0,builder.get("path",[]).size()-int(builder.get("cursor",0))),
			"builder_mode":builder.get("mode","missing"),"builder_health":builder.get("hp",0.0)})
	var status_rect:Rect2=screen*view.status_label.get_global_rect()
	var tactical:Dictionary={}
	if is_instance_valid(view.map_panel) and view.map_panel.visible:
		var goal:=Vector2(-16,8)
		var panel:Control=view.map_panel
		tactical={"goal":xy(goal),"at":xy(screen*(panel.get_global_transform()*view.map_panel.screen_at(goal)))}
	var state={"tactical":tactical,"serial":serial,"blocked_rects":blockers,"status_origin":xy(status_rect.position),"players":view.sim.players.size(),"ticks":view.sim.ticks,"focus":[view.focus.x,view.focus.z],"zoom":view.camera.size,
		"hint":view.status,"active":[active.position.x,active.position.y,active.size.x,active.size.y],"buttons":buttons,"workers":worker_candidates,
		"pads":pads,"free_plot":free_plot,"selected":view.selected,"pending":view.pending,"bank":view.sim.bank(0),"deposited_wood":view.sim.players[0].deposited[1],"sites":sites,"winner":view.sim.winner}
	JavaScriptBridge.eval("window.__teamWebQA="+JSON.stringify(state),true)
