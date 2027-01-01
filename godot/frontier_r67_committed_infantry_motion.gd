extends RefCounted
## Native presentation: actual combat commit -> original nonloop attack/recoil.
## No new hit calculation, target selection, order, damage, path, save or death.
const Units=preload("res://frontier_units.gd")
const Visibility=preload("res://frontier_v9_bounded_visible_combat.gd")
const SixScope=preload("res://frontier_r46_parallel_fronts_scope.gd")
const DuelScope=preload("res://frontier_r62_duel_art_scope.gd")
const META="r67_committed_infantry_presenter"
const POSE="r67_current_infantry_pose"
const MAX_LATE_TICKS=2
var host_ref:WeakRef
var model_ref:WeakRef
var events:Dictionary={}

static func scope(host)->bool:
 if host==null or host.get_script()==null or host.sim==null or host.title_active or host.staff_overview or host.transition_pending or host.match_paused or host.orientation_suspended or host.seat!=0 or host.sim.winner>=0:return false
 var path:String=host.get_script().resource_path
 # The exact default native six-player R102 already emits committed
 # infantry HP events through the unchanged authoritative parent. Reuse
 # the existing original clip controller, not the cooldown approximation.
 # Private R218, Web and all historic route admissions remain unchanged.
 if path==SixScope.VIEW_PATH:
  return not OS.has_feature("web") and SixScope.active_view(host) and host.sim.open_identity==SixScope.Model.PARALLEL_MODEL_ID and not host.sim.r218_identity() and not host.match_menu_open() and not host.expanded_map_open()
 # The ordinary native Duel uses the same true original authored
 # infantry rig and base HP-commit event. No Web or explicit pilot alias.
 if path==DuelScope.VIEW_PATH:
  return not OS.has_feature("web") and OS.get_cmdline_user_args().is_empty() and DuelScope.active_view(host) and host.sim.open_identity==DuelScope.MODEL_ID and not host.match_menu_open() and not host.expanded_map_open()
 if path not in ["res://frontier_r51_spacing_view.gd","res://frontier_v37_food_access_view.gd"]:return false
 return host.sim.players.size()==(4 if path.ends_with("r51_spacing_view.gd") else 6) and host._lab_scope() and not host.match_menu_open() and not host.expanded_map_open()

static func prepare(host):
 var old=host.get_meta(META,null) if host.has_meta(META) else null
 if not scope(host):
  if old!=null:old.detach();host.remove_meta(META)
  return null
 if old!=null and old.model_ref.get_ref()!=host.sim:old.detach();host.remove_meta(META);old=null
 if old==null:
  old=new();old.host_ref=weakref(host);old.model_ref=weakref(host.sim)
  host.sim.infantry_visual_action_committed.connect(old.record)
  host.set_meta(META,old)
 old.prune(host.sim.ticks)
 return old

func detach():
 var g=model_ref.get_ref() if model_ref!=null else null
 if g!=null and g.infantry_visual_action_committed.is_connected(record):g.infantry_visual_action_committed.disconnect(record)
 var h=host_ref.get_ref() if host_ref!=null else null
 if h!=null:
  for v in h.units.values():
   if is_instance_valid(v) and v.has_meta(POSE):v.remove_meta(POSE)
 events.clear()

func prune(tick:int):
 # Never retain replay history, target identity/position, or any hidden actor.
 for id in events.keys():
  if tick-int(events[id].tick)>MAX_LATE_TICKS:events.erase(id)

static func visible_actor(host,a:Dictionary,view:Node3D)->bool:
 var shown:bool=not a.is_empty() and a.get("kind") in ["spear","bow"] and float(a.get("hp",0.))>0. and is_instance_valid(view) and view.is_visible_in_tree() and host.visible_now(a.pos)
 if not shown:return false
 # On the new exact native six route a living owned actor is itself an
 # authoritative radius-eight sight source, so its own current cell does
 # not require another all-population native visibility scan per frame.
 # Every other actor and all target-facing queries retain both authorities.
 if host.get_script().resource_path==SixScope.VIEW_PATH and not OS.has_feature("web") and host.sim.open_identity==SixScope.Model.PARALLEL_MODEL_ID and not host.sim.r218_identity() and a.seat==host.seat and host.sim._live(a.seat):return true
 return host.sim._visible(host.seat,a.pos)

static func supported(view:Node3D,a:Dictionary)->bool:
 if not Visibility.supported(view,a):return false
 var player:=view.get_meta("rig_anim") as AnimationPlayer
 var rig:=view.get_meta("rig_mesh") as Node3D
 if rig==null:return false
 # Exact admitted source family, including existing role-art derivative.
 var paths:=[ "res://art/frontier_units/spearman.glb","res://art/frontier_units/spearman-role-art.glb"] if a.kind=="spear" else ["res://art/frontier_units/archer.glb","res://art/frontier_units/archer-role-art.glb"]
 if rig.scene_file_path not in paths or not player.has_animation("hit"):return false
 return absf(player.get_animation("hit").length-0.4166666667)<.001 and absf(player.get_animation("walk").length-0.8333333333)<.001

func record(actor_id:int,source_tick:int,action:String):
 var h=host_ref.get_ref()
 var g=model_ref.get_ref()
 if h==null or g==null or h.sim!=g or not scope(h) or source_tick!=g.ticks or action not in ["attack","hit"]:return
 if not h.units.has(actor_id) or not g.people.has(actor_id):return
 var a:Dictionary=g.people[actor_id];var view:Node3D=h.units[actor_id]
 if not visible_actor(h,a,view) or not supported(view,a):return
 # Only a post-damage notification from the native combat code may advance
 # this record. Attack has priority over recoil if both happen at same tick.
 var prior:Dictionary=events.get(actor_id,{})
 if prior.is_empty() or source_tick>int(prior.tick) or action=="attack":
  events[actor_id]={"tick":source_tick,"action":action}

func present(host,view:Node3D,a:Dictionary,delta:float)->bool:
 if not supported(view,a):return false
 if not visible_actor(host,a,view):
  events.erase(a.id)
  if view.has_meta(POSE):view.remove_meta(POSE)
  return false
 # Clear old inferred-cooldown metadata only on these exact scoped rigs.
 Visibility.clear(view)
 var player:=view.get_meta("rig_anim") as AnimationPlayer
 var tick:int=host.sim.ticks
 var previous:Dictionary=view.get_meta(POSE,{})
 var active:String=previous.get("active","")
 var observed:=not previous.is_empty() and tick>int(previous.tick)
 var moved_cell:bool=observed and previous.cell!=a.pos
 var moving:bool=Units.motion(view,view.position)
 var action:Dictionary=events.get(a.id,{})
 if not action.is_empty():events.erase(a.id)
 var accepted:bool=not action.is_empty() and tick>=int(action.tick) and tick-int(action.tick)<=MAX_LATE_TICKS
 # Resolve only the current public target, no historical or fogged target.
 var order:Dictionary=Visibility.public_order(host,a)
 var animation_order:Dictionary=previous.get("order",{})
 if active=="attack" and (moved_cell or a.mode=="move" or (not order.is_empty() and not animation_order.is_empty() and order!=animation_order)):active=""
 if active=="hit" and (moved_cell or a.mode=="move"):active=""
 if order.is_empty():animation_order={}
 if accepted and (action.action=="attack" or (active!="attack" and not moving and a.mode!="move")):
  active=action.action;animation_order=order if active=="attack" else {}
  var clip:=player.get_animation(active)
  clip.loop_mode=Animation.LOOP_NONE
  if str(player.current_animation)==active:player.stop(true)
  # This original authored clip is started only after a real committed
  # action. Playback fits actual native cooldown if a future spec is shorter.
  player.speed_scale=1.
  var rate:=1.
  if active=="attack":
   var interval:=float(host.sim.unit_spec(a.kind).get("cooldown",1.))
   if interval>0.:rate=clampf(clip.length/interval,1.,1.6)
  player.play(active,.06,rate)
 elif not active.is_empty() and (str(player.current_animation)!=active or not player.is_playing()):
  active=""
 if active=="attack" and a.mode=="attack" and order==animation_order and not order.is_empty():
  var yaw:Variant=Visibility.current_yaw(host,view,order)
  if yaw!=null:view.rotation.y=lerp_angle(view.rotation.y,float(yaw),minf(1.,delta*18.)) if delta>0. else float(yaw)
 if active.is_empty():
  player.speed_scale=1.
  Units.play(view,"walk" if moving else "idle")
 view.set_meta(POSE,{"tick":tick,"cell":a.pos,"active":active,"order":animation_order if active=="attack" else {}})
 return true
