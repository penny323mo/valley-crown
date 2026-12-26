extends RefCounted
## Isolated first direct worker command subset. Exact model APIs and
## conservative unsupported HOLD, never an inferred replacement command.
## This kernel accepts only CURRENT CPU scene/picker from an admitted
## candidate and the same strict normal battle input state as actual native.
const Crop=preload("res://frontier_r265_cpu_terrain_crop.gd")
var selected:=-1
var pending:=""
var held:=""
var input_state:Dictionary={}
func configure(state:Dictionary)->bool:
 # Original normal context state must be independently proven by fixture.
 var required:={"title":false,"paused":false,"debrief":false,"rally":false,"retreat":false,"forward_depot":false,"staff":false,"expanded_map":false,"normal_difficulty":true,"placement_ui":true}
 if state!=required:return false
 input_state=state.duplicate(true)
 return true
func _scope(v,pick)->bool:
 return not input_state.is_empty() and Crop.exact_map_scope(v,4) and v.eligible and pick.eligible and v.sim._can_order(v.seat) and v.sim.winner<0
func _hold(reason:String)->Dictionary:
 held=reason
 return {"accepted":false,"hold":true,"reason":reason,"selected":selected,"pending":pending}
func _result(kind:String,ok:bool)->Dictionary:
 return {"accepted":ok,"hold":false,"kind":kind,"selected":selected,"pending":pending}
func arm_barracks(v,actual_enabled:bool)->Dictionary:
 # Presentation token qualification remains a separate genuine native
 # current-control witness; never manufacture action availability here.
 if not actual_enabled or selected<0 or not pending.is_empty() or v.sim._actor(v.seat,selected,true).is_empty():return _hold("exact current barracks token/worker absent")
 pending="barracks"
 return _result("arm_barracks",true)
func _direct(v,pick,screen:Vector2)->int:
 return pick.direct_actor(v,screen)
func _all_visible_flags_clear(v,screen:Vector2,cell:Vector2i)->bool:
 # Original flag screen hit uses true native art root. Without that exact
 # asset pose, initial subset only when NO current flags (not hidden reads).
 for f:Dictionary in v.sim.outposts:
  if v.civic_current(f.pos):return false
 return true
func _stock_precedence(v,cell:Vector2i)->Dictionary:
 var nearest:Dictionary={};var distance:=3
 for pile:Dictionary in v.sim.stock:
  # Conservative source scope: satellite/farm/woodlot only if actual full
  # context implementation is later qualified. Never inspect hidden stock.
  if pile.owner!=v.seat:continue
  if pile.left<=0:continue
  if pile.source>=0 or pile.has("farm_site") or pile.has("woodlot_site"):
   if v.civic_current(pile.pos) and v.sim.map.distance(cell-pile.pos)<3:return {"hold":true}
   continue
  var d:int=v.sim.map.distance(cell-pile.pos)
  if d<distance:
   if not v.civic_current(pile.pos):return {"hold":true}
   nearest=pile;distance=d
 return {"hold":false,"stock":nearest}
func _canopy_clear(v,cell:Vector2i)->bool:
 # Original canopy_gather_pick has exact radius7 before mesh/alpha hit.
 # Beyond all actual current own finite wood piles there is provably no
 # canopy hit. Inside radius7 HOLD until actual opaque mesh+UV proof.
 for pile:Dictionary in v.sim.stock:
  if pile.owner!=v.seat or not v.civic_current(pile.pos) or pile.kind!=1 or pile.left<=0:continue
  if v.sim.map.distance(cell-pile.pos)<=7:return false
 return true
func tap(v,pick,screen:Vector2,actual_world_allowed:bool)->Dictionary:
 held=""
 if not _scope(v,pick) or not actual_world_allowed:return _hold("normal actual world-input scope")
 var cell:Vector2i=v.cell_at(v.ground_on_screen(screen))
 if not v.civic_current(cell):return _hold("not wholly current")
 # Native pending exact off-pad build path precedes all selection queries.
 if pending=="barracks":
  var a:Dictionary=v.sim._actor(v.seat,selected,true)
  if a.is_empty() or cell in v.sim.map.seats[v.seat].yards:return _hold("unsupported exact pad or missing worker")
  var footprint:Array=v.sim.site_footprint("barracks",cell)
  if footprint.size()!=21 or not v.full(footprint):return _hold("partial footprint not supported")
  var ok:bool=v.sim.build_open(v.seat,selected,pending,cell)
  if ok:pending=""
  return _result("paid_open_barracks",ok)
 if not pending.is_empty():return _hold("unsupported pending command")
 if not _all_visible_flags_clear(v,screen,cell):return _hold("current flag context not yet qualified")
 # Unfinished own-site repair/resume, other visible sites and enemy roles
 # remain HOLD, not a fall-through to move or gather.
 for s:Dictionary in v.sim.sites:
  if not v.civic_current(s.pos):continue
  # Native resume/facility selection only own; hostile hall/tower and
  # later hostile footprint context explicitly exclude allied seats.
  # Actual R272d over-held the visible ally's unfinished barracks.
  if s.owner!=v.seat and v.sim.allied(v.seat,s.owner):continue
  if s.owner!=v.seat or not s.done or s.kind!="barracks":return _hold("current site context unsupported")
 var ground:Vector3=v.ground_on_screen(screen)
 var ray:Vector3=-v.camera.global_transform.basis.z
 if pick.stronghold_at(v,cell,ground,ray)>=0 or pick.facility_at(v,ground,ray)>=0:return _hold("building repair/selection context")
 if v.sim.map.distance(cell-v.sim.players[v.seat].keep)<=2:return _hold("native keep contextual fallback")
 var actor_id:=_direct(v,pick,screen)
 if actor_id>=0:
  var actor:Dictionary=v.sim._actor(v.seat,actor_id)
  if actor.is_empty():return _hold("enemy/ally actor context unsupported")
  selected=actor_id
  return _result("direct_own_selection",true)
 # Native idle context has forgiving 22px radius; no fall-through when
 # no actual active own unit, nor when any direct target remains unknown.
 if selected<0 or v.sim._actor(v.seat,selected,true).is_empty():return _hold("active single own worker required")
 for row:Dictionary in pick.actor_rows:
  if row.seat!=v.seat and row.alive and row.visible and v.camera.unproject_position(row.position+Vector3.UP*.52).distance_to(screen)<22.:return _hold("possible enemy/ally contextual hit")
 var target:=_stock_precedence(v,cell)
 if target.hold:return _hold("unsupported stock priority")
 var stock:Dictionary=target.stock
 if not stock.is_empty():
  var ok:bool=v.sim.gather(v.seat,selected,stock.id)
  # Original gather rejection may fall through to another context; caller
  # holds instead, never converting rejected gather to unintended move.
  if not ok:return _hold("rejected gather continuation unqualified")
  return _result("nearest_initial_stock_gather",true)
 if not _canopy_clear(v,cell):return _hold("possible canopy context")
 return _result("direct_single_worker_move",v.sim.order_move(v.seat,selected,cell))
