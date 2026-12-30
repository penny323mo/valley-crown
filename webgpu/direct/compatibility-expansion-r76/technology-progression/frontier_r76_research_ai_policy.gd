extends RefCounted
## Conservative optional last-priority military research. Only the exact
## R51 derived controller calls this after inherited real paid economy.
## Never changes bank, time, tiers or queue directly.
static func consider(bot,seat:int,p:Dictionary,before:Array,ordinary_reserve:Array)->bool:
	var g=bot.match_state
	if not g.r76_research_scope() or not bot._selected(seat) or seat==bot.human_seat or p.age<2 or g.bank(seat)!=before or bot._home_enemy(seat,p):return false
	if p.age_ready>0 or p.guild_ready>0 or bot.satellite_expeditions.has(seat) or bot.retained_guards.has(seat) or bot.tactical_reform.plans.has(seat):return false
	if bot.budget.has(seat) and bot.budget[seat]!=[0,0,0]:return false
	var field:=0
	var infantry:=0
	var cavalry:=0
	for id:int in p.troop_ids:
		var a:Dictionary=g.people[id]
		if a.hp<=0.0:continue
		field+=1
		if a.kind in ["spear","bow","armour"]:infantry+=1
		elif a.kind=="horse":cavalry+=1
	if field<6:return false
	# Preserve existing strategic reserve; no new claim, age, farm,
	# workshop or emergency reinforcement money redirected.
	var reserve:Dictionary=bot._reserve_need(seat,p,field,bot._farm(p),g.siege_workshop(seat))
	if reserve.get("kind","")!="":return false
	var margin:Array=[80,80,40]
	if ordinary_reserve.size()!=3:return false
	for i:int in 3:margin[i]=maxi(margin[i],int(ordinary_reserve[i]))
	var kinds:Array=["stable","barracks"] if cavalry>=3 and cavalry>infantry else ["barracks","stable"]
	for kind:String in kinds:
		if kind=="stable" and cavalry<2:continue
		if kind=="barracks" and infantry<4:continue
		var site:int=bot._owned_facility(seat,kind)
		var row:Dictionary=g.r76_research_offer(seat,site)
		if row.is_empty() or not row.get("available",false):continue
		if not range(3).all(func(i):return before[i]>=int(row.cost[i])+int(margin[i])):continue
		if not g.r76_begin_research(seat,site):continue
		bot._op_record(seat,"paid_military_research",site)
		return true
	return false
