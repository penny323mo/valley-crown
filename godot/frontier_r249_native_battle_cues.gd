extends RefCounted
## Exact 4P current native commit -> existing short-lived battle accent.
## No projectile collision, travel time, extra damage or target prediction.
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const BattleArt=preload("res://frontier_battle_fx.gd")
const PROFILE="vc-r249-native-current-committed-unit-cues/1"
var model
var view_ref:WeakRef
var fx
var admitted:int=0
var retired:int=0
var last_tick:int=-1

func enabled()->bool:return "--r249-native-battle-cues" in OS.get_cmdline_user_args()
func _scope(v)->bool:
	return enabled() and Scope.active_view(v) and not v.match_paused and not v.orientation_suspended and v.debrief==null and not v.match_menu_open() and not v.expanded_map_open() and v.sim.winner<0 and is_instance_valid(v.world)

func reset():
	if is_instance_valid(model) and model.r249_unit_strike_committed.is_connected(_record):model.r249_unit_strike_committed.disconnect(_record)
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
	return {"schema":PROFILE,"explicit_private_enabled":enabled(),"actual_bound_current_model":_scope(v) and model==v.sim and is_instance_valid(fx),"actual_visible_commits_admitted":admitted,"actual_active_fx":fx.active.size() if is_instance_valid(fx) else 0,"actual_fog_retired":retired,"last_actual_admitted_model_tick":last_tick,"actual_geometry_or_damage_changed":false,"actual_raster_verified":false}
