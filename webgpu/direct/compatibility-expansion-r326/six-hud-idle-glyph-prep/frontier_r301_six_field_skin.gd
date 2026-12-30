extends "res://frontier_r126_native_field_skin.gd"
## Actual R191 native field instrument rail. Six exposes the existing
## worker cap as well as idle/queued counts, not a second economy UI.
func update_roster(v):
	if not is_instance_valid(roster) or v.sim==null or v.seat<0 or v.seat>=v.sim.players.size():return
	var g=v.sim
	var workers:int=g.worker_population(v.seat)
	var cap_workers:int=g.worker_cap(v.seat)
	var idle:=0;var troops:=0;var queued:=0
	for id:int in g.players[v.seat].worker_ids:
		if g.people.has(id) and g.people[id].hp>0. and g.people[id].mode=="idle":idle+=1
	for id:int in g.players[v.seat].troop_ids:
		if g.people.has(id) and g.people[id].hp>0.:troops+=1
	for site:Dictionary in g.sites:
		if site.owner==v.seat:queued+=site.queue.size()
	var cap:int=g.troop_cap(v.seat)
	var label:String="村%d/%d 待%d  軍%d/%d"%[workers,cap_workers,idle,troops+queued,cap]
	if roster.text!=label:roster.text=label
	roster_values={"actual_worker_count":workers,"actual_worker_cap":cap_workers,"actual_idle_worker_count":idle,"actual_living_troops":troops,"actual_paid_queued_troops":queued,"actual_used_troop_capacity":troops+queued,"actual_native_troop_cap":cap}
