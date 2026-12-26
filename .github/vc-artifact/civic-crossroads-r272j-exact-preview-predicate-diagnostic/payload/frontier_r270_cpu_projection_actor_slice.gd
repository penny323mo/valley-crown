extends RefCounted
## Private first CPU-only visual-state controller. No scene/mesh/material
## creation; an actual isolated disabled-3D viewport owns CPU Camera3D.
## Native authoritative model remains the single source of orders/ticks.
const CELL:=.85
const DIRECT_ACTOR_RADIUS_MAX:=8.
const DirtySight=preload("res://frontier_dirty_sight.gd")
const MatchModel=preload("res://frontier_team_match.gd")
const FlagModel=preload("res://frontier_v15_civic_crossroads_match.gd")
const Crop=preload("res://frontier_r265_cpu_terrain_crop.gd")
var sim
var seat:int=0
var staff_overview:=false
var civic_ready:=false
var camera:Camera3D
var viewport:SubViewport
var sight_now:=PackedByteArray()
var sight_then:=PackedByteArray()
var actors:Dictionary={}
var dirty_sight=DirtySight.new()
var sight_sources:Array=[]
var lazy_actors:=false
var eligible:=false
var hold_reason:=""
var focus:=Vector3.ZERO
func open(parent:Node,model,logical:Vector2i,physical:Vector2i,canvas:Transform2D,lazy:bool)->bool:
 if viewport!=null or model==null or logical.x<=0 or logical.y<=0 or physical.x<=0 or physical.y<=0:return false
 sim=model
 dirty_sight.reset(sim.map.width*sim.map.width)
 lazy_actors=lazy
 viewport=SubViewport.new()
 viewport.disable_3d=true
 viewport.render_target_update_mode=SubViewport.UPDATE_DISABLED
 viewport.size=physical
 viewport.size_2d_override=logical
 viewport.size_2d_override_stretch=true
 viewport.global_canvas_transform=canvas
 parent.add_child(viewport)
 camera=Camera3D.new()
 viewport.add_child(camera)
 camera.make_current()
 eligible=Crop.exact_map_scope(self,4)
 civic_ready=eligible
 return eligible
func close():
 if is_instance_valid(viewport):viewport.queue_free()
 viewport=null;camera=null;sim=null;actors.clear();eligible=false;civic_ready=false
func get_viewport()->SubViewport:return viewport
func _lab_scope()->bool:return eligible
func where(c:Vector2i)->Vector3:
 var p:Vector2=sim.map.world_position(c,CELL)
 return Vector3(p.x,0.,p.y)
func cell_at(p:Vector3)->Vector2i:
 var y:float=p.z/CELL/(sqrt(3.)*.5) if sim.map.hex else p.z/CELL
 var x:float=p.x/CELL-.5*y if sim.map.hex else p.x/CELL
 var center:=Vector2i(roundi(x),roundi(y));var best:=center;var distance:=INF
 for q:Vector2i in sim.map.area(center,1):
  var d:=where(q).distance_squared_to(p)
  if d<distance:distance=d;best=q
 return best
func visible_now(p:Vector2i)->bool:
 return sim.map.distance(p)<sim.map.radius and sight_now.size()==sim.map.width*sim.map.width and sight_now[sim.map.index(p)]!=0
func civic_current(c:Vector2i)->bool:return visible_now(c) and sim._visible(seat,c)
func civic_full(k:int)->bool:
 if not _lab_scope() or not civic_current(sim.players[k].keep):return false
 return full(sim.civic_keep_footprint(k))
func full(cells:Array)->bool:
 if cells.is_empty():return false
 for c:Vector2i in cells:
  if not civic_current(c):return false
 return true
func refresh_sight()->bool:
 if not eligible:return false
 var sources:Array=[]
 for ally:Dictionary in sim.players:
  if ally.hp>0. and sim.allied(seat,ally.seat):
   sources.append([ally.entry,10])
   sources.append([ally.entry,-1,ally.seat])
 for actor:Dictionary in sim.people.values():
  if actor.hp>0. and sim.players[actor.seat].hp>0. and sim.allied(seat,actor.seat):
   sources.append([actor.pos,8])
 for center:Vector2i in sim.tower_sight_sources(seat):sources.append([center,MatchModel.WATCHTOWER_SIGHT])
 # Actual ordinary Crossroads product override, exact ordered model-owned
 # sight source append. R270e measured identical native prefix and exactly
 # one missing product flag source at tick100; no invented flag or sight.
 if _lab_scope():
  for center:Vector2i in sim.pocket_flag_sight_sources(seat):sources.append([center,FlagModel.FLAG_LOCAL_SIGHT])
 if sources!=sight_sources:
  sight_sources=sources
  dirty_sight.apply(sources,sim.map,sim.home_sight_indices)
 sight_now=dirty_sight.now;sight_then=dirty_sight.explored
 return sight_now.size()==sim.map.width*sim.map.width and sight_now.size()==sight_then.size()
func set_camera(projection:int,pose:Transform3D,zoom:float,near_:float,far_:float,aspect:int,h_offset:float,v_offset:float)->bool:
 if not eligible or projection!=Camera3D.PROJECTION_ORTHOGONAL or not pose.is_finite() or zoom<=0 or near_<=0 or far_<=near_:return false
 camera.projection=projection;camera.transform=pose;camera.size=zoom
 camera.near=near_;camera.far=far_;camera.keep_aspect=aspect;camera.h_offset=h_offset;camera.v_offset=v_offset
 return true
func advance_visual(delta:float)->bool:
 if not eligible or delta<0. or not is_finite(delta):return false
 var now:Dictionary={}
 for a:Dictionary in sim.people.values():
  # Hidden enemy positions/HP never enter the presentation map.
  var allied:bool=sim.allied(seat,a.seat)
  if not allied and not civic_current(a.pos):continue
  if a.hp<=0.:continue
  var target:Vector3=where(a.pos)
  if a.pos==sim.players[a.seat].entry:
   var angle:=float(a.id%7)*TAU/7.
   target+=Vector3(cos(angle),0.,sin(angle))*.72
  if not actors.has(a.id):
   # Nonlazy native hidden actors may retain prior invisible interpolation.
   # No approximation of that hidden pose; explicit unsupported re-entry.
   if not allied and not lazy_actors:
    hold_reason="nonlazy enemy pose entry unsupported";eligible=false;return false
   actors[a.id]={"position":target,"yaw":0.}
  var old:Dictionary=actors[a.id]
  var shift:Vector3=target-old.position
  var yaw:float=old.yaw
  if shift.length_squared()>.0001 and delta>0.:yaw=Vector3(0.,lerp_angle(yaw,atan2(shift.x,shift.z),minf(1.,delta*13.)),0.).y
  # Node3D.rotation setter internally reconstitutes a Basis. Retain the same
  # float32 rotation readback instead of accumulating float64 yaw drift.
  now[a.id]={"id":a.id,"seat":a.seat,"alive":true,"visible":true,"position":old.position.lerp(target,1. if delta<=0. else minf(1.,delta*14.)),"yaw":yaw}
 actors=now
 return true
func ordered_actor_rows()->Array:
 var result:Array=[]
 for a:Dictionary in sim.people.values():
  if actors.has(a.id):result.append(actors[a.id].duplicate(false))
 return result

func set_focus(value:Vector3)->bool:
 focus=value
 return focus.is_finite()
func ground_on_screen(screen:Vector2)->Vector3:
 # Orthographic ground projection is affine. Use the same logical
 # coordinates as unit projection and GUI layout, avoiding one-pixel
 # stretch/aspect discrepancies in Camera3D's inverse ray API.
 var origin:=Vector3(focus.x,0.0,focus.z)
 var center:=camera.unproject_position(origin)
 var x_axis:=camera.unproject_position(origin+Vector3.RIGHT)-center
 var z_axis:=camera.unproject_position(origin+Vector3.BACK)-center
 var det:=x_axis.cross(z_axis)
 if absf(det)<0.00001:return origin
 var delta:=screen-center
 return origin+Vector3(delta.cross(z_axis)/det,0.0,x_axis.cross(delta)/det)
