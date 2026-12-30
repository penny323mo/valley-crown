extends SceneTree
## Developer-only R50 source harness for a future isolated exact R46/R47/R48 run.
## Real native match actions and ordinary AI; no state injection, storage, or route activation.
const Scene=preload("res://frontier_r46_parallel_fronts_view.tscn")
const Scope=preload("res://frontier_r46_parallel_fronts_scope.gd")
const ModelCodec=preload("res://frontier_r47_parallel_match_checkpoint_candidate.gd")
const SessionCodec=preload("res://frontier_r47_parallel_session_checkpoint_candidate.gd")
const ViewCodec=preload("res://frontier_r47_parallel_view_checkpoint_candidate.gd")
const Slot=preload("res://frontier_r47_parallel_slot_candidate.gd")
const Resume=preload("res://frontier_r47_parallel_resume_candidate.gd")
const Mount=preload("res://frontier_r48_parallel_restore_mount.gd")
const Pinned=preload("res://frontier_r47_parallel_save_source_pins.gd")
const FLAG:=2
# Static scenario geography, not a fog bypass. These are ordinary ground
# destinations selected from the fixed V45 blueprint. Stock jobs are only
# selected from genuinely current visible, owned fields after the march.
const FLAG_POINT:=Vector2i(0,-90)
const FLAG_GUARD_POINT:=Vector2i(1,-91)
const WORKER_FLAG_POINT:=Vector2i(2,-91)
const SURVEY_POINT:=Vector2i(8,-101)
const WORKER_SURVEY_POINT:=Vector2i(7,-101)
const MAX_PLAY_TICKS:=480
var checks:=0
var failures:Array=[]
var receipt:Dictionary={"scope":"R50 actual 6P outer-neutral gameplay then R47 in-memory transport and R48 isolated title mount; no storage/browser/activation","pass":false,"outer_neutral_qualified":false,"midgame_title_restore_qualified":false,"central_neutral":"not attempted or qualified"}
var deliveries:Array=[]
var progress:Array=[]
var stage_elapsed:=0
func _initialize():call_deferred("run")
func ck(v:bool,label:String)->bool:
	checks+=1
	if not v:failures.append(label);printerr("FAIL ",label)
	return v
func done():
	receipt["checks"]=checks;receipt["failures"]=failures;receipt["pass"]=failures.is_empty()
	receipt["progress"]=progress;receipt["satellite_deliveries"]=deliveries
	print("R50_PARALLEL_NEUTRAL_RESTORE_PROOF ",JSON.stringify(receipt))
	quit(0 if failures.is_empty() else 1)
func ai_wire(bot)->Dictionary:
	var sc:=SessionCodec.new()
	sc.codec.error="";sc.codec.nodes=0
	var packed:Variant=sc.codec._pack(sc._snapshot(bot,SessionCodec.ParallelKind))
	return {"ok":sc.codec.error.is_empty(),"text":JSON.stringify(packed)}
func actor_state(g,id:int)->Dictionary:
	if not g.people.has(id):return {}
	var a:Dictionary=g.people[id]
	return {"id":id,"kind":a.kind,"hp":a.hp,"cell":[a.pos.x,a.pos.y],"goal":[a.goal.x,a.goal.y],"mode":a.mode,"cargo":a.cargo,"material":a.material,"job":a.job,"phase":a.phase}
func mark(v,tag:String,ids:Array)->void:
	var g=v.sim
	var f:Dictionary=g.outposts[FLAG]
	var actors:Array=[]
	for id:int in ids:actors.append(actor_state(g,id))
	var visible:bool=g._visible(0,f.pos)
	progress.append({"milestone":tag,"tick":g.ticks,"flag_visible":visible,"flag_owner_if_visible":f.owner if visible else null,"flag_hp_if_visible":f.hp if visible else null,"bank":g.bank(0),"actors":actors})
	print("R50_NEUTRAL_MILESTONE ",JSON.stringify(progress.back()))
func on_delivery(seat:int,worker:int,node:int,kind:int,amount:int,position:Vector2i)->void:
	# Actual native immutable-origin delivery signal, not inferred solely from
	# bank differences (other home gatherers can deposit at the same tick).
	if seat==0:
		deliveries.append({"worker":worker,"node":node,"kind":kind,"amount":amount,"cell":[position.x,position.y]})
		print("R50_NEUTRAL_DELIVERY ",JSON.stringify(deliveries.back()))
func advance(v,deadline:int,stop:Callable)->bool:
	var g=v.sim
	while stage_elapsed<MAX_PLAY_TICKS and g.ticks<deadline and g.winner<0:
		if stop.call():return true
		var tick:int=g.ticks
		v.advance_one()
		if g.ticks!=tick+1:return false
		stage_elapsed+=1
		if stage_elapsed%5==0:v.refresh(0.)
		else:v.refresh_sight()
	return stop.call()
func next_fog(g,explored:PackedByteArray)->Dictionary:
	var current:=PackedByteArray()
	current.resize(g.map.width*g.map.width)
	var out:=explored.duplicate()
	for point:Vector2i in g._repair_visible_cells(0):
		if g.map.distance(point)>=g.map.radius:continue
		var idx:int=g.map.index(point)
		current[idx]=255;out[idx]=128
	return {"current":current,"explored":out}
func native_outer_gameplay(v)->bool:
	var g=v.sim
	if not ck(g.outposts.size()>FLAG and g.outposts[FLAG].pos==FLAG_POINT,"exact V45 fixed outer objective geography"):return false
	var p:Dictionary=g.players[0]
	var spear:int=p.troop_ids[0]
	var bow:int=p.troop_ids[1]
	var worker:int=p.worker_ids[5]
	var ids:Array=[spear,bow,worker]
	var start:int=g.ticks
	var flag:Dictionary=g.outposts[FLAG]
	g.satellite_delivered.connect(on_delivery)
	mark(v,"opening",ids)
	# One ordinary native order per unit. Target is a static map objective;
	# unseen occupancy/ownership never selects an alternate destination.
	var m1:bool=g.order_move(0,spear,FLAG_POINT)
	var m2:bool=g.order_move(0,bow,FLAG_GUARD_POINT)
	var m3:bool=g.order_move(0,worker,WORKER_FLAG_POINT)
	if not ck(m1 and m2 and m3,"native march accepted for two guards and worker"):
		mark(v,"march_rejected",ids);return false
	var arrived:=advance(v,start+160,func():
		return g.people[spear].hp>0. and g.people[bow].hp>0. and g.people[worker].hp>0. and g.people[spear].pos==FLAG_POINT and g.people[bow].pos==FLAG_GUARD_POINT and g.people[worker].pos==WORKER_FLAG_POINT and g._visible(0,FLAG_POINT))
	mark(v,"arrival",ids)
	if not ck(arrived,"real guards and worker arrive within bounded march, reveal flag"):return false
	if not ck(g._visible(0,flag.pos) and flag.owner==-1,"currently visible neutral flag, not hidden or already claimed"):return false
	var bank_before:Array=g.bank(0)
	var claimed:bool=g.claim(0,FLAG)
	var bank_after:Array=g.bank(0)
	receipt["claim"]={"tick":g.ticks,"accepted":claimed,"before":bank_before,"after":bank_after,"owner":flag.owner,"hp":flag.hp}
	print("R50_NEUTRAL_CLAIM ",JSON.stringify(receipt.claim))
	if not ck(claimed and flag.owner==0 and flag.hp>0. and bank_before[0]-bank_after[0]==15 and bank_before[1]-bank_after[1]==25 and bank_before[2]==bank_after[2],"actual single paid neutral claim 15F 25W"):return false
	mark(v,"paid_claim",ids)
	# Keep spear at the claimed flag. The other guard and worker take an
	# ordinary nearby survey point, genuinely exposing remote field contacts.
	if not ck(g.order_move(0,bow,SURVEY_POINT) and g.order_move(0,worker,WORKER_SURVEY_POINT),"native survey movement accepted"):return false
	var surveyed:=advance(v,g.ticks+120,func():
		return g.people[bow].hp>0. and g.people[worker].hp>0. and g.people[bow].pos==SURVEY_POINT and g.people[worker].pos==WORKER_SURVEY_POINT)
	mark(v,"survey_arrival",ids)
	if not ck(surveyed and flag.owner==0 and flag.hp>0.,"actual remote sight while flag remains owned"):return false
	# Discover only visible accessible owned ore. Select the smallest finite
	# ordinary pile for a realistic complete two-haul depletion; no retry.
	var choices:Array[int]=[]
	for node:int in flag.stocks:
		var s:Dictionary=g.stock[node]
		if s.owner==0 and s.source==FLAG and s.kind==2 and s.left>0 and g._visible(0,s.pos) and g._satellite_available(0,node) and g.satellite_contacts(node).any(func(c):return g._visible(0,c) and g._free(c)):
			choices.append(node)
	choices.sort_custom(func(a,b):
		return g.stock[a].left<g.stock[b].left if g.stock[a].left!=g.stock[b].left else a<b)
	if not ck(not choices.is_empty(),"genuine currently visible owned and uncontested finite outer ore"):return false
	var node:int=choices[0]
	var stock:Dictionary=g.stock[node]
	var quantity:int=stock.left
	var deposits_before:Array=p.deposited.duplicate()
	var initial_mask:bool=g.map.stock_mask.has(stock.pos)
	receipt["outer_stock"]={"node":node,"source":FLAG,"kind":stock.kind,"cell":[stock.pos.x,stock.pos.y],"before":quantity,"had_physical_mask":initial_mask,"order_tick":g.ticks}
	# Physical path must pass ordinary native visibility, contest and cargo gates.
	var ordered:bool=g.gather(0,worker,node)
	receipt.outer_stock["accepted"]=ordered
	print("R50_NEUTRAL_STOCK ",JSON.stringify(receipt.outer_stock))
	if not ck(ordered,"single legal native satellite gather"):return false
	var delivered_all:=advance(v,g.ticks+240,func():
		var sum:=0
		for row:Dictionary in deliveries:
			if row.node==node and row.worker==worker:sum+=int(row.amount)
		return stock.left==0 and sum==quantity and g.people[worker].cargo==0)
	var sum_delivered:=0
	var exact_destination:=true
	for row:Dictionary in deliveries:
		if row.node!=node or row.worker!=worker:continue
		sum_delivered+=int(row.amount)
		exact_destination=exact_destination and row.kind==2 and row.cell==[FLAG_POINT.x,FLAG_POINT.y]
	receipt.outer_stock["after"]=stock.left
	receipt.outer_stock["delivered"]=sum_delivered
	receipt.outer_stock["deposited_before"]=deposits_before
	receipt.outer_stock["deposited_after"]=p.deposited.duplicate()
	receipt.outer_stock["reclaimed"]=g.map.reclaimed.has(stock.pos)
	receipt.outer_stock["mask_remaining"]=g.map.stock_mask.has(stock.pos)
	receipt.outer_stock["final_flag_owner"]=flag.owner
	mark(v,"harvest_end",ids)
	if not ck(delivered_all and sum_delivered==quantity and quantity>0 and stock.left==0 and p.deposited[2]-deposits_before[2]>=quantity and exact_destination and flag.owner==0 and flag.hp>0.,"real depleted outer stock with all native provenance deliveries to the intact owned flag"):return false
	if not ck(initial_mask and not g.map.stock_mask.has(stock.pos) and g.map.reclaimed.has(stock.pos),"actual depleted field physical reclamation"):return false
	receipt["outer_neutral_qualified"]=true
	return true
func qualify_restore(v):
	var g=v.sim
	if not ck(Scope.active_view(v) and g.winner<0 and g._live(0),"active in-scope match for partial or full midgame capture"):return
	v.pan(Vector3(-3.,0.,2.))
	v.refresh(0.)
	v.set_match_paused(true)
	v.refresh(0.)
	if not ck(v.match_paused and Scope.controller(g,v.bots),"actual paused canonical midgame view"):return
	var current:PackedByteArray=v.sight_now.duplicate()
	var explored:PackedByteArray=v.sight_then.duplicate()
	var live_memory:=ViewCodec.new()._live_memory(v)
	var baseline:=ModelCodec.new()._encode_model_wire(g)
	var ai_baseline:=ai_wire(v.bots)
	if not ck(baseline.ok and ai_baseline.ok,"actual complete native and AI wire baseline"):return
	var raw:=ViewCodec.new().capture(v)
	receipt["capture_error"]=raw.get("error","")
	if not ck(raw.ok,"actual canonical midgame in-memory capture"):return
	var transport:=Slot.new().encode_verified(raw.text)
	if not ck(transport.ok and not Slot.STORAGE_QUALIFIED,"memory compression only, storage gate closed"):return
	var r:=Resume.decode_transport(Resume.CANDIDATE_PRESET,6,transport.text)
	receipt["decode_error"]=r.get("error","")
	if not ck(r.ok and r.candidate_only and r.model!=g and r.bot!=v.bots and Scope.controller(r.model,r.bot),"independent exact decoded midgame controller"):return
	var restored:=ModelCodec.new()._encode_model_wire(r.model)
	var restored_ai:=ai_wire(r.bot)
	if not ck(restored.ok and restored.text==baseline.text and restored_ai.ok and restored_ai.text==ai_baseline.text and r.current==current and r.explored==explored and r.memory==live_memory,"full detached decode state/AI/camera/fog/memory equal"):return
	receipt["capture_tick"]=g.ticks
	receipt["capture_sha256"]=raw.text.sha256_text()
	receipt["transport_sha256"]=transport.text.sha256_text()
	receipt["view_bytes"]=raw.text.to_utf8_buffer().size()
	receipt["transport_bytes"]=transport.text.to_utf8_buffer().size()
	print("R50_CAPTURE ",JSON.stringify({"tick":receipt.capture_tick,"sha256":receipt.capture_sha256,"view_bytes":receipt.view_bytes,"transport_sha256":receipt.transport_sha256,"transport_bytes":receipt.transport_bytes}))
	var model_id:int=g.get_instance_id()
	var bot_id:int=v.bots.get_instance_id()
	if not ck(not Mount.restore_from_transport(v,transport.text) and v.sim.get_instance_id()==model_id and v.bots.get_instance_id()==bot_id,"active match protected against replacement"):return
	v._show_lab_menu()
	await process_frame
	if not ck(Mount.title_scope(v),"actual isolated return to native title"):return
	if not ck(Mount.restore_from_transport(v,transport.text),"actual title-only paused native mount and canonical recapture"):return
	v.set_process(false)
	var mounted_model:=ModelCodec.new()._encode_model_wire(v.sim)
	var mounted_ai:=ai_wire(v.bots)
	if not ck(Scope.active_view(v) and v.match_paused and v.sim.get_instance_id()!=model_id and v.bots.get_instance_id()!=bot_id and mounted_model.ok and mounted_model.text==baseline.text and mounted_ai.ok and mounted_ai.text==ai_baseline.text,"mounted independent exact model and AI restore"):return
	if not ck(v.sight_now==current and v.sight_then==explored and ViewCodec.new()._live_memory(v)==live_memory,"mounted full native fog and camera/view memory"):return
	if receipt.outer_neutral_qualified:
		var target:int=receipt.outer_stock.node
		if not ck(v.sim.stock[target].left==0 and not v.sim.map.stock_mask.has(v.sim.stock[target].pos) and v.sim.map.reclaimed.has(v.sim.stock[target].pos) and v.sim.outposts[FLAG].owner==0,"mounted real captured flag and depleted reclaimed outer field"):return
	if not ck(not is_instance_valid(v.pause_ui.save_button) and not v.capture_realm_session().ok and not Slot.STORAGE_QUALIFIED,"existing live slot/save action remains disabled"):return
	# Resume via actual native pause control method; advance detached decoder
	# with same native sim+AI step. No fabricated next snapshot.
	v.set_match_paused(false)
	v.advance_one();v.refresh(0.)
	r.model.advance_ticks();r.bot.update()
	var na:=ModelCodec.new()._encode_model_wire(v.sim)
	var nb:=ModelCodec.new()._encode_model_wire(r.model)
	var aa:=ai_wire(v.bots)
	var ab:=ai_wire(r.bot)
	var fog:=next_fog(r.model,r.explored)
	if not ck(not v.match_paused and v.sim.ticks==receipt.capture_tick+1 and r.model.ticks==v.sim.ticks and na.ok and nb.ok and na.text==nb.text and aa.ok and ab.ok and aa.text==ab.text,"actual mounted resume deterministic next model and AI tick"):return
	if not ck(fog.current==v.sight_now and fog.explored==v.sight_then and r.memory.focus==[v.focus.x,v.focus.z] and r.memory.zoom==v.camera.size,"actual resumed next fog and unchanged camera"):return
	receipt["next_tick"]=v.sim.ticks
	receipt["midgame_title_restore_qualified"]=true
func run():
	receipt["source_bundle_sha256"]=Pinned.SOURCE_BUNDLE_SHA256
	var v=Scene.instantiate()
	root.add_child(v)
	await process_frame
	if not ck(Mount.title_scope(v) and v.title_new.is_visible_in_tree() and not v.title_new.disabled,"exact actual fresh-only R46 title"):done();return
	v.title_new.pressed.emit()
	for i:int in 6:
		await process_frame
		if Scope.active_view(v):break
	v.set_process(false)
	if not ck(Scope.active_view(v) and not v.match_paused and Scope.controller(v.sim,v.bots),"exact R46 model and actual normal AI"):done();return
	var achieved:=native_outer_gameplay(v)
	receipt["outer_neutral_qualified"]=achieved
	receipt["actual_play_ticks"]=stage_elapsed
	# A failed outer attempt is not silently converted to a success. If the
	# still-active match actually progressed, separately verify its present
	# midgame title mount as partial independent evidence.
	if stage_elapsed>0:await qualify_restore(v)
	else:ck(false,"no legitimate progressed game for midgame capture")
	root.remove_child(v);v.queue_free()
	await process_frame
	done()
