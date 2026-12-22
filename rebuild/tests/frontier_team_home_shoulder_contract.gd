extends SceneTree
const Match=preload("res://frontier_team_match.gd")
var errors:=0
var checks:=0
func need(ok:bool, label:String):
	checks+=1
	if not ok:errors+=1; printerr(label)
func _initialize():
	var variant:="before" if OS.get_environment("VC_ACREAGE_VARIANT")=="before" else "after"
	for n in [4,6]:
		for seat in n:
			var g=Match.new()
			need(g.setup(n),"setup")
			var p:Dictionary=g.players[seat]
			var nearest:int=g.map.yard_radius+1
			var worker:int=p.worker_ids[1]
			var chosen:Vector2i=p.entry
			# Same deterministic shoulder in each orientation. A four-step
			# flank for 4P; a five-step flank for 6P; center always inside old ban.
			chosen+=g.map.rotate(Vector2i(0,nearest),seat)
			var before_bank:Array=g.bank(seat).duplicate()
			for blocked:Vector2i in [p.entry,p.entry+g.map.rotate(Vector2i(-nearest,0),seat),p.keep,g.players[(seat+1)%n].entry]:
				need(not g.build_open(seat,worker,"barracks",blocked),"blocked geometry changed")
				need(g.bank(seat)==before_bank and g.sites.is_empty() and g.blockers.is_empty(),"blocked plot consumed resources")
			var accepted:bool=g.build_open(seat,worker,"barracks",chosen)
			need(accepted==(variant=="after"),"%s:%s unexpected shoulder %s %s"%( [n,seat,chosen,accepted] ))
			var stable_plot:Vector2i=p.entry-g.map.rotate(Vector2i(0,nearest),seat)
			if not accepted:
				# Active gathering, not an artificial bank grant, for baseline rejection.
				for step in 900:
					if g.bank(seat)[1]>=84:break
					g.advance_ticks()
				need(g.bank(seat)[1]>=84,"baseline has enough real wood for stable")
				var cash:Array=g.bank(seat).duplicate()
				need(not g.build_open(seat,worker,"stable",stable_plot) and g.bank(seat)==cash,"baseline rejects affordable stable on opposite shoulder")
				continue
			need(g.bank(seat)[1]==before_bank[1]-70 and g.sites.size()==1,"ordinary wood payment")
			need(g.sites[0].pos==chosen and p.pledges.is_empty(),"same tapped plot, no legacy pad")
			g.advance_ticks(300)
			need(g.sites[0].done,"finished paid foundation")
			need(g._open_routes_survive(p.entry,seat),"routes to homes/flags/stocks")
			var along:Vector2i=g.map.rotate(Vector2i.RIGHT,seat)
			var across:Vector2i=g.map.rotate(Vector2i.DOWN,seat)
			for x in range(-nearest-1,1):
				for y in range(-1,2):need(g._free(p.entry+x*along+y*across),"drive is closed")
			need(not g.train(seat,0,"horse"),"barracks must not spawn horse")
			need(g.train(seat,0,"spear"),"real spear payment")
			g.advance_ticks(70)
			need(p.troop_ids.size()==3,"trained spear deployed")
			var stable_cells:=g.site_footprint("stable",stable_plot)
			for step in 1100:
				if g.bank(seat)[1]>=84 and not g.people.values().any(func(a):return a.hp>0 and a.pos in stable_cells):break
				g.advance_ticks()
			var wood:int=g.bank(seat)[1]
			need(wood>=84,"new stable affordable through ordinary gathering")
			need(g.build_open(seat,worker,"stable",stable_plot),"actual stable on opposite shoulder")
			need(g.sites.size()==2 and g.bank(seat)[1]==wood-84,"one second foundation, correct wood debit")
			g.advance_ticks(380)
			need(g.sites.size()==2 and g.sites[1].done,"actual stable finished")
			need(g._open_routes_survive(p.entry,seat),"routes still available with both buildings")
			for x in range(-nearest-1,1):
				for y in range(-1,2):need(g._free(p.entry+x*along+y*across),"drive is closed after two buildings")
			need(g.train(seat,1,"horse"),"actual horse payment")
			g.advance_ticks(100)
			need(p.troop_ids.size()==4 and g.people[p.troop_ids[-1]].kind=="horse","trained horse deployed")
			for step in 1000:
				if g.bank(seat)[1]>=70:break
				g.advance_ticks()
			var final_bank:Array=g.bank(seat).duplicate()
			need(final_bank[1]>=70,"adversarial tests can afford barracks")
			need(not g.build_open(seat,worker,"barracks",p.entry-nearest*along),"third build cannot cut drive")
			need(not g.build_open(seat,worker,"barracks",chosen) and not g.build_open(seat,worker,"stable",stable_plot),"cannot overlap either foundation")
			var next:Dictionary=g.players[(seat+1)%n]
			var foreign:Vector2i=next.entry+g.map.rotate(Vector2i(0,nearest),int(next.seat))
			# Visibility fixture isolates the ownership protection from fog.
			for c in g.site_footprint("barracks",foreign):g.home_survey[seat][c]=true
			need(g.site_footprint("barracks",foreign).all(func(c):return g._visible(seat,c) and g._free(c)),"foreign fixture visible and free")
			need(not g.build_open(seat,worker,"barracks",foreign),"cannot claim anyone else's entry shoulders")
			need(g.bank(seat)==final_bank and g.sites.size()==2,"adversarial builds don't debit or add sites")
			print(n," seat ",seat," complete: ",chosen," + ",stable_plot,", routes + two trained units")
	print("ACREAGE ", checks-errors,"/",checks," ",variant)
	quit(1 if errors else 0)
