extends Node
## Only copied into the separate diagnostic export on opt-in CI runs.
## Sets up an uncontested six-seat economy through normal MatchModel orders.
## Web input, marker observation and paid fifth construction are tested
## separately by Chromium. This is not a replay against active opponents.
const PREPARE := ["barracks", "stable", "barracks", "barracks"]
var prepared:Dictionary={}
var serial:=0

func _ready():
	if not OS.has_feature("web"):return
	var timer:=Timer.new()
	timer.wait_time=0.35
	add_child(timer)
	timer.timeout.connect(snapshot)
	timer.start()

func snapshot():
	var view=get_tree().current_scene
	if view==null or not ("yard_nodes" in view) or not is_instance_valid(view.camera):return
	if prepared.is_empty():
		prepared=prepare(view)
		print("TEAM_FIFTH_FIXTURE_PREPARED ",JSON.stringify(prepared))
	serial+=1
	var sample:Dictionary={"setup":prepared,"serial":serial}
	var marker=view.get("expansion_marker")
	if is_instance_valid(marker):
		var vp:Viewport=view.get_viewport()
		var point:Vector2=vp.get_screen_transform()*view.camera.unproject_position(marker.position)
		sample["marker"]={"visible":marker.visible,"at":[point.x,point.y]}
	JavaScriptBridge.eval("window.__teamFifthQA="+JSON.stringify(sample),true)

func until_time(g, goal:Callable, max_ticks:int)->bool:
	for i in max_ticks:
		if goal.call():return true
		g.advance_ticks()
	return goal.call()

func prepare(view)->Dictionary:
	view.enable_bots=false
	if not view.open_map(6):return {"error":"six-seat setup failed"}
	view.set_process(false)
	var g=view.sim
	var p:Dictionary=g.players[0]
	var scout:int=p.troop_ids[0]
	var worker:int=p.worker_ids[0]
	var remote:int=p.worker_ids[1]
	var nearest:=-1
	var dist:=9999
	for i in g.outposts.size():
		var steps:int=g._search(p.entry,[g.outposts[i].pos]).cells.size()
		if steps<dist:dist=steps;nearest=i
	if nearest<0:return {"error":"no neutral supply flag"}
	var flag:Vector2i=g.outposts[nearest].pos
	if not g.order_move(0,scout,flag) or not until_time(g,func():return g.people[scout].pos==flag,500) or not g.claim(0,nearest):
		return {"error":"normal paid neutral capture failed"}
	if not until_time(g,func():return g.people[remote].cargo==0,400) or not g.gather(0,remote,g.outposts[nearest].stocks[1]):
		return {"error":"normal remote timber order failed"}
	for pad in PREPARE.size():
		var kind:String=PREPARE[pad]
		var cost:int=g.BUILD[kind].cost[1]
		var idx:int=g.sites.size()
		if not until_time(g,func():return g.bank(0)[1]>=cost,3000) or not g.build(0,worker,kind,pad):
			return {"error":"natural funded setup failed pad "+str(pad)}
		if not until_time(g,func():return g.sites[idx].done,1400):
			return {"error":"setup did not finish pad "+str(pad)}
	if not until_time(g,func():return g.bank(0)[1]>=70,3000):
		return {"error":"could not earn fifth barracks timber"}
	var cell:=Vector2i(49,-3)
	view.focus=view.where(cell)+Vector3(0.4,0,0)
	view.camera.size=31
	view.pan(Vector3.ZERO)
	view.refresh(0)
	var mask:Array=g.site_footprint("barracks",cell)
	var seen:=mask.filter(func(pos):return view.visible_now(pos)).size()
	if seen!=mask.size() or not is_instance_valid(view.get("expansion_marker")):
		return {"error":"fifth footprint or runtime marker unavailable"}
	var source:=int(g.outposts[nearest].stocks[1])
	var proof:Dictionary={"count":6,"worker":worker,"site":[cell.x,cell.y],"visible":seen,"mask":mask.size(),
		"bank":g.bank(0),"wood":p.deposited[1],"sites":g.sites.size(),"pledges":p.pledges,"stockLeft":g.stock[source].left,
		"ticks":g.ticks,"enemyAI":false}
	view.set_process(true)
	return proof
