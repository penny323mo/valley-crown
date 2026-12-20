extends SceneTree
const Match=preload("res://frontier_team_match.gd")
func _initialize():call_deferred("run")
func until(g:RefCounted,condition:Callable,steps:int)->bool:
	for i in steps:
		if condition.call():return true
		g.advance_ticks()
	return condition.call()
func run_case(count:int)->bool:
	var g:=Match.new()
	if not g.setup(count):return false
	var player:Dictionary=g.players[0]
	if not g.build(0,player.worker_ids[0],"barracks",0):return false
	if not until(g,func():return g.sites[0].done and g.bank(0)[1]>=20,1200):return false
	var site:Dictionary=g.sites[0]
	var initial_count:int=player.troop_ids.size()
	var baseline:Array=g.bank(0)
	if not g.train(0,0,"spear"):return false
	if g.bank(0)[1]!=baseline[1]-20:return false
	# Adversarial geometry fixture: ordinary reserved placement cannot seal
	# this exact ring. Inject only map obstruction, never actors or money.
	var ring:Array=g.map.area(site.pos,g.map.yard_radius+1).filter(func(c):return g.map.distance(c-site.pos)==g.map.yard_radius+1 and g._free(c))
	if ring.is_empty():return false
	for p in ring:g.blockers[p]=true
	g.blockers[player.entry]=true
	g.deployment_dirty=true
	g.advance_ticks(75)
	if player.troop_ids.size()!=initial_count or site.queue.size()!=1 or site.queue[0].left!=0.0:return false
	if g.deployment_dirty or int(site.queue[0].retry_at)<=g.ticks:return false
	var retry:int=site.queue[0].retry_at
	g.advance_ticks(retry-g.ticks-1)
	if site.queue[0].retry_at!=retry or site.queue[0].left!=0.0:return false
	# A now-open exterior must allow the already-paid troop out even though
	# its owner's entry stays blocked; job identity and purpose unchanged.
	for p in ring:g.blockers.erase(p)
	g.deployment_dirty=true
	var paid_bank:Array=g.bank(0)
	var paid_deposits:Array=player.deposited.duplicate()
	if not until(g,func():return player.troop_ids.size()==initial_count+1,12):return false
	if g._free(player.entry) or not site.queue.is_empty():return false
	for k in paid_bank.size():
		if g.bank(0)[k]!=paid_bank[k]+player.deposited[k]-paid_deposits[k]:return false
	var spawned:Dictionary=g.people[player.troop_ids.back()]
	return spawned.kind=="spear" and spawned.pos==g.facility_deployment(site).cell and g._free(spawned.pos)
func run():
	for count in [4,6]:
		if not run_case(count):
			printerr("TEAM_DEPLOYMENT failed on %d" % count)
			quit(1)
			return
	print("TEAM_DEPLOYMENT passed 4/6: paid, sealed wait with clamped ETA and bounded retry, recovered while home stayed blocked")
	quit()
