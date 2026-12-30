extends "res://frontier_v36_civic_crossroads_food_access_ai.gd"
## The existing paid strategic controller with an explicit new model fence.
## Original target policy, timing, model resource access and fairness remain unchanged.
const ParallelModel=preload("res://frontier_v45_civic_parallel_fronts_match_candidate.gd")
func _lab_model(g)->bool:
	return g!=null and g.get_script()==ParallelModel and g.players.size()==6 and g.open_identity==ParallelModel.PARALLEL_MODEL_ID and g.openlands_enabled() and g.roster_enabled() and g.satellite_enabled()

## R135: Six-player bots have the inherited fixed eight-worker civic goal,
## whereas the qualified four-player controller also has surplus economy.
## Extend the exact six model only. The original controller acts first;
## one bounded optional real paid housing/hiring/employment decision may
## consume genuine surplus without stealing the standing military reserve.
const ParallelGrowth=preload("res://frontier_r135_parallel_growth.gd")
var parallel_growth=ParallelGrowth.new()

func _economy(seat:int,p:Dictionary)->void:
	var g=match_state
	var before:Array=g.bank(seat)
	var worker_before:Dictionary={}
	var site_count:int=g.sites.size()
	var ready_before:int=p.worker_ready
	if _selected(seat):
		for id:int in p.worker_ids:
			var a:Dictionary=g.people[id]
			worker_before[id]=[a.mode,a.job,a.phase,a.goal,a.cargo,a.work,a.cursor,a.pace]
	super._economy(seat,p)
	if not _selected(seat) or before!=g.bank(seat) or site_count!=g.sites.size() or ready_before!=p.worker_ready:return
	if g.map.get_script()!=ParallelModel.ParallelMap or g.map.width!=337 or not g.map.hex:return
	if p.age<2 or p.age_ready>0 or p.guild_ready>0 or _home_enemy(seat,p):return
	if satellite_expeditions.has(seat) or retained_guards.has(seat):return
	var ordinary:Dictionary=_ordinary_goal(seat,p)
	if ordinary.field<4:return
	var reserve:Dictionary=_reserve_need(seat,p,ordinary.field,_farm(p),g.siege_workshop(seat))
	if reserve.kind!="" or (budget.has(seat) and budget[seat]!=[0,0,0]):return
	# The native force's preferred next paid ordinary recruit AND claim
	# costs are reserved even if the inherited queue was busy.
	var surplus_reserve:Array=ordinary.goal.duplicate()
	var unchanged:Array=[]
	for id:int in _workers(seat,p):
		var a:Dictionary=g.people[id]
		if worker_before.get(id,[])==[a.mode,a.job,a.phase,a.goal,a.cargo,a.work,a.cursor,a.pace]:
			unchanged.append(id)
	parallel_growth.tick(g,seat,p,ordinary.field,surplus_reserve,unchanged,Callable(self,"_op_record"))
