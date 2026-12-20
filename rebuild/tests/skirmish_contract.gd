extends SceneTree
const Match=preload("res://skirmish.gd")
var count=0
var failed=0
func check(value:bool,label:String):
	count+=1
	if not value:
		printerr(label)
		failed+=1
func _initialize():call_deferred("run")
func elapsed(m,seconds:int):
	for i in seconds*20:m.step(0.05)
func run():
	var m=Match.new();m.ai_enabled=false
	var bank=m.bank(0)
	check(not m.enqueue(0,"horse") and m.bank(0)==bank,"locked horse cannot charge")
	check(m.enqueue(0,"spear"),"funded training")
	check(m.bank(0)==[45.0,55.0,18.0],"pay exactly once")
	elapsed(m,5);check(m.troops.is_empty(),"training not instant")
	elapsed(m,2);check(m.troops.size()==1,"training completes")
	check(not m.set_workers(0,[5,2,0]),"reject duplicate assigned workers")
	check(m.set_workers(0,[2,2,1]),"accept exactly five assigned workers")
	check(not m.expand(0,1),"no remote claim")
	m.order(0,Match.SITES[1]);elapsed(m,10)
	check(m.expand(0,1),"units secure first expansion")
	check(not m.expand(0,1),"cannot pay twice for owned camp")
	m.site_state[0].stock[1]=0.0
	var before=m.site_state[1].stock[1]
	elapsed(m,1);check(m.site_state[1].stock[1]<before,"expansion feeds economy after home is exhausted")
	check(m.damage("spear","horse")>m.damage("spear","bow") and m.damage("bow","spear")>m.damage("bow","horse") and m.damage("horse","bow")>m.damage("horse","spear"),"counter triangle")
	var a=Match.new();elapsed(a,90)
	check(a.serial>0 and a.troops.any(func(u):return u.team==1),"AI creates real units")
	check(a.site_state[3].owner==1,"AI expands")
	var v=Match.new();v.ai_enabled=false
	for i in 6:v.spawn(0,"spear")
	v.order(0,Match.SITES[4]);elapsed(v,75)
	check(v.winner==0,"ordinary army can destroy opposing keep")
	var cavalry=Match.new("riders");cavalry.ai_enabled=false
	check(cavalry.sides[0].age==1 and cavalry.enqueue(0,"horse"),"Ash Riders can open with mounted unit")
	check(cavalry.bank(0)==[32.0,63.0,3.0],"early rider pays faction cost")
	elapsed(cavalry,8)
	check(cavalry.troops.size()==1 and cavalry.troops[0].kind=="horse","first mounted order completes in Age I")
	check(cavalry.faction(0).camp[1]>m.faction(0).camp[1] and cavalry.faction(0).camp_hp<m.faction(0).camp_hp,"territory faction has stronger and cheaper camps")
	var h=Match.new();h.ai_enabled=false
	h.enqueue(0,"spear")
	h.order(0,Match.SITES[1]);elapsed(h,15)
	check(h.expand(0,1),"territory route secures first site through normal orders")
	h.order(0,Match.SITES[2]);elapsed(h,17)
	check(h.expand(0,2) and h.frontier_count(0)==2,"territory route secures second site through normal orders")
	elapsed(h,119);check(h.winner==-1 and h.territory_hold[0]>=118.0,"no early victory")
	elapsed(h,2);check(h.winner==0 and h.victory_reason=="territory" and h.sides[1].hp==820.0,"holding frontier wins without damaging the keep")
	var reset=Match.new();reset.ai_enabled=false
	reset.site_state[1].owner=0;reset.site_state[2].owner=0
	elapsed(reset,35);reset.site_state[1].owner=-1
	elapsed(reset,1);check(reset.territory_hold[0]==0.0,"losing a camp resets the continuous hold")
	var defend=Match.new();defend.ai_enabled=false
	for i in 3:defend.spawn(1,"bow")
	defend.order(1,Match.SITES[2])
	defend.spawn(0,"spear")
	var raider=defend.troops[-1]
	raider.pos=Match.SITES[4]-Vector2(132,0)
	defend.order(0,Match.SITES[4])
	defend.enemy()
	check(defend.enemy_home_defense and defend.sides[1].rally.distance_to(Match.SITES[4])<50.0,"AI recalls defenders against an approaching keep raid")
	raider.pos=Match.SITES[1];defend.order(0,Match.SITES[1]);defend.enemy()
	check(not defend.enemy_home_defense,"AI ends recall after threat moves away")
	raider.pos=Match.SITES[4]-Vector2(190,0)
	defend.order(0,Match.SITES[4])
	defend.enemy()
	check(not defend.enemy_home_defense,"AI cannot recall defenders based on the enemy's future move order")
	var scouting=Match.new("riders");scouting.ai_enabled=false
	scouting.spawn(0,"spear")
	var hidden_spear=scouting.troops[0]
	hidden_spear.pos=Vector2(310,189)
	scouting.site_state[1].owner=0
	scouting.site_state[2].owner=0
	scouting.enemy()
	check(scouting.sides[1].queue.size()==1 and scouting.sides[1].queue[0].kind=="spear","opening spear does not pre-counter an unseen opposing spear")
	check(not scouting.enemy_seen_sites.has(1) and not scouting.enemy_seen_sites.has(2),"unseen hostile camp ownership never enters territorial plans")
	scouting.sides[1].queue.clear()
	scouting.sides[1].bank=[75.0,80.0,18.0]
	scouting.spawn(1,"spear");scouting.troops[-1].pos=Vector2(380,189)
	scouting.enemy()
	check(scouting.sides[1].queue.size()==1 and scouting.sides[1].queue[0].kind=="bow","genuine scouting contact lets the AI recruit a bow counter")

	var split=Match.new("riders");split.ai_enabled=false
	split.spawn(0,"horse");split.spawn(0,"bow");split.spawn(1,"spear")
	var detachment=split.troops[0];var rear=split.troops[1];var threat=split.troops[2]
	detachment.pos=Vector2(450,248);rear.pos=Vector2(352,104);threat.pos=Vector2(464,248)
	threat.goal=threat.pos;rear.goal=rear.pos
	var original_rally:Vector2=split.sides[0].rally
	split.order(0,Vector2(350,248),[detachment.id],true)
	var outgoing_hp:float=threat.hp
	split.step(0.05)
	check(detachment.pos.x<450.0 and threat.hp==outgoing_hp and detachment.hp<116.0,"withdrawal moves out of melee, does not attack, remains vulnerable")
	check(rear.goal==Vector2(352,104) and split.sides[0].rally==original_rally,"detachment order leaves rear group and reinforcement rally alone")
	elapsed(split,3)
	check(not detachment.disengage and detachment.pos.x<350.0,"withdrawal ends at destination")
	var lanes=Match.new("riders");lanes.ai_enabled=false;lanes.external_labor=true
	var barracks=Vector2(140,194);var stable=Vector2(121,336)
	lanes.production_gate=func(_team,kind):return stable if kind=="horse" else barracks
	lanes.sides[0].bank=[150.0,140.0,30.0]
	check(lanes.enqueue(0,"spear") and lanes.enqueue(0,"bow") and lanes.enqueue(0,"horse"),"training deducts resources and records physical origin")
	check(lanes.bank(0)==[57.0,70.0,15.0] and lanes.active_production(0).map(func(j):return j.kind)==["spear","horse"],"barracks and stable active at once; bow queues behind spear")
	elapsed(lanes,6)
	check(lanes.troops.size()==1 and lanes.troops[0].kind=="spear" and lanes.sides[0].queue[0].left==7.0,"waiting unit does not get earlier elapsed time")
	elapsed(lanes,1)
	check(lanes.troops.size()==2 and lanes.troops[1].kind=="horse" and lanes.sides[0].queue[0].left<6.1,"cavalry completes independently while barracks trains the archer")
	elapsed(lanes,6)
	check(lanes.troops.size()==3 and lanes.troops[2].kind=="bow" and lanes.sides[0].queue.is_empty(),"barracks FIFO and stable completion both preserved")
	var p=load("res://prototype.tscn").instantiate();root.add_child(p)
	await process_frame
	check(p.scores!=null and p.match_state.sides.size()==2,"playable scene loads")
	p.faction_button.select(1)
	p.restart()
	check(p.match_state.sides[0].faction=="riders" and p.horse_button.text=="Horse 43F 12W 15I","scene switches faction and displays its real costs")
	print(JSON.stringify({"checks":count,"failed":failed}))
	quit(1 if failed else 0)
