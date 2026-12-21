extends SceneTree
var errors:=0
var checks:=0
const PLACE=Vector3(-9.337879,0.0,0.728788)
func _initialize():call_deferred("go")
func need(x:bool,msg:String)->bool:
	checks+=1
	if not x:errors+=1;printerr("FAIL ",msg)
	return x
func touch(v,p:Vector2):
	var e:=InputEventScreenTouch.new()
	e.index=0;e.position=p;e.pressed=true
	v._unhandled_input(e)
	e.pressed=false
	v._unhandled_input(e)
func condition(v,plot:Vector3)->String:
	var banks:Array=v.m.sides[0].bank
	var stock:Array=v.m.site_state[0].stock
	var walk:PackedVector2Array=v.route_grid.route(v.Match.SITES[0],v.board(plot))
	return JSON.stringify({"match_seconds":v.m.now,"bank":banks,"stock":stock,"fog":v.scout.cells.hex_encode().sha256_text(),"known":v.known_stock[0],"walk":str(walk),"camera":[str(v.camera.position),str(v.camera.rotation),v.camera.size]})
func go():
	root.size=Vector2i(844,390)
	var v=load("res://realm.tscn").instantiate()
	root.add_child(v)
	v.set_process(false)
	v.begin("riders")
	v.m.ai_enabled=false
	var plot:=PLACE
	var stock:Dictionary=v.m.site_state[0]
	var before:float=stock.stock[1]
	var walk:PackedVector2Array=v.route_grid.route(v.Match.SITES[0],v.board(plot))
	var ground:Vector3=v.field(v.labor.gathering_point(0,0,1))
	if not need(v.resource_views[0][1].visible and before==95 and plot.distance_to(ground)<1.52 and v.scout.state(v.board(plot))==v.Scout.VISIBLE and not v.clear_plot(plot,"barracks"),"exact live own grove blocks but is full and known"):quit(1);return
	v.arm_building("barracks")
	var target:Vector2=v.camera.unproject_position(plot)
	var actual:Vector3=v.position_from_pixel(target)
	need(actual.distance_to(plot)<0.15 and actual.distance_to(ground)<1.52,"actual touched ground is same adjacent grove clearing")
	print("TAP_COORD ",target," desired=",plot," intersect=",actual)
	var live_bank:float=v.m.sides[0].bank[1]
	touch(v,target)
	need(v.placement and is_equal_approx(live_bank,v.m.sides[0].bank[1]) and v.building_jobs.is_empty(),"original touch rejects live grove without charge")
	v.cancel_construction_preview()
	for i in range(793):
		v.m.step(.05)
		v.economy_tick(.05)
		v.scan_front(.05)
	v.scan_front(0,true)
	v.refresh_hud()
	if not need(stock.stock[1]<=0.001 and v.known_stock[0][1]<=0.001 and not v.resource_views[0][1].visible,"real initial wood naturally depleted, observed, art absent at tick 793"):quit(1);return
	need(v.route_grid.route(v.Match.SITES[0],v.board(plot))==walk,"same movement route before/after")
	need(v.clear_plot(plot,"barracks",1)==false,"enemy planning still has fixed own player anchor")
	need(not v.clear_plot(v.field(v.Match.SITES[0]),"barracks"),"keep exclusion still blocks")
	need(not v.clear_plot(v.field(Vector2(455,296)),"stable"),"water exclusion still blocks")
	var live_iron:Vector3=v.field(v.labor.gathering_point(0,0,2))
	need(not v.clear_plot(live_iron,"barracks"),"other stock obstacle still blocks")
	var non_self_wood:Vector3=v.field(v.labor.gathering_point(1,4,1))
	need(not v.clear_plot(non_self_wood,"barracks"),"enemy wood remains protected")
	# Retreat vision without erasing explored history. This is a bounded
	# negative fixture and ordinary vision is restored before actual purchase.
	v.scout.step(0,[],true)
	need(v.scout.state(v.board(plot))==v.Scout.EXPLORED and not v.clear_plot(plot,"barracks"),"refuse last-known exhausted but not currently observed")
	var remembered_bank:float=v.m.sides[0].bank[1]
	v.arm_building("barracks");touch(v,target)
	need(v.building_jobs.is_empty() and is_equal_approx(remembered_bank,v.m.sides[0].bank[1]),"known but off-sight tap cannot pay via now hidden grove")
	v.cancel_construction_preview()
	v.scan_front(0,true);v.refresh_hud()
	# Re-adding an independent overlapping obstacle must still decline.
	v.obstacles.append(ground)
	need(not v.clear_plot(plot,"barracks"),"other obstacle at identical position not accidentally removed")
	v.obstacles.pop_back()
	var last_known:float=v.known_stock[0][1]
	v.known_stock[0][1]=1.0
	need(not v.clear_plot(plot,"barracks"),"no rumor or unseen authoritative depleted counter")
	v.known_stock[0][1]=last_known
	var key:int=stock.owner
	stock.owner=1
	need(not v.clear_plot(plot,"barracks"),"no stale ownership override")
	stock.owner=key
	need(v.clear_plot(plot,"barracks"),"fully observed own exhausted wood leaves usable plot")
	var before_bank:float=v.m.sides[0].bank[1]
	v.draw_units();v.draw_labor();v.refresh_hud()
	v.arm_building("barracks")
	v.refresh_hud()
	print("REALM_GROVE_PRE ",condition(v,plot))
	touch(v,target)
	var debit:float=before_bank-v.m.sides[0].bank[1]
	if not need(v.building_jobs.size()==1 and not v.placement and absf(debit-70.0)<0.001,"touch paid original 70 once"):quit(1);return
	var job:Dictionary=v.building_jobs[0]
	need(job.position.distance_to(actual)<0.002 and job.remaining==19.0 and job.team==0,"same expected plot, real worker project")
	need(not v.clear_plot(plot,"barracks"),"paid construction footprint occupied")
	v.refresh_hud()
	print("REALM_GROVE_TAP ",condition(v,plot)," debit=",debit," jobs=",v.building_jobs.size()," hint=",v.hint)
	var completion_tick:=-1
	for i in 500:
		v.m.step(.05)
		v.economy_tick(.05)
		v.scan_front(.05)
		if v.building_jobs.is_empty() and v.facilities.has("barracks") and completion_tick<0:completion_tick=i+1
	v.scan_front(0,true)
	v.draw_units();v.draw_labor();v.refresh_hud()
	need(v.building_jobs.is_empty() and v.facilities.has("barracks"),"ordinary construction worker completes without extra debit")
	if v.facilities.has("barracks"):need(v.facilities.barracks[0].distance_to(actual)<0.002,"completed same exact paid point")
	print("REALM_GROVE_FINISH ",condition(v,plot)," finish_tick=",completion_tick," finished=",v.facilities.has("barracks"))
	# A fresh game must restore load and exact original blockage.
	v.begin("riders")
	need(v.m.site_state[0].stock[1]==95 and not v.clear_plot(plot,"barracks") and v.building_jobs.is_empty(),"restart starts with restored active grove")
	print("REALM_GROVE_CHECKS ",checks," failures=",errors)
	quit(1 if errors>0 else 0)
