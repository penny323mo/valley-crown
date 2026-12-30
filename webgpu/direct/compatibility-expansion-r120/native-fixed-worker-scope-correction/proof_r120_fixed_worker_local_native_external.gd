extends SceneTree
## External native signal proof only; no physical/browser input or model edit.
const Scene=preload("res://frontier_r51_spacing_view.tscn")
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const SOURCE_PINS={"frontier_team_view.gd":"72f46b3461ddb7e62b1d1c7f2f02922a141df0bc7d991bd8bb2edfecb867e15f","frontier_team_selection.gd":"7caa05c0730a3cf952991dfbbdf9f90b3072ddf47768cb5fdaaa37d4906785c1","frontier_r90_native_compact_aim.gd":"060a75ef672cbaf8433ad7c11d08fd1ba10779a83fb71ec3c64ab42617aa3f45"}
var v
var failures:Array[String]=[]
var e:Dictionary={}
func _initialize():call_deferred("run")
func check(ok:bool,label:String)->bool:
 if not ok:failures.append(label);printerr("FAIL ",label)
 return ok
func state()->Dictionary:
 return {"model":str(v.sim.get_instance_id()),"tick":v.sim.ticks,"people":v.sim.people.duplicate(true),"stock":v.sim.stock.duplicate(true),"sites":v.sim.sites.duplicate(true),"bank":v.sim.bank(v.seat),"stock_mask":v.sim.map.stock_mask.duplicate(true),"native_sight":v.sight_now.duplicate(),"native_seen":v.sight_then.duplicate(),"camera_transform":v.camera.global_transform,"camera_size":v.camera.size,"focus":v.focus,"touch_positions":v.touch.positions.duplicate(),"pending":v.pending,"rally":v.rally_mode}
func finish():
 e.merge({"schema":"vc-r120-native-fixed-worker-local-signal-proof/1","pass":failures.is_empty(),"failures":failures,"actual_native_signal_only":true,"actual_physical_input":false,"actual_browser":false,"actual_raster":false,"physical_phone":false,"public":false})
 print("R120_NATIVE_FIXED_WORKER_PROOF "+JSON.stringify(e))
 if is_instance_valid(v) and v.is_inside_tree():root.remove_child(v);v.queue_free()
 quit(0 if failures.is_empty() else 1)
func run():
 for name:String in SOURCE_PINS:
  if not check(FileAccess.get_sha256("res://"+name)==SOURCE_PINS[name],"unchanged existing world touch/gesture source "+name):finish();return
 v=Scene.instantiate();root.add_child(v);await process_frame
 if not check(v.start_lab(4,true),"actual fresh native four-person match"):finish();return
 v.set_process(false);v.refresh_sight()
 if not check(Scope.active_view(v) and v.r70_battle_hud!=null and v.r70_battle_hud.active(v),"actual mounted native HUD"):finish();return
 var h=v.r70_battle_hud
 # Let existing real container sizing and existing native presentation
 # refresh settle; do not advance or grant any actor, bank or map state.
 for i:int in range(5):
  await create_timer(.22).timeout
  v.refresh(0.);h.reflow(v)
  await process_frame
  if not h.worker_button.disabled and h.worker_button.is_visible_in_tree():break
 var r:Dictionary=h.worker_selection_receipt()
 var geo:Dictionary=v.r70_native_hud_receipt()
 e["opening_receipt"]=r;e["native_geometry"]=geo
 if not check(r.actual_name=="R119SelectVisibleWorker" and r.actual_visible and r.actual_enabled and r.actual_pressed_connections==1 and not r.actual_current_eligible_ids.is_empty() and not r.bridge_action_added,"actual fixed button visible/enabled and one native pressed signal"):finish();return
 var b:Button=h.worker_button
 var br:Rect2=b.get_global_rect()
 var safe:Rect2=h.root.get_meta("r70_hud_safe_rect",Rect2())
 var scale:float=h.cached_css_scale
 var css_measured:bool=h.cached_css_measured
 var min_logical:float=maxf(54.,ceilf(44./scale))
 if not check(not geo.actual_geometry_hold and safe.encloses(br) and br.size.x>=min_logical and br.size.y>=min_logical and b.mouse_filter==Control.MOUSE_FILTER_STOP,"actual button safe and measured/reference logical target"):
  finish();return
 if css_measured and not check(br.size.x*scale>=44. and br.size.y*scale>=44.,"actual CSS-measured target"):finish();return
 e["actual_native_local_bridge_absent"]=v.spacing_render_bridge==null;e["actual_css_measured"]=css_measured;e["target_reference_logical"]=min_logical;e["actual_native_rect"]=[br.position.x,br.position.y,br.size.x,br.size.y]
 var p:Vector2=br.get_center()
 var blocked:bool=h._worker_world_exclusions().any(func(x):return Rect2(x[0],x[1],x[2],x[3]).has_point(p))
 if not check(v.spacing_render_bridge==null and r.actual_scope_diagnostic.native_local and r.actual_scope_diagnostic.actual_native_local_no_external_bridge_required and r.actual_scope_diagnostic.eligible_scope and not r.actual_per_worker_eligibility.is_empty(),"real local native scope without fabricated bridge and current per-worker eligibility"):finish();return
 if not check(blocked,"actual button native GUI exclusion"):finish();return
 var original:=state()
 # Current eligible tier, not a hardcoded worker. Actual signal emission
 # verifies the connected callback, not actual physical input delivery.
 var initial_rows:Array=h._current_workers()
 var first_tier:int=initial_rows[0].tier
 var same_tier:Array=initial_rows.filter(func(row):return row.tier==first_tier)
 if not check(same_tier.size()>=2,"actual at least two current eligible same-priority workers for explicit cycling"):finish();return
 b.pressed.emit()
 var first:Dictionary=h.worker_selection_receipt().actual_last_native_selection
 e["actual_first_signal_receipt"]=first
 if not check(first.actual_pressed and first.actor==same_tier[0].id and first.actual_own_visible_at_press and first.actual_cargo==0 and first.actual_bank_unchanged and first.actual_actor_unchanged and first.actual_selected_after==[first.actor] and state()==original,"first native signal selected current visible worker only; exact model/camera unchanged"):finish();return
 b.pressed.emit()
 var second:Dictionary=h.worker_selection_receipt().actual_last_native_selection
 e["actual_cycle_signal_receipt"]=second
 if not check(second.actual_pressed and second.actor==same_tier[1].id and second.actual_own_visible_at_press and second.actual_cargo==0 and second.actual_bank_unchanged and second.actual_actor_unchanged and second.actual_selected_after==[second.actor] and state()==original,"second explicit native signal cycles next eligible worker; no game-state mutation"):finish();return
 # Existing gesture discriminator observation only, no source edits or
 # claim of phone physical gesture performance.
 e["exact_world_gesture_sources_unchanged"]=true
 e["actual_model_unchanged"]=state()==original
 finish()
