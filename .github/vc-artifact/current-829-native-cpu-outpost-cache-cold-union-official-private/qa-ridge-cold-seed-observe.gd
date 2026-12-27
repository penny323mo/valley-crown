extends SceneTree
## Run against isolated actual R164 product checkout plus R180 files, no game args.
const Launch=preload("res://frontier_realm_launch.tscn")
const OldRoute=preload("res://frontier_v14_civic_product_route_gate.gd")
const NewRoute=preload("res://frontier_v15_civic_crossroads_product_route_gate.gd")
const Versions=preload("res://frontier_v19_civic_crossroads_product_versions.gd")
const Bridge=preload("res://frontier_v21_crossroads_webgpu_bridge.gd")
var failures:Array=[]
var result:Dictionary={}
var mount_observations:Array=[]
var mode:String=""
var observed_pre:=false
var observed_post:=false
var actual_ready_before_mount:Variant=null
var actual_ready_at_mount:Variant=null
var checks:=0
var h
var v
var lineage:int=0
var actual_stock_rows:int=0
var paid_facts:Dictionary={}
var market_facts:Dictionary={}
var advanced_facts:Dictionary={}
var native_role_geometry:Array=[]
var actual_market_camera_pair:Dictionary={}
var camera_orders:Array=[]
var request_id:int=0
var opening_latch:Dictionary={}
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
func raw(name_:String,settle:bool=true)->bool:
 var b:=v.find_child(name_,true,false) as Button
 if not ck(is_instance_valid(b) and b.is_visible_in_tree() and not b.disabled,"actual raw enabled "+name_):return false
 var r:Rect2=root.get_stretch_transform()*b.get_global_rect()
 for down:bool in [true,false]:
  var e:=InputEventScreenTouch.new();e.index=0;e.position=r.get_center();e.pressed=down
  Input.parse_input_event(e);Input.flush_buffered_events();await process_frame
 if settle:await frames()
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
 result["checks"]=checks;result["failures"]=failures;result["native_only"]=true;result["webgpu_rendered"]=false;result["mode"]=mode;result["mount_observations"]=mount_observations
 var f:=FileAccess.open(OS.get_environment("VC_RIDGE_COLD_RECEIPT"),FileAccess.WRITE)
 if f!=null:f.store_string(JSON.stringify(result));f.close()
 print("VC_RIDGE_COLD_NATIVE_RESULT ",JSON.stringify(result))
 quit(0 if failures.is_empty() else 1)
func state(tag:String)->Dictionary:
 var g=v.sim
 var r=v.crossroads_ridge
 var mounted:bool=is_instance_valid(r.node)
 return {"tag":tag,"actual_tick":int(g.ticks),"actual_title_active":v.title_active,"actual_transition_pending":v.transition_pending,"actual_pocket_restoring":v._pocket_restoring,"actual_lab_scope":v._lab_scope(),"actual_paused":v.match_paused,"actual_camera_valid":is_instance_valid(v.camera),"actual_ridge_node_valid":mounted,"actual_ridge_layout_same":r.layout==g.map,"actual_ridge_mask_same":r.mask==g.map.crossroads_ridges,"actual_ridge_reason":r.reason,"actual_ridge_mask_count":r.mask.size(),"actual_model_ridge_count":g.map.crossroads_ridges.size()}
func observed_node(n:Node):
 # Passive native scene-tree ordering observation: no packet, no model mutation.
 if not is_instance_valid(v) or v.sim==null or v.title_active or int(v.sim.ticks)!=1052:return
 var r=v.crossroads_ridge
 if is_instance_valid(r.node):
  if observed_post:return
  observed_post=true
  actual_ready_at_mount=v._ridge_cold_publish_ready(v.sim.get_instance_id())
 else:
  if observed_pre:return
  observed_pre=true
  actual_ready_before_mount=v._ridge_cold_publish_ready(v.sim.get_instance_id())
 mount_observations.append(state("node-added:"+str(n.name)))
func run():
 mode=OS.get_environment("VC_RIDGE_COLD_MODE")
 if mode not in ["cold","new"] or not OS.get_cmdline_user_args().is_empty():quit(2);return
 root.size=Vector2i(844,390);await frames(3)
 var initial:=files()
 var profile:String=ProjectSettings.globalize_path("user://").simplify_path()
 var home:String=OS.get_environment("XDG_DATA_HOME").simplify_path()
 if not ck(not home.is_empty() and profile.begins_with(home+"/") and initial.is_empty(),"fresh isolated QA native profile only"):finish();return
 var slot=Versions.slot(3,4)
 var raw_seed:String=""
 var native_stored_sha:String=""
 if mode=="cold":
  var seed_path:String=OS.get_environment("VC_RIDGE_COLD_SEED")
  raw_seed=FileAccess.get_file_as_string(seed_path)
  if not ck(raw_seed.to_utf8_buffer().size()==40936 and raw_seed.sha256_text()=="b648216dfc6d5844850dc2582af94eb4b529b644d354577d7dc856f6af97eaf6","exact genuine prior warm market browser transport bytes"):finish();return
  # Exactly mirror browser storage seed timing: store bytes first, no
  # count/typed decoder before ordinary Crossroads route has been admitted.
  var dest:String=slot.slot_path()
  if not ck(dest.begins_with("user://") and ProjectSettings.globalize_path(dest).simplify_path().begins_with(home+"/"),"exact isolated native QA slot path"):finish();return
  var f:=FileAccess.open(dest,FileAccess.WRITE)
  if not ck(f!=null,"actual isolated QA seed destination"):finish();return
  f.store_string(raw_seed);f.close()
  native_stored_sha=FileAccess.get_sha256(dest)
  if not ck(native_stored_sha==raw_seed.sha256_text(),"exact original browser compressed storage seed retained in native QA slot"):finish();return
  result["actual_seed_sha256"]=raw_seed.sha256_text()
  result["actual_native_storage_sha256"]=native_stored_sha
  result["actual_same_browser_transport_file_claim"]=true

 h=Launch.instantiate();root.add_child(h);await frames(8);v=h.match_view
 if not await enter():finish();return
 if mode=="cold":
  slot=Versions.slot(3,4)
  var rd:Dictionary=slot.read_slot()
  var text:String=str(rd.get("text",""))
  result["actual_admitted_native_transport_read"]={"ok":rd.get("ok",false),"error":rd.get("error",""),"text_bytes":text.to_utf8_buffer().size(),"text_sha":text.sha256_text() if not text.is_empty() else ""}
  if not ck(rd.get("ok",false) and text.to_utf8_buffer().size()==1336785 and text.sha256_text()=="647101321abfe67db78ee6d4165f98b955022b4560493c470c8d47665273f241","actual admitted ordinary route native strict decoder exact canonical state"):finish();return
  var decoded:Dictionary=Versions.view(3).decode(text)
  if not ck(decoded.get("ok",false) and slot._valid_payload(decoded) and int(decoded.model.ticks)==1052,"actual admitted native typed payload exact restored model"):finish();return
  result["actual_canonical_payload_sha256"]=text.sha256_text()
  node_added.connect(observed_node)
  if not await raw("ContinuePockets4",false):finish();return
  if not ck(await wait_for(func():return ready() and v.match_paused and int(v.sim.ticks)==1052),"actual ordinary raw Continue restored paused tick1052"):finish();return
  node_added.disconnect(observed_node)
 else:
  if not await raw("NewPockets4") or not await raw("CrossroadsNewTimber",false):finish();return
  if not ck(await wait_for(ready),"actual ordinary raw New4 Timber"):finish();return
 v.set_process(false)
 var g=v.sim
 if not ck(Versions.version(v.bots)==3 and Versions.controller(g,v.bots) and g.players.size()==4,"exact native Timber model controller and seat count"):finish();return
 var before:String=Marshalls.raw_to_base64(var_to_bytes(g.export_checkpoint())).sha256_text() if g.has_method("export_checkpoint") else ""
 result["actual_post_mount_state"]=state("ordinary-ready-before-extra-refresh")
 result["actual_pure_publish_ready_after_mount"]=v._ridge_cold_publish_ready(g.get_instance_id())
 result["actual_private_native_latch_id"]=v._ridge_cold_publish_model_id
 if mode=="cold":
  result["actual_pure_ready_before_mount"]=actual_ready_before_mount
  result["actual_pure_ready_at_mount"]=actual_ready_at_mount
  ck(actual_ready_before_mount==false and actual_ready_at_mount==false and result.actual_pure_publish_ready_after_mount==true,"actual pure gate rejects pre/mid restore and accepts paused exact postmount")
 else:
  ck(result.actual_pure_publish_ready_after_mount==false,"actual fresh New no restored paused gate")
 ck(v._ridge_cold_publish_model_id==0,"native no host opt-in publication latch unchanged")
 ck(not v._ridge_cold_publish_ready(g.get_instance_id()+1),"actual stale model id denied")

 var bridge=Bridge.new(v,true)
 for k:String in ["qa_r190_count_art","qa_r216_nonwood_art","qa_r198_grand_slots","qa_r273_command_prices","qa_r229_barracks_preview","qa_construction_source_art_v2","qa_construction_progress_art_v3","qa_r280_ash_settlement_art","qa_r281_outpost_stock_presentation","qa_current_ridge_art"]:
  bridge.set(k,true)
 # Exact real snapshot AFTER ordinary ready and BEFORE extra refresh.
 var first:Dictionary=bridge.snapshot(true)
 var ridge:Dictionary=first.get("native_ridge_art_current",{})
 result["actual_first_wire"]=ridge
 var packet_path:String=OS.get_environment("VC_RIDGE_COLD_PACKET")
 var out:=FileAccess.open(packet_path,FileAccess.WRITE)
 if not ck(out!=null,"actual first native packet output"):bridge.dispose();finish();return
 out.store_string(JSON.stringify(first));out.close()
 result["actual_first_packet_sha256"]=FileAccess.get_sha256(packet_path)
 ck(first.active and first.lineage==3 and first.terrain.width==257 and first.terrain.hex==false and first.tick==g.ticks,"actual exact native first snapshot scope")
 if mode=="cold":
  ck(first.tick==1052 and first.paused and first.hud.bank==[347,38,145],"actual exact restored bank/tick and paused lifecycle")
  ck(first.sites.any(func(x):return x.id==3 and x.kind=="barracks" and x.done and x.cell==[56,-13]) and first.sites.any(func(x):return x.id==6 and x.kind=="market" and x.done and x.cell==[52,-17]),"actual genuine paid buildings retained")
  ck(FileAccess.get_sha256(slot.slot_path())==native_stored_sha,"actual converted native storage bytes unchanged after native Continue")
 ck(ridge.get("schema","")=="vc-current-native-civic-ridge/1","actual ridge wire present, eligible and reason retained verbatim")
 result["actual_first_ridge_eligible"]=ridge.get("eligible",false)
 result["actual_first_ridge_reason"]=ridge.get("reason","")
 v.refresh(0.0)
 var second:Dictionary=bridge.snapshot(true)
 result["actual_second_wire"]=second.get("native_ridge_art_current",{})
 result["actual_second_ridge_eligible"]=result.actual_second_wire.get("eligible",false)
 result["actual_second_ridge_reason"]=result.actual_second_wire.get("reason","")
 result["actual_after_refresh_state"]=state("ordinary-ready-after-extra-refresh")
 ck(second.tick==first.tick and second.hud.bank==first.hud.bank and second.sites==first.sites,"native diagnostic refresh no tick or economy/building changes")
 if mode=="cold":ck(FileAccess.get_sha256(slot.slot_path())==native_stored_sha,"actual isolated native imported storage still exact")
 else:ck(files()==initial,"actual new native control storage untouched")
 if not before.is_empty():ck(Marshalls.raw_to_base64(var_to_bytes(g.export_checkpoint())).sha256_text()==before,"actual authoritative checkpoint unchanged by observational bridge")
 bridge.dispose();finish()
