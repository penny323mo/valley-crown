extends SceneTree
## Future isolated native source qualification, deliberately NOT run in R44
## preparation. One explicit count + kind per invocation, one actual paid
## command, no geometry/resource/worker/tick injection and no browser.
const Timber=preload("res://frontier_v17_civic_crossroads_timber_match.gd")
const FoodAccess=preload("res://frontier_v35_civic_crossroads_food_access_match.gd")
const Preview=preload("res://frontier_r44_current_ground_preview.gd")
const PreviewBridge=preload("res://frontier_v21_crossroads_webgpu_bridge.gd")
const SixBridge=preload("res://frontier_r39_six_render_bridge.gd")
var failures:Array=[]
func _initialize():call_deferred("run")
func state_digest(g)->String:
	var ctx:=HashingContext.new()
	ctx.start(HashingContext.HASH_SHA256)
	ctx.update(var_to_bytes([g.players,g.people,g.stock,g.sites,g.outposts,g.blockers,g.deployment_dirty,g.ticks,g.winner,g._bfs_seen,g._bfs_target,g._bfs_parent,g._bfs_epoch,g.map.solid,g.map.reclaimed,g.map.mirror_layout_id,g.open_identity]))
	return ctx.finish().hex_encode()
func note(ok:bool,label:String):
	if not ok:failures.append(label)
func far_open(g,kind:String)->Array[Vector2i]:
	# Same static necessary candidate filter as the R43 measured audit.
	var rows:Array[Vector2i]=[]
	var p:Dictionary=g.players[0]
	var occupied:Dictionary={}
	for a:Dictionary in g.people.values():
		if a.hp>0.0:occupied[a.pos]=true
	for c:Vector2i in g.home_survey[0]:
		if c in g.map.seats[0].yards or g.map.distance(c-p.entry)<20:continue
		if g.outposts.any(func(f):return g.map.distance(c-f.pos)<=g.map.yard_radius+2):continue
		var mask:Array=g.site_footprint(kind,c)
		if mask.any(func(q):return not g.home_survey[0].has(q) or not g._visible(0,q) or not g._free(q) or g.live_flag_stock_at(q) or occupied.has(q) or g.map.artery_cells.has(q)):continue
		var restricted:=false
		for player:Dictionary in g.players:
			if g.map.distance(c-player.entry)>g.map.yard_radius+1:continue
			if player.seat!=0 or not g._clears_home_drive(player,mask):restricted=true;break
		if restricted or not g.site_contact(kind,c).any(func(q):return g._free(q)):continue
		rows.append(c)
	rows.sort_custom(func(a,b):var da:int=g.map.distance(a-p.entry);var db:int=g.map.distance(b-p.entry);return da>db if da!=db else (a.x<b.x if a.x!=b.x else a.y<b.y))
	return rows
func run():
	var n:=4
	var kind:="barracks"
	for arg:String in OS.get_cmdline_user_args():
		if arg.begins_with("--count="):n=int(arg.trim_prefix("--count="))
		elif arg.begins_with("--kind="):kind=arg.trim_prefix("--kind=")
	if n not in [2,4,6] or kind not in ["housing","barracks"]:
		push_error("explicit supported scope only");quit(1);return
	var Script=FoodAccess if n==6 else Timber
	var g=Script.new()
	if not g.setup(n,"grand_estates_realm","stronghold","belt","plain",Script.VALLEY_COMPACT_HALL_COMBAT,0,Script.OPEN_MODEL_PROFILE,Script.OPEN_MODEL_IDS[n]):
		push_error("exact model setup rejected");quit(1);return
	var candidates:=far_open(g,kind)
	if candidates.is_empty():
		push_error("no predetermined static candidate");quit(1);return
	var c:Vector2i=candidates[0]
	var worker:int=g.players[0].worker_ids[0]
	var full:=func(q):return g._visible(0,q)
	var footprint:Array=g.site_footprint(kind,c)
	var omitted:Vector2i=footprint[0] if footprint[0]!=c else footprint[1]
	var before:=state_digest(g)
	var partial:Dictionary=Preview.capture(g,0,worker,kind,c,func(q):return q!=omitted and g._visible(0,q))
	note(partial.state=="unknown" and not partial.has("footprint"),"partial view must be neutral")
	var unknown:Dictionary=Preview.capture(g,0,worker,"stable",c,full)
	note(unknown.state=="unsupported" and not unknown.has("footprint"),"unqualified building must be neutral")
	var reserved:Dictionary={}
	if not g.map.seats[0].yards.is_empty():
		reserved=Preview.capture(g,0,worker,"barracks",g.map.seats[0].yards[0],full)
		note(reserved.state=="unsupported" and reserved.reason=="reserved_pad_route","mixed paid yard neutral")
	var began:=Time.get_ticks_msec()
	var proposed:Dictionary=Preview.capture(g,0,worker,kind,c,full)
	var elapsed:=Time.get_ticks_msec()-began
	note(state_digest(g)==before,"preview must not mutate model or BFS scratch")
	note(proposed.state in ["allowed","blocked"],"complete native sample qualified")
	var bank:Array=g.bank(0)
	var site_count:int=g.sites.size()
	# Exactly one independent authoritative paid command. No retry if blocked.
	var paid:bool=g.build_open(0,worker,kind,c)
	note(paid==(proposed.state=="allowed"),"preview/paid exact parity")
	note(paid and g.sites.size()==site_count+1,"actual distant paid reservation")
	var after:Array=g.bank(0)
	var expected:Array=g._building_spec(kind).cost
	note(not paid or [bank[0]-after[0],bank[1]-after[1],bank[2]-after[2]]==expected,"exact native cost")
	note(not paid or footprint.all(func(q):return g.blockers.has(q)),"exact paid footprint")
	print("R44_GROUND_PREVIEW_NATIVE ",JSON.stringify({"scope":"isolated copied native model; view callback mirrors model visibility, not actual rendered browser; one paid reservation only","count":n,"kind":kind,"cell":[c.x,c.y],"radial_steps":g.map.distance(c-g.players[0].entry),"elapsed_ms":elapsed,"preview":proposed,"partial":partial,"unsupported":unknown,"reserved":reserved,"bank_before":bank,"bank_after":after,"model_read_only":failures.find("preview must not mutate model or BFS scratch")<0,"paid":paid,"failures":failures}))
	quit(0 if failures.is_empty() else 1)
