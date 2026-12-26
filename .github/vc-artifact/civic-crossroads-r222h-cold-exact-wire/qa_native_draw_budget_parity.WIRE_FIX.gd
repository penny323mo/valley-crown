extends SceneTree
## Run against isolated actual R164 product checkout plus R180 files, no game args.
const Launch=preload("res://frontier_realm_launch.tscn")
const OldRoute=preload("res://frontier_v14_civic_product_route_gate.gd")
const NewRoute=preload("res://frontier_v15_civic_crossroads_product_route_gate.gd")
const Versions=preload("res://frontier_v19_civic_crossroads_product_versions.gd")
const Bridge=preload("res://frontier_v21_crossroads_webgpu_bridge.gd")
var failures:Array=[]
var checks:=0
var h
var v
var lineage:int=0
var count:int=0
var arm:String=""
var phase:String="save"
var implementation:String=""
var cold_actual:Dictionary={}
var proof_trace:Array=[]
var draw_trace:Array=[]
var draw_frame_stats:Array=[]
var save_digest:String=""
var saved_physical:Dictionary={}
var cold_wire_exact:Dictionary={}
var initial_mask:int=-1
var final_mask:int=-1
func _initialize():run.call_deferred()
func ck(ok:bool,msg:String)->bool:
 checks+=1;print("R185_NATIVE ", "PASS " if ok else "HOLD ",msg)
 if not ok:failures.append(msg)
 return ok
func frames(n:int=4):
 for i:int in n:await process_frame
func wait_for(p:Callable,n:int=1200)->bool:
 for i:int in n:
  if p.call():return true
  await process_frame
 return false
func raw(name_:String)->bool:
 var b:=v.find_child(name_,true,false) as Button
 if not ck(is_instance_valid(b) and b.is_visible_in_tree() and not b.disabled,"actual raw enabled "+name_):return false
 var r:Rect2=root.get_stretch_transform()*b.get_global_rect()
 for down:bool in [true,false]:
  var e:=InputEventScreenTouch.new();e.index=0;e.position=r.get_center();e.pressed=down
  Input.parse_input_event(e);Input.flush_buffered_events();await process_frame
 await frames()
 return true
func enter()->bool:
 await frames(6)
 if not is_instance_valid(v.find_child("CompactV5Selector",true,false)):
  if not await raw("TitleCompactV5"):return false
 var id:int=v.get_instance_id()
 if not await raw("CompactV5CivicProduct"):return false
 if not ck(await wait_for(func():return OldRoute.ordinary_active() and is_instance_valid(h.match_view) and h.match_view.get_instance_id()!=id),"actual ordinary Civic title"):return false
 v=h.match_view;await frames(7);id=v.get_instance_id()
 if not await raw("OpenCrossroads"):return false
 if not ck(await wait_for(func():return NewRoute.ordinary_active() and is_instance_valid(h.match_view) and h.match_view.get_instance_id()!=id),"actual ordinary Crossroads title"):return false
 v=h.match_view;await frames(7)
 return ck(v.title_active and NewRoute.ordinary_active_for(v) and not OldRoute.ordinary_active(),"exact intended title authority")
func ready()->bool:
 return not v.title_active and not v.transition_pending and not v.opening_frame_pending and not v.pocket_busy and v.hero_route_pending.is_empty() and v._lab_scope()
func files()->Dictionary:
 var a:Dictionary={}
 var d:=DirAccess.open("user://")
 if d==null:return {"PROFILE_UNREADABLE":true}
 for f:String in d.get_files():
  if f.ends_with(".json") or f.ends_with(".tmp"):a[f]=FileAccess.get_sha256("user://"+f)
 return a
func finish():
 var data={"schema":"vc-r222-actual-native-draw-mask-parity-v1","checks":checks,"failures":failures,"lineage":lineage,"count":count,"arm":arm,"phase":phase,"implementation":implementation,"actual_cold":cold_actual,"native_only":true,"webgpu_rendered":false,"native_draw_mask_trace":draw_trace,"actual_native_frame_stats":draw_frame_stats,"actual_core_trace":proof_trace,"actual_saved_transport_sha256":save_digest,"actual_saved_physical":saved_physical,"actual_cold_wire_exact":cold_wire_exact,"initial_mask":initial_mask,"final_mask":final_mask,"public":false}
 var dest:=FileAccess.open(OS.get_environment("VC_R185_RECEIPT"),FileAccess.WRITE)
 if dest!=null:
  dest.store_string(JSON.stringify(data));dest.close()
 else:failures.append("actual receipt write failed")
 print("R185_NATIVE_RESULT ",JSON.stringify(data))
 quit(0 if failures.is_empty() else 1)
func canonical(s:Dictionary)->Dictionary:
 var d:Dictionary=s.duplicate(true);d.erase("sequence");d.erase("native_draw_budget")
 if not d.get("active",false):return d
 for a:Dictionary in d.actors:
  if a.has("visual"):a.visual.erase("phase")
 for r:Dictionary in d.hud.commands:r.erase("token")
 for r:Dictionary in d.hud.lifecycle_commands:r.erase("token")
 d.hud.commands.sort_custom(func(a,b):return JSON.stringify(a)<JSON.stringify(b))
 d.hud.lifecycle_commands.sort_custom(func(a,b):return JSON.stringify(a)<JSON.stringify(b))
 return d
func observe(label_:String,b):
 proof_trace.append({"label":label_,"actual_core":canonical(b.snapshot())})
func exact_camera_points(s:Dictionary)->Dictionary:
 var points:Dictionary={}
 for a:Dictionary in s.actors:
  var model:Node3D=v.units[a.id]
  var p:Vector2=v.camera.unproject_position(model.global_position+Vector3.UP*.52)
  points[str(a.id)]={"point":[p.x,p.y],"visible":model.visible,"visible_in_tree":model.is_visible_in_tree(),"world":a.world,"yaw":a.yaw}
 return points
func frame_stats(label_:String):
 await frames(3)
 draw_frame_stats.append({"label":label_,"actual_frame_draw_calls":int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)),"actual_frame_primitives":int(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)),"actual_camera_mask":v.camera.cull_mask,"actual_model_tick":v.sim.ticks})
func draw_step(b,state:String,sid:int,hb:int,now_ms:int,expected_mask:int,label_:String)->bool:
 var r:Dictionary=b.qa_native_draw_reconcile(state,sid,hb,now_ms)
 draw_trace.append({"label":label_,"actual":r,"actual_camera_mask":v.camera.cull_mask})
 await frame_stats(label_)
 return ck(not r.is_empty() and v.camera.cull_mask==expected_mask and r.actual_native_camera_mask==expected_mask,"actual exact camera render-mask "+label_)
func request(b,typ:String,id:int,extra:Dictionary={})->Dictionary:
 var q={"schema":Bridge.PROTOCOL,"type":typ,"session":b.session(),"request_id":id}
 q.merge(extra,true)
 var r:Dictionary=b.dispatch(JSON.stringify(q))
 proof_trace.append({"label":"request:"+str(id)+":"+typ,"accepted":r.accepted,"reason":r.reason,"actual_core":canonical(r.snapshot)})
 return r
func token(s:Dictionary,action:String)->String:
 for c:Dictionary in s.hud.lifecycle_commands:
  if c.action==action:return c.token
 return ""
func life(b,action:String,id:int)->Dictionary:
 var snap:Dictionary=b.snapshot();var t:=token(snap,action)
 if not ck(not t.is_empty(),"actual currently visible lifecycle "+action):return {}
 var r:Dictionary=request(b,"lifecycle",id,{"token":t})
 ck(r.accepted,"actual native button callback "+action)
 return r
func stable_saved(s:Dictionary)->Dictionary:
 var actors_:Array=[]
 for a:Dictionary in s.actors:
  var row:Dictionary=a.duplicate(true)
  for k:String in ["visual","selected","world","yaw"]:row.erase(k)
  actors_.append(row)
 var sites_:Array=[]
 for a:Dictionary in s.sites:
  var row:Dictionary=a.duplicate(true);row.erase("selected")
  sites_.append(row)
 return {"lineage":s.lineage,"tick":s.tick,"seat":s.seat,"winner":s.winner,"terrain":s.terrain,"actors":actors_,"sites":sites_,"stocks":s.stocks,"keeps":s.keeps,"flags":s.flags,"bank":s.hud.bank,"age":s.hud.age,"focus":s.view.focus,"ortho":s.view.orthographic_size}
# Exact native-to-declared JSON wire comparison, only the representation
# ambiguity measured by R222g. Never approximate floats, drop fields, infer
# IDs or normalize arbitrary values. Actual live scalar type is the contract.
const MAX_WIRE_SAFE_INTEGER:=9007199254740991
func strict_wire_value(live:Variant,prior:Variant,path:String,audit:Dictionary)->Variant:
 if live is Dictionary:
  audit.containers+=1
  if not prior is Dictionary or live.size()!=prior.size():audit.errors.append({"path":path,"reason":"dictionary_shape"});return null
  var dict_out:Dictionary={}
  for key in live:
   if not key is String or not prior.has(key):audit.errors.append({"path":path,"reason":"dictionary_key"});return null
   dict_out[key]=strict_wire_value(live[key],prior[key],path+"/"+key,audit)
  return dict_out
 if live is Array:
  audit.containers+=1
  if not prior is Array or live.size()!=prior.size():audit.errors.append({"path":path,"reason":"array_shape"});return null
  var array_out:Array=[]
  for i:int in live.size():array_out.append(strict_wire_value(live[i],prior[i],path+"/"+str(i),audit))
  return array_out
 if typeof(live)==TYPE_INT:
  if not (typeof(prior)==TYPE_INT or typeof(prior)==TYPE_FLOAT) or not is_finite(float(prior)) or absf(float(prior))>float(MAX_WIRE_SAFE_INTEGER) or absf(float(live))>float(MAX_WIRE_SAFE_INTEGER) or floorf(float(prior))!=float(prior) or int(prior)!=live:
   audit.errors.append({"path":path,"reason":"integer_not_exact_safe_integral"});return null
  audit.exact_integer+=1
  if typeof(prior)==TYPE_FLOAT:audit.prior_float_normalized_to_live_int+=1
  return int(prior)
 if typeof(live)==TYPE_FLOAT:
  if typeof(prior)!=TYPE_FLOAT or not is_finite(live) or not is_finite(prior) or JSON.stringify(live)!=JSON.stringify(prior):
   audit.errors.append({"path":path,"reason":"float_declared_wire_decimal_not_exact"});return null
  audit.exact_wire_float+=1
  if live!=prior:audit.float_binary_diff_but_wire_exact+=1
  return prior
 if typeof(live) in [TYPE_BOOL,TYPE_STRING,TYPE_NIL]:
  if typeof(live)!=typeof(prior) or live!=prior:audit.errors.append({"path":path,"reason":"exact_scalar_type_or_value"});return null
  audit.exact_other_scalar+=1
  return prior
 audit.errors.append({"path":path,"reason":"unsupported_wire_type_"+type_string(typeof(live))})
 return null
func exact_stable_wire(saved_live:Dictionary,saved_prior:Dictionary)->Dictionary:
 var audit={"exact_integer":0,"prior_float_normalized_to_live_int":0,"exact_wire_float":0,"float_binary_diff_but_wire_exact":0,"exact_other_scalar":0,"containers":0,"errors":[]}
 var normalized:Variant=strict_wire_value(saved_live,saved_prior,"",audit)
 var live_json:=JSON.stringify(saved_live);var prior_json:=JSON.stringify(saved_prior);var normalized_json:=JSON.stringify(normalized)
 return {"scope":"native live scalar types validate prior archive; finite safe integral values exact, floats exact original serializer decimal, same arrays/keys/strings/bools; no tolerance/ignored fields","original_direct_variant_equal":saved_live==saved_prior,"original_unadapted_json_equal":live_json==prior_json,"actual_live_stable_sha256":live_json.sha256_text(),"actual_original_prior_stable_sha256":prior_json.sha256_text(),"actual_normalized_prior_stable_sha256":normalized_json.sha256_text(),"exact_wire_equal":audit.errors.is_empty() and normalized_json==live_json,"actual_type_audit":audit}
func cold_continue(initial:Dictionary):
 var expect:String=OS.get_environment("VC_R222_EXPECTED_SAVE_SHA")
 var source:=FileAccess.open(OS.get_environment("VC_R222_SAVE_RECEIPT"),FileAccess.READ)
 if not ck(source!=null and expect.length()==64,"cold prior exact saved proof provided"):finish();return
 var prior:Dictionary=JSON.parse_string(source.get_as_text());source.close()
 if not ck(prior.count==count and prior.lineage==3 and prior.arm==arm and prior.actual_saved_transport_sha256==expect and prior.failures.is_empty(),"cold source exact prior arm receipt"):finish();return
 var rows:Array=prior.actual_core_trace.filter(func(row):return row.label=="actual-save-terminal")
 if not ck(rows.size()==1,"cold prior actual saved authority sample present"):finish();return
 # The typed slot is intentionally protected by the actual ordinary route
 # gate. Before entering that route, check ONLY the physical file identity
 # from the previous real warm save; do not decode or bypass native gate.
 var physical:Dictionary=prior.get("actual_saved_physical",{})
 var slot_path:String=Versions.slot(3,count).slot_path()
 if not ck(physical.get("path","")==slot_path and physical.get("decoded_sha256","")==expect and String(physical.get("raw_sha256","")).length()==64 and FileAccess.file_exists(slot_path) and FileAccess.get_sha256(slot_path)==physical.raw_sha256 and files()==physical.files and not initial.is_empty(),"cold original actual physical stored file/path/hash exact before route"):finish();return
 saved_physical=physical.duplicate(true)
 h=Launch.instantiate();root.add_child(h);await frames(8);v=h.match_view
 if not await enter():finish();return
 if not ck(NewRoute.ordinary_active() and NewRoute.ordinary_active_for(v),"cold actual ordinary Crossroads route active before protected slot read"):finish();return
 var slot:Dictionary=Versions.slot(3,count).read_slot()
 if not ck(slot.get("ok",false) and String(slot.text).sha256_text()==expect and FileAccess.get_sha256(slot_path)==physical.raw_sha256 and files()==initial,"cold original typed bytes physically available after actual ordinary route"):finish();return
 var available:Dictionary=Versions.inventory(count)
 if not ck(available.available==[3] and int(available.errors)==0,"cold sole valid original Timber slot"):finish();return
 if not await raw("ContinuePockets"+str(count)) or not ck(await wait_for(ready),"cold actual sole-slot Continue restored"):finish();return
 v=h.match_view;v.set_process(false);v.refresh(0.)
 var b=Bridge.new(v,true);b.qa_r190_count_art=true;b.qa_r216_nonwood_art=true
 var restored:Dictionary=b.snapshot()
 if not ck(v.match_paused and Versions.version(v.bots)==3 and Versions.controller(v.sim,v.bots),"cold distinct process typed model restored paused"):b.dispose();finish();return
 var stable_live:=stable_saved(restored);var stable_prior:=stable_saved(rows[0].actual_core)
 var exact_before:=exact_stable_wire(stable_live,stable_prior)
 cold_wire_exact={"actual_pre_resume_stable":stable_live,"actual_saved_stable":stable_prior,"actual_pre_resume_exact":exact_before,"actual_physical_raw_sha256":FileAccess.get_sha256(slot_path),"actual_model_tick":v.sim.ticks,"actual_paused":v.match_paused,"actual_process_disabled":not v.is_processing()}
 ck(exact_before.exact_wire_equal,"cold exact typed saved tick/model/bank/fog/current/projection facts preserved at declared wire representation (strict R222g evidence)")
 # Isolated copies of prior archive facts; negative comparator checks never
 # modify or feed the actual native model, storage, controls or renderer.
 var probes:Dictionary={}
 var bad:Dictionary=stable_prior.duplicate(true);bad.actors[0].id=float(bad.actors[0].id)+.5
 probes["fractional_actor_id_rejected"]=not exact_stable_wire(stable_live,bad).exact_wire_equal
 bad=stable_prior.duplicate(true);bad.actors[0].id=9007199254740992.0
 probes["unsafe_actor_id_rejected"]=not exact_stable_wire(stable_live,bad).exact_wire_equal
 bad=stable_prior.duplicate(true);bad.actors[0].id=true
 probes["boolean_actor_id_rejected"]=not exact_stable_wire(stable_live,bad).exact_wire_equal
 bad=stable_prior.duplicate(true);bad.ortho=float(bad.ortho)+.0001
 probes["changed_camera_decimal_rejected"]=not exact_stable_wire(stable_live,bad).exact_wire_equal
 bad=stable_prior.duplicate(true);bad.erase("focus")
 probes["missing_camera_field_rejected"]=not exact_stable_wire(stable_live,bad).exact_wire_equal
 bad=stable_prior.duplicate(true);bad.actors.reverse()
 probes["actor_order_changed_rejected"]=not exact_stable_wire(stable_live,bad).exact_wire_equal
 bad=stable_prior.duplicate(true);var fog:String=bad.terrain.current_b64
 bad.terrain.current_b64=("B" if fog.begins_with("A") else "A")+fog.substr(1)
 probes["fog_wire_byte_changed_rejected"]=not exact_stable_wire(stable_live,bad).exact_wire_equal
 cold_wire_exact["isolated_negative_comparator_probes"]=probes
 ck(probes.values().all(func(ok):return ok),"strict comparator rejects fractional/unsafe/bool IDs, camera decimal/field, actor order and fog byte changes in isolated copies")
 ck(files()==initial and String(Versions.slot(3,count).read_slot().text).sha256_text()==expect,"cold load did not rewrite exact actual saved bytes")
 initial_mask=v.camera.cull_mask
 if arm=="external":
  b.qa_r222_draw_budget=true
  if not await draw_step(b,"presented",b.session(),1,1000,0,"cold fresh external session actual mask zero"):finish();return
 var resumed_reply:Dictionary=life(b,"resume",1)
 if not ck(not resumed_reply.is_empty() and b.snapshot().input_allowed,"cold actual original restored resume"):finish();return
 var resumed_stable:=stable_saved(resumed_reply.snapshot)
 var exact_after:=exact_stable_wire(resumed_stable,stable_prior)
 cold_wire_exact["actual_post_resume_pre_camera_stable"]=resumed_stable
 cold_wire_exact["actual_post_resume_pre_camera_exact"]=exact_after
 cold_wire_exact["actual_pre_resume_to_post_resume_exact_live_wire"]=JSON.stringify(resumed_stable)==JSON.stringify(stable_live)
 ck(exact_after.exact_wire_equal and cold_wire_exact.actual_pre_resume_to_post_resume_exact_live_wire and v.sim.ticks==int(stable_live.tick),"cold actual first resumed snapshot before camera preserves exactly same declared wire facts and model tick")
 var cam:Dictionary=request(b,"camera",2,{"pan":[12.0,-8.0],"zoom":.95})
 ck(cam.accepted and files()==initial and String(Versions.slot(3,count).read_slot().text).sha256_text()==expect,"cold actual camera route no typed rewrite")
 observe("actual-cold-resumed",b)
 save_digest=expect;cold_actual={"actual_distinct_process":true,"actual_original_saved_sha256":expect,"actual_original_physical_path":slot_path,"actual_original_physical_raw_sha256":physical.raw_sha256,"actual_physical_raw_sha256_after_resume":FileAccess.get_sha256(slot_path),"actual_resumed":true,"actual_saved_bytes_unchanged":files()==initial and FileAccess.get_sha256(slot_path)==physical.raw_sha256}
 b.dispose();final_mask=v.camera.cull_mask;ck(final_mask==initial_mask,"cold dispose restores exact native mask")
 finish()
func run():
 lineage=3;count=int(OS.get_environment("VC_R222_COUNT"));arm=OS.get_environment("VC_R222_ARM");phase=OS.get_environment("VC_R222_PHASE");implementation=OS.get_environment("VC_R222_IMPL")
 if count not in [2,4,6] or arm not in ["native","external"] or phase not in ["save","continue"] or implementation not in ["official","candidate"] or (implementation=="official" and arm!="native") or not OS.get_cmdline_user_args().is_empty():quit(2);return
 root.size=Vector2i(844,390);await frames(3)
 var initial:=files()
 var profile:String=ProjectSettings.globalize_path("user://").simplify_path()
 var data_home:String=OS.get_environment("XDG_DATA_HOME").simplify_path()
 if not ck(not data_home.is_empty() and profile.begins_with(data_home+"/") and DirAccess.open("user://")!=null and (initial.is_empty() if phase=="save" else not initial.is_empty()),"correct phase readable isolated saves under dedicated XDG"):finish();return
 if phase=="continue":await cold_continue(initial);return
 h=Launch.instantiate();root.add_child(h);await frames(8);v=h.match_view
 if not await enter():finish();return
 var title_bridge=Bridge.new(v,true)
 ck(not title_bridge.snapshot().active,"title scope denied")
 title_bridge.dispose()
 if not await raw("NewPockets"+str(count)):finish();return
 var mode:String="CrossroadsNewTimber" if lineage==3 else "CrossroadsNewStandard"
 if not await raw(mode) or not ck(await wait_for(ready),"fresh ordinary map ready"):finish();return
 v.set_process(false)
 if not ck(v.sim.ticks in [0,1],"actual opening deterministic tick0/1"):finish();return
 if v.sim.ticks==0:v.advance_one()
 v.refresh(0.)
 if not ck(v.sim.ticks==1,"actual same native opening tick1"):finish();return
 var g=v.sim
 if not ck(Versions.version(v.bots)==lineage and Versions.controller(g,v.bots),"exact live model + AI lineage"):finish();return
 ck(v._web_render_bridge==null,"default native presentation no Web host")
 var b=Bridge.new(v,true)
 b.qa_r190_count_art=true;b.qa_r216_nonwood_art=true
 initial_mask=v.camera.cull_mask
 var actual_before:Dictionary=b.snapshot()
 var projection_before:=exact_camera_points(actual_before)
 await frame_stats("actual original matched native before")
 ck(initial_mask>0 and not actual_before.has("native_draw_budget"),"default native original nonzero camera mask and wire absent")
 if arm=="external":
  b.qa_r222_draw_budget=true
  var sid:int=b.session()
  if not await draw_step(b,"preload",0,0,1000,0,"preload actual native mask zero"):finish();return
  if not await draw_step(b,"presented",sid,1,1100,0,"presented exact session heartbeat"):finish();return
  if not await draw_step(b,"presented",sid+1,2,1200,initial_mask,"stale external session restores exact"):finish();return
  if not await draw_step(b,"presented",sid,3,1300,0,"fresh external session resumes"):finish();return
  if not await draw_step(b,"presented",sid,3,4301,initial_mask,"heartbeat expiry restores exact"):finish();return
  if not await draw_step(b,"presented",sid,4,4400,0,"fresh heartbeat resumes"):finish();return
  if not await draw_step(b,"native",sid,4,4500,initial_mask,"explicit native fallback restores exact"):finish();return
  if not await draw_step(b,"presented",sid,5,4600,0,"external resumes for actual native input"):finish();return
  var after:Dictionary=b.snapshot()
  ck(canonical(actual_before)==canonical(after) and exact_camera_points(after)==projection_before,"camera draw only, exact same visible actor roots, native projection/model/fog/HUD")
 else:ck(v.camera.cull_mask==initial_mask,"native unchanged control")
 observe("actual-open",b)
 var s:Dictionary=b.snapshot()
 if not ck(s.active and s.input_allowed and s.lineage==lineage and s.tick==g.ticks and s.hud.bank==g.bank(0),"actual snapshot exact authority"):finish();return
 var widths:Dictionary=s.terrain
 ck(Marshalls.base64_to_raw(widths.current_b64)==v.sight_now and Marshalls.base64_to_raw(widths.explored_b64)==v.sight_then,"actual human fog bytes exact")
 var ids:Array=[]
 var own:int=-1
 for a:Dictionary in s.actors:
  ids.append(a.id)
  var actor:Dictionary=g.people[a.id]
  ck(a.cell==[actor.pos.x,actor.pos.y] and Vector3(a.world[0],a.world[1],a.world[2]).distance_to(v.units[a.id].global_position)<.0001,"actual live actor transform "+str(a.id))
  if actor.seat==0 and actor.kind=="worker" and own<0:own=a.id
  if not g.allied(0,actor.seat):ck(v.visible_now(actor.pos) and g._visible(0,actor.pos) and not a.has("goal") and not a.has("hp") and not a.has("path"),"enemy row current human visibility only")
 for id:int in g.people:
  var actor:Dictionary=g.people[id]
  if not g.allied(0,actor.seat) and not (v.visible_now(actor.pos) and g._visible(0,actor.pos)):ck(id not in ids,"hidden enemy omitted "+str(id))
 var before:Dictionary=g.people[own].duplicate(true) if own>=0 else {}
 var bank:Array=g.bank(0)
 var bad:Dictionary=request(b,"tap_px",1,{"session":b.session()+9,"at":[50,50]})
 ck(not bad.accepted and g.bank(0)==bank and (own<0 or g.people[own]==before),"stale session no mutation")
 if not ck(own>=0,"actual player worker shown"):finish();return
 var point:Vector2=v.camera.unproject_position(v.units[own].global_position+Vector3.UP*.45)
 var tap:Dictionary=request(b,"tap_px",2,{"at":[point.x,point.y]})
 ck(tap.accepted and own in v.picked_units() and own in tap.snapshot.hud.selected,"native context tap selects real worker")
 var dupe:Dictionary=request(b,"camera",2,{"pan":[10,0],"zoom":1.0})
 ck(not dupe.accepted and g.bank(0)==bank,"same request stale and no extra charge")
 var old_size:float=v.camera.size
 var zoom:Dictionary=request(b,"camera",3,{"pan":[0,0],"zoom":1.1})
 ck(zoom.accepted and is_equal_approx(v.camera.size,clampf(old_size*1.1,12.,145.)) and g.bank(0)==bank,"camera routed; economic state immutable")
 var denied:Dictionary=request(b,"command",4,{"token":"button:fake"})
 ck(not denied.accepted and g.bank(0)==bank,"invented command rejected")
 ck(files()==initial,"no JSON/tmp saves changed by raw gameplay bridge")
 var snap:Dictionary=b.snapshot()
 var pt:Array=[]
 for c:Dictionary in snap.hud.lifecycle_commands:
  if c.action=="pause":pt=[c.rect[0]+c.rect[2]*.5,c.rect[1]+c.rect[3]*.5]
 if not ck(pt.size()==2 and not snap.hud.world_input_exclusions.is_empty(),"actual native pause rectangle & world exclusions"):finish();return
 var blocked:Dictionary=request(b,"world_tap_px",5,{"at":pt})
 ck(not blocked.accepted and blocked.reason=="native_control_exclusion" and not v.match_paused,"world tap excludes actual native pause button")
 var field_point:Vector2=v.camera.unproject_position(v.units[own].global_position+Vector3.UP*.45)
 var field:Dictionary=request(b,"world_tap_px",6,{"at":[field_point.x,field_point.y]})
 ck(field.accepted and own in v.picked_units(),"actual clear field world tap selects real worker (not all field blocked)")
 # Select an actual current legal free destination and reject native contextual
 # hit priority; no arbitrary direct model order or position writes.
 var target:Vector2i=Vector2i(99999,99999);var destination:Vector2
 var origin:Vector2i=g.people[own].pos
 for c:Vector2i in g.map.area(origin,12):
  if g.map.distance(c-origin)<3 or not g._free(c) or not v.visible_now(c) or not g._visible(0,c):continue
  if g.people.values().any(func(a):return a.hp>0. and a.pos==c):continue
  if g.stock.any(func(a):return a.left>0 and g.map.distance(c-a.pos)<6):continue
  if g.outposts.any(func(a):return g.map.distance(c-a.pos)<4):continue
  if g.players.any(func(a):return g.map.distance(c-a.keep)<=g.map.keep_radius+3):continue
  var pt0:Vector2=v.camera.unproject_position(v.where(c))
  if not b._world_point(v,pt0) or not v.preview_worker_tap_clear_ground(pt0) or v.preview_worker_tap_direct_id(pt0)>=0:continue
  target=c;destination=pt0;break
 if not ck(target.x!=99999,"actual current clear raw movement destination"):finish();return
 var move:Dictionary=request(b,"world_tap_px",7,{"at":[destination.x,destination.y]})
 if not ck(move.accepted and v.status=="已落移動指令。" and String(g.people[own].mode)=="move","actual native direct movement routed and actor accepts"):finish();return
 for i:int in 100:
  if g.people[own].pos==target:break
  v.advance_one()
 v.refresh(0.)
 if not ck(g.people[own].pos==target and g.people[own].pos!=origin,"actual direct movement reaches exact real tile via original native steps"):finish();return
 observe("actual-direct-arrived",b)
 # Actual visible current own worker pair, native logical projections and
 # unmodified authorized raw world-box route.
 var ids0:Array=g.players[0].worker_ids.duplicate();ids0.sort();var pair:Array=[];var pa:Vector2;var pb:Vector2
 for i:int in ids0.size():
  for j:int in range(i+1,ids0.size()):
   var u:int=ids0[i];var w:int=ids0[j]
   if not v.units.has(u) or not v.units.has(w) or not v.units[u].visible or not v.units[w].visible:continue
   var aa:Vector2=v.camera.unproject_position(v.units[u].global_position+Vector3.UP*.45)
   var bb:Vector2=v.camera.unproject_position(v.units[w].global_position+Vector3.UP*.45)
   var a0:=Vector2(minf(aa.x,bb.x)-12.,minf(aa.y,bb.y)-12.);var b0:=Vector2(maxf(aa.x,bb.x)+12.,maxf(aa.y,bb.y)+12.)
   if not b._world_point(v,a0) or not b._world_point(v,b0):continue
   pair=[u,w];pa=a0;pb=b0;break
  if not pair.is_empty():break
 if not ck(pair.size()==2,"actual current visible own raw box pair"):finish();return
 var box:Dictionary=request(b,"world_box_px",8,{"a":[pa.x,pa.y],"b":[pb.x,pb.y]})
 if not ck(box.accepted and pair.all(func(id):return id in v.picked_units()),"actual native raw box selects both real workers"):finish();return
 observe("actual-own-box-selected",b)
 var pose:Dictionary={}
 for a:Dictionary in snap.actors:
  if a.id==own:pose=a.get("visual",{})
 ck(not pose.is_empty() and pose.has("clip") and pose.has("phase"),"actual rig visual telemetry for real selected actor")
 # Strict Timber save eligibility belongs to actual native controller.
 if lineage==3:
  for i:int in 30:
   if v.bots.next_tick>g.ticks and v.bots.committed.is_empty():break
   v.advance_one()
  v.refresh(0.)
 var p:Dictionary=life(b,"pause",9)
 if not ck(not p.is_empty() and v.match_paused and b.snapshot().hud.lifecycle_state=="paused","actual native pause state"):finish();return
 var rq:Dictionary=life(b,"request_save",10)
 if not ck(not rq.is_empty() and b.snapshot().hud.lifecycle_state=="confirm" and v.pause_ui.pending_action=="save","actual native save confirmation"):finish();return
 var ct:=token(b.snapshot(),"confirm_save")
 var canceled:Dictionary=life(b,"cancel_save",11)
 ck(not canceled.is_empty() and b.snapshot().hud.lifecycle_state=="paused" and files()==initial,"native Cancel leaves storage untouched")
 var stale:Dictionary=request(b,"lifecycle",12,{"token":ct})
 ck(not stale.accepted and files()==initial,"hidden/stale confirmation can't save")
 if not ck(not life(b,"request_save",13).is_empty() and b.snapshot().hud.lifecycle_state=="confirm","actual second save confirmation"):finish();return
 if not ck(not life(b,"confirm_save",14).is_empty(),"actual confirmed native save requested"):finish();return
 if not ck(await wait_for(func():return not v.pocket_busy),"actual deferred native save terminal"):finish();return
 var slot:Dictionary=Versions.slot(lineage,v.lab_count).read_slot()
 if not ck(slot.get("ok",false) and not String(slot.get("text","")).is_empty() and files()!=initial,"actual typed native slot stored, not a bridge fake"):finish();return
 var saved:=files();var digest:String=String(slot.text).sha256_text();save_digest=digest
 var physical_path:String=Versions.slot(lineage,v.lab_count).slot_path()
 var physical_sha:String=FileAccess.get_sha256(physical_path) if FileAccess.file_exists(physical_path) else ""
 if not ck(physical_sha.length()==64 and saved.get(physical_path.get_file(),"")==physical_sha,"actual warm physical native transport file/path/hash from real save"):finish();return
 saved_physical={"path":physical_path,"raw_sha256":physical_sha,"decoded_sha256":digest,"files":saved.duplicate(true)}
 observe("actual-save-terminal",b)
 ck(not life(b,"request_title",15).is_empty() and b.snapshot().hud.lifecycle_state=="confirm","actual native return title confirmation")
 ck(not life(b,"cancel_title",16).is_empty() and b.snapshot().hud.lifecycle_state=="paused" and files()==saved,"native cancel return preserves real saved bytes")
 ck(not life(b,"resume",17).is_empty() and not v.match_paused and b.snapshot().input_allowed,"actual resume callback unpauses")
 ck(String(Versions.slot(lineage,v.lab_count).read_slot().text).sha256_text()==digest and files()==saved and FileAccess.get_sha256(physical_path)==saved_physical.raw_sha256,"resume retains real saved transport and physical file hash")
 observe("actual-resumed",b)
 await frame_stats("actual completed raw route")
 ck(v.camera.cull_mask==(0 if arm=="external" else initial_mask),"actual camera draw mode retained throughout raw selection/camera/lifecycle/save")
 b.dispose();final_mask=v.camera.cull_mask
 ck(final_mask==initial_mask,"disposing bridge restores exact native camera mask")
 ck(not b.snapshot().active,"disposed scope denied")
 finish()
