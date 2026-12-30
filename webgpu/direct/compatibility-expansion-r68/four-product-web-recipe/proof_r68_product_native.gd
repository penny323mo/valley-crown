extends SceneTree
## HEADLESS STATE-MACHINE FIXTURE ONLY. Synthetic same-page host attestation
## tests actual native state and viewport transitions, never actual GPU evidence.
const Scene=preload("res://frontier_r51_spacing_view.tscn")
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const Formation=preload("res://frontier_r66_spacing_squad_formation.gd")
const Motion=preload("res://frontier_r67_committed_infantry_motion.gd")
const Bridge=preload("res://frontier_r61_native_presentation_bridge.gd")
const WIRE="vc-r61-four-presentation-lease/1"
var failures:Array[String]=[]
var receipt:Dictionary={"schema":"vc-r68-four-product-native-proof/1","headless":true,"synthetic_host_attestation_for_native_state_only":true,"actual_gpu":false,"actual_browser_overlay":false,"actual_pixels":false,"screenshot":false,"export":false,"deployment":false,"pass":false}
var serial:=0
var g
var b
func _initialize():call_deferred("run")
func check(ok:bool,label:String)->bool:
	if not ok:failures.append(label);printerr("FAIL ",label)
	return ok
func finish():
	if b!=null:
		if process_frame.is_connected(b.publish):process_frame.disconnect(b.publish)
		b.dispose()
	if is_instance_valid(g) and g.is_inside_tree():root.remove_child(g);g.queue_free()
	receipt["failures"]=failures;receipt["pass"]=failures.is_empty()
	print("R68_FOUR_PRODUCT_NATIVE_PROOF ",JSON.stringify(receipt))
	quit(0 if failures.is_empty() else 1)
func _request(t:String,p:Dictionary,id:String,changes:Dictionary={})->Dictionary:
	var offer:Dictionary=p.presentation_lease.offer
	serial+=1
	var q:Dictionary={"schema":WIRE,"type":t,"request_id":serial,"session":p.session,"model_instance":offer.model_instance,"lease_id":id}
	if t!="lease_release":
		# Intentionally synthetic header. A Godot headless run cannot prove
		# WebGL2 draw/fence or actual Three overlay; never report this as GPU.
		q.merge({"sequence":offer.sequence,"tick":offer.tick,"token":offer.token,"frame":{"source_session":offer.session,"source_sequence":offer.sequence,"source_tick":offer.tick,"backend":"webgl2","context_confirmed":true,"frame_submitted":true,"gpu_completion_observed":true}})
	if t=="lease_activate":q["overlay_visible"]=true
	q.merge(changes,true)
	return b.dispatch(JSON.stringify(q))
func _same_identity(p:Dictionary,session:int,model:String)->bool:
	return p.active and p.session==session and p.presentation_lease.offer.model_instance==model and str(g.sim.get_instance_id())==model
func _arm_activate(p:Dictionary)->Dictionary:
	var armed:Dictionary=_request("lease_acquire",p,"")
	if not check(armed.accepted and armed.snapshot.presentation_lease.state=="armed" and not g.camera.get_viewport().disable_3d,"acquire ACK keeps true native 3D enabled"):
		return {}
	var next:Dictionary=armed.snapshot
	var id:String=next.presentation_lease.lease_id
	var active:Dictionary=_request("lease_activate",next,id)
	if not check(active.accepted and active.snapshot.presentation_lease.state=="active" and g.camera.get_viewport().disable_3d and active.snapshot.presentation_lease.native_changed_3d,"only accepted synthetic activation changes actual native 3D viewport"):
		return {}
	return active.snapshot
func run():
	g=Scene.instantiate()
	root.add_child(g)
	await process_frame
	b=Bridge.new(g,true)
	g.spacing_render_bridge=b
	check(not b.snapshot().active,"no active prestart native data")
	check(g.title_new.is_visible_in_tree() and not g.title_new.disabled and g.title_new.name=="NewSpacingFour" and g.title_new.text=="開始戰局  ›","real immersive title and original actual start button")
	receipt["actual_title_button"]={"name":str(g.title_new.name),"text":g.title_new.text,"visible":g.title_new.is_visible_in_tree()}
	g.title_new.pressed.emit()
	for i:int in 6:
		await process_frame
		if Scope.active_view(g):break
	if not check(Scope.active_view(g),"real R50 four-player native view + controller"):finish();return
	# Real process_frame watchdog, no actual web host in this headless test.
	process_frame.connect(b.publish)
	var p:Dictionary=b.snapshot(true)
	if not check(p.active and p.schema==WIRE and p.lineage==51 and not g.camera.get_viewport().disable_3d,"actual native 3D active with new wire"):finish();return
	var session:int=p.session
	var model:String=p.presentation_lease.offer.model_instance
	receipt["actual_session"]=session;receipt["actual_model_instance"]=model
	receipt["opening_tick"]=g.sim.ticks
	var rejected:Dictionary=b.dispatch(JSON.stringify({"schema":"vc-r53-spacing-three-render/1","type":"snapshot"}))
	check(not rejected.accepted and not g.camera.get_viewport().disable_3d,"old external wire rejected without suspension")
	p=rejected.snapshot
	rejected=_request("lease_acquire",p,"",{"model_instance":"wrong"})
	check(not rejected.accepted and not g.camera.get_viewport().disable_3d,"wrong actual model rejected")
	p=rejected.snapshot
	rejected=_request("lease_acquire",p,"",{"token":"forged"})
	check(not rejected.accepted and not g.camera.get_viewport().disable_3d,"wrong offer rejected")
	p=rejected.snapshot
	rejected=_request("lease_activate",p,"unarmed")
	check(not rejected.accepted and not g.camera.get_viewport().disable_3d,"early activation denied while true native fallback remains")
	p=_arm_activate(rejected.snapshot)
	if p.is_empty():finish();return
	var active_tick:int=g.sim.ticks
	receipt["active_tick"]=active_tick
	receipt["active_actual_viewport_disable_3d"]=g.camera.get_viewport().disable_3d
	check(_same_identity(p,session,model),"same actual session retained during lease")
	var id:String=p.presentation_lease.lease_id
	var renewal_offer:Dictionary=p
	var renewed:Dictionary=_request("lease_renew",renewal_offer,id)
	if not check(renewed.accepted and renewed.snapshot.presentation_lease.state=="active" and renewed.snapshot.presentation_lease.ack_frame_sequence==renewal_offer.sequence,"distinct offered frame renewal accepted"):
		finish();return
	var expiry:int=b.lease_deadline
	var replay:Dictionary=_request("lease_renew",renewal_offer,id)
	check(not replay.accepted and b.lease_deadline<=expiry,"consumed exact proof rejected; expiry not extended")
	# No frame heartbeat (including no passive snapshot) until actual
	# native watchdog independently restores the previously enabled viewport.
	var wait_start:=Time.get_ticks_msec()
	while b.state!="native" and Time.get_ticks_msec()-wait_start<4200:
		await process_frame
	var after:Dictionary=b.snapshot()
	receipt["expired_actual_viewport_disable_3d"]=g.camera.get_viewport().disable_3d
	receipt["expired_tick"]=g.sim.ticks
	receipt["actual_expiry_reason"]=after.presentation_lease.reason
	check(after.presentation_lease.state=="native" and not g.camera.get_viewport().disable_3d and after.presentation_lease.reason=="lease_expired","actual heartbeat expiry restores true native property without host release")
	check(g.sim.ticks>active_tick and _same_identity(after,session,model),"actual native simulation advanced while leased and retained identity on fallback")
	p=_arm_activate(after)
	if p.is_empty():finish();return
	# Existing pause callback, not a lease command or model reset.
	g.pause_ui.toggle_requested.emit()
	await process_frame
	var paused:Dictionary=b.snapshot()
	receipt["actual_user_pause"]=g.match_paused
	receipt["actual_paused_tick"]=g.sim.ticks
	receipt["paused_actual_viewport_disable_3d"]=g.camera.get_viewport().disable_3d
	check(g.match_paused and paused.presentation_lease.state=="native" and not g.camera.get_viewport().disable_3d and _same_identity(paused,session,model),"real native user pause independently restores display without releasing pause")
	var denied:Dictionary=_request("lease_acquire",paused,"")
	check(not denied.accepted and g.match_paused and not g.camera.get_viewport().disable_3d,"paused native battle cannot acquire lease")
	g.pause_ui.toggle_requested.emit()
	await process_frame
	p=_arm_activate(b.snapshot())
	if p.is_empty():finish();return
	var released:Dictionary=_request("lease_release",p,p.presentation_lease.lease_id)
	check(released.accepted and released.snapshot.presentation_lease.state=="native" and not g.camera.get_viewport().disable_3d and _same_identity(released.snapshot,session,model),"explicit release restores actual native property and identity")
	receipt["last_tick"]=g.sim.ticks
	check(not g.capture_realm_session().ok and not is_instance_valid(g.pause_ui.save_button),"no save path acquired")
	g.set_process(false)
	check(_combat_motion_fixture(g),"actual committed infantry attack fixture")
	check(_squad_fixture(g),"actual R66 squad native regression fixture")
	finish()

func _orders(g,ids:Array)->Dictionary:
	var q:Dictionary={}
	for id:int in ids:
		var a:Dictionary=g.people[id]
		q[id]=[a.mode,a.goal,a.path.duplicate(),a.cursor,a.cargo,a.job]
	return q

func _squad_fixture(v)->bool:
	var g=v.sim
	var entry:Vector2i=g.players[0].entry
	var occupied:Dictionary={}
	for a:Dictionary in g.people.values():
		if a.hp>0.0:occupied[a.pos]=true
	var starts:Array[Vector2i]=[]
	for p:Vector2i in g.map.area(entry,10):
		if g._visible(0,p) and g._free(p) and not occupied.has(p):starts.append(p)
	if not check(starts.size()>=12,"twelve distinct currently visible fixture cells"):return false
	var ids:Array[int]=[]
	for i:int in 12:
		var kind:String=["spear","horse","bow"][i%3]
		var id:int=g._spawn(0,kind,starts[i])
		g.players[0].troop_ids.append(id)
		ids.append(id)
	v.refresh(0.)
	var before:Dictionary=_orders(g,ids)
	var bank:Array=g.bank(0)
	var anchor=Vector2i.ZERO
	var chosen:Dictionary={}
	# Bounded read-only choice over actual native visible empty ground.
	var attempts:=0
	for p:Vector2i in g.map.area(entry,16):
		if g.map.distance(p-entry)<5 or not v.visible_now(p) or not g._visible(0,p) or not g._free(p):continue
		attempts+=1
		var q:=Formation.plan(g,0,ids,p,v.visible_now)
		if q.get("orders",[]).size()==ids.size():
			anchor=p;chosen=q;break
		if attempts>=32:break
	if not check(not chosen.is_empty(),"complete twelve-slot formation on real Timber map"):return false
	check(_orders(g,ids)==before and g.bank(0)==bank,"planning is read-only")
	var seen:Dictionary={}
	var rank_depth:Dictionary={0:[],1:[],2:[]}
	for row:Dictionary in chosen.orders:
		check(not seen.has(row.goal),"distinct arrival goal per actor")
		seen[row.goal]=true
		var start:Vector2i=g.people[row.id].pos
		for cell:Vector2i in row.cells:
			check(g._free(cell) and v.visible_now(cell) and g._visible(0,cell),"actual known walkable route cell")
			check(g.map.distance(cell-start)==1,"adjacent native route cell")
			start=cell
		check(start==row.goal,"route ends at assigned goal")
		var delta:Vector2=g.map.world_position(row.goal,1.0)-g.map.world_position(anchor,1.0)
		rank_depth[{"spear":0,"horse":1,"bow":2}[row.kind]].append(delta.dot(chosen.heading))
	var means:Array=[]
	for band:int in 3:
		var sum_depth:=0.0
		for n:float in rank_depth[band]:sum_depth+=n
		means.append(sum_depth/rank_depth[band].size())
	check(means[0]>means[1] and means[1]>means[2],"spear front, horse middle, bows rear measured from assigned ground slots")
	# A current occupied anchor must refuse the whole formation, not move a
	# subset; preserve an already-active actual native move.
	var worker:int=g.players[0].worker_ids[0]
	var blocked:Vector2i=g.people[worker].pos
	check(g.order_move(0,ids[0],chosen.orders[0].goal),"native previous move installed")
	var prior_moves:=_orders(g,ids)
	var refuse:=Formation.issue(g,0,ids,blocked,v.visible_now)
	check(refuse.get("reason","") in ["occupied_anchor","blocked_anchor"] and refuse.get("ordered",[]).is_empty() and _orders(g,ids)==prior_moves,"atomic occupied formation refusal")
	var foreign:int=g.players[1].troop_ids[0]
	var enemy_before:Dictionary=_orders(g,[foreign])
	check(Formation.issue(g,0,[ids[0],foreign],anchor,v.visible_now).is_empty(),"foreign unit rejected by native actor ownership")
	check(_orders(g,[foreign])==enemy_before,"foreign order unchanged")
	# Real live view ground command path; selection fixture set explicitly,
	# so do not claim that drag/tap hardware itself was tested by this proof.
	v.selected_group.assign(ids);v.selected=ids[0]
	if not check(v.group_move(anchor),"exact native live ground group dispatch"):return false
	var ordered:=0;var goals:Dictionary={}
	for id:int in ids:
		var a:Dictionary=g.people[id]
		if a.mode=="move" and a.has("march") and a.has("march_speed"):
			ordered+=1;goals[id]=a.goal
	check(ordered==12,"all twelve received native paced moves")
	check(g.bank(0)==bank,"no resource/economy mutation from movement")
	for i:int in 180:
		g.advance_ticks(1)
		if ids.all(func(id):return g.people[id].pos==goals.get(id) and g.people[id].mode=="idle"):break
	var arrived:=0
	for id:int in ids:
		if g.people[id].pos==goals.get(id) and g.people[id].mode=="idle":arrived+=1
	check(arrived==12,"all twelve reached assigned positions under native simulation")
	receipt["squad"]={"fixture_units":ids.size(),"anchor":str(anchor),"rank_depth_means":means,"ordered":ordered,"arrived":arrived,"distinct_goals":seen.size(),"native_tick":g.ticks,"paid_production_tested":false,"physical_phone_tested":false}
	return arrived==12 and ordered==12

func _combat_motion_fixture(v)->bool:
	# Spawn-only known fixture for actual combat commit, not paid production.
	# Never emit the visual signal ourselves or play a fake animation.
	var m=v.sim
	var entry:Vector2i=m.players[0].entry
	var pair:Array[Vector2i]=[]
	var occupied:Dictionary={}
	for z:Dictionary in m.people.values():
		if z.hp>0.0:occupied[z.pos]=true
	for x:Vector2i in m.map.area(entry,8):
		if occupied.has(x) or not m._free(x) or not v.visible_now(x) or not m._visible(0,x):continue
		for y:Vector2i in m.map.area(x,1):
			if y!=x and not occupied.has(y) and m._free(y) and v.visible_now(y) and m._visible(0,y):pair=[x,y];break
		if pair.size()==2:break
	if not check(pair.size()==2,"visible adjacent free combat fixture cells"):return false
	var a:int=m._spawn(0,"spear",pair[0]);m.players[0].troop_ids.append(a)
	var enemy:int=m._spawn(2,"bow",pair[1]);m.players[2].troop_ids.append(enemy)
	v.refresh(0.)
	if not check(v.units.has(a) and v.units.has(enemy) and Motion.supported(v.units[a],m.people[a]) and Motion.supported(v.units[enemy],m.people[enemy]),"actual native rigs and authored clips"):return false
	var before:float=m.people[enemy].hp
	if not check(m.attack(0,a,"unit",enemy),"actual native combat order accepted"):return false
	var proof:Dictionary={}
	for i:int in 24:
		m.advance_ticks(1);v.refresh(.1)
		if not m.people.has(enemy) or not v.units.has(a):break
		var hp:float=m.people[enemy].hp
		var node:Node3D=v.units[a]
		var pose:Dictionary=node.get_meta(Motion.POSE,{})
		var player:AnimationPlayer=node.get_meta("rig_anim") as AnimationPlayer
		if hp<before and pose.get("active")=="attack" and player.current_animation=="attack":
			proof={"tick":m.ticks,"hp_before":before,"hp_after":hp,"actual_attack_clip":str(player.current_animation),"actual_mode":m.people[a].mode,"fixture_spawn_only":true,"synthetic_commit":false}
			break
	receipt["motion"]=proof
	return not proof.is_empty()
