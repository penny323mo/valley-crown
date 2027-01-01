extends RefCounted
## Exact 4P current native commit -> existing short-lived battle accent.
## No projectile collision, travel time, extra damage or target prediction.
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const BattleArt=preload("res://frontier_battle_fx.gd")
const SixScope=preload("res://frontier_r46_parallel_fronts_scope.gd")
const DuelScope=preload("res://frontier_r62_duel_art_scope.gd")
const SIX_BOW_CAP=6
const HIT_HEALTH_CAP=12
const HIT_HEALTH_TICKS=14
const HIT_HEALTH_SIZE=Vector2(30.,5.)
const HIT_HEALTH_PALETTE=[Color("#71a8bb"),Color("#ca7266")]
# The existing field HUD uses #17221e and a #b39a70 border.
# Draw tiny, unlit, non-interactive, screen-space bars below the HUD.
class NativeHitHealth extends Node2D:
	var rows:Array[Dictionary]=[]
	func set_rows(next:Array[Dictionary]):
		rows=next
		visible=not rows.is_empty()
		queue_redraw()
	func _draw():
		for row:Dictionary in rows:
			var r:Rect2=row.rect
			draw_rect(r,Color("#17221e"))
			draw_rect(Rect2(r.position+Vector2.ONE,Vector2((r.size.x-2.)*float(row.ratio),r.size.y-2.)),row.tint)
			draw_rect(r,Color("#b39a70"),false,1.)

const PROFILE="vc-r249-native-current-committed-unit-cues/1"
var model
var view_ref:WeakRef
var fx
var admitted:int=0
var retired:int=0
var last_tick:int=-1
var hit_health_recent:Dictionary={}
var hit_health_layer:CanvasLayer
var hit_health_overlay:NativeHitHealth


func enabled()->bool:return "--r249-native-battle-cues" in OS.get_cmdline_user_args()
func _scope(v)->bool:
	return enabled() and Scope.active_view(v) and not v.match_paused and not v.orientation_suspended and v.debrief==null and not v.match_menu_open() and not v.expanded_map_open() and v.sim.winner<0 and is_instance_valid(v.world)

func reset():
	_hit_health_reset()
	if is_instance_valid(model):
		if model.has_signal("r249_unit_strike_committed") and model.r249_unit_strike_committed.is_connected(_record):model.r249_unit_strike_committed.disconnect(_record)
		if model.has_signal("infantry_visual_action_committed") and model.infantry_visual_action_committed.is_connected(_record_six_bow):model.infantry_visual_action_committed.disconnect(_record_six_bow)
	if is_instance_valid(fx):
		fx.clear()
		fx.hide()
		fx.queue_free()
	fx=null;model=null;view_ref=null;admitted=0;retired=0;last_tick=-1

func _point_current(v,p:Vector3)->bool:
	var cell:Vector2i=v.cell_at(p)
	return v.visible_now(cell) and v.sim._visible(v.seat,cell)
func _segment_current(v,a:Vector3,b:Vector3)->bool:
	# Both authoritative native fog and current presentation mask along
	# the entire short segment, including possible diagonal corner cells.
	# Four subcell samples per cell and conservative cardinal neighbours
	# where a sample lies on a cell edge. No hidden trajectory retained.
	var distance:float=Vector2(a.x-b.x,a.z-b.z).length()
	var steps:int=maxi(1,ceili(distance/(v.CELL*.2)))
	if steps>64:return false
	for i:int in range(steps+1):
		var p:Vector3=a.lerp(b,float(i)/float(steps))
		if not _point_current(v,p):return false
		# Half of the sample spacing on both map axes covers the visual
		# tracer width and the cell-corner boundary in the square map.
		for d:Vector3 in [Vector3(.07,0.,0.),Vector3(-.07,0.,0.),Vector3(0.,0.,.07),Vector3(0.,0.,-.07)]:
			if not _point_current(v,p+d):return false
	return true
func _rendered(v,id:int,cell:Vector2i)->Dictionary:
	if not v.visible_now(cell) or not v.sim._visible(v.seat,cell) or not v.units.has(id):return {}
	var n:Node3D=v.units[id]
	if not is_instance_valid(n) or not n.is_visible_in_tree():return {}
	var point:Vector3=n.global_position
	# Last actual render may still be interpolating a prior native pose.
	# Refuse distant/mismatched pose, don't infer a visual projectile origin.
	var actual:Vector3=v.where(cell)
	if Vector2(point.x-actual.x,point.z-actual.z).length()>v.CELL:return {}
	var middle:Vector3=point+Vector3.UP*.52
	if v.camera.is_position_behind(middle) or not v.get_viewport().get_visible_rect().has_point(v.camera.unproject_position(middle)):return {}
	return {"point":point}
func _record(actor_id:int,target_id:int,source_tick:int,source_cell:Vector2i,target_cell:Vector2i,role:String):
	var v=view_ref.get_ref() if view_ref!=null else null
	if v==null or not _scope(v) or v.sim!=model or not is_instance_valid(fx) or source_tick!=model.ticks:return
	# Read actual unit semantics after both current native cells are known.
	if not v.visible_now(source_cell) or not v.visible_now(target_cell) or not model._visible(v.seat,source_cell) or not model._visible(v.seat,target_cell):return
	var source:Dictionary=model.people.get(actor_id,{})
	var target:Dictionary=model.people.get(target_id,{})
	if source.is_empty() or target.is_empty() or source.kind!=role or source.pos!=source_cell or target.pos!=target_cell or model.allied(source.seat,target.seat):return
	var a:Dictionary=_rendered(v,actor_id,source_cell)
	var b:Dictionary=_rendered(v,target_id,target_cell)
	if a.is_empty() or b.is_empty() or not _segment_current(v,a.point,b.point):return
	# Existing native game FX geometry/color; a post-commit tracer
	# for bow and a contact accent for melee. Never delay damage or invent
	# a hit during approach. Existing tower effects are separate.
	fx.strike(a.point,b.point,role,"unit",int(model.players[source.seat].team))
	admitted+=1;last_tick=source_tick

func tick(v,delta:float):
	# Existing R51 already calls this once after authoritative refresh.
	# No-argument native product gets the same committed-bow presentation
	# as R102; every explicit private flag retains the historical path.
	if _default_four_route(v):
		_tick_native_bow(v,delta,4)
		return
	if not _scope(v):
		if is_instance_valid(fx):
			if not fx.active.is_empty() or fx.geometry.get_surface_count()>0:fx.clear()
			fx.hide()
		return
	if model!=v.sim or not is_instance_valid(fx) or fx.get_parent()!=v.world:
		reset()
		model=v.sim;view_ref=weakref(v)
		fx=BattleArt.new();fx.name="R249ActualCommittedUnitContactFX";v.world.add_child(fx)
		model.r249_unit_strike_committed.connect(_record)
	# Existing exact native view world has identity and the actual authored
	# unit coordinates are world coordinates; no hidden query or collider.
	fx.show()
	var before:int=fx.active.size()
	if before==0:return
	fx.active=fx.active.filter(func(hit):return _segment_current(v,hit.a,hit.b))
	retired+=before-fx.active.size()
	if fx.active.is_empty():fx.clear();return
	fx.advance(delta,func(p):return _point_current(v,p))
func receipt(v)->Dictionary:
	var result:Dictionary={"schema":PROFILE,"explicit_private_enabled":enabled(),"actual_bound_current_model":_scope(v) and model==v.sim and is_instance_valid(fx),"actual_visible_commits_admitted":admitted,"actual_active_fx":fx.active.size() if is_instance_valid(fx) else 0,"actual_fog_retired":retired,"last_actual_admitted_model_tick":last_tick,"actual_geometry_or_damage_changed":false,"actual_raster_verified":false}
	if _default_four_route(v):
		result["default_native_bow_only"]=true
		result["actual_bound_current_model"]=_scope_four(v) and model==v.sim and is_instance_valid(fx)
	return result

# Canonical native default R51 and R102 bow contact only. The 4P opt-in
# presentation above, tower FX, experimental large/R218 and Web remain.
func _default_four_route(v)->bool:
	return not OS.has_feature("web") and OS.get_cmdline_user_args().is_empty() and Scope.scene(v)

func _scope_four(v)->bool:
	return _default_four_route(v) and Scope.active_view(v) and not v.match_paused and not v.orientation_suspended and v.debrief==null and not v.match_menu_open() and not v.expanded_map_open() and v.sim.winner<0 and is_instance_valid(v.world)
func _default_duel_route(v)->bool:
	return not OS.has_feature("web") and OS.get_cmdline_user_args().is_empty() and DuelScope.scene(v)

func _scope_duel(v)->bool:
	return _default_duel_route(v) and DuelScope.active_view(v) and v.sim.open_identity==DuelScope.MODEL_ID and not v.match_paused and not v.orientation_suspended and v.debrief==null and not v.match_menu_open() and not v.expanded_map_open() and v.sim.winner<0 and is_instance_valid(v.world)

func _scope_six(v)->bool:
	return not OS.has_feature("web") and SixScope.active_view(v) and v.sim.open_identity==SixScope.Model.PARALLEL_MODEL_ID and not v.sim.r218_identity() and not v.sim.large_identity() and not v.match_paused and not v.orientation_suspended and v.debrief==null and not v.match_menu_open() and not v.expanded_map_open() and v.sim.winner<0 and is_instance_valid(v.world)

func _six_cell_current(v,cell:Vector2i,seen:Dictionary)->bool:
	# Reuse only this synchronous query's own exact cell results. Never
	# retain visibility across model ticks or later view refreshes.
	if not seen.has(cell):seen[cell]=v.visible_now(cell) and v.sim._visible(v.seat,cell)
	return bool(seen[cell])

func _six_segment_current(v,a:Vector3,b:Vector3,seen:Dictionary)->bool:
	# Same conservative existing battle-cue corridor as the private 4P
	# route, now deduplicate exact axial cell queries for the six-seat map.
	var distance:float=Vector2(a.x-b.x,a.z-b.z).length()
	var steps:int=maxi(1,ceili(distance/(v.CELL*.2)))
	if steps>64:return false
	for i:int in range(steps+1):
		var p:Vector3=a.lerp(b,float(i)/float(steps))
		for d:Vector3 in [Vector3.ZERO,Vector3(.07,0.,0.),Vector3(-.07,0.,0.),Vector3(0.,0.,.07),Vector3(0.,0.,-.07)]:
			if not _six_cell_current(v,v.cell_at(p+d),seen):return false
	return true

func _six_current_actor(v,id:int,seen:Dictionary)->bool:
	if not model.people.has(id) or not v.units.has(id):return false
	var actor:Dictionary=model.people[id]
	if not _six_cell_current(v,actor.pos,seen):return false
	var node:Node3D=v.units[id]
	return actor.hp>0.0 and model._live(actor.seat) and is_instance_valid(node) and node.is_visible_in_tree()

func _record_six_bow(actor_id:int,source_tick:int,action:String):
	var v=view_ref.get_ref() if view_ref!=null else null
	if v==null or action not in ["attack","hit"] or not (_scope_six(v) or _scope_four(v) or _scope_duel(v)) or v.sim!=model or not is_instance_valid(fx) or source_tick!=model.ticks:return
	var seen:Dictionary={}
	if not _six_current_actor(v,actor_id,seen):return
	# The authoritative base emits "hit" only for a genuinely damaged
	# living spear/bow. No polling-based fake damage, hidden or historic HP.
	if action=="hit":
		_hit_health_admit(v,actor_id,source_tick)
		return
	var source:Dictionary=model.people[actor_id]
	# This existing post-HP-decrease signal is synchronous: the original
	# current attack ID is still authoritative, not a guessed destination.
	if source.kind!="bow" or source.mode!="attack" or source.attack.get("kind","")!="unit":return
	var target_id:int=int(source.attack.get("id",-1))
	if not _six_current_actor(v,target_id,seen):return
	var target:Dictionary=model.people[target_id]
	if model.allied(source.seat,target.seat):return
	var a:Dictionary=_rendered(v,actor_id,source.pos)
	var b:Dictionary=_rendered(v,target_id,target.pos)
	if a.is_empty() or b.is_empty() or not _six_segment_current(v,a.point,b.point,seen):return
	if fx.active.any(func(row):return row.get("source_id",-1)==actor_id and row.get("source_tick",-1)==source_tick):return
	if fx.active.size()>=SIX_BOW_CAP:fx.active.pop_front()
	# Existing original tracer and immediate contact accent, purely
	# post-commit feedback (not projectile travel or delayed damage).
	# Fatal targets are not granted a lingering visible trajectory.
	fx.strike(a.point,b.point,"bow","unit",int(model.players[source.seat].team))
	var row:Dictionary=fx.active[-1]
	row["source_id"]=actor_id;row["target_id"]=target_id;row["source_tick"]=source_tick
	admitted+=1;last_tick=source_tick

func tick_six(v,delta:float):
	_tick_native_bow(v,delta,6)

func tick_duel(v,delta:float):
	_tick_native_bow(v,delta,2)

func _tick_native_bow(v,delta:float,count:int):
	var allowed:bool=false
	match count:
		2:allowed=_scope_duel(v)
		4:allowed=_scope_four(v)
		6:allowed=_scope_six(v)
	if not allowed:
		_hit_health_clear()
		if is_instance_valid(fx):
			if not fx.active.is_empty() or fx.geometry.get_surface_count()>0:fx.clear()
			fx.hide()
		return
	if model!=v.sim or not is_instance_valid(fx) or fx.get_parent()!=v.world:
		reset()
		model=v.sim;view_ref=weakref(v)
		fx=BattleArt.new();fx.name={2:"R62ActualCommittedBowContactFX",4:"R51ActualCommittedBowContactFX",6:"R102ActualCommittedBowContactFX"}[count];v.world.add_child(fx)
		model.infantry_visual_action_committed.connect(_record_six_bow)
	fx.show()
	_hit_health_tick(v)
	var before:int=fx.active.size()
	if before==0:return
	var seen:Dictionary={}
	fx.active=fx.active.filter(func(hit):return _six_current_actor(v,hit.source_id,seen) and _six_current_actor(v,hit.target_id,seen) and _six_segment_current(v,hit.a,hit.b,seen))
	retired+=before-fx.active.size()
	if fx.active.is_empty():fx.clear();return
	fx.advance(delta,func(p):return _six_cell_current(v,v.cell_at(p),seen))

# Current committed infantry health, in the same native-only scope as
# the original bow contact cue. Store only authorized actor ID and tick;
# re-read exact current health against current native AND view sight.
func _hit_health_clear():
	hit_health_recent.clear()
	if is_instance_valid(hit_health_overlay):hit_health_overlay.set_rows([])

func _hit_health_reset():
	_hit_health_clear()
	if is_instance_valid(hit_health_layer):
		hit_health_layer.hide()
		hit_health_layer.queue_free()
	hit_health_layer=null;hit_health_overlay=null

func _hit_health_admit(v,id:int,source_tick:int):
	var actor:Dictionary=model.people[id]
	if actor.kind not in ["spear","bow"] or _rendered(v,id,actor.pos).is_empty():return
	var hp_max:float=float(model.unit_spec(actor.kind).get("hp",0.))
	if hp_max<=0. or actor.hp>=hp_max:return
	if not hit_health_recent.has(id) and hit_health_recent.size()>=HIT_HEALTH_CAP:
		# Bounded active records; stable oldest-first eviction at ties.
		var oldest:int=int(hit_health_recent.keys()[0])
		for other:int in hit_health_recent:
			if int(hit_health_recent[other])<int(hit_health_recent[oldest]) or (hit_health_recent[other]==hit_health_recent[oldest] and other<oldest):oldest=other
		hit_health_recent.erase(oldest)
	hit_health_recent[id]=source_tick

func _hit_health_tick(v):
	if hit_health_recent.is_empty():
		if is_instance_valid(hit_health_overlay) and not hit_health_overlay.rows.is_empty():hit_health_overlay.set_rows([])
		return
	var seen:Dictionary={}
	var rows:Array[Dictionary]=[]
	var bounds:Rect2=v.get_viewport().get_visible_rect()
	for id:int in hit_health_recent.keys():
		var age:int=model.ticks-int(hit_health_recent[id])
		if age<0 or age>=HIT_HEALTH_TICKS or not _six_current_actor(v,id,seen):
			hit_health_recent.erase(id);continue
		var actor:Dictionary=model.people[id]
		var hp:float=float(actor.hp)
		var hp_max:float=float(model.unit_spec(actor.kind).get("hp",0.))
		if hp_max<=0. or hp>=hp_max:
			hit_health_recent.erase(id);continue
		# No bar at a stale render pose. Existing archer/spear skin height
		# is ~1.22 world m; project above the current native root/rig.
		var node:Node3D=v.units[id]
		var origin:Vector3=node.global_position
		var actual:Vector3=v.where(actor.pos)
		var top:Vector3=origin+Vector3.UP*1.42
		if Vector2(origin.x-actual.x,origin.z-actual.z).length()>v.CELL or v.camera.is_position_behind(top):
			hit_health_recent.erase(id);continue
		var at:Vector2=v.camera.unproject_position(top)
		var p:=Vector2(roundf(at.x-HIT_HEALTH_SIZE.x*.5),roundf(at.y-HIT_HEALTH_SIZE.y*.5))
		var rect:=Rect2(p,HIT_HEALTH_SIZE)
		if not bounds.encloses(rect):
			hit_health_recent.erase(id);continue
		var team:int=int(model.players[actor.seat].team)
		if team<0 or team>=HIT_HEALTH_PALETTE.size():
			hit_health_recent.erase(id);continue
		rows.append({"id":id,"rect":rect,"ratio":clampf(hp/hp_max,0.,1.),"hp":hp,"hp_max":hp_max,"tint":HIT_HEALTH_PALETTE[team],"hit_tick":int(hit_health_recent[id])})
	if rows.is_empty():
		if is_instance_valid(hit_health_overlay):hit_health_overlay.set_rows([])
		return
	if not is_instance_valid(hit_health_layer):
		hit_health_layer=CanvasLayer.new();hit_health_layer.name="R249CurrentInfantryHealthLayer";hit_health_layer.layer=0
		v.add_child(hit_health_layer)
		hit_health_overlay=NativeHitHealth.new();hit_health_overlay.name="CurrentInfantryHealth"
		hit_health_layer.add_child(hit_health_overlay)
	hit_health_overlay.set_rows(rows)
