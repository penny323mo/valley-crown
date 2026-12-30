extends "res://frontier_v19_civic_crossroads_timber_secure_composition_ai.gd"
## New fresh-only exact 1v1 controller. Keep shared V19 and all old codecs
## unchanged. Native model, map, fog and ordinary military doctrine remain.
const DuelModel=preload("res://frontier_v17_civic_crossroads_timber_match.gd")
const DuelGeometry=preload("res://frontier_v15_civic_crossroads_geometry.gd")
const Growth=preload("res://frontier_r90_duel_growth_policy.gd")
const GROWTH_POLICY:="vc-r90-exact-duel-concurrent-paid-economy/1"
var duel_growth=Growth.new()
func _lab_model(g)->bool:
	return g!=null and g.get_script()==DuelModel and g.players.size()==2 and g.open_identity==DuelModel.OPEN_MODEL_IDS[2] and g.map!=null and g.map.get_script()==DuelGeometry and g.map.width==197 and g.map.radius==98 and not g.map.hex and g.openlands_enabled() and g.roster_enabled() and g.satellite_enabled() and g.players[0].team==0 and g.players[1].team==1
func _worker_command(a:Dictionary)->Array:
	return [a.mode,a.job,a.phase,a.goal,a.cargo,a.work,a.cursor,a.pace]
func _growth_accepted(seat:int,action:String,target:int,_actor:int=-1):
	# Existing bounded observation only; no campaign/AI decision reads it.
	_record(seat,action,target)
func _economy(seat:int,p:Dictionary)->void:
	if not _selected(seat) or human_seat!=0 or seat!=1:return
	var g=match_state
	# Early hiring is a bounded parallel native commitment BEFORE routine
	# recruitment consumes every possible surplus. Parent economy still
	# runs exactly once even when the opening hire succeeds.
	var opening:Dictionary=_ordinary_goal(seat,p)
	var barracks:int=_owned_facility(seat,"barracks")
	if p.age!=1:duel_growth.note_skip(g,seat,"opening_age")
	elif barracks<0:duel_growth.note_skip(g,seat,"opening_barracks_not_started")
	elif opening.field<2:duel_growth.note_skip(g,seat,"opening_defence_floor",{"field":opening.field})
	elif _home_enemy(seat,p) or satellite_expeditions.has(seat) or retained_guards.has(seat):duel_growth.note_skip(g,seat,"opening_priority_threat")
	else:
		var actual:Dictionary=g.sites[barracks]
		if actual.hp<=0. or not g._visible(seat,actual.pos):duel_growth.note_skip(g,seat,"opening_facility_not_current")
		else:
			var critical:Dictionary=_reserve_need(seat,p,opening.field,_farm(p),g.siege_workshop(seat))
			var reserve:Array=opening.goal.duplicate()
			# Existing baseline asks for one hire only after field>=3.
			# The early hire itself fulfils that reserved hire, do not
			# double-charge a hypothetical second simultaneous hire.
			if critical.kind not in ["","hire"]:
				for k:int in 3:reserve[k]+=critical.cost[k]
			duel_growth.early_tick(g,seat,p,opening.field,reserve,Callable(self,"_growth_accepted"))
	var before:Array=g.bank(seat)
	var ready:int=p.worker_ready
	var sites:int=g.sites.size()
	var old_worker:Dictionary={}
	for id:int in p.worker_ids:
		old_worker[id]=_worker_command(g.people[id])
	# Actual inherited production, age, defense, market, farm, forestry,
	# visible flag and expedition/secure siege policy always runs first.
	super._economy(seat,p)
	if not _selected(seat) or before!=g.bank(seat) or ready!=p.worker_ready or sites!=g.sites.size():duel_growth.note_skip(g,seat,"late_inherited_commitment",{"before":before,"worker_ready_before":ready,"worker_ready_after":p.worker_ready,"sites_before":sites,"sites_after":g.sites.size()});return
	if _home_enemy(seat,p) or satellite_expeditions.has(seat) or retained_guards.has(seat):duel_growth.note_skip(g,seat,"late_priority_threat");return
	var ordinary:Dictionary=_ordinary_goal(seat,p)
	if p.age<2 or ordinary.field<4:duel_growth.note_skip(g,seat,"late_age_or_field",{"field":ordinary.field});return
	var reserve:Dictionary=_reserve_need(seat,p,ordinary.field,_farm(p),g.siege_workshop(seat))
	if reserve.kind!="" or (budget.has(seat) and budget[seat]!=[0,0,0]):duel_growth.note_skip(g,seat,"late_civic_or_military_reserve",{"kind":reserve.kind,"cost":reserve.cost,"budget":budget.get(seat,[0,0,0])});return
	var unchanged:Array=[]
	for id:int in _workers(seat,p):
		var a:Dictionary=g.people[id]
		if old_worker.has(id) and old_worker[id]==_worker_command(a):unchanged.append(id)
	# Preserve complete ordinary preferred recruit plus claim reserve.
	# Existing no-spend decision may optionally employ idle or grow an
	# economy only with genuine visible work/cap. No quota override.
	duel_growth.tick(g,seat,p,ordinary.field,ordinary.goal.duplicate(),unchanged,Callable(self,"_growth_accepted"))
