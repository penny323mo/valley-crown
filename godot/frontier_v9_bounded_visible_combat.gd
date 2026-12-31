extends RefCounted
## Scoped visual-only original infantry action presentation. No model, HP,
## path, cooldown, sight, selection, target eligibility or saved-state writes.
## A freshly visible actor does not replay an unseen past attack.
const Units=preload("res://frontier_units.gd")
const META:="bounded_visible_combat_pose"
const EPS:=0.0001

static func supported(view:Node3D,a:Dictionary)->bool:
 if a.kind not in ["spear","bow"] or not is_instance_valid(view) or not view.has_meta("rig_anim") or not view.has_meta("rig_mesh"):return false
 var player:=view.get_meta("rig_anim") as AnimationPlayer
 if not is_instance_valid(player) or not player.has_animation("attack") or not player.has_animation("walk") or not player.has_animation("idle"):return false
 # Exact currently licensed original infantry action; not a generated
 # stand-in motion or arbitrary new gear/rig compatibility.
 return is_equal_approx(player.get_animation("attack").length,1.)

static func clear(view:Node3D)->void:
 if is_instance_valid(view) and view.has_meta(META):view.remove_meta(META)

static func public_order(host,a:Dictionary)->Dictionary:
 if a.mode!="attack" or a.attack.is_empty():return {}
 var target:Dictionary=host.sim._target(str(a.attack.get("kind","")),int(a.attack.get("id",-1)))
 if target.is_empty():return {}
 var pos:Vector2i=target.pos
 if not host.visible_now(pos) or not host.sim._visible(host.seat,pos):return {}
 return a.attack.duplicate()

static func current_yaw(host,view:Node3D,order:Dictionary)->Variant:
 # Only use the current actual public target position if both existing
 # model and view current-visibility authorities agree. Do not return a
 # remembered/fogged target yaw; no hidden identity or HP is surfaced.
 if order.is_empty():return null
 var target:Dictionary=host.sim._target(str(order.get("kind","")),int(order.get("id",-1)))
 if target.is_empty():return null
 var pos:Vector2i=target.pos
 if not host.visible_now(pos) or not host.sim._visible(host.seat,pos):return null
 var toward:Vector3=host.where(pos)-view.position;toward.y=0.
 if toward.length_squared()<.0001:return null
 return atan2(toward.x,toward.z)

static func present(host,view:Node3D,a:Dictionary,delta:float)->bool:
 if not supported(view,a) or a.hp<=0. or not view.visible or not host.visible_now(a.pos) or not host.sim._visible(host.seat,a.pos):
  clear(view);return false
 var player:=view.get_meta("rig_anim") as AnimationPlayer
 var now_cool:float=float(a.cool)
 var tick:int=host.sim.ticks
 var previous:Dictionary=view.get_meta(META,{})
 # Lease only from a real observed rising simulation cooldown. A new
 # materialized actor or repeated render at the same tick never invents
 # a swing or retriggers a previously observed hit.
 var observed:bool=not previous.is_empty() and tick>int(previous.tick)
 var moved_cell:bool=observed and previous.cell!=a.pos
 var struck:bool=observed and now_cool>float(previous.cool)+EPS and now_cool>EPS and a.mode=="attack"
 var moving:bool=Units.motion(view,view.position)
 var active:bool=bool(previous.get("active",false))
 var order:Dictionary=public_order(host,a)
 var animation_order:Dictionary=previous.get("order",{})
 # A genuine new move or different target order interrupts the prior
 # swing. An idle after the struck target dies may finish the visible
 # real follow-through; no phantom later attacks or target yaw updates.
 var interrupted:bool=moved_cell or a.mode=="move" or (not order.is_empty() and not animation_order.is_empty() and order!=animation_order)
 if active and interrupted:active=false
 # Remove previously visible order identity immediately when no longer
 # current. Do not retain a hidden enemy target in view metadata, and do
 # not reacquire an unobserved old swing on re-entry.
 if order.is_empty():animation_order={}
 if struck:
  animation_order=order
  var clip:=player.get_animation("attack")
  clip.loop_mode=Animation.LOOP_NONE
  # Actual new combat event: restart even when the last real action
  # animation is still active. No extra hits, no timing in the model.
  if player.current_animation=="attack":player.stop(true)
  player.play("attack",.06)
  active=true
 elif active and (player.current_animation!="attack" or not player.is_playing()):
  active=false
 if active:
  # During a real attack only, face the same actual current-visible
  # target; no hidden direction after loss of sight or changed order.
  if a.mode=="attack" and order==animation_order:
   var yaw:Variant=current_yaw(host,view,animation_order)
   if yaw!=null:
    view.rotation.y=lerp_angle(view.rotation.y,float(yaw),minf(1.,delta*18.)) if delta>0. else float(yaw)
 else:
  Units.play(view,"walk" if moving else "idle")
 view.set_meta(META,{"tick":tick,"cool":now_cool,"cell":a.pos,"active":active,"order":animation_order if active else {}})
 return true
