extends SceneTree
## Private paired deterministic benchmark only. Runs ordinary R164 product
## scenes; native and bridge arms perform the same actual raw field actions.
## No synthetic actors/resources or save writes. Renderer clone lane separate.
const Launch=preload("res://frontier_realm_launch.tscn")
const OldRoute=preload("res://frontier_v14_civic_product_route_gate.gd")
const Route=preload("res://frontier_v15_civic_crossroads_product_route_gate.gd")
const Versions=preload("res://frontier_v19_civic_crossroads_product_versions.gd")
const Standard=preload("res://frontier_v16_civic_crossroads_affordable_session.gd")
const Timber=preload("res://frontier_v19_civic_crossroads_timber_secure_composition_session.gd")
const PROTOCOL="vc-crossroads-render/1"

var exporter
var exact_credits:Dictionary={}
var asset_out:=OS.get_environment("VC_ASSET_OUT")
const START=10
const FINAL=601
var h
var v
var g
var bridge
var codec
var lineage:=int(OS.get_environment("VC_LINEAGE"))
var n:=int(OS.get_environment("VC_N"))
var arm:=OS.get_environment("VC_ARM")
var out:=OS.get_environment("VC_OUT")
var checks:=0
var failures:Array=[]
var tapes:Array=[]
var marks:Array=[]
var pre_files:Dictionary={}
var timings:Array=[]
var request_id:=0
var raw_menu:Array=[]
var traced_worker:=-1
var trace:Array=[]
func trace_worker():
 if traced_worker<0 or not g.people.has(traced_worker):return
 var a:Dictionary=g.people[traced_worker]
 var row:Dictionary={"tick":g.ticks,"cell":cell(a.pos),"mode":str(a.mode),"phase":str(a.phase),"cargo":a.cargo,"bank":g.bank(0).duplicate()}
 if trace.is_empty() or trace[-1].cell!=row.cell or trace[-1].phase!=row.phase or trace[-1].cargo!=row.cargo or trace[-1].bank!=row.bank:trace.append(row)
func _initialize()->void:run.call_deferred()
func ck(ok:bool,label:String)->bool:
 checks+=1
 print("R180_REAL_BENCH ","PASS " if ok else "HOLD ",label)
 if not ok:failures.append(label)
 return ok
func frames(count:int=4):
 for i:int in count:await process_frame
func wait_for(p:Callable,count:int=1200)->bool:
 for i:int in count:
  if p.call():return true
  await process_frame
 return false
func files()->Dictionary:
 var rows:Dictionary={}
 var d:=DirAccess.open("user://")
 if d==null:return {"PROFILE_UNREADABLE":true}
 for f:String in d.get_files():
  if f.ends_with(".json") or f.ends_with(".tmp"):rows[f]=FileAccess.get_sha256("user://"+f)
 return rows
func raw(name_:String)->bool:
 var b:=v.find_child(name_,true,false) as Button
 if not ck(is_instance_valid(b) and b.is_visible_in_tree() and not b.disabled,"real enabled menu "+name_):return false
 var r:Rect2=root.get_stretch_transform()*b.get_global_rect()
 if not ck(minf(r.size.x,r.size.y)>=43.9 and Rect2(Vector2.ZERO,Vector2(root.size)).encloses(r),"actual menu target "+name_):return false
 raw_menu.append({"button":name_,"point":str(r.get_center()),"rect":str(r)})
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
 if not ck(await wait_for(func():return Route.ordinary_active() and is_instance_valid(h.match_view) and h.match_view.get_instance_id()!=id),"actual ordinary Crossroads title"):return false
 v=h.match_view;await frames(7)
 if not await raw("NewPockets"+str(n)) or not await raw("CrossroadsNewTimber" if lineage==Versions.TIMBER else "CrossroadsNewStandard"):return false
 return ck(await wait_for(func():return not v.title_active and not v.transition_pending and not v.opening_frame_pending and not v.pocket_busy and v.hero_route_pending.is_empty() and v._lab_scope()),"actual same-map variant ready")
func digest(model,bot)->String:
 # Canonical exact existing model and AI implementation; no altered codec.
 codec.codec.error="";codec.codec.nodes=0
 var data:Variant=codec.codec._pack(codec.codec._encode_payload(model))
 if not codec.codec.error.is_empty():return "ERR"
 codec.codec.error="";codec.codec.nodes=0
 var ai:Variant=codec.codec._pack(codec._snapshot(bot,codec.GuardedKind))
 if not codec.codec.error.is_empty():return "ERR"
 return JSON.stringify([data,ai]).sha256_text()
func xy(q:Vector2)->Array:return [q.x,q.y]
func cell(q:Vector2i)->Array:return [q.x,q.y]
func open_screen(p:Vector2)->bool:
 # Strict middle of actual logical game viewport. Never tap UI.
 var r:Rect2=root.get_visible_rect()
 return p.x>r.position.x+r.size.x*.08 and p.x<r.end.x-r.size.x*.08 and p.y>r.position.y+r.size.y*.22 and p.y<r.end.y-r.size.y*.27
func native_tap(p:Vector2):
 for down:bool in [true,false]:
  var e:=InputEventScreenTouch.new();e.index=0;e.position=p;e.pressed=down
  root.push_input(e,true)
 v.refresh(0.)
func tap(label:String,p:Vector2)->bool:
 if not ck(open_screen(p),"actual open field coordinate "+label):return false
 var before:=digest(g,v.bots)
 var bnk:Array=g.bank(0).duplicate()
 var tick:int=g.ticks
 if arm=="bridge":
  request_id+=1
  var req:Dictionary={"schema":PROTOCOL,"session":bridge.session(),"request_id":request_id,"type":"tap_px","at":xy(p)}
  var reply:Dictionary=bridge.dispatch(JSON.stringify(req))
  if not ck(reply.accepted and reply.reason=="routed_native_input","actual bridge routed input "+label):return false
 else:native_tap(p)
 tapes.append({"label":label,"point":xy(p),"tick":tick,"before":before,"after":digest(g,v.bots),"bank_before":bnk,"bank_after":g.bank(0).duplicate(),"picked":v.picked_units().duplicate(),"status":str(v.status)})
 return ck(tick==g.ticks,"no implicit simulation tick during input "+label)
func permitted(q:Vector2i)->bool:return v.visible_now(q) and g._visible(0,q)
func snapshot_audit(label:String)->Dictionary:
 var before:=digest(g,v.bots)
 var current_bytes:PackedByteArray=v.sight_now
 var explored_bytes:PackedByteArray=v.sight_then
 var cur:String=current_bytes.hex_encode().sha256_text();var explored:String=explored_bytes.hex_encode().sha256_text()
 var snap:Dictionary=bridge.snapshot()
 if not ck(before!="ERR" and digest(g,v.bots)==before and cur==v.sight_now.hex_encode().sha256_text() and explored==v.sight_then.hex_encode().sha256_text(),"pure snapshot model/AI/fog "+label):return {}
 if not ck(snap.active and snap.schema==PROTOCOL and snap.tick==g.ticks and snap.seat==0 and snap.lineage==lineage and snap.hud.bank==g.bank(0),"exact genuine snapshot authority "+label):return {}
 var ids:Array=[]
 for r:Dictionary in snap.actors:
  if not ck(g.people.has(r.id),"snapshot genuine actor id"):return {}
  var a:Dictionary=g.people[r.id]
  if not ck(a.hp>0 and r.cell==cell(a.pos) and (g.allied(0,a.seat) or permitted(a.pos)) and not r.has("goal") and not r.has("path") and not r.has("attack"),"live authorized actor no hidden order"):return {}
  ids.append(r.id)
 for id:int in g.people:
  var a:Dictionary=g.people[id]
  if a.hp<=0. or not v.units.has(id) or not is_instance_valid(v.units[id]) or not v.units[id].visible:continue
  if not ck((id in ids)==(g.allied(0,a.seat) or permitted(a.pos)),"visible actor membership"):return {}
 for r:Dictionary in snap.stocks:
  var a:Dictionary=g.stock[r.id]
  if not ck(r.left==a.left and a.left>0 and permitted(a.pos) and r.cell==cell(a.pos),"genuine visible finite stock"):return {}
 for r:Dictionary in snap.sites:
  var a:Dictionary=g.sites[r.id]
  if not ck(r.cell==cell(a.pos) and (g.allied(0,a.owner) or permitted(a.pos)) and r.done==a.done,"genuine authorized site"):return {}
 for r:Dictionary in snap.flags:
  if not ck(permitted(g.outposts[r.id].pos) and v.seen_flags.has(r.id) and r.owner==v.seen_flags[r.id],"genuine visible flag discovery"):return {}
 for r:Dictionary in snap.keeps:
  if not ck(g.allied(0,r.id) or permitted(g.players[r.id].keep),"genuine authorized keep"):return {}
 if not ck(Marshalls.base64_to_raw(snap.terrain.current_b64)==v.sight_now and Marshalls.base64_to_raw(snap.terrain.explored_b64)==v.sight_then,"exact current/explored terrain transport"):return {}
 var known:PackedByteArray=Marshalls.base64_to_raw(snap.terrain.known_terrain_b64)
 if not ck(known.size()==v.sight_then.size(),"complete terrain mask"):return {}
 for i:int in known.size():
  if v.sight_then[i]==0 and known[i] not in [0,255]:
   ck(false,"unknown terrain leaked");return {}
 if not ck(snap.hud.selected==v.picked_units(),"actual exact selected units"):return {}
 # Do not expose opaque per-process command tokens in comparable marks.
 for r:Dictionary in snap.hud.commands:r.erase("token")
 snap.hud.commands.sort_custom(func(a,b):return str(a.action)+str(a.method)+str(a.rect)<str(b.action)+str(b.method)+str(b.rect))
 snap.erase("sequence");snap.erase("session")
 marks.append({"name":label,"tick":g.ticks,"digest":before,"current":cur,"explored":explored,"snapshot":snap})
 return snap
func export_current(label:String)->bool:
 var before:=digest(g,v.bots)
 var fog:PackedByteArray=v.sight_now.duplicate()
 var explored:PackedByteArray=v.sight_then.duplicate()
 return ck(before!="ERR" and before==digest(g,v.bots) and fog==v.sight_now and explored==v.sight_then,"actual read-only checkpoint "+label)
func advance_to(target:int)->bool:
 while g.ticks<target:
  if g.winner>=0:return ck(false,"terminal before predetermined sample")
  var before:int=g.ticks
  var t:int=Time.get_ticks_usec()
  v.advance_one()
  timings.append(Time.get_ticks_usec()-t)
  if not ck(g.ticks==before+1,"one actual simulation tick"):return false
  trace_worker()
 v.refresh(0.)
 return true
func choose_worker(exclude:int=-1)->int:
 var choices:Array=g.players[0].worker_ids.duplicate();choices.sort()
 for id:int in choices:
  var a:Dictionary=g.people[id]
  if id==exclude or a.hp<=0. or a.cargo>0 or a.mode=="build" or not v.units.has(id):continue
  var p:Vector2=v.camera.unproject_position(v.units[id].global_position+Vector3.UP*.52)
  if open_screen(p):return id
 return -1
func worker_select(id:int)->bool:
 if not ck(id>=0,"actual available visible own worker"):return false
 if not tap("select_worker_"+str(id),v.camera.unproject_position(v.units[id].global_position+Vector3.UP*.52)):return false
 return ck(v.picked_units()==[id],"actual worker selected")
func gather(id:int)->int:
 for st:Dictionary in g.stock:
  if st.owner!=0 or st.left<=0 or st.source>=0 or not permitted(st.pos):continue
  var p:Vector2=v.camera.unproject_position(v.where(st.pos))
  if not open_screen(p):continue
  # Choose only unoccluded ground away from existing direct actor pick.
  var crowded:=false
  for a:Dictionary in g.people.values():
   if a.hp>0. and v.units.has(a.id) and v.units[a.id].visible and v.camera.unproject_position(v.units[a.id].global_position+Vector3.UP*.52).distance_to(p)<14.:crowded=true
  if crowded:continue
  if not tap("context_gather_"+str(st.id),p):return -1
  if not ck(g.people[id].mode=="gather" and g.people[id].job==st.id,"actual no-command-menu context gather"):return -1
  return st.id
 ck(false,"no genuinely usable visible own finite stock in fixed camera");return -1
func paid_build(exclude:int)->Dictionary:
 # Deliberately labeled controlled ordinary model API, not raw UI coverage.
 # No fabricated funds/sites. Exact existing real placement/price/work path.
 var cost:Array=g._building_spec("barracks").cost
 var centers:Array=g.map.seats[0].yards.duplicate()
 for c:Vector2i in g.map.area(g.players[0].keep,17):
  if c not in centers:centers.append(c)
 for c:Vector2i in centers:
  var mask:Array=g.site_footprint("barracks",c)
  if not mask.all(func(q):return permitted(q) and g._free(q)):continue
  if g.people.values().any(func(a):return a.pos in mask and a.hp>0.):continue
  for id:int in g.players[0].worker_ids:
   if id==exclude:continue
   var bank:Array=g.bank(0).duplicate()
   var idx:int=g.sites.size()
   if not g.build_open(0,id,"barracks",c):continue
   if not ck(g.bank(0)==[bank[0]-cost[0],bank[1]-cost[1],bank[2]-cost[2]],"actual single paid construction fee"):return {}
   return {"tick":g.ticks,"id":idx,"worker":id,"cell":cell(c),"cost":cost,"bank_before":bank,"bank_after":g.bank(0).duplicate(),"input_scope":"controlled ordinary paid model API; not raw UI"}
 ck(false,"no lawful affordable paid building under actual state");return {}
func finish(extra:Dictionary={}):
 ck(pre_files==files(),"no save bytes changed")
 var f:=FileAccess.open(out,FileAccess.WRITE)
 if f==null:quit(4);return
 f.store_string(JSON.stringify({"schema":"vc-crossroads-authority-benchmark/1","seats":n,"lineage":lineage,"arm":arm,"checks":checks,"failures":failures,"marks":marks,"tape":tapes,"raw_menu":raw_menu,"advance_one_usec":timings,"extra":extra,"own_worker_trace":trace}, "  "));f.close()
 quit(0 if failures.is_empty() else 1)
func run():
 if n not in [2,4,6] or lineage not in [2,3] or arm not in ["native","bridge"] or DisplayServer.get_name()=="headless" or not out.is_absolute_path() or FileAccess.file_exists(out) or not OS.get_cmdline_user_args().is_empty():quit(2);return
 root.size=Vector2i(844,390)
 await frames(3);pre_files=files()
 if not ck(pre_files.is_empty(),"actual fresh disposable profile"):finish();return
 h=Launch.instantiate();root.add_child(h);await frames(8);v=h.match_view
 if not await enter():finish();return
 v.set_process(false);g=v.sim
 codec=Timber.new() if lineage==3 else Standard.new()
 if not ck(n==4 and lineage==3 and arm=="native" and asset_out.is_absolute_path() and DirAccess.dir_exists_absolute(asset_out) and not FileAccess.file_exists(asset_out.path_join("barracks-source.json")),"private actual R184 export scope"):finish();return
 var pin_path:=OS.get_environment("VC_LICENSE_CATALOG")
 var catalog:Variant=JSON.parse_string(FileAccess.get_file_as_string(pin_path))
 if not ck(catalog is Dictionary and catalog.has("credit_source_paths"),"existing exact source credit catalog present"):finish();return
 var helper:Script=load(OS.get_environment("VC_STATIC_HELPER"))
 if not ck(helper!=null and helper.can_instantiate(),"actual private local static exporter source parsed"):finish();return
 exporter=helper.new();exact_credits=catalog.credit_source_paths
 var script:Script=load(OS.get_environment("VC_BRIDGE_SCRIPT"))
 if not ck(script!=null and Versions.controller(g,v.bots) and g.players.size()==n and Versions.version(v.bots)==lineage,"exact R164 typed authority"):finish();return
 bridge=script.new(v,true)
 if not ck(g.ticks<=START and bridge.scope(),"actual bridge scope recognized"):finish();return
 if not advance_to(START) or snapshot_audit("opening").is_empty() or not export_current("opening"):finish();return
 var id:=choose_worker()
 if not worker_select(id):finish();return
 var node:=gather(id)
 if node<0 or snapshot_audit("gather_order").is_empty():finish();return
 traced_worker=id;trace_worker()
 var initial_stock:int=g.stock[node].left
 var initial_bank:Array=g.bank(0).duplicate()
 if not advance_to(201) or snapshot_audit("first_economy").is_empty() or not export_current("first_economy"):finish();return
 if not ck(g.stock[node].left<initial_stock and g.bank(0)[g.stock[node].kind]>initial_bank[g.stock[node].kind],"actual finite depletion and own resource bank credit"):finish();return
 var distinct_cells:Dictionary={}
 var loaded:=false;var unloaded_after_load:=false
 for row:Dictionary in trace:
  distinct_cells[str(row.cell)]=true
  if row.cargo>0:loaded=true
  elif loaded and row.cargo==0:unloaded_after_load=true
 if not ck(distinct_cells.size()>1 and loaded and unloaded_after_load,"actual route movement and loaded-to-unloaded cargo witness"):finish();return
 var construction:=paid_build(id)
 if construction.is_empty():finish();return
 v.refresh(0.)
 if snapshot_audit("paid_site").is_empty() or not export_current("paid_site") or not advance_to(FINAL) or snapshot_audit("late").is_empty() or not export_current("late"):finish();return
 if not ck(g.sites[construction.id].done,"actual ordinary paid building completed"):finish();return
 var proof:Dictionary=construction.duplicate(true)
 proof.merge({"kind":"barracks","payment_tick":construction.tick,"completion_observed_tick":g.ticks,"actual_paid_and_done":true,"controlled_model_api_not_raw_ui":true})
 var payfile:=FileAccess.open(asset_out.path_join("paid-proof.json"),FileAccess.WRITE)
 if not ck(payfile!=null,"actual paid proof writable"):finish();return
 payfile.store_string(JSON.stringify(proof));payfile.close()
 var creditsfile:=FileAccess.open(asset_out.path_join("credit-pins.json"),FileAccess.WRITE)
 if not ck(creditsfile!=null,"actual source credit pins writable"):finish();return
 creditsfile.store_string(JSON.stringify(exact_credits));creditsfile.close()
 var before_export:=digest(g,v.bots)
 var fog_before:PackedByteArray=v.sight_now.duplicate();var explored_before:PackedByteArray=v.sight_then.duplicate()
 await RenderingServer.frame_post_draw
 var img:Image=root.get_texture().get_image()
 if not ck(img!=null and img.get_size()==Vector2i(844,390) and img.save_png(asset_out.path_join("actual-native-paid-barracks.png"))==OK,"genuine same-state actual native paid barracks PNG"):finish();return
 var asset:Dictionary=exporter.capture(v,construction.id,asset_out,exact_credits)
 print("R196_ACTUAL_BARRACKS_EXPORT ",JSON.stringify({"status":asset.get("status",""),"reason":asset.get("reason",""),"node":asset.get("node",""),"surface":asset.get("surface",-1),"triangles":asset.get("triangles",0),"geometry_bytes":asset.get("geometry_bytes",0),"unique_texture_bytes":asset.get("unique_texture_bytes",0),"actual_source_id":construction.id,"actual_tick":g.ticks}))
 var asset_receipt:=FileAccess.open(asset_out.path_join("export-status.json"),FileAccess.WRITE)
 if asset_receipt!=null:
  if asset.get("status","")=="PRIVATE_ACTUAL_COMPLETED_BARRACKS_SOURCE":
   asset_receipt.store_string(JSON.stringify({"status":asset.status,"triangles":asset.triangles,"geometry_bytes":asset.geometry_bytes,"unique_texture_bytes":asset.unique_texture_bytes,"manifest_sha256":FileAccess.get_sha256(asset_out.path_join("barracks-source.json"))}))
  else:asset_receipt.store_string(JSON.stringify(asset))
  asset_receipt.close()
 var exact_read_only:bool=before_export!="ERR" and before_export==digest(g,v.bots) and fog_before==v.sight_now and explored_before==v.sight_then
 ck(exact_read_only,"actual export no model/AI/fog mutation")
 ck(asset.get("status","")=="PRIVATE_ACTUAL_COMPLETED_BARRACKS_SOURCE","exact own completed visible barracks source transport")
 # Continue exact prior session fingerprint even if new asset held.
 # Actual strict existing session roundtrip. Due-tick rejection is HOLD;
 # do not silently chase different time or bypass strict decoder.
 var saved:Dictionary=codec._save_session(g,v.bots,1,null)
 if not ck(saved.ok,"strict real session in-memory roundtrip "+str(saved.get("error",""))):finish();return
 var restored:Dictionary=codec.restore_session(saved.text)
 if not ck(restored.ok and digest(restored.model,restored.bot)==digest(g,v.bots),"actual exact model/AI roundtrip"):finish();return
 var other=Standard.new() if lineage==3 else Timber.new()
 if not ck(not other.restore_session(saved.text).ok,"strict other lineage rejected"):finish();return
 finish({"gather_worker":id,"stock_id":node,"paid":construction,"session_sha256":saved.text.sha256_text(),"final_tick":g.ticks,"genuine_actor_count":g.people.size(),"genuine_sites":g.sites.size(),"synthetic_instances":0})
