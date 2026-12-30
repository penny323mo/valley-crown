extends SceneTree
## Targeted real model scenario from R87 guard-blocked paid farm. No
## treasury grants, fake position, age, actor, site state or construction.
const Scene=preload("res://frontier_r51_spacing_view.tscn")
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const Inspection=preload("res://frontier_realm_resource_inspection.gd")
const ORE_SHA="26c8a07cc5ff2f9d9bbb9776df04a0324a8dde9a4fa6f53f25a768f1135a0d74"
const ORE_MAPS={"diff":"90bbaa17c1fe0254d2b0b6e5148264fa834953a72724d566f14af029eebe3ca3","normal":"0810cf6e89d89bb6eb065b4d2e2855288f5dcbd2c15c6e40ab90d462021b50aa","arm":"c57187c5746b6be913fa53846cb44ff78743e7ca5000f131c9627b99563c2b87"}
const FORGE_SHA="0ee382e9f4f25b083440605708fd15ea5e203861858d9e046f1ac9389a5bb533"
const FORGE_MAPPED={"body_oak":[4708,"timber"],"body_plank":[356,"timber"],"body_wood":[520,"timber"],"body_stone":[254,"stone"],"body_dressed":[96,"dressed"],"body_daub":[280,"daub"],"body_shingle":[352,"shingle"]}
const FORGE_MAPS={"timber_diff":["90f32ac00dcd02df8fcad16ea80801a1c0014842eb077b5fe1b9496a1ae55413",2048],"timber_normal":["2e030a3d124249ba6e5a9f7bd4b44c59dd612e33502597dbb5452cfb3e1d9d99",1024],"timber_arm":["24c4fe3f0089cc554763e730ba74dd859708524d2fb5fdc7ed6b5b8f67c55095",1024],"dressed_diff":["63cc2220ed9e72c8dda620474c10fc26657552c5309c77c114b5ac725edfb902",2048],"dressed_normal":["01b4627577ee7269a0ccc489fc21ab77fd43f1b72c01ba9c3a94ed3e2d676cf5",1024],"dressed_arm":["4c3cccfda22b631aaf484f2fdf0f06b3eab0a3842e7182e6908747b29373469a",1024],"stone_diff":["de442faf434b186b2008d55dbeaee9c5cb2c46c472e40e58c5e4907854462041",2048],"stone_normal":["080194537d44e4a262f95483ee2cf4914c7b6da99859021b318a4d98ce2f13c2",1024],"stone_arm":["b111d00447fb85811441d0c573a1c8df261f8c574f5b99984f92a017b0ebf3fe",1024],"daub_diff":["194545715b5c03e8715cbedf2f3ae9de164789ad7eb6c7a74a640f6483b0a89d",2048],"daub_normal":["f9d15f0adb27a3cbcffe11bea7a14d486d036b0251e01ec24c3ca0ae05aef54b",1024],"daub_arm":["a9097eddee7fa503f8baa0f19406a67796d1b9ef6ca4e33d5f4d49298ae48c5f",1024],"shingle_diff":["393a45ea5048dfa3812482c6f65004713485ae7fc8f78dd1afffacb492402bf1",2048],"shingle_normal":["338ad277dafc4ce488101132c40f2dbd5b5afef20079452f60ee0399310f7f45",1024],"shingle_arm":["0b2b26e6baf5d9728df5fbcf9e61179570791f145616453e2f3f7d177858c315",1024]}
var ore_failures:Array[String]=[]
var failures:Array[String]=[]
var evidence:Dictionary={"scope":"actual early-opening ore material/query and established R104 natural AgeIII route then one genuine paid workshop, no native grants","fixture_bank":false}
var v
func bump(d:Dictionary,key:String):d[key]=int(d.get(key,0))+1
func plot_candidate(g,a:Dictionary,b:Dictionary,center:Vector2i,diag:Dictionary,check_guard_route:bool)->Dictionary:
	var mask:Array=g.site_footprint("farm",center)
	if not mask.all(func(c):return g._visible(0,c)):
		bump(diag,"footprint_fog");return {}
	if mask.any(func(c):return not g._free(c) or g.live_flag_stock_at(c)):
		bump(diag,"footprint_solid_or_flag_stock");return {}
	if mask.any(func(c):return g.map.artery_cells.has(c)):
		bump(diag,"footprint_artery");return {}
	if g.people.values().any(func(p):return p.hp>0. and p.pos in mask):
		bump(diag,"footprint_current_actor");return {}
	# Conservative subset of exact native build rules: avoid every home
	# drive collar and strategic flag collar instead of probing contested.
	for player:Dictionary in g.players:
		if g.map.distance(center-player.entry)<=g.map.yard_radius+1 and (player.seat!=0 or not g._clears_home_drive(player,mask)):
			bump(diag,"home_drive");return {}
	for flag:Dictionary in g.outposts:
		if g.map.distance(center-flag.pos)<=g.map.yard_radius+2:
			bump(diag,"flag_collar");return {}
	var legal:Array=g.site_contact("farm",center)
	var visible:Array=legal.filter(func(c):return g._visible(0,c) and g._free(c))
	if visible.size()<g.farm_capacity()+2:
		bump(diag,"insufficient_current_contacts");return {}
	# Exact native _search tie ordering. Path cannot traverse future
	# footprint; if it did, this candidate is discarded, not altered.
	var native:Dictionary=g._search(a.pos,legal)
	if native.is_empty() or native.cells.is_empty() or native.goal not in visible or native.cells.any(func(c):return c in mask or not g._visible(0,c)):
		bump(diag,"native_goal_or_route");return {}
	var occupied:Dictionary=g._owned_traffic_cells(a,true)
	if occupied.has(native.goal) and occupied[native.goal]!=b.id:
		bump(diag,"goal_other_owned_reservation");return {}
	# R90: actual current/future reservations on intermediate cells are
	# diagnostic only. The native R49 hard step gate determines movement.
	# Do not refuse the actual paid authority on fixture speculation.
	if native.cells.slice(0,native.cells.size()-1).any(func(c):return occupied.has(c)):
		bump(diag,"builder_route_owned_reservation_not_a_fixture_gate")
		if check_guard_route:return {}
	var alternatives:Array=visible.filter(func(c):return c!=native.goal and not occupied.has(c))
	if alternatives.size()<2:
		bump(diag,"no_alternative_current_contact");return {}
	var extra:Dictionary={}
	for c:Vector2i in mask:extra[c]=true
	if not g._preview_barracks_routes_survive(g.players[0].entry,0,extra):
		bump(diag,"native_global_routes");return {}
	if not g._preview_barracks_path_exists(a.pos,[native.goal],extra):
		bump(diag,"native_reserved_path_missing");return {}
	var access:=0
	for c:Vector2i in alternatives:
		if g._preview_barracks_path_exists(g.players[0].entry,[c],extra):access+=1
		if access>=g.farm_capacity():break
	if access<g.farm_capacity():
		bump(diag,"native_required_access");return {}
	if check_guard_route:
		if native.goal==b.pos:
			bump(diag,"guard_already_on_candidate");return {}
		var route:Dictionary=g._search(b.pos,[native.goal])
		var guard_occupied:Dictionary=g._owned_traffic_cells(b,true)
		if route.is_empty() or route.cells.size()>16 or route.cells.any(func(c):return guard_occupied.has(c) or not g._visible(0,c) or c in mask):
			bump(diag,"guard_route_not_visible_free");return {}
	return {"plot":center,"goal":native.goal,"route":native.cells,"mask":mask,"visible_contacts":visible,"alternatives":alternatives}
func _initialize():call_deferred("run")
func check(ok:bool,label:String)->bool:
	if not ok:failures.append(label);printerr("FAIL ",label)
	return ok
func finish():
	evidence["ore_failures"]=ore_failures
	evidence.merge({"schema":"vc-r123-native-combined-ore-forge/1","pass":failures.is_empty() and ore_failures.is_empty(),"failures":failures,"browser":false,"raster":false,"phone":false,"public":false})
	print("R123_NATIVE_COMBINED_ART_PROOF "+JSON.stringify(evidence))
	if is_instance_valid(v) and v.is_inside_tree():root.remove_child(v);v.queue_free()
	quit(0 if failures.is_empty() and ore_failures.is_empty() else 1)
func xy(p:Vector2i)->Array:return [p.x,p.y]
func delta(a:Array,b:Array)->Array:return [a[0]-b[0],a[1]-b[1],a[2]-b[2]]
func wait_bank(g,cost:Array,max_ticks:int)->bool:
	for t:int in range(max_ticks):
		var b:Array=g.bank(0)
		if range(cost.size()).all(func(i):return b[i]>=cost[i]):return true
		g.advance_ticks(1)
	return false
func run():
	v=Scene.instantiate();root.add_child(v);await process_frame
	if not check(v.start_lab(4,true),"actual precise R50 four-player opening"):finish();return
	v.set_process(false)
	if not check(Scope.active_view(v),"exact actual scoped native view"):finish();return
	var g=v.sim
	var worker:int=1
	var guard:int=8
	var farm_plot:=Vector2i.ZERO
	var blocked_contact:=Vector2i.ZERO
	evidence["opening_bank"]=g.bank(0)
	if not check(g.people.has(worker) and g.people[worker].kind=="worker" and g.people[worker].seat==0 and g.people.has(guard) and g.people[guard].kind=="spear" and g.people[guard].seat==0,"same original worker and guard IDs"):finish();return
	var before:Array=g.bank(0)
	if not check(g.preview_open_barracks(0,worker,Vector2i(67,8)) and g.build_open(0,worker,"barracks",Vector2i(67,8)) and delta(before,g.bank(0))==g._building_spec("barracks").cost,"real prior paid barracks from opening bank"):finish();return
	for t:int in range(400):
		if g.sites[0].done:break
		g.advance_ticks(1)
		if g.ticks==26:
			var ore_state:=native_state(g)
			await prove_opening_ore(g)
			if not check(native_state(g)==ore_state,"early opening ore proof made no model/cell changes"):finish();return
	if not check(g.sites[0].done,"real barracks completed at normal ticks"):finish();return
	if not check(wait_bank(g,g.AGE2_COST,1000),"ordinary native income affords AgeII"):finish();return
	before=g.bank(0)
	if not check(g.begin_age2(0) and delta(before,g.bank(0))==g.AGE2_COST,"real paid AgeII"):finish();return
	g.advance_ticks(g.AGE2_TICKS)
	if not check(g.players[0].age==2,"native AgeII timer completed"):finish();return
	if not check(wait_bank(g,g._building_spec("farm").cost,1000),"ordinary native income affords farm"):finish();return
	var a:Dictionary=g.people[worker]
	var b:Dictionary=g.people[guard]
	if not check(a.mode=="idle" and a.cargo==0 and a.hp>0. and b.mode=="idle" and b.hp>0.,"original builder and guard available naturally"):finish();return
	var diag:Dictionary={}
	var chosen:Dictionary={}
	var entry:Vector2i=g.players[0].entry
	var candidates:Array=g.map.area(entry,22)
	candidates.sort_custom(func(x:Vector2i,y:Vector2i):return g.map.distance(x-a.pos)<g.map.distance(y-a.pos) if g.map.distance(x-a.pos)!=g.map.distance(y-a.pos) else (x.x<y.x if x.x!=y.x else x.y<y.y))
	var tested:=0
	for center:Vector2i in candidates:
		if g.map.distance(center-entry)<8:continue
		tested+=1
		chosen=plot_candidate(g,a,b,center,diag,true)
		if not chosen.is_empty():break
	evidence["preflight_counts"]=diag;evidence["preflight_candidates_tested"]=tested
	if not check(not chosen.is_empty(),"actual dynamic visible legal farm with native predicted contact, real alternatives and legal guard movement"):finish();return
	farm_plot=chosen.plot;blocked_contact=chosen.goal
	evidence["candidate"]={"plot":xy(farm_plot),"goal":xy(blocked_contact),"worker_start":xy(a.pos),"guard_start":xy(b.pos),"native_path":chosen.route.map(xy),"actual_current_contacts":chosen.visible_contacts.map(xy),"legal_alternatives":chosen.alternatives.map(xy)}
	if not check(g.order_move(0,guard,blocked_contact),"actual ordinary guard movement to predicted contact"):finish();return
	var move_ticks:=0
	for t:int in range(100):
		if b.mode=="idle" and b.pos==blocked_contact:break
		g.advance_ticks(1);move_ticks+=1
	evidence["guard_order_ticks"]=move_ticks;evidence["actual_guard_after"]=xy(b.pos)
	if not check(b.pos==blocked_contact and b.mode=="idle" and b.goal==blocked_contact,"guard naturally reached predicted contact and stopped"):finish();return
	var post:Dictionary={}
	var reconfirm:=plot_candidate(g,a,b,farm_plot,post,false)
	evidence["prepayment_recheck"]=post
	if not check(not reconfirm.is_empty() and reconfirm.goal==blocked_contact and a.mode=="idle" and a.cargo==0,"actual current geometry and native selected exit remain legal after guard arrival"):finish();return
	var mask:Array=reconfirm.mask
	var legal:Array=g.site_contact("farm",farm_plot)
	var count:int=g.sites.size()
	before=g.bank(0)
	g.traffic_trace_enabled=true
	var accepted:bool=g.build_open(0,worker,"farm",farm_plot)
	evidence["actual_payment_call"]={"accepted":accepted,"sites_before":count,"sites_after":g.sites.size(),"bank_before":before,"bank_after":g.bank(0),"actual_delta":delta(before,g.bank(0)),"expected_fee":g._building_spec("farm").cost,"prepayment_native_plot":xy(farm_plot),"prepayment_native_contact":xy(blocked_contact)}
	if not check(accepted and g.sites.size()==count+1 and delta(before,g.bank(0))==g._building_spec("farm").cost,"one actual paid farm exact native charge"):
		if not accepted:check(g.sites.size()==count and g.bank(0)==before,"native refusal preserves original bank and site count")
		finish();return
	var site:Dictionary=g.sites[count]
	if not check(site.exit==blocked_contact and a.goal==blocked_contact and site.builder==worker and not site.done,"native accepted exactly the dynamically predicted blocked contact"):finish();return
	var initial_remaining:float=site.remaining
	var guard_goal:Vector2i=b.goal
	var guard_pos:Vector2i=b.pos
	var guard_hp:float=b.hp
	var start:int=g.ticks
	var change_tick:int=-1
	var first_work:int=-1
	var previous:Vector2i=a.pos
	var violations:Array=[]
	var previous_remaining:float=site.remaining
	var previous_bank:Array=g.bank(0)
	evidence["paid_bank_after"]=previous_bank
	for t:int in range(400):
		if site.done:break
		g.advance_ticks(1)
		if b.pos!=guard_pos or b.goal!=guard_goal or b.mode!="idle" or b.hp!=guard_hp:violations.append("guard changed")
		if g.map.distance(a.pos-previous)>1:violations.append("noncontiguous worker move")
		if g._owned_traffic_cells(a).has(a.pos):violations.append("shared native own cell")
		if not g._free(a.pos):violations.append("worker occupied blocked cell")
		if site.exit!=blocked_contact and change_tick<0:
			change_tick=g.ticks
			evidence["retarget"]={"old_contact":xy(blocked_contact),"new_contact":xy(site.exit),"worker_pos":xy(a.pos),"remaining":site.remaining,"tick":g.ticks}
		if site.remaining<previous_remaining-0.00001:
			if first_work<0:first_work=g.ticks
			if a.pos!=a.goal or a.pos not in legal or a.pos==blocked_contact or site.exit!=a.pos or previous_remaining-site.remaining>g.DT+0.00001:violations.append("work before actual arrival or abnormal rate")
		if site.pos!=farm_plot or site.builder!=worker or site.owner!=0 or g.sites.size()!=count+1:violations.append("paid site identity changed")
		var now_bank:Array=g.bank(0)
		if range(3).any(func(i):return now_bank[i]<previous_bank[i]):violations.append("unexpected subsequent native debit")
		previous_bank=now_bank
		previous=a.pos;previous_remaining=site.remaining
	check(violations.is_empty(),"no displaced guard, teleport, duplicate cell, remote work, rate or site mutation")
	check(change_tick>start and first_work>=change_tick,"contact reselected before ordinary construction work")
	check(site.done and site.remaining<=0.00001 and site.exit in legal and site.exit!=blocked_contact and site.has("crop"),"same paid farm completed and created native crop")
	if site.has("crop"):
		check(g.stock[site.crop].farm_site==count and g.stock[site.crop].farm_owner==0,"actual native crop lineage")
	else:check(false,"native crop missing")
	var trace:Array=g.traffic_events.filter(func(row):return row.id==worker and row.event=="same_paid_site_contact")
	check(g.traffic_counts.get("build/same_paid_site_contact",0)>=1,"actual native same-site traffic event")
	evidence.merge({"paid_cost":g._building_spec("farm").cost,"paid_bank_before":before,"bank_at_finish":g.bank(0),"plot":xy(farm_plot),"footprint_cells":mask.size(),"guard_id":guard,"guard_pos":xy(guard_pos),"guard_still_same":b.pos==guard_pos and b.goal==guard_goal and b.mode=="idle","initial_remaining":initial_remaining,"final_remaining":site.remaining,"finish_ticks":g.ticks-start,"first_work_tick":first_work,"retarget_tick":change_tick,"final_contact":xy(site.exit),"violations":violations,"actual_traffic_events":trace})
	if not failures.is_empty():finish();return
	prove_earned_technology(g,worker,count,0)
	if failures.is_empty() and g.players[0].age==3:await prove_forge(g,worker)
	finish()

func actor_diag(g,id:int)->Dictionary:
	var a:Dictionary=g.people[id]
	var row:Dictionary={"id":id,"pos":xy(a.pos),"goal":xy(a.goal),"mode":a.mode,"phase":a.phase,"job":a.job,"cargo":a.cargo,"work":a.work,"cursor":a.cursor,"path_size":a.path.size(),"traffic":g.traffic_states.get(id,{}).duplicate(true)}
	if a.cursor<a.path.size():
		var next:Vector2i=a.path[a.cursor]
		row["next"]=xy(next)
		var blocker:int=g._owned_traffic_cells(a).get(next,-1)
		row["owned_blocker"]=blocker
		if blocker>=0:
			var b:Dictionary=g.people[blocker]
			row["owned_blocker_state"]={"id":blocker,"kind":b.kind,"mode":b.mode,"pos":xy(b.pos),"goal":xy(b.goal)}
	if row.traffic.has("goal"):row.traffic.goal=xy(row.traffic.goal)
	return row

func prove_earned_technology(g,worker:int,farm:int,hall:int):
	var site:Dictionary=g.sites[farm]
	var crop:int=site.crop
	var prior_counter:int=g.players[0].crop_delivered
	var prior_produced:int=g.stock[crop].produced
	var deposits:Array=[]
	var samples:Array=[]
	evidence["crop_deposit_signals"]=deposits;evidence["crop_samples"]=samples
	g.resource_deposited.connect(func(seat:int,id:int,kind:int,amount:int,origin:int):
		if seat==0 and id==worker and kind==0 and origin==crop:deposits.append({"actor":id,"origin":origin,"amount":amount,"tick":g.ticks,"counter":g.players[0].crop_delivered}))
	if not check(prior_counter==0 and prior_produced==0 and not g.guild_available(0,farm),"new real crop and guild locked before physical production"):return
	if not check(g.gather(0,worker,crop),"one ordinary actual crop gathering command"):return
	var crop_start:int=g.ticks
	var a:Dictionary=g.people[worker]
	var guard_id:int=int(evidence.guard_id)
	var guard:Dictionary=g.people[guard_id]
	var guard_pos:Vector2i=guard.pos
	var guard_goal:Vector2i=guard.goal
	var guard_hp:float=guard.hp
	var original_site:Dictionary=site.duplicate(true)
	var legal:Array=g.site_contact("farm",site.pos)
	var previous:Vector2i=a.pos
	var previous_produced:int=g.stock[crop].produced
	var previous_work:float=a.work
	var retarget_count:int=g.traffic_counts.get("gather/same_paid_crop_contact",0)
	var observed_retargets:Array=[]
	var crop_violations:Array=[]
	for t:int in range(1000):
		if g.players[0].crop_delivered>=g.GUILD_FOOD_REQUIRED:break
		g.advance_ticks(1)
		if guard.pos!=guard_pos or guard.goal!=guard_goal or guard.mode!="idle" or guard.hp!=guard_hp:crop_violations.append("guard changed")
		if g.map.distance(a.pos-previous)>1:crop_violations.append("noncontiguous farmer move")
		if g._owned_traffic_cells(a).has(a.pos) or not g._free(a.pos):crop_violations.append("farmer shared own cell or native blocker")
		if site!=original_site or g.stock[crop].farm_site!=farm or g.stock[crop].farm_owner!=0 or g.stock[crop].owner!=0 or a.job!=crop or a.mode!="gather":crop_violations.append("same paid site/crop/job changed")
		var now_produced:int=g.stock[crop].produced
		if a.work>previous_work+.00001 or now_produced>previous_produced:
			if a.pos not in legal or a.pos==guard_pos or a.get("farm_contact",Vector2i.ZERO)!=a.pos or not g._visible(0,a.pos) or (a.phase=="seek" and a.pos!=a.goal) or now_produced<previous_produced:crop_violations.append("work outside actual legal current crop contact")
		if now_produced>previous_produced and (a.get("crop_origin",-1)!=crop or a.cargo!=now_produced-previous_produced or a.phase!="deliver"):crop_violations.append("crop loaded without real same-origin cargo")
		var count_now:int=g.traffic_counts.get("gather/same_paid_crop_contact",0)
		if count_now>retarget_count:
			var events:Array=g.traffic_events.filter(func(r):return r.id==worker and r.event=="same_paid_crop_contact" and r.tick==g.ticks)
			for event:Dictionary in events:
				observed_retargets.append(event.duplicate(true))
				var old:Vector2i=Vector2i(event.detail.previous_goal[0],event.detail.previous_goal[1])
				var goal:Vector2i=Vector2i(event.goal[0],event.goal[1])
				var last:Vector2i=Vector2i(event.pos[0],event.pos[1])
				if old!=guard_pos or event.blocker!=guard_id or event.job!=crop or event.detail.crop!=crop or event.detail.farm!=farm or goal==old or goal not in legal or event.route.size()>event.detail.bounded_path_limit or event.detail.bounded_path_limit>12:crop_violations.append("alternate crop event identity/limit")
				for c:Array in event.route:
					var step:=Vector2i(c[0],c[1])
					if g.map.distance(step-last)!=1 or not g._visible(0,step) or not g._free(step) or step==guard_pos:crop_violations.append("alternate route not current legal contiguous")
					last=step
				if last!=goal:crop_violations.append("alternate route does not end at exact contact")
			if events.size()!=count_now-retarget_count:crop_violations.append("missing actual crop retarget trace")
			retarget_count=count_now
		if t%40==39:samples.append({"tick":g.ticks,"actor":actor_diag(g,worker),"produced":g.stock[crop].produced,"delivered":g.players[0].crop_delivered,"bank":g.bank(0)})
		previous=a.pos;previous_produced=now_produced;previous_work=a.work
	evidence["actual_same_paid_crop_contact_events"]=observed_retargets
	evidence["crop_route_violations"]=crop_violations
	if not check(not observed_retargets.is_empty() and crop_violations.is_empty(),"actual bounded same-crop retarget and untouched guard/identity/physical work"):return
	var delivered:int=g.players[0].crop_delivered-prior_counter
	var produced:int=g.stock[crop].produced-prior_produced
	var deposit_sum:int=0
	for row:Dictionary in deposits:deposit_sum+=int(row.amount)
	evidence["crop_final"]={"ticks":g.ticks-crop_start,"required":g.GUILD_FOOD_REQUIRED,"actual_produced":produced,"actual_delivered":delivered,"actual_deposit_sum":deposit_sum,"actor":actor_diag(g,worker),"guard_still_on_original_paid_contact":guard.pos==guard_pos and guard.goal==guard_goal and guard.mode=="idle" and guard.hp==guard_hp}
	if not check(delivered>=g.GUILD_FOOD_REQUIRED and delivered==deposit_sum and produced>=delivered,"native crop labor + actual same-origin deposited signals unlock AgeIII"):return
	if not check(wait_bank(g,g.GUILD_COST,600),"ordinary earned bank affords guild"):return
	if not check(g.guild_available(0,farm),"actual completed crop farm qualifies for AgeIII guild"):return
	var before:Array=g.bank(0)
	var started:int=g.ticks
	if not check(g.begin_guild(0,farm) and delta(before,g.bank(0))==g.GUILD_COST,"actual paid guild cost exactly once"):return
	evidence["guild"]={"fee":g.GUILD_COST,"before":before,"after":g.bank(0),"start_tick":started,"ready_tick":g.players[0].guild_ready}
	g.advance_ticks(g.GUILD_TICKS-1)
	if not check(g.players[0].age==2,"AgeIII not prematurely granted"):return
	g.advance_ticks(1)
	if not check(g.players[0].age==3,"real native AgeIII fixed timer complete"):return
	evidence["guild"]["actual_age3_tick"]=g.ticks

func native_state(g)->Dictionary:
	return {"people":g.people.duplicate(true),"stock":g.stock.duplicate(true),"players":g.players.duplicate(true),"sites":g.sites.duplicate(true),"blockers":g.blockers.duplicate(true),"stock_mask":g.map.stock_mask.duplicate(true),"stock_cover":g.map.stock_cover.duplicate(true),"ticks":g.ticks}

func ore_check(ok:bool,label:String)->bool:
	if not ok:ore_failures.append(label);printerr("ORE FAIL ",label)
	return ok

func projected_query_rect(n:MeshInstance3D,pose:Transform3D)->Rect2:
	var box:=n.mesh.get_aabb()
	var rect:=Rect2()
	for i:int in range(8):
		var p:Vector3=pose*box.get_endpoint(i)
		var q:Vector2=v.camera.unproject_position(p)
		rect=Rect2(q,Vector2.ZERO) if i==0 else rect.expand(q)
	return rect

func query_samples(n:MeshInstance3D,rect:Rect2)->Array:
	var points:Array=[rect.get_center(),rect.position+Vector2.ONE,rect.end-Vector2.ONE,Vector2(rect.position.x-2.,rect.get_center().y),Vector2(rect.end.x+2.,rect.get_center().y),Vector2(rect.get_center().x,rect.position.y-2.),Vector2(rect.get_center().x,rect.end.y+2.)]
	var result:Array=[]
	for p:Vector2 in points:result.append(Inspection.projected_mesh_contains(v,n,p))
	return result

func prove_opening_ore(g):
	# This is early real opening tick26 during the previously paid barracks
	# build. Camera only navigates to actual current home stock; never move
	# stock, actor, camera-independent fog or model state.
	var id:=-1
	for key:int in g.players[0].stocks:
		var s:Dictionary=g.stock[key]
		var mask:Array=g.map.stock_mask.get(s.pos,[])
		if s.kind==2 and s.owner==0 and s.left>0 and s.source<0 and mask.size()==9 and mask.all(func(c):return g._visible(0,c)):
			id=key;break
	if not ore_check(id>=0,"actual early opening own current 9-cell iron stock"):return
	var stock:Dictionary=g.stock[id]
	var stable:=native_state(g)
	v.pan(v.where(stock.pos)-v.focus)
	v.refresh(0.)
	if not ore_check(native_state(g)==stable and v.resource_views.has(id),"actual existing home ore visual and no model mutation"):return
	var holder:Node3D=v.resource_views[id][0]
	var n:=holder.get_meta("realm_stock_photo",null) as MeshInstance3D
	var fallback:=holder.get_meta("realm_stock_original",null) as MeshInstance3D
	if not ore_check(is_instance_valid(n) and n.is_visible_in_tree() and is_instance_valid(fallback) and not fallback.is_visible_in_tree() and n.mesh!=null and n.mesh.get_surface_count()==1 and not n.has_meta("r122_original_ore_inspection_pose"),"actual original visible photographic ore baseline with hidden fallback"):return
	var mesh:=n.mesh;var old_pose:=n.transform;var old_material:=n.material_override
	var arr:Array=mesh.surface_get_arrays(0)
	if not ore_check(arr[Mesh.ARRAY_VERTEX].size()==2520 and arr[Mesh.ARRAY_INDEX].size()==6120 and arr[Mesh.ARRAY_TEX_UV].size()==2520,"actual original 2040tri/2520vertex ore geometry"):return
	var original_rect:=projected_query_rect(n,n.global_transform)
	var old_query:=query_samples(n,original_rect)
	var sight_now:PackedByteArray=v.sight_now.duplicate()
	var sight_then:PackedByteArray=v.sight_then.duplicate()
	evidence["ore_initial"]={"id":id,"pos":xy(stock.pos),"left":stock.left,"actual_tick":g.ticks,"actual_original_query_rect":[original_rect.position.x,original_rect.position.y,original_rect.size.x,original_rect.size.y],"actual_original_query_samples":old_query}
	print("R123_OPENING_ORE_BASELINE "+JSON.stringify(evidence.ore_initial))
	var receipt:Dictionary={}
	for k:int in range(12):
		await process_frame
		v.refresh(0.)
		if not ore_check(native_state(g)==stable and v.sight_now==sight_now and v.sight_then==sight_then,"actual ore material frame state and fog unchanged"):return
		receipt=v.r122_ore.receipt(v)
		if receipt.actual_current_ore_rows.any(func(row):return row.id==id) or not receipt.error.is_empty():break
	evidence["actual_opening_ore"]=receipt
	var found:Array=receipt.get("actual_current_ore_rows",[]).filter(func(row):return row.id==id)
	if not ore_check(found.size()==1,"actual opening own ore source map witness: "+str(receipt.get("error",""))):return
	var row:Dictionary=found[0]
	var mat:=n.material_override as StandardMaterial3D
	if not ore_check(row.source_glb_sha256==ORE_SHA and row.same_actual_mesh and row.actual_triangles==2040 and row.original_query_pose_retained and row.original_fallback_retained and row.actual_native_current_mask.size()==9 and row.actual_diffuse_pixels==2048 and row.actual_normal_pixels==1024 and row.actual_arm_pixels==1024 and n.mesh==mesh and n.get_meta("r122_original_ore_inspection_pose",null)==old_pose and mat!=null and mat.albedo_texture==v.r122_ore.textures.diff and mat.normal_texture==v.r122_ore.textures.normal and mat.ao_texture==v.r122_ore.textures.arm and mat.roughness_texture==v.r122_ore.textures.arm,"actual same original ore mesh/native query with exact 2K diffuse and matched1K PBR bindings"):return
	for k:String in ORE_MAPS:
		if not ore_check(row.source_pins[k].sha==ORE_MAPS[k] and v.r122_ore.textures[k].resource_name.contains(ORE_MAPS[k]),"actual original ore source SHA "+k):return
	var after_query:=query_samples(n,original_rect)
	var actual_original_rect:Array=row.actual_crop_witness.actual_projected_original_query_rect
	if not ore_check(actual_original_rect.size()==4 and absf(actual_original_rect[0]-original_rect.position.x)<.01 and absf(actual_original_rect[1]-original_rect.position.y)<.01 and absf(actual_original_rect[2]-original_rect.size.x)<.01 and absf(actual_original_rect[3]-original_rect.size.y)<.01 and row.actual_crop_witness.actual_projected_visual_in_viewport and after_query==old_query,"actual original projected ore inspection query unchanged and new visual fits current viewport"):return
	evidence["ore_actual_after_query"]=after_query
	# Keep actual material witness in evidence independent of later paid
	# progression. Exact reset restores native old query pose and material.
	v.r122_ore.reset()
	if not ore_check(n.mesh==mesh and n.transform==old_pose and n.material_override==old_material and not n.has_meta("r122_original_ore_inspection_pose") and native_state(g)==stable and v.sight_now==sight_now and v.sight_then==sight_then,"actual ore exact original visual/query reset and native model/fog unchanged"):return
	evidence["actual_ore_reset"]=true
	print("R123_OPENING_ORE_NATIVE_WITNESS "+JSON.stringify({"row":row,"reset":true}))

func forge_candidate(g,a:Dictionary,center:Vector2i)->Dictionary:
	var mask:Array=g.site_footprint("siege_workshop",center)
	if mask.size()!=21 or not mask.all(func(c):return g._visible(0,c)):return {}
	if mask.any(func(c):return not g._free(c) or g.live_flag_stock_at(c) or g.map.artery_cells.has(c)):return {}
	if g.people.values().any(func(b):return b.hp>0. and b.pos in mask):return {}
	for player:Dictionary in g.players:
		if g.map.distance(center-player.entry)<=g.map.yard_radius+1 and (player.seat!=0 or not g._clears_home_drive(player,mask)):return {}
	for flag:Dictionary in g.outposts:
		if g.map.distance(center-flag.pos)<=g.map.yard_radius+2:return {}
	var contacts:Array=g.site_contact("siege_workshop",center)
	var allowed:Array=contacts.filter(func(c):return g._visible(0,c) and g._free(c))
	if allowed.is_empty():return {}
	var path:Dictionary=g._search(a.pos,contacts)
	if path.is_empty() or path.goal not in allowed or path.cells.any(func(c):return c in mask or not g._visible(0,c)):return {}
	var extra:Dictionary={}
	for c:Vector2i in mask:extra[c]=true
	if not g._preview_barracks_routes_survive(g.players[0].entry,0,extra) or not g._preview_barracks_path_exists(a.pos,[path.goal],extra):return {}
	return {"plot":center,"mask":mask,"goal":path.goal,"contacts":contacts}

func forge_query(h:Node3D,id:int,center:Vector2i)->Array:
	var origin:Vector3=v.where(center)
	var samples:Array=[]
	for offset:Vector3 in [Vector3.ZERO,Vector3(2.4,0.,-2.4),Vector3(-2.4,0.,2.4)]:
		v.pan(origin+offset-v.focus)
		var ray:Vector3=-v.camera.global_transform.basis.z
		var hits:Array=[]
		for target:Vector3 in [origin,origin+Vector3.UP*1.65,origin+Vector3(.55,1.30,.45),origin+Vector3(-.55,1.30,-.45)]:
			var screen:Vector2=v.camera.unproject_position(target)
			var ground:Vector3=v.ground_on_screen(screen)
			hits.append(v.facility_at(ground,ray))
		samples.append(hits)
	v.pan(origin-v.focus)
	return samples

func prove_forge(g,preferred:int):
	var fee:Array=g._building_spec("siege_workshop").cost
	if not check(g.siege_enabled() and g.siege_workshop_available(0) and fee==[0,100,30] and wait_bank(g,fee,800),"actual natural AgeIII paid workshop available, native earned 100W30I"):return
	var candidates:Array=g.players[0].worker_ids.duplicate()
	candidates.erase(preferred);candidates.push_front(preferred)
	var worker:=-1
	var chosen:Dictionary={}
	# Natural wait only for a currently unloaded worker. One bounded
	# read-only candidate sweep once available; no repeated same-state
	# probing, cargo/position edits or duplicate actual paid attempts.
	var ready:Array=[]
	for t:int in range(80):
		ready=candidates.filter(func(wid):return g.people.has(wid) and g.people[wid].hp>0. and g.people[wid].mode!="build" and g.people[wid].cargo==0)
		if not ready.is_empty():break
		g.advance_ticks(1)
	for wid:int in ready:
		var a:Dictionary=g.people[wid]
		var centers:Array=g.map.area(g.players[0].entry,22)
		centers.sort_custom(func(x:Vector2i,y:Vector2i):return g.map.distance(x-a.pos)<g.map.distance(y-a.pos) if g.map.distance(x-a.pos)!=g.map.distance(y-a.pos) else (x.x<y.x if x.x!=y.x else x.y<y.y))
		for center:Vector2i in centers:
			if g.map.distance(center-g.players[0].entry)<8:continue
			chosen=forge_candidate(g,a,center)
			if not chosen.is_empty():worker=wid;break
		if worker>=0:break
	if not check(worker>=0 and not chosen.is_empty(),"actual legal current visible one workshop plot and unloaded ordinary builder"):return
	var center:Vector2i=chosen.plot
	var before:Array=g.bank(0);var count:int=g.sites.size()
	var accepted:bool=g.build_open(0,worker,"siege_workshop",center)
	evidence["forge_payment"]={"accepted":accepted,"worker":worker,"before":before,"after":g.bank(0),"fee":fee,"delta":delta(before,g.bank(0)),"site_id":count,"plot":xy(center),"cells":chosen.mask.map(xy),"tick":g.ticks}
	print("R123_FORGE_PAYMENT_OBSERVED "+JSON.stringify(evidence.forge_payment))
	if not check(accepted and g.sites.size()==count+1 and delta(before,g.bank(0))==fee,"one genuine exact paid workshop construction debit"):
		if not accepted:check(g.sites.size()==count and g.bank(0)==before,"native rejection pays no fee")
		return
	var site:Dictionary=g.sites[count];var actor:Dictionary=g.people[worker]
	var start:int=g.ticks
	var prev:Vector2i=actor.pos;var remaining:float=site.remaining;var bank:Array=g.bank(0)
	var violations:Array=[]
	for t:int in range(500):
		if site.done:break
		g.advance_ticks(1)
		if g.map.distance(actor.pos-prev)>1:violations.append("noncontiguous builder")
		if site.remaining<remaining-.00001 and (actor.pos!=site.exit or actor.pos not in chosen.contacts or remaining-site.remaining>g.DT+.00001):violations.append("nonphysical or abnormal work")
		if site.owner!=0 or site.pos!=center or site.builder!=worker or g.sites.size()!=count+1:violations.append("same paid site changed")
		var next:Array=g.bank(0)
		if range(3).any(func(k):return next[k]<bank[k]):violations.append("unexpected duplicate native debit")
		bank=next;prev=actor.pos;remaining=site.remaining
	evidence["forge_construction"]={"done":site.done,"remaining":site.remaining,"hp":site.hp,"ticks":g.ticks-start,"violations":violations,"bank":bank,"exact_native_cells":g.site_footprint("siege_workshop",center).size()}
	if not check(violations.is_empty() and site.done and site.remaining<=.00001 and site.hp>0. and g.siege_workshop(0)==count and g.site_footprint("siege_workshop",center)==chosen.mask,"same actual paid native workshop completed 21 cells without duplicate debit"):return
	var stable:=native_state(g)
	v.pan(v.where(center)-v.focus);v.refresh(0.)
	if not check(native_state(g)==stable and v.facilities.has(count),"actual old original workshop view exists, no model mutation"):return
	var holder:Node3D=v.facilities[count].model
	if not check(is_instance_valid(holder) and holder.get_child_count()>0,"actual original paid Smithy holder"):return
	var old:=holder.get_child(0) as Node3D
	if not check(is_instance_valid(old) and old.is_visible_in_tree(),"actual original paid Smithy visual baseline"):return
	var old_meshes:Array=[]
	if old is MeshInstance3D:old_meshes.append(old)
	old_meshes.append_array(old.find_children("*","MeshInstance3D",true,false))
	if not check(old_meshes.size()==1 and old.scene_file_path=="res://art/settlement/siege-workshop.glb","actual exact original Smithy source one mesh"):return
	var old_node:=old_meshes[0] as MeshInstance3D
	var old_mesh:=old_node.mesh;var old_transform:=old.transform;var old_visible:=old.visible
	var old_bounds:AABB=(holder.global_transform.affine_inverse()*old_node.global_transform)*old_mesh.get_aabb()
	var prior_query:=forge_query(holder,count,center)
	var fog_now:PackedByteArray=v.sight_now.duplicate();var fog_then:PackedByteArray=v.sight_then.duplicate()
	evidence["forge_original_visual"]={"source":old.scene_file_path,"scale":[old.scale.x,old.scale.y,old.scale.z],"old_bounds":[[old_bounds.position.x,old_bounds.position.y,old_bounds.position.z],[old_bounds.size.x,old_bounds.size.y,old_bounds.size.z]],"surfaces":old_mesh.get_surface_count(),"native_query":prior_query,"frustum":v.camera.is_position_in_frustum(holder.global_position+Vector3.UP*.8)}
	print("R123_FORGE_BASELINE "+JSON.stringify(evidence.forge_original_visual))
	var forged:Dictionary={};var progress:Array=[];var previous:=""
	for k:int in range(56):
		await process_frame
		v.refresh(0.)
		if not check(native_state(g)==stable and v.sight_now==fog_now and v.sight_then==fog_then,"actual forge source frame native model and fog unchanged"):return
		forged=v.r121_paid_forge_receipt()
		var stage:=JSON.stringify({"maps":forged.loaded_maps,"hold":forged.source_hold,"sites":forged.site_holds,"active":forged.actual_authored_forge_current})
		if stage!=previous:progress.append({"frame":k+1,"state":stage});print("R123_FORGE_ART_STAGE "+stage);previous=stage
		if forged.actual_authored_forge_current or not forged.source_hold.is_empty() or not forged.site_holds.is_empty():break
	evidence["forge_art_progress"]=progress;evidence["actual_forge_art"]=forged
	if not check(forged.get("actual_authored_forge_current",false) and forged.get("actual_seven_broad_2k_materials",false) and not forged.get("hd_quality_ready",true),"actual forge detailed authored material bindings, no raster claim: "+str(forged.get("source_hold",""))+" "+str(forged.get("site_holds",{}))):
		check(old.is_visible_in_tree() and old_node.mesh==old_mesh and old.transform==old_transform and native_state(g)==stable and v.sight_now==fog_now,"held new forge retains actual original Smithy and native model/fog")
		return
	var found:Array=forged.actual_forges.filter(func(row):return row.site==count)
	if not check(found.size()==1 and found[0].actual_native_cells==21 and found[0].actual_original_smithy_mesh_preserved and found[0].native_query_source_unchanged and found[0].actual_forge_source_sha256==FORGE_SHA and found[0].actual_roles.size()==21,"actual new authored source exact current ordinary workshop and native21cells"):return
	var mounted:Dictionary=v.r121_paid_forge.rows.get(holder.get_instance_id(),{})
	if not check(not mounted.is_empty() and is_instance_valid(mounted.group) and mounted.group.is_visible_in_tree() and not old.visible and mounted.old_mesh==old_mesh and old.transform==old_transform and mounted.roles.size()==21,"actual new exact current visual with original Smithy retained, visibility only changed"):return
	var actual_maps:Dictionary=v.r121_paid_forge.textures
	for key:String in FORGE_MAPS:
		var tex:Texture2D=actual_maps.get(key)
		if not check(tex!=null and tex.get_width()==FORGE_MAPS[key][1] and tex.get_height()==FORGE_MAPS[key][1] and tex.resource_name.contains(FORGE_MAPS[key][0]),"actual exact original compatible forge source pin "+key):return
	var total:=0;var mapped:=0;var retained:=0;var seen:Dictionary={}
	for role:Dictionary in mounted.roles:
		var node:MeshInstance3D=role.node
		if not check(is_instance_valid(node) and node.is_visible_in_tree() and node.mesh==role.mesh and node.get_active_material(0)==role.material and node.mesh.surface_get_array_index_len(0)/3==role.tri,"actual real authored forge mesh/material "+String(node.name)):return
		total+=role.tri
		var name:=String(node.name)
		if FORGE_MAPPED.has(name):
			var pin:Array=FORGE_MAPPED[name]
			var mat:=node.get_active_material(0) as StandardMaterial3D
			var band:String=pin[1];var tx:Dictionary=v.r121_paid_forge.textures
			if not check(not seen.has(name) and role.tri==pin[0] and role.band==band and mat!=null and mat.albedo_texture==tx[band+"_diff"] and mat.albedo_texture.get_size()==Vector2(2048,2048) and mat.normal_texture==tx[band+"_normal"] and mat.normal_texture.get_size()==Vector2(1024,1024) and mat.normal_enabled and mat.ao_enabled and mat.ao_texture==tx[band+"_arm"] and mat.roughness_texture==tx[band+"_arm"] and mat.ao_texture.get_size()==Vector2(1024,1024),"actual compatible current 2K diffuse+matching1K PBR role "+name):return
			seen[name]=true;mapped+=role.tri
		else:
			if not check(role.band.is_empty() and role.material==role.original,"actual original forge accent role untouched "+name):return
			retained+=role.tri
	if not check(total==9334 and mapped==6566 and retained==2768 and seen.size()==7,"actual seven broad 6566 triangles high-resolution plus original 2768 accents"):return
	evidence["forge_triangle_roles"]={"all":total,"true_2k_broad":mapped,"original_accents":retained}
	var after_query:=forge_query(holder,count,center)
	if not check(after_query==prior_query and after_query.all(func(hits):return hits[0]==count),"same actual native query hits unchanged through real camera pan"):return
	# Independent actual projected source roof vertex hits via unchanged
	# native query, not a fabricated geometry proxy.
	var roof:MeshInstance3D
	for role:Dictionary in mounted.roles:
		if role.node.name=="body_shingle":roof=role.node
	if not check(is_instance_valid(roof),"actual authored forge roof exists"):return
	var roof_arr:Array=roof.mesh.surface_get_arrays(0)
	var verts:PackedVector3Array=roof_arr[Mesh.ARRAY_VERTEX]
	var hits:Array=[]
	for i:int in range(0,verts.size(),maxi(1,int(verts.size()/12.))):
		var screen:Vector2=v.camera.unproject_position(roof.to_global(verts[i]))
		var ground:Vector3=v.ground_on_screen(screen);var ray:Vector3=-v.camera.global_transform.basis.z
		hits.append(v.facility_at(ground,ray))
	evidence["forge_actual_roof_query_hits"]=hits
	if not check(not hits.is_empty() and hits.all(func(id):return id==count),"actual new source roof sample native facility query returns same workshop"):return
	v.r121_paid_forge.reset()
	if not check(old.visible==old_visible and old.is_visible_in_tree() and old.transform==old_transform and old_node.mesh==old_mesh and native_state(g)==stable and v.sight_now==fog_now and v.sight_then==fog_then,"actual exact original Smithy visual reset and authoritative model/fog intact"):return
	evidence["actual_forge_reset"]=true
