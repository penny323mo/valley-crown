extends Node
## Isolated QA export only. Reports visible tap geometry and resource receipts;
## never issues commands, unlocks land, changes timers or touches saves.
var serial:=0
var last_touch:=Vector2.INF
func _ready():
	if not OS.has_feature("web"):return
	var timer:=Timer.new()
	timer.wait_time=0.35; add_child(timer)
	timer.timeout.connect(report); timer.start()

func _input(event:InputEvent):
	if event is InputEventScreenTouch and event.pressed:last_touch=event.position

func vec(p:Vector2)->Array:return [p.x,p.y]

func old_plot(r:Node3D,p:Vector3)->bool:
	# Counterfactual strictly for the known old overlap witness. Copied old
	# barracks rails: if any rail rejects this tap it is not our witness.
	var radius:float=r.BUILD.barracks.radius
	return r.Match.FIELD.grow(-24).has_point(r.board(p)) and not r.Match.SITES.any(func(c):return p.distance_to(r.field(c))<radius) and not r.obstacles.any(func(c):return p.distance_to(c)<radius-0.42) and not r.cottages.any(func(c):return p.distance_to(c)<radius+0.32) and not r.waterways.any(func(seg):return Geometry3D.get_closest_point_to_segment(p,seg[0],seg[1]).distance_to(p)<radius)

func geometry(r:Node3D,p:Vector3,xf:Transform2D,usable:Rect2,ui:Array)->Dictionary:
	var world_screen:Vector2=r.camera.unproject_position(p)
	var at:Vector2=xf*world_screen
	var visible:bool=r.scout.state(r.board(p))>r.Scout.UNKNOWN
	var clear:bool=r.clear_plot(p,"barracks")
	var on_canvas:bool=usable.has_point(at) and not ui.any(func(box):return box.has_point(at))
	return {"ground":vec(r.board(p)),"at":vec(at),"visible":visible,"old_valid":old_plot(r,p),"clear":clear,"on_canvas":on_canvas}

func report():
	var r:=get_tree().current_scene as Node3D
	if r==null or not ("deployed" in r) or not is_instance_valid(r.camera):return
	serial+=1
	var screen:Transform2D=r.get_viewport().get_screen_transform()
	var active:Rect2=screen*r.get_viewport().get_visible_rect()
	var excluded:Array=[]
	for control in [r.hud_top,r.hud_lower,r.placement_plate,r.overview]:
		if is_instance_valid(control) and control.is_visible_in_tree():
			excluded.append(screen*control.get_global_rect())
	var buttons:Dictionary={}
	for control in r.find_children("*","Button",true,false):
		if not control.is_visible_in_tree() or control.disabled:continue
		buttons[str(control.get_meta("qa_action",control.text))]=vec(screen*control.get_global_rect().get_center())
	var out:Dictionary={"serial":serial,"buttons":buttons,"deployed":r.deployed,"hint":r.hint,"placing":r.placement,
		"kind":r.placement_kind,"active":[active.position.x,active.position.y,active.size.x,active.size.y],
		"touch":vec(screen*last_touch) if last_touch.is_finite() else []}
	if r.deployed:
		var ours:Array=r.active_foundations.filter(func(f):return f.team==0)
		var carried_wood:=0.0
		for person in r.labor.roster[0]:
			if person.carry_kind==1:carried_wood+=person.carry
		var remaining:float=r.m.site_state[0].stock[1]
		var owner_ok:bool=r.m.site_state[0].owner==0 and r.m.site_state.filter(func(x):return x.owner==0).size()==1
		out.merge({"faction":r.realm_faction,"wood":r.m.bank(0)[1],"home_wood":remaining,
			"carried_wood":carried_wood,"sim_time":r.m.now,"home_only":owner_ok,
			"deposited_wood":r.Match.STOCK[0][1]-remaining-carried_wood,
			"own":ours.map(func(f):return vec(f.point)),"completed_count":r.facilities.get("barracks",[]).size(),
			"plots":[],"camera":[r.pan.x,r.pan.y,r.zoom]})
		if ours.size()==0 and r.placement and r.placement_kind=="barracks":
			# Calibrate using the actual camera and the same work area that
			# will receive taps. Search bounded candidate centers deterministically.
			for x in range(-10,-3):
				for z in range(-3,4):
					for side in [1,-1]:
						var a:=Vector3(x,0,z)
						var left:Dictionary=geometry(r,a,screen,active.grow(-12.0),excluded)
						if not left.visible or not left.clear or not left.on_canvas:continue
						var near:Dictionary=geometry(r,a+Vector3(side*2.30,0,0),screen,active.grow(-12.0),excluded)
						var far:Dictionary=geometry(r,a+Vector3(side*2.85,0,0),screen,active.grow(-12.0),excluded)
						if near.visible and near.clear and near.on_canvas and far.visible and far.clear and far.on_canvas:
							out.plots.append({"first":left,"near":near,"wide":far,"side":side})
							break
					if not out.plots.is_empty():break
				if not out.plots.is_empty():break
		elif ours.size()==1 and r.placement and r.placement_kind=="barracks":
			# Use the real paid first anchor as observed after the touch,
			# not the fixture's desired location.
			var anchor:Vector3=r.field(ours[0].point)
			for side in [1,-1]:
				var near:Dictionary=geometry(r,anchor+Vector3(side*2.30,0,0),screen,active.grow(-12.0),excluded)
				var far:Dictionary=geometry(r,anchor+Vector3(side*2.85,0,0),screen,active.grow(-12.0),excluded)
				out.plots.append({"near":near,"wide":far,"side":side})
	JavaScriptBridge.eval("window.__realmFootprintQA="+JSON.stringify(out),true)
