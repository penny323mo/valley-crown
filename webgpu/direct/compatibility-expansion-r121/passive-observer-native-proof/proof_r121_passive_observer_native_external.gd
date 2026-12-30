extends SceneTree
## Exact short native method smoke; no browser, GPU, or synthetic host attestation.
## Toggle only the new read-only contract flag here; actual JS attach negotiation
## remains an independent future Web qualification.
const Scene=preload("res://frontier_r51_spacing_view.tscn")
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const Bridge=preload("res://frontier_r83_startup_transition_bridge.gd")
const PROFILE="vc-r120-native-only-passive-observer/1"
const WIRE="vc-r83-four-watchdog-pulse-transition/1"
const SOURCE_HASHES=["9b62c662740fac8966929ac19e9f15609d8f199b4870ba8b0e2beed58656b103","2c8bf1ce2e0235a9cf9968e46ff8cc1421bb5bf51487f75dc20b7fa7cbed88a4"]
const CORE_KEYS=["schema","session","active","lineage","tick","seat","paused","input_allowed","winner","view","terrain","actors","sites","stocks","keeps","flags","hud","spacing_authority","stock_art_current","nonwood_stock_art_current"]
var g
var b
var failures:Array[String]=[]
var receipt:Dictionary={"schema":"vc-r121-passive-native-observer-method-proof/1","actual_native_method_only":true,"actual_headless":true,"actual_host_attach_negotiation":false,"fixture_direct_passive_flag_only":true,"actual_browser":false,"actual_gpu":false,"actual_raster":false,"physical_phone":false,"public":false}
func _initialize():call_deferred("run")
func check(ok:bool,label:String)->bool:
 if not ok:failures.append(label);printerr("FAIL ",label)
 return ok
func sha_bytes(bytes:PackedByteArray)->String:
 var h:=HashingContext.new()
 if h.start(HashingContext.HASH_SHA256)!=OK or h.update(bytes)!=OK:return ""
 return h.finish().hex_encode()
func finish():
 if b!=null:b.dispose();b=null
 if is_instance_valid(g) and g.is_inside_tree():root.remove_child(g);g.queue_free()
 receipt["failures"]=failures;receipt["pass"]=failures.is_empty()
 print("R121_NATIVE_PASSIVE_OBSERVER_PROOF "+JSON.stringify(receipt))
 quit(0 if failures.is_empty() else 1)
func native_state()->Dictionary:
 return {"model":str(g.sim.get_instance_id()),"tick":g.sim.ticks,"people":g.sim.people.duplicate(true),"sites":g.sim.sites.duplicate(true),"stocks":g.sim.stock.duplicate(true),"bank":g.sim.bank(g.seat).duplicate(),"blockers":g.sim.blockers.duplicate(true),"current":g.sight_now.duplicate(),"explored":g.sight_then.duplicate(),"camera":g.camera.global_transform,"camera_size":g.camera.size,"focus":g.focus,"selection":g.picked_units().duplicate(),"facility":g.selected_facility,"pending":g.pending,"rally":g.rally_mode,"paused":g.match_paused,"native_process_mode":g.process_mode,"native_processing":g.is_processing(),"native_3d_disabled":g.get_viewport().disable_3d}
func current(cell:Vector2i)->bool:return g.visible_now(cell) and g.sim._visible(g.seat,cell)
func paid_hall_candidate()->Dictionary:
 # Exact existing actual preview route, read-only candidate scan; no injected
 # resource, no direct model writes, no rejected build retry. Site can be
 # outside camera crop but must be fully authorized native current cells.
 var model=g.sim
 var entry:Vector2i=model.players[g.seat].entry
 var candidates:Array=model.map.area(entry,22)
 candidates.sort_custom(func(a,b):return model.map.distance(a-entry)<model.map.distance(b-entry))
 var checks:=0
 for site:Vector2i in candidates:
  if model.map.distance(site-entry)<8:continue
  var cells:Array=model.site_footprint("barracks",site)
  if not cells.all(func(c):return current(c) and model._free(c) and not model.map.artery_cells.has(c)):continue
  if model.people.values().any(func(a):return a.hp>0. and a.pos in cells):continue
  for id:int in model.players[g.seat].worker_ids:
   var worker:Dictionary=model.people[id]
   if worker.hp<=0. or worker.mode=="build" or worker.cargo>0:continue
   checks+=1
   if model.preview_open_barracks(g.seat,id,site):return {"site":site,"worker":id,"checks":checks}
   if checks>=24:return {}
 return {}
func expected_mask()->PackedByteArray:
 # Independent original full-map intersection, exact source bytes. No
 # hypothetical model data or fabricated fog, including out-of-map cells.
 var out:PackedByteArray=g.sight_now.duplicate()
 var model_visible:Dictionary=g.sim._repair_visible_cells(g.seat)
 for i:int in out.size():
  if out[i]>0 and not model_visible.has(g.sim.map.decode(i)):out[i]=0
 return out
func active_native_packet(p:Dictionary)->bool:
 return p.get("active",false) and p.get("session",0)>0 and p.get("schema","")==WIRE and p.get("input_allowed",false) and p.get("presentation_lease",{}).get("state","")=="native" and not p.presentation_lease.get("actual_viewport_disable_3d",true) and p.get("startup_transition",{}).get("state","")=="native" and not p.startup_transition.get("actual_native_process_disabled",true) and p.startup_transition.get("native_3d_enabled",false)
func sites_for(p:Dictionary,id:int)->Array:return p.get("sites",[]).filter(func(row):return row.id==id)
func run():
 var source_sha:String=FileAccess.get_sha256("res://frontier_r53_spacing_artist_bridge.gd")
 receipt["actual_r53_source_sha256"]=source_sha
 if not check(source_sha in SOURCE_HASHES,"exact R121 combined or corrected construction-backfill R53 source"):finish();return
 if not check(FileAccess.get_sha256("res://frontier_r83_startup_transition_bridge.gd")=="c1ed1275212f19e47047e3d220dd7407b20fd3146b263c79775125190130b25d","exact passive-capable R83 bridge source"):finish();return
 g=Scene.instantiate();root.add_child(g);await process_frame
 if not check(g.start_lab(4,true),"actual native four-player opening"):finish();return
 # One actual process frame for native current HUD/actor view. No paused
 # or frozen native scene: all comparative snapshots below are synchronous.
 await process_frame
 if not check(Scope.active_view(g) and g.is_processing() and not g.match_paused and not g.get_viewport().disable_3d,"actual native model and 3D enabled"):finish();return
 b=Bridge.new(g,true)
 if not check(b._native_readback_only()==false and b.host==null and b._start_transition_clock(),"actual full default and independent native process clock; no JS host"):finish();return
 if not check(g.r53_refresh_actual_landscape(),"actual native landscape mounted"):finish();return
 # One real paid in-progress site, so site/footprint and possible construction
 # source witness are compared as actual non-empty packet fields.
 var plan:=paid_hall_candidate()
 if not check(not plan.is_empty() and g.sim.bank(g.seat)[1]>=70,"actual affordable current barracks preview"):finish();return
 var site_id:int=g.sim.sites.size()
 var bank:Array=g.sim.bank(g.seat).duplicate()
 if not check(g.sim.build_open(g.seat,plan.worker,"barracks",plan.site) and g.sim.sites.size()==site_id+1 and g.sim.bank(g.seat)==[bank[0],bank[1]-70,bank[2]],"one real paid barracks, 70 wood debit"):finish();return
 g.refresh(0.)
 receipt["paid_site"]={"id":site_id,"worker":plan.worker,"cell":[plan.site.x,plan.site.y],"charge_wood":70,"actual_complete":g.sim.sites[site_id].done,"actual_tick":g.sim.ticks}
 var before:=native_state()
 var hud_before:Dictionary=g.r70_native_hud_receipt()
 var mask:=expected_mask()
 var at:=Time.get_ticks_usec()
 var full:Dictionary=b.snapshot()
 var full_time:=Time.get_ticks_usec()-at
 b.passive_native_readback=true
 # Actual method dispatch must reject before any gameplay or lease logic.
 # The denied request itself returns a real passive snapshot, not a fake
 # packet. No physical input or GPU claims are made.
 at=Time.get_ticks_usec()
 var rejected:Dictionary=b.dispatch(JSON.stringify({"schema":WIRE,"type":"startup_prepare","request_id":1,"session":full.get("session",0),"model_instance":str(g.sim.get_instance_id()),"explicit_user_opt_in":true}))
 var passive_time:=Time.get_ticks_usec()-at
 var passive:Dictionary=rejected.get("snapshot",{})
 b.passive_native_readback=false
 var restored:Dictionary=b.snapshot()
 var after:=native_state()
 var hud_after:Dictionary=g.r70_native_hud_receipt()
 var same_keys:Dictionary={}
 for key:String in CORE_KEYS:
  same_keys[key]=full.has(key) and passive.has(key) and restored.has(key) and full[key]==passive[key] and full[key]==restored[key]
  check(same_keys[key],"exact full/passive/restored core field "+key)
 check(active_native_packet(full) and active_native_packet(passive) and active_native_packet(restored),"actual same native active/input allowed/3D retained and no freeze")
 check(full.sequence<passive.sequence and passive.sequence<restored.sequence and full.session==passive.session and passive.session==restored.session and full.tick==passive.tick and passive.tick==restored.tick,"actual increasing sequence, same current model and tick")
 check(before==after and hud_before==hud_after and before.native_processing and not before.native_3d_disabled,"actual authoritative model/camera/fog/selection/GUI unchanged, native process remained enabled")
 check(not rejected.get("accepted",true) and rejected.get("reason","")=="native_only_observer_readonly" and b.pending_startup_intent.is_empty(),"native passive rejects transition request before state mutation")
 var fp:Dictionary=full.get("r53_render_authority",{})
 var pp:Dictionary=passive.get("r53_render_authority",{})
 var rp:Dictionary=restored.get("r53_render_authority",{})
 var full_terrain:Dictionary=full.get("terrain_art_current",{})
 var full_settle:Dictionary=full.get("settlement_authority",{})
 var passive_terrain:Dictionary=passive.get("terrain_art_current",{})
 var passive_settle:Dictionary=passive.get("settlement_authority",{})
 check(not fp.has("native_readback_only") and not rp.has("native_readback_only") and fp==rp and full_terrain==restored.get("terrain_art_current",{}) and full_settle==restored.get("settlement_authority",{}),"full optional original current capture retained on default and restored branch")
 check(pp.get("native_readback_only","")==PROFILE and pp.get("actual_native_landscape_refreshed",false) and not pp.get("actual_terrain_eligible",true) and passive_terrain=={"schema":"vc-current-terrain-art/1","eligible":false,"reason":"explicit_native_only_observer_no_optional_renderer_crop"} and passive_settle=={"schema":"vc-r183-settlement-authority/1","eligible":false},"only passive omits optional renderer crop/settlement; actual native landscape still refreshed")
 var actual:PackedByteArray=Marshalls.base64_to_raw(passive.get("terrain",{}).get("current_b64",""))
 check(actual.size()==257*257 and actual==mask and actual==Marshalls.base64_to_raw(full.get("terrain",{}).get("current_b64","")),"exact current fog bytes equal independent old intersection")
 var paid_rows:=sites_for(passive,site_id)
 check(paid_rows.size()==1 and paid_rows[0].owner==g.seat and paid_rows[0].kind=="barracks" and paid_rows[0].footprint.size()==21 and not paid_rows[0].done,"actual current paid in-progress site identity and full native footprint retained")
 receipt.merge({"core_fields_equal":same_keys,"actual_model":before.model,"actual_session":full.get("session",0),"actual_tick":full.get("tick",-1),"actual_sequences":[full.get("sequence",0),passive.get("sequence",0),restored.get("sequence",0)],"actual_unchanged_native_state":before==after,"actual_unchanged_hud":hud_before==hud_after,"actual_current_bytes":actual.size(),"actual_current_sha256":sha_bytes(actual),"actual_explored_sha256":sha_bytes(before.explored),"actual_actor_count":passive.get("actors",[]).size(),"actual_stock_count":passive.get("stocks",[]).size(),"actual_site_count":passive.get("sites",[]).size(),"actual_paid_site_rows":paid_rows,"actual_construction_pose_included":not paid_rows.is_empty() and paid_rows[0].has("construction_art_pose"),"actual_full_terrain_eligible":full_terrain.get("eligible",false),"actual_full_terrain_hold_reason":full_terrain.get("reason",""),"actual_full_settlement_eligible":full_settle.get("eligible",false),"actual_full_terrain_keys":full_terrain.keys(),"actual_full_settlement_keys":full_settle.keys(),"actual_passive_terrain":passive_terrain,"actual_passive_settlement":passive_settle,"actual_passive_landscape_refresh":pp.get("actual_native_landscape_refreshed",false),"actual_full_snapshot_us":full_time,"actual_passive_denied_dispatch_snapshot_us":passive_time,"timing_scope":"single native synchronous method diagnostic, different call wrappers; not browser, GPU, or benchmark","actual_full_packet_json_bytes":JSON.stringify(full).to_utf8_buffer().size(),"actual_passive_packet_json_bytes":JSON.stringify(passive).to_utf8_buffer().size(),"native_readback_timestamp_synthetic":false})
 finish()
