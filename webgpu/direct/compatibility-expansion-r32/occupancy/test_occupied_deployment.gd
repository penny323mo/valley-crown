extends SceneTree
const Match=preload("res://frontier_team_match.gd")
var checks:=0
var failures:Array[String]=[]
func _initialize():call_deferred("run")
func expect(ok:bool,message:String)->bool:
	checks+=1
	if not ok:failures.append(message)
	return ok
func until(g:RefCounted,condition:Callable,steps:int)->bool:
	for i in steps:
		if condition.call():return true
		g.advance_ticks()
	return condition.call()
func live_cells(g:RefCounted)->Dictionary:
	var cells:Dictionary={}
	for a:Dictionary in g.people.values():
		if a.hp>0.0:cells[a.pos]=true
	return cells
func run_case(count:int):
	var g:=Match.new()
	if not expect(g.setup(count),str(count)+": setup"):return
	var label: String="%dP %s" % [count,"hex" if g.map.hex else "square"]
	var player:Dictionary=g.players[0]
	var worker:int=player.worker_ids[0]
	if not expect(g.build(0,worker,"barracks",0),label+": actual paid build accepted"):return
	if not expect(until(g,func():return g.sites[0].done,1200),label+": actual build completes"):return
	var site:Dictionary=g.sites[0]
	var preferred:Dictionary=g.facility_deployment(site)
	if not expect(not preferred.is_empty(),label+": baseline contact"):return
	# Controlled occupancy fixture: stand idle builder at exact preferred
	# contact (unless already there naturally). No production code writes him.
	g.people[worker].pos=preferred.cell
	g.people[worker].goal=preferred.cell
	g.people[worker].mode="idle"
	# Fixed bank is deliberate test funding, not simulated income.
	player.bank=[200,200,200]
	var before:Array=g.bank(0)
	var initial:int=player.troop_ids.size()
	var builder:Dictionary=g.people[worker].duplicate(true)
	if not expect(g.train(0,0,"spear"),label+": paid spear accepted"):return
	var paid:Array=g.bank(0)
	expect(paid==[before[0]-30,before[1]-20,before[2]],label+": exact debit F30 W20")
	# Step only authoritative production until ready; isolate occupancy from
	# worker/combat motion. No fabricated success or skipped queue mutation.
	var free_target:Dictionary=g.facility_deployment(site,live_cells(g))
	if not expect(not free_target.is_empty() and free_target.cell!=preferred.cell,label+": occupied exit filtered"):return
	var rally:Vector2i=player.entry
	if not g._free(rally) or not g._visible(0,rally) or not g._deployment_routes().has(rally):
		for c:Vector2i in g.site_contact(site.kind,site.pos,site.get("legacy_pad",false)):
			if c!=free_target.cell and g._free(c) and g._visible(0,c) and g._deployment_routes().has(c):
				rally=c
				break
	if not expect(g.set_rally(0,0,rally),label+": visible rally accepted"):return
	for i in range(200):
		g.ticks+=1
		g._train_tick()
		if site.queue.is_empty():break
	if not expect(player.troop_ids.size()==initial+1 and site.queue.is_empty(),label+": exactly one paid spawn"):return
	var spawned:Dictionary=g.people[player.troop_ids.back()]
	expect(spawned.pos==free_target.cell and spawned.pos!=preferred.cell,label+": new actor on deterministic alternate")
	expect(g.people[worker]==builder,label+": builder unchanged, no forced move")
	expect(g.bank(0)==paid,label+": no second debit")
	expect(spawned.mode=="move" and spawned.goal==rally,label+": native rally retained")
	expect(g.facility_deployment(site)==preferred,label+": exploratory chooser unchanged")
	# Reveal and fill every physically reachable contact using synthetic
	# living actors. Leave all terrain and deployment routes untouched.
	var eligible:Array[Vector2i]=[]
	var occupied:=live_cells(g)
	for c:Vector2i in g.site_contact(site.kind,site.pos,site.get("legacy_pad",false)):
		if not g._deployment_routes().has(c):continue
		eligible.append(c)
		if not occupied.has(c):
			var id:int=g._spawn(1,"worker",c)
			occupied[c]=true
	expect(not eligible.is_empty() and g.facility_deployment(site,occupied).is_empty(),label+": all legal exits occupied")
	if not expect(g.train(0,0,"spear"),label+": blocked paid order accepted"):return
	var blocked_paid:Array=g.bank(0)
	var prior_population:int=player.troop_ids.size()
	for i in range(200):
		g.ticks+=1
		g._train_tick()
		if site.queue[0].left==0.0:break
	if not expect(site.queue.size()==1 and site.queue[0].left==0.0 and player.troop_ids.size()==prior_population,label+": paid queue retained and no spawn when full"):return
	var retry:int=site.queue[0].retry_at
	expect(retry==g.ticks+10,label+": bounded ten-tick retry")
	# Remove occupancy only from one contact by marking its actor dead. Dead
	# actors must not prevent deployment; other live contacts stay occupied.
	var reopened:Vector2i=eligible[0]
	for a:Dictionary in g.people.values():
		if a.pos==reopened:a.hp=0.0
	while g.ticks<retry-1:
		g.ticks+=1
		g._train_tick()
	if not expect(player.troop_ids.size()==prior_population and site.queue[0].retry_at==retry,label+": no early attempt"):return
	g.ticks+=1
	g._train_tick()
	if not expect(site.queue.is_empty() and player.troop_ids.size()==prior_population+1,label+": reopened contact spawns on retry"):return
	var recovered:Dictionary=g.people[player.troop_ids.back()]
	expect(recovered.pos==reopened,label+": formerly occupied contact reused")
	expect(g.bank(0)==blocked_paid,label+": retry didn't charge")
	# Same-tick adversarial fixture: two due paid queues deliberately share
	# identical legal contact geometry, forcing the second to avoid the
	# just-spawned cell. This is not a claim about ordinary placement.
	for a:Dictionary in g.people.values():
		if a.pos in eligible:a.hp=0.0
	var second:=site.duplicate(true)
	second.queue=[]
	g.sites.append(second)
	if not expect(g.train(0,0,"spear") and g.train(0,1,"spear"),label+": both fixture queues paid"):return
	var simultaneous_bank:Array=g.bank(0)
	site.queue[0].left=0.0
	second.queue[0].left=0.0
	var pre_simultaneous:int=player.troop_ids.size()
	g.ticks+=1
	g._train_tick()
	if not expect(site.queue.is_empty() and second.queue.is_empty() and player.troop_ids.size()==pre_simultaneous+2,label+": both same-tick jobs deploy"):return
	var first_new:Dictionary=g.people[player.troop_ids[pre_simultaneous]]
	var second_new:Dictionary=g.people[player.troop_ids[pre_simultaneous+1]]
	expect(first_new.pos!=second_new.pos,label+": same tick reservations avoid overlap")
	expect(g.bank(0)==simultaneous_bank,label+": same tick no extra debit")
	print(label+" preferred="+str(preferred.cell)+" alternate="+str(spawned.pos)+" retry="+str(reopened)+" same tick="+str(first_new.pos)+"/"+str(second_new.pos))
func run():
	for count in [4,6]:run_case(count)
	print("R32_OCCUPANCY checks=",checks," failures=",failures.size())
	for message in failures:printerr(message)
	quit(1 if not failures.is_empty() else 0)
