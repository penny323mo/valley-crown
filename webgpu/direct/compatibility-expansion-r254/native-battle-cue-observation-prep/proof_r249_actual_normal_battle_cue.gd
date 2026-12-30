extends SceneTree
## One ordinary 4P native scout and contextual attack. No spawn/teleport,
## model damage edits, fake enemy/contact, grants or artificial fog.
const Scene=preload("res://frontier_r51_spacing_view.tscn")
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const MAX_SCOUT_TICKS=600
const MAX_ATTACK_TICKS=104
var v
var g
var bow:int=-1
var wanted_target:int=-1
var before_hp:float=-1.
var previous_admitted:int=0
var strikes:Array=[]
var failures:Array[String]=[]
var evidence:Dictionary={}
func _initialize():call_deferred("run")
func xy(p:Vector2i)->Array:return [p.x,p.y]
func check(ok:bool,label:String)->bool:
	if not ok:failures.append(label);printerr("FAIL ",label)
	return ok
func finish():
	if is_instance_valid(v) and Scope.active_view(v):
		evidence["actual_last_fx_receipt"]=v.r249_battle_cues.receipt(v)
		evidence["actual_terminal_tick"]=g.ticks
	evidence.merge({"schema":"vc-r249-ordinary-native-battle-cue/1","pass":failures.is_empty(),"failures":failures,"actual_strikes":strikes,"fixture_grants":false,"fixture_actor":false,"fixture_positions":false,"fixture_fog":false,"fixture_damage":false,"actual_raster":false,"actual_physical_input":false,"public":false})
	print("R249_ACTUAL_NORMAL_BATTLE "+JSON.stringify(evidence))
	if is_instance_valid(v) and v.is_inside_tree():root.remove_child(v);v.queue_free()
	quit(0 if failures.is_empty() else 1)
func current_enemy()->int:
	var a:Dictionary=g._actor(v.seat,bow)
	if a.is_empty():return -1
	var best:int=-1
	var best_distance:int=2147483647
	for id:int in g.people:
		var t:Dictionary=g.people[id]
		# Both current fog authorities before target role or HP.
		if not v.visible_now(t.pos) or not g._visible(v.seat,t.pos):continue
		if g.allied(v.seat,t.seat) or t.hp<=0. or not v.units.has(id) or not is_instance_valid(v.units[id]) or not v.units[id].is_visible_in_tree():continue
		var distance:int=g.map.distance(a.pos-t.pos)
		if distance<best_distance or distance==best_distance and id<best:
			best=id;best_distance=distance
	return best
func follow_real_bow():
	var a:Dictionary=g._actor(v.seat,bow)
	if a.is_empty():return
	# Actual camera pan to owned troop's native position; cannot reveal map.
	var focus_delta:Vector3=v.where(a.pos)-v.focus
	focus_delta.y=0.
	v.pan(focus_delta)
func _observe(actor_id:int,target_id:int,tick:int,source_cell:Vector2i,target_cell:Vector2i,role:String):
	var fx=v.r249_battle_cues
	var admitted_delta:int=fx.admitted-previous_admitted
	previous_admitted=fx.admitted
	if target_id!=wanted_target or not g.people.has(target_id):return
	var hp:float=g.people[target_id].hp
	# The exact chosen source/target event only. Other ordinary actual
	# reported strikes on that target update observed preceding HP.
	if actor_id!=bow:
		before_hp=hp
		previous_admitted=v.r249_battle_cues.admitted
		return
	var actual:Dictionary={}
	if is_instance_valid(fx.fx) and not fx.fx.active.is_empty():
		var row:Dictionary=fx.fx.active.back()
		var a:Vector3=row.a
		var b:Vector3=row.b
		actual={"role":str(row.kind),"target_kind":str(row.target_kind),"a":[a.x,a.y,a.z],"b":[b.x,b.y,b.z],"actual_current_segment":fx._segment_current(v,a,b),"actual_source_pose_current":v.cell_at(a)==source_cell,"actual_target_pose_current":v.cell_at(b)==target_cell,"life":row.left}
	strikes.append({"actor":actor_id,"target":target_id,"role":role,"tick":tick,"source_cell":xy(source_cell),"target_cell":xy(target_cell),"actual_native_hp_before_tick_or_previous_commit":before_hp,"actual_native_hp_after_commit":hp,"actual_positive_hp_loss":before_hp>hp,"actual_source_current":v.visible_now(source_cell) and g._visible(v.seat,source_cell),"actual_target_current":v.visible_now(target_cell) and g._visible(v.seat,target_cell),"actual_fx_admitted_delta":admitted_delta,"actual_last_fx_tick":fx.last_tick,"actual_active_last_fx":actual})
	before_hp=hp
	previous_admitted=fx.admitted
func run():
	v=Scene.instantiate();root.add_child(v);await process_frame
	if not check(v.start_lab(4,true),"actual native fresh four-player start"):finish();return
	v.set_process(false)
	g=v.sim
	if not check(Scope.active_view(v) and v.r249_battle_cues.enabled(),"exact native private R249 enabled"):finish();return
	v.refresh(0.)
	if not check(v.r249_battle_cues.receipt(v).actual_bound_current_model,"actual native cue listener attached after real start"):finish();return
	g.r249_unit_strike_committed.connect(_observe)
	for id:int in g.players[0].troop_ids:
		var a:Dictionary=g._actor(0,id)
		if not a.is_empty() and a.kind=="bow" and a.mode=="idle" and v.visible_now(a.pos) and g._visible(0,a.pos):
			bow=id;break
	if not check(bow>=0,"actual initial owned idle archer, not spawned fixture"):finish();return
	# Known static map objective, chosen by distance to own actual entry.
	# No hidden enemy/stock/terrain walkability scan, no alternative retries.
	var flags:Array=g.map.neutral.duplicate()
	var origin:Vector2i=g.people[bow].pos
	flags.sort_custom(func(a:Vector2i,b:Vector2i):
		var d1:int=g.map.distance(a-origin);var d2:int=g.map.distance(b-origin)
		return d1<d2 or d1==d2 and (a.x<b.x or a.x==b.x and a.y<b.y))
	if not check(not flags.is_empty(),"actual existing public map objectives"):finish();return
	var goal:Vector2i=flags[0]
	evidence["scout"]={"actor":bow,"start":xy(origin),"public_objective_cell":xy(goal),"maximum_ticks":MAX_SCOUT_TICKS,"actual_order_accepted":false}
	if not check(g.order_move(0,bow,goal),"single ordinary native scout move accepted"):finish();return
	evidence.scout.actual_order_accepted=true
	var start_tick:int=g.ticks
	# Normal live AI decisions and native model advancement. Batch UI
	# refresh during exploration; never grant sight or move enemy units.
	var contact:int=-1
	while g.ticks-start_tick<MAX_SCOUT_TICKS and not g._actor(0,bow).is_empty() and g.winner<0:
		for i:int in range(12):
			v.advance_one()
		follow_real_bow()
		v.refresh(0.)
		contact=current_enemy()
		if contact>=0:break
		if g._actor(0,bow).is_empty() or g.people[bow].mode=="idle":break
		await process_frame
	evidence.scout.elapsed_ticks=g.ticks-start_tick
	evidence.scout.actual_contact=contact
	if not check(contact>=0,"HOLD no ordinary current native enemy contact on single bounded public-objective scout"):finish();return
	wanted_target=contact
	var target:Dictionary=g.people[wanted_target]
	var a:Dictionary=g._actor(0,bow)
	evidence["attack_order"]={"actor":bow,"target":wanted_target,"source":xy(a.pos),"target_cell":xy(target.pos),"tick":g.ticks,"actual_native_attack_accepted":false}
	if not check(g.attack(0,bow,"unit",wanted_target),"ordinary native accepted attack on actual current visible contact"):finish();return
	evidence.attack_order.actual_native_attack_accepted=true
	var attack_start:int=g.ticks
	# At most one chosen-source commit. Every step gets actual presentation
	# refresh before the next tick, so event admission cannot depend on fake
	# old view coordinates. Stop on first real event even if cue is held.
	while strikes.is_empty() and g.ticks-attack_start<MAX_ATTACK_TICKS and g.winner<0 and not g._actor(0,bow).is_empty() and g.people.has(wanted_target):
		before_hp=float(g.people[wanted_target].hp)
		previous_admitted=v.r249_battle_cues.admitted
		if before_hp<=0.:break
		v.advance_one()
		if not strikes.is_empty():break
		if g._actor(0,bow).is_empty() or g.people[bow].mode!="attack":break
		follow_real_bow()
		v.refresh(0.)
		await process_frame
	if not check(strikes.size()==1,"HOLD exactly one actual chosen native arrow-hit commit not observed"):finish();return
	var hit:Dictionary=strikes[0]
	if not check(hit.actual_positive_hp_loss and hit.actual_source_current and hit.actual_target_current and hit.actual_fx_admitted_delta==1 and hit.actual_last_fx_tick==hit.tick and not hit.actual_active_last_fx.is_empty() and hit.actual_active_last_fx.role=="bow" and hit.actual_active_last_fx.actual_current_segment,"single actual native HP-loss signal with single genuine current-visible bow FX admission"):finish();return
	# One actual visual refresh at same tick generates real ImmediateMesh
	# triangle surface; no claim GPU raster or simulated arrow collision.
	var tick_before:int=g.ticks
	var native_before:Dictionary=g.people.duplicate(true)
	v.r249_battle_cues.tick(v,0.05)
	var fx=v.r249_battle_cues.fx
	evidence["actual_mesh"]={"active":fx.active.size(),"surfaces":fx.geometry.get_surface_count(),"actual_tick_unchanged":g.ticks==tick_before,"actual_people_unchanged":g.people==native_before,"actual_native_node":fx.name}
	check(fx.geometry.get_surface_count()==1 and g.ticks==tick_before and g.people==native_before,"actual native geometry emitted without any extra HP or tick mutation")
	finish()
