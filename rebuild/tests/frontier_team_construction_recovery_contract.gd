extends SceneTree
const Match=preload("res://frontier_team_match.gd")
const AI=preload("res://frontier_team_ai.gd")

func _initialize():call_deferred("run")

func advance(m:RefCounted,bots:RefCounted,count:int):
	for i in count:
		m.advance_ticks()
		bots.update()

func run():
	var m=Match.new()
	assert(m.setup(6))
	# Pin deliberate conventional lumber orders for this hostile frontage drill.
	# Normal new-start economy is tested separately by the paid settlement stress.
	# The drill must not depend on whatever split default the game ships next.
	for starting in m.players:
		var cutter:int=starting.worker_ids[3]
		assert(m.gather(starting.seat,cutter,starting.stocks[1]))
	var bots=AI.new(m,0,1)
	advance(m,bots,35)
	var owner:Dictionary=m.players[0]
	var first:int=owner.worker_ids[0]
	var wood:int=m.bank(0)[1]
	assert(m.build(0,first,"barracks",0))
	assert(m.bank(0)[1]==wood-70)
	var sid:int=m.people[first].job
	var site:Dictionary=m.sites[sid]
	var initial_count=m.sites.size()
	var rival_worker:int=m.players[5].worker_ids[0]
	assert(not m.resume_construction(5,rival_worker,sid))
	assert(not m.resume_construction(0,owner.worker_ids[2],sid))
	while m.people[first].hp>0.0 and m.ticks<220:advance(m,bots,1)
	assert(m.people[first].hp==0.0 and not site.done and site.remaining>0.0)
	var death_tick:int=m.ticks
	var lost_remaining:float=site.remaining
	advance(m,bots,6)
	assert(is_equal_approx(site.remaining,lost_remaining),"Dead builder cannot process unfinished work")
	assert(site.pos==m.map.seats[0].yards[0] and 0 in owner.pledges)
	assert(not m.resume_construction(0,first,sid))
	assert(not m.resume_construction(0,owner.troop_ids[0],sid))
	assert(not m.resume_construction(0,owner.worker_ids[2],-1))
	var new_builders:Array[int]=[]
	while not site.done and m.winner<0 and m.ticks<350:
		for id in owner.worker_ids:
			var before:=m.bank(0)
			var remaining:float=site.remaining
			if not m.resume_construction(0,id,sid):continue
			assert(m.bank(0)==before,"Resume must not charge another fee")
			assert(is_equal_approx(site.remaining,remaining),"Resume preserves exact work already done")
			assert(site.builder==id and m.people[id].job==sid)
			new_builders.append(id)
			break
		advance(m,bots,1)
	assert(new_builders.size()>0 and site.done and site.remaining==0.0)
	assert(site==m.sites[sid] and site.pos==m.map.seats[0].yards[0])
	assert(m.sites.size()>=initial_count and owner.pledges.count(0)==1)
	assert(not m.resume_construction(0,owner.worker_ids[2],sid))
	assert(m.map.can_walk(site.exit) and not m.blockers.has(site.exit))
	print("TEAM_CONSTRUCTION_RECOVERY 6 seats | initial builder fell tick=%d remaining=%.1fs | replacements=%s | same pad completion tick=%d | no second charge" % [death_tick,lost_remaining,new_builders,m.ticks])
	quit()
