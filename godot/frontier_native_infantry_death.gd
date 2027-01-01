extends Node3D
## Short-lived current-fog visual only. No live actor dictionary or new model state.
const Four=preload("res://frontier_r51_spacing_scope.gd")
const Six=preload("res://frontier_r46_parallel_fronts_scope.gd")
const CAP=6
const CLIP_SECONDS=1.5
const META="native_infantry_death_fx"
const SOURCES={
 "spear":{"res://art/frontier_units/spearman.glb":"b8c3771d00fe23903a1626f3b6f07ccc32157425c8a00b4f6eceb59a0e4bddc1","res://art/frontier_units/spearman-role-art.glb":"3fcaa584746aab8b6819324c23cd0cf63d6e4f85dd03a3d32f3d3b6492ae59ef"},
 "bow":{"res://art/frontier_units/archer.glb":"802a9be2b7b21b78ca4374602aa2e4be3a4128361fd58271853f3652002e5d7d","res://art/frontier_units/archer-role-art.glb":"07762832df37b57452e878fb9759849ef2806943e82a9e9d59e034b9035bb66e"}}
static var verified:Dictionary={}
var host_ref:WeakRef
var model_ref:WeakRef
var events:Dictionary={}
var rows:Dictionary={}

static func scope(v)->bool:
 if v==null or OS.has_feature("web") or not OS.get_cmdline_user_args().is_empty() or v.title_active or v.transition_pending or v.staff_overview or v.match_paused or v.orientation_suspended or v.debrief!=null or v.match_menu_open() or v.expanded_map_open() or v.sim.winner>=0 or not is_instance_valid(v.world):return false
 return Four.active_view(v) or (Six.active_view(v) and v.sim.open_identity==Six.Model.PARALLEL_MODEL_ID and not v.sim.r218_identity() and not v.sim.large_identity())

static func prepare(v):
 var old=v.get_meta(META,null) if v.has_meta(META) else null
 if not scope(v):
  if is_instance_valid(old):old.clear_all()
  return null
 if is_instance_valid(old) and (old.get_parent()!=v.world or old.model_ref.get_ref()!=v.sim):
  old.clear_all();old.queue_free();old=null
 if not is_instance_valid(old):
  old=new();old.name="NativeInfantryDeathVisualOnly";v.world.add_child(old);old.host_ref=weakref(v);old.model_ref=weakref(v.sim)
  v.sim.infantry_visual_action_committed.connect(old.record)
  v.set_meta(META,old)
 old.sweep()
 return old

func _exit_tree():
 var g=model_ref.get_ref() if model_ref!=null else null
 if g!=null and g.infantry_visual_action_committed.is_connected(record):g.infantry_visual_action_committed.disconnect(record)

func _on_screen(v,at:Vector3)->bool:
 var top:=at+Vector3.UP*.5
 return not v.camera.is_position_behind(top) and v.get_viewport().get_visible_rect().has_point(v.camera.unproject_position(top))

func _current(v,cell:Vector2i,at:Vector3)->bool:
 var shown_cell:Vector2i=v.cell_at(at)
 return v.visible_now(cell) and v.sim._visible(v.seat,cell) and v.visible_now(shown_cell) and v.sim._visible(v.seat,shown_cell) and _on_screen(v,at)

func record(id:int,tick:int,action:String):
 if action!="death":return
 var v=host_ref.get_ref();var g=model_ref.get_ref()
 if v==null or g==null or v.sim!=g or tick!=g.ticks or not scope(v) or not v.units.has(id) or not g.people.has(id):return
 var a:Dictionary=g.people[id];var actor:Node3D=v.units[id]
 if a.hp!=0. or a.kind not in SOURCES or not is_instance_valid(actor) or not actor.is_visible_in_tree() or not _current(v,a.pos,actor.global_position):return
 # Do not keep a render pose far behind the last authoritative cell.
 if actor.global_position.distance_to(v.where(a.pos))>v.CELL*1.5:return
 events[id]={"tick":tick,"cell":a.pos}

func _source(actor:Node3D,kind:String)->AnimationPlayer:
 var anim:=actor.get_meta("rig_anim",null) as AnimationPlayer
 var rig:=actor.get_meta("rig_mesh",null) as Node3D
 if anim==null or rig==null or not SOURCES[kind].has(rig.scene_file_path) or not anim.has_animation("death"):return null
 var path:String=rig.scene_file_path
 if not verified.has(path):verified[path]=FileAccess.get_sha256(path)==SOURCES[kind][path]
 if not verified[path]:return null
 var clip:Animation=anim.get_animation("death")
 if absf(clip.length-CLIP_SECONDS)>.001:return null
 for sk:Skeleton3D in rig.find_children("*","Skeleton3D",true,false):
  if sk.get_bone_count()==(25 if kind=="spear" else 24) and sk.find_bone("pelvis")>=0:return anim
 return null

func admit(v,id:int,actor:Node3D)->bool:
 var ev:Dictionary=events.get(id,{})
 events.erase(id)
 if ev.is_empty() or rows.has(id) or rows.size()>=CAP or not scope(v) or not v.sim.people.has(id) or not is_instance_valid(actor):return false
 var a:Dictionary=v.sim.people[id]
 if a.hp!=0. or v.sim.ticks-int(ev.tick)>2 or a.pos!=ev.cell or not _current(v,a.pos,actor.global_position):return false
 # Own high-detail bindings restore on retirement; do not introduce a
 # visible art regression by retaining those actors through that teardown.
 if a.seat==v.seat:
  for prop:Dictionary in v.get_property_list():
   if String(prop.name) not in ["r130_armored_spear","r159_archer_wool"]:continue
   var controller=v.get(prop.name)
   if controller!=null and controller.bound.has(id):return false
 var anim:=_source(actor,a.kind)
 if anim==null:return false
 # Existing original rig only. Strip all top-level marker visuals and
 # refuse any scene collision authority rather than creating a ghost.
 if not actor.find_children("*","CollisionObject3D",true,false).is_empty():return false
 var rig:Node3D=actor.get_meta("rig_mesh")
 for child in actor.get_children():
  if child!=rig and child is Node3D:child.hide()
 actor.reparent(self,true)
 actor.name="RetiredInfantryVisual"
 anim.get_animation("death").loop_mode=Animation.LOOP_NONE
 anim.speed_scale=1.;anim.play("death",.0);anim.advance(0.)
 rows[id]={"visual":actor,"anim":anim,"tick":int(ev.tick),"cell":a.pos,"started_ms":Time.get_ticks_msec()}
 return true

func _drop(id:int):
 var row:Dictionary=rows[id];rows.erase(id)
 var n:Node3D=row.visual
 if is_instance_valid(n):
  n.hide();n.queue_free()

func clear_all():
 events.clear()
 for id in rows.keys():_drop(id)

func sweep():
 var v=host_ref.get_ref() if host_ref!=null else null
 var g=model_ref.get_ref() if model_ref!=null else null
 if v==null or g==null or v.sim!=g or not scope(v):clear_all();return
 for id in events.keys():
  if g.ticks-int(events[id].tick)>2:events.erase(id)
 for id in rows.keys():
  var row:Dictionary=rows[id];var actor:Node3D=row.visual
  if not is_instance_valid(actor) or Time.get_ticks_msec()-int(row.started_ms)>=1500 or g.ticks-int(row.tick)>=15 or not row.anim.is_playing() or not _current(v,row.cell,actor.global_position):_drop(id)

func _process(_delta:float):
 # Runs independently of the host's early-return pause/menu branches.
 sweep()
