extends SceneTree
## Future one-pass actual native scenario. This script does not inject
## bank, units, ages, HP, visibility, targets, or bypass the normal AI.
const Model=preload("res://frontier_r50_timber_reserved_contacts_candidate.gd")
const AI=preload("res://frontier_r51_spacing_ai.gd")
const LIMIT:=3600
func _initialize()->void:
	call_deferred("_run")
func _run()->void:
	var g=Model.new()
	if not g.setup_candidate():
		print("R76 HOLD exact candidate setup")
		quit(1);return
	var bot=AI.new(g,0,1)
	var births:Dictionary={}
	var new_ids:Dictionary={}
	var max_population:Dictionary={}
	var original:Dictionary={}
	var paid_house_ids:Dictionary={}
	var events:Array=[]
	var seen:Dictionary={}
	var bad:Array=[]
	for p:Dictionary in g.players:
		original[p.seat]=p.worker_ids.duplicate()
		max_population[p.seat]=g.worker_population(p.seat)
	for tick:int in LIMIT:
		bot.update()
		for e:Dictionary in bot.competitive_growth.receipts:
			var key:String="%s:%s:%s:%s" % [e.tick,e.seat,e.action,e.get("site",e.get("worker",-1))]
			if seen.has(key):continue
			seen[key]=true;events.append(e.duplicate(true))
			if e.seat==0 or e.seat>=g.players.size():bad.append("human or invalid seat")
			if e.action in ["paid_worker","paid_house"]:
				for k:int in 3:
					if e.before[k]-e.after[k]!=e.cost[k] or e.after[k]<e.reserve[k]:bad.append("payment/reserve")
				if e.action=="paid_worker":
					if e.cost!=g.WORKER_COST or e.population>=e.capacity or e.target<=e.population or e.ready<=e.tick:bad.append("worker contract")
					births[e.seat]={"ready":e.ready,"prior":g.players[e.seat].worker_ids.duplicate()}
				else:
					if e.cost!=g._building_spec("housing").cost or e.footprint!=9 or g.sites[e.site].owner!=e.seat or g.sites[e.site].kind!="housing":bad.append("house contract")
					paid_house_ids[e.site]=e.seat
			if e.action=="employment":
				if not g.people.has(e.worker) or g.people[e.worker].seat!=e.seat or e.native_mode!="gather" or e.native_job!=e.node:bad.append("employment contract")
		g.advance_ticks(1)
		for p:Dictionary in g.players:
			max_population[p.seat]=maxi(max_population[p.seat],g.worker_population(p.seat))
			if not births.has(p.seat) or g.ticks<births[p.seat].ready:continue
			for id:int in p.worker_ids:
				if id not in births[p.seat].prior:
					new_ids[id]=p.seat
			births.erase(p.seat)
		if not bad.is_empty() or g.winner>=0:break
	# Report actual housing separately: it is not claimed if the normal
	# match did not earn enough to purchase or finish one in this bound.
	var completed_houses:Array=[]
	for id:int in paid_house_ids:
		if g.sites[id].done and g.sites[id].hp>0.:
			completed_houses.append({"site":id,"seat":paid_house_ids[id],"cap":g.worker_cap(paid_house_ids[id])})
	var new_work:Array=[]
	for id:int in new_ids:
		var a:Dictionary=g.people[id]
		if a.hp>0. and a.mode=="gather" and a.job>=0:new_work.append({"id":id,"seat":new_ids[id],"node":a.job})
	var result:Dictionary={"schema":"vc-r76-competitive-growth-native/1","ticks":g.ticks,"map":g.open_identity,"seats":g.players.size(),"events":events,"max_population":max_population,"paid_new_worker_ids":new_ids,"living_employed_proven_now":new_work,"completed_paid_houses":completed_houses,"errors":bad,"housing_status":"PASS" if not completed_houses.is_empty() else "HOLD no actual completed paid house in bound","direct_state_fixture":false}
	var ok:bool=bad.is_empty() and not new_ids.is_empty() and not new_work.is_empty()
	result["pass"]=ok
	print("R76_ACTUAL "+JSON.stringify(result))
	quit(0 if ok else 1)
