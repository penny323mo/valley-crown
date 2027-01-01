extends Node
## Optional single voice of existing project-original nonmusical UI cues.
## No world/audio spatial source, music, inferred harvest or win/lose event.
const Four=preload("res://frontier_r51_spacing_scope.gd")
const Six=preload("res://frontier_r46_parallel_fronts_scope.gd")
const META="native_feedback_cues"
const DIR="res://audio/original_feedback/"
const PINS={"build":"43e33302fec777a3ea0dd8d897f44d7458a4bd9466def39f30310a7e53b621d2","combat":"d41195510efcd4896a3250dac4d9b2f7665fbb1094a8afb5b7c21788bf49c918","select":"69bc2494d8cdc92291b521b99d7d5542baaddba2758be0ea18017e8582834c3c","train":"b25d9addb55c6470fa4228880e2025bc9413fa14c8224849e2d6a26148b08b80"}
const LENGTH={"build":.3,"combat":.2,"select":.1,"train":.2}
const LABELS=["提示音：關閉","提示音：輕聲","提示音：標準"]
const LEVELS=[-80.,-22.,-14.]
var host_ref:WeakRef
var model_ref:WeakRef
var player:AudioStreamPlayer
var streams:Dictionary={}
var enabled_level:int=0
var last_any:int=-10000
var last_kind:Dictionary={}
var previous_selection:Array=[]
var counts:Dictionary={}
var last_cue:String=""
var last_source_tick:int=-1
var source_error:String=""

static func scope(v)->bool:
 if v==null or OS.has_feature("web") or not OS.get_cmdline_user_args().is_empty() or v.sim==null or v.title_active or v.transition_pending or v.staff_overview or v.sim.winner>=0 or not is_instance_valid(v.world):return false
 return Four.active_view(v) or (Six.active_view(v) and v.sim.open_identity==Six.Model.PARALLEL_MODEL_ID and not v.sim.r218_identity() and not v.sim.large_identity())

static func prepare(v):
 var old=v.get_meta(META,null) if v.has_meta(META) else null
 if not scope(v):
  if is_instance_valid(old):old.stop()
  return null
 if is_instance_valid(old) and (old.get_parent()!=v.world or old.model_ref.get_ref()!=v.sim):
  old.stop();old.queue_free();old=null
 if not is_instance_valid(old):
  old=new();old.name="NativeOriginalFeedbackCues";v.world.add_child(old)
  old.host_ref=weakref(v);old.model_ref=weakref(v.sim)
  old.player=AudioStreamPlayer.new();old.player.max_polyphony=1;old.player.volume_db=-80.;old.add_child(old.player)
  v.sim.paid_order_visual_committed.connect(old.paid)
  v.sim.infantry_visual_action_committed.connect(old.infantry)
  v.sim.mounted_visual_action_committed.connect(old.mounted)
  old.previous_selection=old.selection(v)
  v.set_meta(META,old)
 return old

func _exit_tree():
 var g=model_ref.get_ref() if model_ref!=null else null
 if g==null:return
 if g.paid_order_visual_committed.is_connected(paid):g.paid_order_visual_committed.disconnect(paid)
 if g.infantry_visual_action_committed.is_connected(infantry):g.infantry_visual_action_committed.disconnect(infantry)
 if g.mounted_visual_action_committed.is_connected(mounted):g.mounted_visual_action_committed.disconnect(mounted)

func _load_sources()->bool:
 if streams.size()==4:return true
 for kind in PINS:
  var path:String=DIR+kind+".wav"
  if not FileAccess.file_exists(path) or FileAccess.get_sha256(path)!=PINS[kind]:source_error="original source missing: "+kind;streams.clear();return false
  var sound:=AudioStreamWAV.load_from_buffer(FileAccess.get_file_as_bytes(path))
  if sound==null or absf(sound.get_length()-LENGTH[kind])>.001:source_error="invalid original source: "+kind;streams.clear();return false
  sound.loop_mode=AudioStreamWAV.LOOP_DISABLED
  streams[kind]=sound
 source_error=""
 return true

func cycle(v)->int:
 if not scope(v) or not v.match_paused:return enabled_level
 if enabled_level==0 and not _load_sources():return 0
 enabled_level=(enabled_level+1)%LABELS.size()
 player.volume_db=LEVELS[enabled_level]
 player.stop()
 previous_selection=selection(v)
 return enabled_level

func stop():
 if is_instance_valid(player):player.stop()

func _blocked(v)->bool:
 return not scope(v) or v.match_paused or v.orientation_suspended or v.debrief!=null or v.match_menu_open() or v.expanded_map_open() or enabled_level==0

func _visible(v,cell:Vector2i)->bool:
 return v.visible_now(cell) and v.sim._visible(v.seat,cell)

func _on_screen(v,cell:Vector2i)->bool:
 var at:Vector3=v.where(cell)+Vector3.UP*.5
 return not v.camera.is_position_behind(at) and v.get_viewport().get_visible_rect().has_point(v.camera.unproject_position(at))

func play_cue(v,kind:String,tick:int):
 if _blocked(v) or not streams.has(kind):return
 var now:=Time.get_ticks_msec()
 var gap:=700 if kind=="combat" else 350
 if now-last_any<120 or now-int(last_kind.get(kind,-10000))<gap:return
 last_any=now;last_kind[kind]=now
 player.stream=streams[kind];player.play()
 counts[kind]=int(counts.get(kind,0))+1;last_cue=kind;last_source_tick=tick

func selection(v)->Array:
 var current:Array=[]
 for id:int in v.picked_units():
  if not v.sim.people.has(id) or not v.units.has(id):continue
  var a:Dictionary=v.sim.people[id]
  if a.seat==v.seat and a.hp>0. and v.sim._live(v.seat) and _visible(v,a.pos) and v.units[id].is_visible_in_tree():current.append(id)
 current.sort()
 return current

func observe_selection(v):
 if enabled_level==0:return
 var current:=selection(v)
 var changed:=current!=previous_selection
 previous_selection=current
 if changed and not current.is_empty():play_cue(v,"select",v.sim.ticks)

func paid(owner:int,kind:String,cell:Vector2i,tick:int):
 var v=host_ref.get_ref();var g=model_ref.get_ref()
 if v==null or g==null or v.sim!=g or tick!=g.ticks or owner!=v.seat or kind not in ["build","train"] or _blocked(v) or not _visible(v,cell):return
 play_cue(v,kind,tick)

func infantry(id:int,tick:int,action:String):
 if action=="attack":mounted(id,tick)

func mounted(id:int,tick:int):
 var v=host_ref.get_ref();var g=model_ref.get_ref()
 if v==null or g==null or v.sim!=g or tick!=g.ticks or _blocked(v) or not g.people.has(id):return
 var a:Dictionary=g.people[id]
 if a.hp<=0. or a.mode!="attack" or not _visible(v,a.pos) or not _on_screen(v,a.pos):return
 var target:Dictionary=g._target(a.attack.kind,a.attack.id)
 if target.is_empty() or not _visible(v,target.pos) or not _on_screen(v,target.pos):return
 play_cue(v,"combat",tick)

func _process(_delta:float):
 var v=host_ref.get_ref() if host_ref!=null else null
 if v==null or model_ref.get_ref()!=v.sim:stop();return
 if _blocked(v):stop()
