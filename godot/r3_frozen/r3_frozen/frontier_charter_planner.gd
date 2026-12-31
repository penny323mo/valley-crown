extends RefCounted
## Separate actual paid optional charter adviser. Never reads opponent
## economy, hidden troop state, hidden ownership or hidden buildings.
var receipts:Array=[]
var completed:Array=[]
var seen:Dictionary={}
var reasons:Dictionary={}
func _note(seat:int,why:String):
	var row:Dictionary=reasons.get(seat,{})
	row[why]=row.get(why,0)+1
	reasons[seat]=row
func _sum(a:Array,b:Array)->Array:return [a[0]+b[0],a[1]+b[1],a[2]+b[2]]
func _choice(g,seat:int,p:Dictionary)->String:
	var actual_paid:int=maxi(0,p.troop_ids.size()-2)
	var queued:=0
	var farmers:=0
	for s:Dictionary in g.sites:
		if s.owner==seat and s.done and s.get("hp",1.0)>0 and s.kind in ["barracks","stable","siege_workshop"]:queued+=s.queue.size()
	for id:int in p.worker_ids:
		var w:Dictionary=g.people[id]
		if w.hp>0 and w.mode=="gather" and w.job>=0 and g.stock[w.job].owner==seat and g.stock[w.job].has("farm_site"):farmers+=1
	# Actual sustained own crop makes agriculture meaningful. Actual paid
	# army/queue and sufficient food justify production instead; no seat
	# bias and no guessed hostile economy.
	if p.bank[0]>=120 and actual_paid+queued>=4:return "military"
	if p.crop_delivered>=24 and farmers>0:return "economy"
	if actual_paid+queued>=4:return "military"
	return ""
func consider(bot,seat:int,p:Dictionary):
	var g=bot.match_state
	if g.economy_profile!="grand_estates_realm_charter" or not g.charter_enabled() or not g._can_order(seat):return
	var st:Dictionary=g.charter_own_state(seat)
	if st.choice!="":
		if seen.get(seat,"")!=st.choice:
			seen[seat]=st.choice
			completed.append({"seat":seat,"tick":g.ticks,"choice":st.choice,"crop":p.crop_delivered,"troops":p.troop_ids.size()})
		_note(seat,"completed");return
	if st.pending!="":_note(seat,"pending");return
	# Do not compete with earned age technology or visible urgent defense.
	if p.age!=3:_note(seat,"age_priority");return
	if bot._home_enemy(seat,p):_note(seat,"urgent_home");return
	var force:Dictionary=bot._current_force(seat,p)
	var field:int=force.spear+force.bow+force.horse+force.armour
	if field<4 or force.spear<1 or force.bow<1:_note(seat,"ordinary_mixed_defense");return
	var farm:int=bot._farm(p);var workshop:int=g.siege_workshop(seat)
	var critical:Dictionary=bot._reserve_need(seat,p,field,farm,workshop)
	if critical.kind!="":_note(seat,"critical_"+critical.kind);return
	var choice:=_choice(g,seat,p)
	if choice=="":_note(seat,"no_observed_economic_or_production_need");return
	var defense:Array=g.UNIT.spear.cost
	var market:int=bot._owned_facility(seat,"market")
	if market<0:
		var total:Array=_sum(_sum(g.MARKET_SPEC.cost,g.CHARTER_COST),defense)
		if not bot._afford(p,total):_note(seat,"full_market_research_defense_fee");return
		var before:Array=g.bank(seat)
		var site:int=bot._plot(seat,p,"market")
		if site<0:_note(seat,"no_visible_legal_site");return
		bot._civic(seat,"charter_market",site)
		receipts.append({"tick":g.ticks,"seat":seat,"kind":"market","site":site,"before":before,"after":g.bank(seat),"choice_intent":choice,"age":p.age,"field":field,"crop":p.crop_delivered})
		return
	var site:Dictionary=g.sites[market]
	if not site.done or not g._visible(seat,site.pos) or not site.market_order.is_empty():_note(seat,"market_not_ready");return
	if not bot._afford(p,g.CHARTER_COST,defense):_note(seat,"research_defense_fee");return
	var before:Array=g.bank(seat)
	if not g.begin_charter(seat,market,choice):_note(seat,"normal_command_rejected");return
	bot._civic(seat,"charter_"+choice,market)
	receipts.append({"tick":g.ticks,"seat":seat,"kind":choice,"site":market,"before":before,"after":g.bank(seat),"age":p.age,"field":field,"crop":p.crop_delivered,"paid_troops":maxi(0,p.troop_ids.size()-2),"food":before[0]})
