extends SceneTree
## Private model/AI/fog + descriptor qualification ONLY. No real view,
## route mount/restore, slot, UI, save activation or user file. The
## descriptor is an explicitly labelled test fixture derived from actual
## native state/observation; it does NOT call Stage.encode_session(view).
const Scope=preload("res://frontier_r46_parallel_fronts_scope.gd")
const Phase2=preload("res://frontier_r218_actor_site_snapshot.gd")
const Phase3=preload("res://frontier_r218_ai_fog_view_snapshot.gd")
const Stage=preload("res://frontier_r218_full_session_stage.gd")
const Dirty=preload("res://frontier_dirty_sight.gd")
const OPENING:=120
const CONTINUE:=39
const FOG_SIZE:=113569
var record:Dictionary={"schema":"vc-r343-native-detached-cold-witness/1","actual_rendered_view":false,"actual_live_view_capture":false,"actual_durable_slot":false,"actual_view_mounted":false,"actual_phone":false,"actual_browser":false,"actual_fixture_descriptor":true,"actual_fixture_grants":false,"actual_fixture_positions":false,"actual_fixture_damage":false,"actual_fog_engine":"frontier_dirty_sight.gd"}
func _initialize():call_deferred("run")
func finish(ok:bool,why:String):
	record["pass"]=ok;record["reason"]=why
	print("R343_NATIVE_COLD "+JSON.stringify(record));quit(0 if ok else 1)
func arg(prefix:String)->String:
	var out:PackedStringArray=[]
	for a:String in OS.get_cmdline_user_args():
		if a.begins_with(prefix):out.append(a.substr(prefix.length()))
	return out[0] if out.size()==1 else ""
func path_ok(path:String)->bool:
	return path.is_absolute_path() and path==OS.get_environment("VC_R343_PRIVATE_CAPTURE") and path.ends_with("/private/r343-session.capture") and not path.contains("/../") and not path.contains("/./")
func current(dirty,g)->bool:
	# Actual inherited V15 refresh_sight source list, minus only the renderer
	# texture/map upload. Native model methods decide towers and outer flags.
	var sources:Array=[]
	for ally:Dictionary in g.players:
		if ally.hp>0. and g.allied(0,ally.seat):
			sources.append([ally.entry,10]);sources.append([ally.entry,-1,ally.seat])
	for actor:Dictionary in g.people.values():
		if actor.hp>0. and g.players[actor.seat].hp>0. and g.allied(0,actor.seat):
			sources.append([actor.pos,8])
	for center:Vector2i in g.tower_sight_sources(0):sources.append([center,Scope.Model.WATCHTOWER_SIGHT])
	for center:Vector2i in g.pocket_flag_sight_sources(0):sources.append([center,Scope.Model.FLAG_LOCAL_SIGHT])
	dirty.apply(sources,g.map,g.home_sight_indices)
	# Codec's independent implementation must agree every tick, including
	# outer flag sources if naturally observed; never inject ownership.
	var d:Dictionary={"players":g.players,"people":g.people,"sites":g.sites,"outposts":g.outposts}
	return dirty.now==Phase3.new()._native_current(d,g)
func seen(dirty,g,c:Vector2i)->bool:
	return g.map.distance(c)<g.map.radius and dirty.now[g.map.index(c)]>0
func make_descriptor(g)->Dictionary:
	# Deterministic admissible test descriptor, no camera or selection node.
	var approach:Vector2=g.map.world_position(g.players[0].entry-g.players[0].keep,.85)
	var forward:=Vector3(approach.x,0.,approach.y).normalized()
	var group:Array[int]=[]
	return {"focus":g.map.world_position(g.players[0].entry,.85),"zoom":31.,"camera_offset":forward.rotated(Vector3.UP,PI/4.)*37.+Vector3.UP*37.,"remainder":0.,"flags":{},"stocks":{},"sites":{},"keeps":{},"towers":[],"selected":-1,"selected_group":group,"selected_facility":-1,"selected_resource":-1,"deck_category":"build","grid_want_open":true,"high_quality":true}
func update_descriptor(v:Dictionary,dirty,g):
	# Independent headless observation tracker, matching sourced ordinary
	# memory gates. This fixture is not a renderer or a live view capture.
	for p:Dictionary in g.players:
		if g.allied(0,p.seat) or seen(dirty,g,p.keep):v.keeps[p.seat]=p.hp>0.
	for i:int in 60:
		var stock:Dictionary=g.stock[i]
		if stock.owner==0 or seen(dirty,g,stock.pos):v.stocks[i]=stock.left
	for i:int in g.outposts.size():
		var f:Dictionary=g.outposts[i]
		if seen(dirty,g,f.pos):v.flags[i]=f.owner
	for i:int in g.sites.size():
		var s:Dictionary=g.sites[i];var allied:bool=g.allied(0,s.owner)
		var center_role:bool=s.kind in ["watchtower","woodlot","storehouse"]
		if center_role and not allied:
			var full:bool=g.site_footprint(s.kind,s.pos).all(func(c):return seen(dirty,g,c) and g._visible(0,c))
			if full:
				if s.hp<=0.:v.towers.erase(i)
				elif not i in v.towers:v.towers.append(i)
			else:
				if (v.sites.has(i) or (seen(dirty,g,s.pos) and g._visible(0,s.pos) and s.hp>0.)) and not i in v.towers:v.towers.append(i)
				continue
		if s.kind=="woodlot" and (not seen(dirty,g,s.pos) or not g._visible(0,s.pos)):continue
		if (s.kind in ["housing","farm","woodlot","siege_workshop","market","watchtower","storehouse"] or g._combat_hall(s.kind)) and s.hp<=0. and (seen(dirty,g,s.pos) or ((s.kind in ["watchtower","storehouse"] or g._combat_hall(s.kind)) and allied)):
			v.sites.erase(i);continue
		if allied or seen(dirty,g,s.pos):v.sites[i]=s.done
	v.towers.sort()
func digest(g,bot,dirty,v:Dictionary)->Dictionary:
	var m:Dictionary=Phase2.new().encode_component(g)
	var ai:Dictionary=Phase3.new()._ai_capture(bot)
	var cache:Dictionary=Stage.new()._cache_capture(g)
	if not m.ok or not ai.ok or not cache.ok:return {"ok":false,"reason":"native component encode"}
	var pair:Dictionary=Phase3.new()._pack_text({"ai":ai.data,"view":v})
	if not pair.ok:return {"ok":false,"reason":"ai/fixture descriptor typed encode"}
	return {"ok":true,"tick":g.ticks,"model_sha":m.text.sha256_text(),"ai_descriptor_sha":pair.text.sha256_text(),"cache_sha":cache.sha256,"cache_dirty":cache.dirty,"current_sha":dirty.now.hex_encode().sha256_text(),"explored_sha":dirty.explored.hex_encode().sha256_text()}
func envelope(g,bot,dirty,v:Dictionary)->Dictionary:
	# Exercise original Phase1/2 encoders and full Phase3+4 decoders, with
	# explicitly test-only descriptor envelope assembly. Never bypass the
	# actual Stage.stage_session validator or expose this fixture to UI.
	var m:Dictionary=Phase2.new().encode_component(g)
	var ai:Dictionary=Phase3.new()._ai_capture(bot)
	var cache:Dictionary=Stage.new()._cache_capture(g)
	if not m.ok or not ai.ok or not cache.ok:return {"ok":false}
	var packed:Dictionary=Phase3.new()._pack_text({"ai":ai.data,"view":v})
	if not packed.ok:return {"ok":false}
	var b:=JSON.stringify({"phase2":m.text,"records":packed.text,"current":dirty.now.hex_encode(),"explored":dirty.explored.hex_encode()})
	var phase3:=JSON.stringify({"format":Phase3.FORMAT,"build":Phase3.WIRE_BUILD,"model":Phase3.MODEL_ID,"geometry":Phase3.MAP_ID,"phase2_build":Phase3.PHASE2_BUILD,"body":b,"sha256":b.sha256_text()})
	var full:=JSON.stringify({"session":phase3,"deployment_cache":Stage.new()._cache_body(cache)})
	var text:=JSON.stringify({"format":Stage.FORMAT,"build":Stage.WIRE_BUILD,"model":Stage.MODEL_ID,"geometry":Stage.MAP_ID,"phase3_build":Stage.PHASE3_BUILD,"body":full,"sha256":full.sha256_text()})
	return {"ok":true,"text":text}
func stage_tracker(stage:Dictionary)->Dictionary:
	var d=Dirty.new();d.reset(FOG_SIZE)
	if not current(d,stage.model) or d.now!=stage.view_plan.expected_current:return {"ok":false}
	# Rehydrate captured authentic observation history into independent
	# DirtySight arrays. This is not a live view or renderer mount.
	d.explored=stage.view_plan.expected_explored.duplicate()
	for i:int in FOG_SIZE:d.pixels[i]=d.now[i] if d.now[i]>0 else d.explored[i]
	return {"ok":true,"dirty":d,"descriptor":stage.view_plan.expected_view_records.duplicate(true)}
func step(g,bot,dirty,v:Dictionary)->bool:
	g.advance_ticks(1);bot.update()
	if g.winner>=0 or not Scope.controller(g,bot) or not current(dirty,g):return false
	update_descriptor(v,dirty,g)
	return true
func read_cold(path:String,sha_expected:String):
	if not path_ok(path) or sha_expected.length()!=64 or not FileAccess.file_exists(path):finish(false,"private cold input");return
	var f:=FileAccess.open(path,FileAccess.READ)
	if f==null or f.get_length()>Stage.MAX_TEXT:finish(false,"private cold size");return
	var text:=f.get_as_text();f.close()
	if text.sha256_text()!=sha_expected:finish(false,"private cold digest");return
	var restored:Dictionary=Stage.new().stage_session(text)
	if not restored.ok:finish(false,"cold stage "+restored.reason);return
	var tracker:Dictionary=stage_tracker(restored)
	if not tracker.ok:finish(false,"cold original native fog");return
	var g=restored.model;var bot=restored.bot
	var first:=digest(g,bot,tracker.dirty,tracker.descriptor)
	if not first.ok:finish(false,"cold initial source");return
	for i:int in CONTINUE:
		if not step(g,bot,tracker.dirty,tracker.descriptor):finish(false,"cold continued source");return
	record["initial"]=first;record["final"]=digest(g,bot,tracker.dirty,tracker.descriptor)
	record["actual_cold_process"]=true;record["capture_sha"]=sha_expected
	finish(record.final.ok and record.final.tick==OPENING+CONTINUE,"native detached cold continuation")
func run():
	if DisplayServer.get_name()!="headless" or OS.has_feature("web") or current_scene!=null or "--r343-detached-witness" not in OS.get_cmdline_user_args() or not Scope.Model.r218_native_requested():finish(false,"exact native qualification only");return
	var cold:=arg("--r343-cold-input=")
	if not cold.is_empty():read_cold(cold,arg("--r343-capture-sha="));return
	var g=Phase2.new()._new_reference()
	if g==null:finish(false,"actual native opening");return
	var bot=Scope.AI.new(g,0,6)
	if not Scope.controller(g,bot) or g.ticks!=0:finish(false,"actual exact model/AI");return
	var dirty=Dirty.new();dirty.reset(FOG_SIZE)
	var v:=make_descriptor(g)
	if not current(dirty,g):finish(false,"actual tick zero fog");return
	update_descriptor(v,dirty,g)
	var flag_seen:=not g.pocket_flag_sight_sources(0).is_empty()
	var pursuit_seen:=false
	for i:int in OPENING:
		if not step(g,bot,dirty,v):finish(false,"actual ordinary opening");return
		flag_seen=flag_seen or not g.pocket_flag_sight_sources(0).is_empty()
		pursuit_seen=pursuit_seen or g.people.values().any(func(a):return a.hp>0. and a.mode=="attack" and a.attack.get("kind","")=="unit")
	if g.ticks!=OPENING or bot.observed_orders.is_empty() or not g.people.values().any(func(a):return a.hp>0. and (a.cargo>0 or not a.path.is_empty())):finish(false,"no natural gameplay evidence");return
	var e:=envelope(g,bot,dirty,v)
	if not e.ok:finish(false,"descriptor envelope generation");return
	var restored:Dictionary=Stage.new().stage_session(e.text)
	if not restored.ok:finish(false,"detached stage "+restored.reason);return
	var tracker:=stage_tracker(restored)
	if not tracker.ok or is_same(g,restored.model) or is_same(bot,restored.bot):finish(false,"detached identity/fog initialization");return
	var first:=digest(g,bot,dirty,v)
	if not first.ok or first!=digest(restored.model,restored.bot,tracker.dirty,tracker.descriptor):finish(false,"initial canonical mismatch");return
	var out:=arg("--r343-cold-output=")
	if not path_ok(out) or FileAccess.file_exists(out):finish(false,"private cold output");return
	var f:=FileAccess.open(out,FileAccess.WRITE)
	if f==null:finish(false,"private cold open");return
	f.store_string(e.text);f.flush();f.close()
	if FileAccess.get_sha256(out)!=e.text.sha256_text():finish(false,"private capture digest");return
	record["capture_sha"]=e.text.sha256_text();record["capture_bytes"]=e.text.to_utf8_buffer().size()
	record["actual_paid_sites_at_capture"]=g.sites.size();record["actual_orders_at_capture"]=bot.observed_orders.size()
	record["initial"]=first
	for i:int in CONTINUE:
		if not step(g,bot,dirty,v) or not step(restored.model,restored.bot,tracker.dirty,tracker.descriptor):finish(false,"actual ordinary continuation");return
		flag_seen=flag_seen or not g.pocket_flag_sight_sources(0).is_empty()
		pursuit_seen=pursuit_seen or g.people.values().any(func(a):return a.hp>0. and a.mode=="attack" and a.attack.get("kind","")=="unit")
		if dirty.now!=tracker.dirty.now or dirty.explored!=tracker.dirty.explored:finish(false,"detached native fog continuation");return
	var last:=digest(g,bot,dirty,v);var other:=digest(restored.model,restored.bot,tracker.dirty,tracker.descriptor)
	record["final"]=last;record["restored_final"]=other
	record["actual_outer_flag_source_exercised"]=flag_seen
	record["actual_unit_attack_order_observed"]=pursuit_seen
	record["actual_cold_process"]=false
	finish(last.ok and last==other and last.tick==OPENING+CONTINUE,"detached native same-process continuation")
