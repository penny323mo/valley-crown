extends SceneTree
## FUTURE single isolated actual R47 native scene/bridge proof. No fake
## browser/renderer, no export, no engine action in the preparation turn.
const Scene=preload("res://frontier_r47_parallel_housing_view.tscn")
const Scope=preload("res://frontier_r47_parallel_housing_scope.gd")
const Bridge=preload("res://frontier_r47_parallel_housing_bridge.gd")
const PriorBridge=preload("res://frontier_r46_parallel_render_bridge.gd")
const PriorScope=preload("res://frontier_r46_parallel_fronts_scope.gd")
const OldCodec=preload("res://frontier_v36_civic_crossroads_food_access_match_checkpoint.gd")
const TARGET:=Vector2i(25,-111) # actual R45 native prior, not injected geometry
const WORKER:=1
var failures:Array[String]=[]
var checks:=0
var request_id:=0
var last_raw:=""
var receipt:Dictionary={"schema":"r47-parallel-housing-native-route-proof/1","scope":"one isolated actual R47 native title, actual bridge dispatch/selection/arm/read-only candidate and independent raw paid world tap; no browser or export","pass":false}
func _initialize():call_deferred("run")
func check(ok:bool,label:String)->bool:
	checks+=1
	if not ok:failures.append(label);printerr("FAIL ",label)
	return ok
func finish():
	receipt.merge({"checks":checks,"failures":failures,"pass":failures.is_empty()})
	print("R47_PARALLEL_HOUSING_ROUTE_PROOF ",JSON.stringify(receipt))
	quit(0 if failures.is_empty() else 1)
func command(b,s:Dictionary,t:String,attrs:Dictionary)->Dictionary:
	request_id+=1
	var q:Dictionary={"schema":"vc-crossroads-render/1","session":s.session,"request_id":request_id,"type":t}
	q.merge(attrs)
	last_raw=JSON.stringify(q)
	return b.dispatch(last_raw)
func token(s:Dictionary,action:String,method:String)->String:
	var rows:Array=s.hud.commands.filter(func(row):return row.action==action and row.method==method)
	return String(rows[0].token) if rows.size()==1 else ""
func pair(p:Vector2)->Array:return [p.x,p.y]
func digest(g)->String:
	var m=g.sim
	var h:=HashingContext.new();h.start(HashingContext.HASH_SHA256)
	h.update(var_to_bytes([m.players,m.people,m.stock,m.sites,m.outposts,m.blockers,m.deployment_dirty,m.ticks,m.winner,m._bfs_seen,m._bfs_target,m._bfs_parent,m._bfs_epoch,m.map.solid,m.map.static_solid,m.map.stock_cover,m.map.reclaimed,m.map.mirror_layout_id,m.open_identity,m.satellite_fields,m.home_survey,m.home_sight_indices,g.pending,g.picked_units(),g.selected_facility,g.rally_mode,g.construction_retreat_actor,g.sight_now,g.sight_then,g.focus,g.camera.global_transform,g.camera.size]))
	return h.finish().hex_encode()
# Native camera command from actual projection to logical center; no manual
# position or selection injection. Each move is a distinct intended action.
func pan_center(b,g,s:Dictionary,world:Vector3)->Dictionary:
	var center:Vector2=g.get_viewport().get_visible_rect().get_center()
	var projected:Vector2=g.camera.unproject_position(world)
	var delta:=projected-center
	return command(b,s,"camera",{"pan":pair(delta),"zoom":1.0})
func run():
	var g=Scene.instantiate();root.add_child(g);await process_frame
	var b=Bridge.new(g,true);var prior=PriorBridge.new(g,true)
	if not check(not b.snapshot().active and not prior.snapshot().active,"no prestart live P47 or old R46 data"):finish();return
	if not check(g.title_new.is_visible_in_tree() and not g.title_new.disabled,"new actual native title control"):finish();return
	g.title_new.pressed.emit()
	for i:int in 6:
		await process_frame
		if Scope.active_view(g):break
	g.set_process(false)
	if not check(Scope.active_view(g),"actual title callback mounted exact private V45 controller"):receipt["mount"]=g.last_start;finish();return
	if not check(not PriorScope.active_view(g) and not prior.snapshot().active and not OldCodec.new()._typed_scope(g.sim) and not g.capture_realm_session().ok and not is_instance_valid(g.pause_ui.save_button),"old R46 bridge and legacy codec/save remain excluded"):finish();return
	var s:Dictionary=b.snapshot(true)
	if not check(s.active and s.lineage==47 and s.six_authority.profile==Scope.PROFILE and s.six_authority.geometry==Scope.Geometry.CANDIDATE_ID and s.six_authority.model==Scope.Model.PARALLEL_MODEL_ID and s.six_authority.save_mode=="fresh_only_codec_unqualified" and not s.six_authority.has("housing_preview_profile"),"new native bridge identity; preview default off"):finish();return
	if not check(s.settlement_authority.eligible and s.settlement_authority.rows.size()==3 and s.stock_art_current.rows.size()==18 and s.nonwood_stock_art_current.rows.size()==12 and s.actors.size()==27 and s.keeps.size()==3 and s.stocks.size()==30,"prior actual current art/actor counts preserved"):finish();return
	if not check(g.sim.players[0].worker_ids[0]==WORKER and g.units.has(WORKER) and is_instance_valid(g.units[WORKER]) and g.visible_now(g.sim.people[WORKER].pos),"known actual native worker visible"):finish();return
	# Worker projection could lie behind real HUD in initial camera; one
	# explicit centering camera action before a single native selection.
	var worker_world:Vector3=g.units[WORKER].position+Vector3.UP*.52
	var center_reply:=pan_center(b,g,s,worker_world);s=center_reply.snapshot
	var worker_screen:Vector2=g.camera.unproject_position(worker_world)
	if not check(center_reply.accepted and b._world_point(g,worker_screen),"actual native worker camera aim outside controls"):finish();return
	var selected:=command(b,s,"world_tap_px",{"at":pair(worker_screen)});s=selected.snapshot
	if not check(selected.accepted and s.hud.selected==[WORKER] and g.picked_units()==[WORKER],"actual native raw worker selection"):finish();return
	# Separate camera pan before arming to the actual previously qualified
	# outside-pad current area. No alternate candidate or post-reject retry.
	var target_reply:=pan_center(b,g,s,g.where(TARGET));s=target_reply.snapshot
	var point:Vector2=g.camera.unproject_position(g.where(TARGET))
	var mask:Array[Vector2i]=g.sim.site_footprint("housing",TARGET)
	if not check(target_reply.accepted and b._world_point(g,point) and g.cell_at(g.ground_on_screen(point))==TARGET and g.sim.map.distance(TARGET-g.sim.players[0].entry)==20 and TARGET not in g.sim.map.seats[0].yards and mask.size()==13 and mask.all(func(c):return g.visible_now(c) and g.sim._visible(0,c)),"actual current target projection, distant outside pad, exact 13 visible native cells"):finish();return
	var house:=token(s,"grand_house","grand_slot")
	if house.is_empty():
		var deck:=token(s,"deck_open","presentation_control")
		if not check(not deck.is_empty(),"real visible deck-open command"):finish();return
		var opened:=command(b,s,"command",{"token":deck});s=opened.snapshot
		if not check(opened.accepted,"native deck opened"):finish();return
		house=token(s,"grand_house","grand_slot")
	if not check(not house.is_empty(),"actual visible native house token"):finish();return
	var armed:=command(b,s,"command",{"token":house});s=armed.snapshot
	if not check(armed.accepted and g.pending=="housing" and s.hud.pending=="housing" and g.placement_ui_active() and g.picked_units()==[WORKER],"real native house armed, no payment"):finish();return
	# New profile denied by default even during exact eligible interaction.
	var attrs:Dictionary={"kind":"housing","at":pair(point),"view_sequence":s.sequence,"worker":WORKER,"expected_cell":[TARGET.x,TARGET.y],"model":Scope.Model.PARALLEL_MODEL_ID,"geometry":Scope.Geometry.CANDIDATE_ID}
	var off_digest:=digest(g)
	var off:=command(b,s,"placement_preview_current_v1",attrs);s=off.snapshot
	if not check(not off.accepted and off.reason=="unknown_action" and not off.has("placement_preview_current_v1") and off_digest==digest(g),"default-off native advisory rejection; unchanged state"):finish();return
	b.qa_parallel_housing_preview=true # explicit isolated native QA only; JS cannot set this
	s=b.snapshot(true)
	if not check(s.six_authority.get("housing_preview_profile","")==Bridge.HousingPreview.PROFILE,"explicit QA-only preview profile advertised"):finish();return
	# Exactly ONE actual advisory calculation. The previous gate rejection
	# had no capture/footprint; replay below must fail before calculation.
	attrs.view_sequence=s.sequence
	var before_digest:=digest(g);var bank_before:Array=g.sim.bank(0);var mask_wire:Array=mask.map(func(c):return [c.x,c.y]);var native_sequence:int=s.sequence
	var start:=Time.get_ticks_msec();var preview:=command(b,s,"placement_preview_current_v1",attrs);receipt["preview_elapsed_ms"]=Time.get_ticks_msec()-start
	var preview_id:=request_id;var preview_raw:=last_raw;var row:Dictionary=preview.get("placement_preview_current_v1",{});var preview_snapshot:Dictionary=preview.get("snapshot",{})
	receipt.merge({"preview":row,"preview_request_id":preview_id,"preview_snapshot_sequence":preview_snapshot.get("sequence",-1),"native_footprint":mask_wire,"model_read_only":before_digest==digest(g),"bank_before":bank_before,"target":[TARGET.x,TARGET.y],"worker":WORKER})
	if not check(preview.accepted and preview.reason=="read_only_parallel_current_housing_preview" and preview.request_id==preview_id and preview.session==s.session and row.get("schema","")==Bridge.HousingPreview.SCHEMA and row.get("profile","")==Bridge.HousingPreview.PROFILE and row.get("model","")==Scope.Model.PARALLEL_MODEL_ID and row.get("geometry","")==Scope.Geometry.CANDIDATE_ID,"actual exact advisory bridge ACK"):finish();return
	if not check(row.get("state","")=="allowed" and row.get("cell",[])==[TARGET.x,TARGET.y] and row.get("worker",-1)==WORKER and row.get("footprint",[])==mask_wire and row.get("sample_sequence",-1)==native_sequence and preview_snapshot.get("sequence",-1)==native_sequence+1 and row.get("tick",-1)==preview_snapshot.get("tick",-2) and row.get("advisory",false) and not row.get("payment",true) and not row.get("model_mutated",true),"native advisory exact 13 current footprint and sample identity"):finish();return
	if not check(receipt.model_read_only and bank_before==[115,110,24] and g.sim.sites.is_empty() and g.pending=="housing","actual no model/BFS/payment or selection mutation"):finish();return
	var replay:=b.dispatch(preview_raw);s=replay.snapshot
	if not check(not replay.accepted and replay.reason=="stale_request" and replay.request_id==preview_id and not replay.has("placement_preview_current_v1") and before_digest==digest(g),"same request replay denied before advisory calculation"):finish();return
	# Separate actual existing native world tap, no direct build_open, no
	# payment implied by preview. One attempt, no retry if rejected.
	var paid:=command(b,s,"world_tap_px",{"at":pair(point)});s=paid.snapshot
	var after:Array=g.sim.bank(0);var reserved:bool=mask.all(func(c):return g.sim.blockers.has(c))
	receipt.merge({"paid_request_id":request_id,"paid_ack":paid.accepted,"paid_reason":paid.reason,"paid_snapshot_sequence":s.sequence,"bank_after":after,"all_13_reserved":reserved,"sites":g.sim.sites.size()})
	if not check(paid.accepted and paid.reason=="routed_native_input" and paid.request_id==request_id and request_id>preview_id and after==[115,65,24] and reserved and g.sim.sites.size()==1 and g.pending.is_empty(),"independent actual raw native paid 45 wood and 13 blockers"):finish();return
	var site:Dictionary=g.sim.sites[0]
	if not check(site.owner==0 and site.kind=="housing" and site.pos==TARGET and site.builder==WORKER and not site.done,"new exact owned native housing reservation"):finish();return
	var rows:Array=s.sites.filter(func(r):return r.id==0 and r.owner==0 and r.kind=="housing" and r.cell==[TARGET.x,TARGET.y] and r.footprint==mask_wire and not r.done)
	check(rows.size()==1,"native ACK packet exposes exact new current incomplete site");receipt["paid_site"]=rows[0] if rows.size()==1 else {}
	b.dispose();prior.dispose();root.remove_child(g);g.queue_free();await process_frame
	finish()
