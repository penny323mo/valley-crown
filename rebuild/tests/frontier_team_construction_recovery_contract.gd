extends SceneTree
const Match=preload("res://frontier_team_match.gd")
const AI=preload("res://frontier_team_ai.gd")

func _initialize():call_deferred("run")

func advance(m:RefCounted,bots:RefCounted,count:int):
	for i in count:
		m.advance_ticks()
		bots.update()

func adjacent_paid_foundations(count:int,seat:int):
	var m=Match.new()
	assert(m.setup(count))
	var owner:Dictionary=m.players[seat]
	var first:int=owner.worker_ids[0]
	var second:int=owner.worker_ids[1]
	if count==6:
		var scout:int=owner.troop_ids[0]
		var overlook:Vector2i=m.map.rotate(Vector2i(35,0),seat)
		assert(m.order_move(seat,first,owner.entry) and m.order_move(seat,second,owner.entry))
		assert(m.order_move(seat,scout,overlook))
		while m.people[scout].pos!=overlook and m.ticks<150:m.advance_ticks()
		assert(m.people[scout].pos==overlook)
	# Fixed budget to exercise two fast orders, not an opening economy test.
	owner.bank[1]=140
	var a:Vector2i=m.map.rotate(Vector2i(35,-3) if count==4 else Vector2i(35,-6),seat)
	var b:Vector2i=m.map.rotate(Vector2i(35,2) if count==4 else Vector2i(37,-3),seat)
	assert(m.build_open(seat,first,"barracks",a) and m.bank(seat)[1]==70)
	var old_goal:Vector2i=m.people[first].goal
	assert(m.build_open(seat,second,"barracks",b) and m.bank(seat)[1]==0)
	assert(not m._free(old_goal))
	var alternate:Dictionary=m._search(m.people[first].pos,m.site_contact("barracks",a))
	assert(not alternate.is_empty() and alternate.goal!=old_goal)
	var occupied:Dictionary=m.blockers.duplicate()
	m.advance_ticks(400)
	assert(m.sites.size()==2 and m.sites[0].done and m.sites[1].done)
	assert(m.sites[0].builder==first and m.sites[1].builder==second and m.blockers==occupied)
	assert(m.sites[0].pos==a and m.sites[1].pos==b and m.sites[0].exit==alternate.goal)
	print("TEAM_ADJACENT_CONSTRUCTION %d seats owner=%d | old=%s alternate=%s | both paid sites completed" % [count,seat,old_goal,alternate.goal])

func run():
	for seat in [0,2]:adjacent_paid_foundations(4,seat)
	for seat in [0,3]:adjacent_paid_foundations(6,seat)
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
