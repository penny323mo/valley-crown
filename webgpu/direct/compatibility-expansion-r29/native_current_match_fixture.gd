extends SceneTree
const M=preload("res://frontier_v17_civic_crossroads_timber_match.gd")
const A=preload("res://frontier_v19_civic_crossroads_timber_secure_composition_ai.gd")
var m
var deposits:=[0,0,0]
var started:=0
func logrow(kind:String,data:Dictionary):
	data["event"]=kind
	data["tick"]=m.ticks
	print("R29 ",JSON.stringify(data))
func _initialize():
	started=Time.get_ticks_msec()
	m=M.new()
	if not m.setup(4,"grand_estates_realm","stronghold","belt","plain",M.VALLEY_COMPACT_HALL_COMBAT,0,M.OPEN_MODEL_PROFILE,M.OPEN_MODEL_IDS[4]):
		print("SETUP FAILURE ",m.open_failure);quit(2);return
	var ai=A.new(m,0,1)
	var p:Dictionary=m.players[0]
	m.resource_deposited.connect(func(owner:int,_worker:int,kind:int,amount:int,_crop:int):
		if owner==0 and kind>=0 and kind<3: deposits[kind]+=amount)
	logrow("start",{"bank":m.bank(0),"workers":p.worker_ids.size(),"troops":p.troop_ids.size(),"keep":str(p.keep),"entry":str(p.entry),"width":m.map.width,"model":m.open_identity,"victory":m.victory_profile,"ai":"v19, seed 1"})
	var worker:int=p.worker_ids[4]
	var built:=-1
	var trained:=false
	var spawn:=false
	var troop_initial:Array=p.troop_ids.duplicate()
	var before_hp:Array=m.players.map(func(x):return x.hp)
	var prev_hurt:={}
	var harm:=0
	var recorded:=false
	var abandoned:=""
	for i in 10000:
		if Time.get_ticks_msec()-started>140000:abandoned="wall cap";break
		if m.winner>=0:break
		m.advance_ticks(1)
		ai.update()
		if built<0 and (i==100 or i==200 or i==300):
			var center:=Vector2i(62,-10)
			if not m.preview_open_barracks(0,worker,center):
				for y in range(-14,15):
					for x in range(-14,15):
						var c:Vector2i=p.entry+Vector2i(x,y)
						if m.preview_open_barracks(0,worker,c):center=c;break
					if m.preview_open_barracks(0,worker,center):break
			var bank:Array=m.bank(0).duplicate()
			if m.preview_open_barracks(0,worker,center) and m.build_open(0,worker,"barracks",center):
				built=m.sites.size()-1
				logrow("paid_barracks",{"before":bank,"after":m.bank(0),"site":built,"worker":worker,"center":str(center),"deposits":deposits})
		if built>=0 and not trained and m.sites[built].done:
			if not recorded:logrow("barracks_finished",{"site":built,"bank":m.bank(0),"hp":m.sites[built].hp});recorded=true
			var bank:Array=m.bank(0).duplicate()
			if m.train(0,built,"spear"):
				trained=true
				logrow("paid_training",{"kind":"spear","before":bank,"after":m.bank(0),"queue":m.sites[built].queue})
		if trained and not spawn:
			for id in p.troop_ids:
				if not id in troop_initial and m.people[id].kind=="spear":
					spawn=true
					logrow("trained_spawn",{"unit":id,"kind":m.people[id].kind,"pos":str(m.people[id].pos),"bank":m.bank(0),"deposits":deposits})
					ai.human_seat=-1 # controller handoff only; no model mutation
					break
		for id in m.people:
			var a:Dictionary=m.people[id]
			if prev_hurt.has(id) and a.hp<prev_hurt[id]:
				harm+=1
				if harm<=5:logrow("observed_actor_hp_loss",{"id":id,"kind":a.kind,"seat":a.seat,"previous":prev_hurt[id],"now":a.hp})
			prev_hurt[id]=a.hp
		for seat in m.players.size():
			if m.players[seat].hp<before_hp[seat]:
				logrow("observed_keep_damage",{"seat":seat,"before":before_hp[seat],"after":m.players[seat].hp})
				before_hp[seat]=m.players[seat].hp
		if i%500==499:logrow("checkpoint",{"deposits":deposits,"banks":m.players.map(func(x):return x.bank),"troops":m.players.map(func(x):return x.troop_ids.size()),"keep_hp":before_hp,"sites":m.sites.size(),"damage_events":harm,"orders":ai.observed_orders.size()})
	logrow("end",{"elapsed_ms":Time.get_ticks_msec()-started,"stop":abandoned,"winner":m.winner,"reason":m.reason,"keeps":before_hp,"deposits":deposits,"built":built,"completed":built>=0 and m.sites[built].done,"training":trained,"spawn":spawn,"actor_damage_events":harm,"actor_count":m.people.size(),"last_orders":ai.observed_orders.slice(-15)})
	quit(0)
