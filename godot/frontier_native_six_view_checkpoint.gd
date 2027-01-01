extends "res://frontier_compact_v3_view_checkpoint.gd"
## Strict distinct Regional V2-only full view and independently checked current/historical fog envelope.
## Satellite art is current-only; no field quantity/owner memory allowed. Old view/slot files unchanged.
## No V3/V4 transaction witness, migration, or renderer state materialization.
const Scope9=preload("res://frontier_r46_parallel_fronts_scope.gd")
const Session9=preload("res://frontier_native_six_session_checkpoint.gd")
const GUARDED_VIEW_FORMAT="valley-crown-view-native-r102-6p-v1"
# Retain the independently verified direct R131 wire ABI identity. The exact R133
# implementation is separately pinned; fast code does not rename a saved match.
const V9_SESSION_SOURCE_SHA="92818c5231e5b840c5487d039c3e74918e43c215ddc1a3267bee20227d277fc0"
const CROSSROADS_SESSION_IMPLEMENTATION_SHA="54cf1b7f9cd5e7de05bafdbb1c396f96dd027f15e3a3b11638a4c62c2bcfffb5"
const V8_VIEW_PARENT_SHA="4ec6aed397d5ffe0a98a05dbfa9b8fc10ae6dae394421268a5cc0fc79fa04963"
const GUARDED_VIEW_BUILD="native-r102-6p-view-v1-"+Session9.GuardedBuild

static func enabled()->bool:return not OS.has_feature("web") and OS.get_cmdline_user_args().is_empty()
func stable(v)->bool:
	return enabled() and Scope9.active_view(v) and v.sim.open_identity==Scope9.Model.PARALLEL_MODEL_ID and v.match_paused and not v.orientation_suspended and not v.staff_overview and v.debrief==null and not v.pocket_busy and not v._pocket_restoring and not v.external_viewport_recovery_active() and v.enable_bots and v.session_seed==6 and v.pending.is_empty() and not v.rally_mode and v.construction_retreat_actor<0 and not v.depot_abandon_confirm and v.touch.positions.is_empty() and not v.expanded_map_open()
func _capture(v,tx)->Dictionary:
	if tx!=null or not stable(v):return fail("compact_v9_explicit_scope")
	if not is_instance_valid(v.camera) or not v.camera is Camera3D or not v.sight_then is PackedByteArray or not v.sight_now is PackedByteArray or v.sight_now.size()!=v.sim.map.width*v.sim.map.width:return fail("compact_v9_render_boundary")
	var session=Session9.new()
	if session._kind(v.bots)!=Session9.GuardedKind:return fail("compact_v9_controller")
	var memory:Dictionary=_live_memory(v)
	var explored:PackedByteArray=v.sight_then.duplicate()
	if not validate(v.sim,Session9.GuardedKind,memory,explored,v.sight_now):return fail(error)
	var actual:Dictionary=session._save_session(v.sim,v.bots,v.session_seed,null)
	if not actual.ok:return fail("session_"+actual.error)
	codec.error="";codec.nodes=0
	var packed:Variant=codec._pack(memory)
	if not codec.error.is_empty():return fail("memory_"+codec.error)
	var body:=JSON.stringify({"session":actual.text,"explored":explored.hex_encode(),"current":v.sight_now.hex_encode(),"memory":JSON.stringify(packed)})
	var text:=JSON.stringify({"format":GUARDED_VIEW_FORMAT,"build":GUARDED_VIEW_BUILD,"body":body,"sha256":body.sha256_text()})
	if not codec._json_safe(text,4):return fail("view_size")
	var rt:Dictionary=_decode(text,null)
	if not rt.ok:return fail("view_roundtrip_"+rt.error)
	if rt.memory!=memory or rt.explored!=explored or rt.current!=v.sight_now or rt.model.ticks!=v.sim.ticks:return fail("view_live_roundtrip")
	return {"ok":true,"text":text,"tick":v.sim.ticks,"model_id":v.sim.get_instance_id(),"view_ui_qualified":false}

func _decode(text:String,tx)->Dictionary:
	if not enabled() or tx!=null:return fail("compact_v9_private_gate_or_witness")
	error=""
	if not codec._json_safe(text,4):return fail("view_limits")
	var parser:=JSON.new()
	if parser.parse(text)!=OK:return fail("view_parse")
	var env:Variant=parser.data
	if not env is Dictionary or not keys(env,["format","build","body","sha256"]) or env.format!=GUARDED_VIEW_FORMAT or env.build!=GUARDED_VIEW_BUILD:return fail("view_version")
	if not env.body is String or not env.sha256 is String or env.body.sha256_text()!=env.sha256 or JSON.stringify(env)!=text or not codec._json_safe(env.body,4):return fail("view_checksum_or_canonical")
	if parser.parse(env.body)!=OK:return fail("view_body")
	var d:Variant=parser.data
	if not d is Dictionary or not keys(d,["session","explored","current","memory"]) or not d.session is String or not d.explored is String or not d.current is String or not d.memory is String or JSON.stringify(d)!=env.body:return fail("view_fields")
	if not codec._json_safe(d.memory,Codec.MAX_DEPTH*3) or parser.parse(d.memory)!=OK or JSON.stringify(parser.data)!=d.memory:return fail("memory_parse")
	codec.error="";codec.nodes=0
	var m:Variant=codec._unpack(parser.data)
	if not m is Dictionary or not codec.error.is_empty():return fail("memory_schema")
	codec.error="";codec.nodes=0
	if JSON.stringify(codec._pack(m))!=d.memory or not codec.error.is_empty():return fail("memory_canonical")
	var s:Dictionary=Session9.new()._restore_session(d.session,null)
	if not s.ok:return fail("session_"+s.error)
	if s.kind!=Session9.GuardedKind or not Scope9.controller(s.model,s.bot):return fail("controller_view_version")
	var g=s.model
	if d.explored.length()!=2*g.map.width*g.map.width or d.current.length()!=d.explored.length():return fail("explored_or_current_length")
	var explored:PackedByteArray=d.explored.hex_decode()
	var current:PackedByteArray=d.current.hex_decode()
	if explored.hex_encode()!=d.explored or current.hex_encode()!=d.current:return fail("explored_or_current_hex")
	if s.seed!=6 or s.bot.human_seat!=0 or g.home_food_handoff_seat!=0:return fail("view_human_or_seed")
	if not validate(g,s.kind,m,explored,current):return fail(error)
	return {"ok":true,"model":g,"bot":s.bot,"kind":s.kind,"seed":s.seed,"memory":m,"explored":explored,"current":current}

func _center_memory_role(g,site:Dictionary)->bool:
	return site.kind=="storehouse" or super._center_memory_role(g,site)

# The parent's helper calls this override: hostile warehouses require every
# current visible footprint cell, while own/allied keep the existing tower
# known-asset policy. Center-only flags can never authorize full memory.
# The copied validator below preserves every prior check plus exact V9 scope,
# warehouse historical explored footprint and destroyed-site completeness.
func validate(g,kind:String,m:Dictionary,explored:PackedByteArray,current:=PackedByteArray())->bool:
	error=""
	if not enabled() or kind!=Session9.GuardedKind or not Scope9.model(g) or g.open_identity!=Scope9.Model.PARALLEL_MODEL_ID:return bad("compact_v9_memory_profile")
	if g.winner>=0 or not g._live(0) or g.home_food_handoff_seat!=0:return bad("inactive_match")
	if not keys(m,["seat","focus","zoom","remainder","flags","stocks","sites","keeps","towers","guide"]) or not integer(m.seat,0,0):return bad("memory_fields")
	var bound:float=g.map.radius*CELL
	if not m.focus is Array or m.focus.size()!=2 or not m.focus.all(func(x):return number(x,-bound,bound)) or not number(m.zoom,12.,145.) or not number(m.remainder,0.,DT) or float(m.remainder)>=DT:return bad("camera_or_clock")
	if explored.size()!=g.map.width*g.map.width or current.size()!=explored.size():return bad("explored_size")
	var live:Dictionary=g._repair_visible_cells(0)
	for i:int in explored.size():
		var p:Vector2i=g.map.decode(i)
		var inside:bool=g.map.distance(p)<g.map.radius
		if explored[i] not in [0,128] or (not inside and explored[i]!=0):return bad("explored_byte_or_boundary")
		var visible:bool=inside and live.has(p)
		if visible and explored[i]!=128:return bad("current_not_explored")
		if current[i]!=(255 if visible else 0):return bad("stale_view_sight")
	for name:String in ["flags","stocks","sites","keeps"]:
		if not m[name] is Dictionary:return bad("memory_dict")
	for id:Variant in m.flags:
		if not integer(id,0,g.outposts.size()-1) or not integer(m.flags[id],-1,g.players.size()-1):return bad("known_flag")
		var f:Dictionary=g.outposts[id]
		if not _known(g,f.pos,explored) or (live.has(f.pos) and m.flags[id]!=f.owner):return bad("flag_sight_or_live")
	for id:Variant in m.stocks:
		if not integer(id,0,g.stock.size()-1) or not integer(m.stocks[id],0,1000000):return bad("known_stock")
		var p:Dictionary=g.stock[id]
		if g.satellite_fields.has(id):return bad("satellite_no_stock_memory")
		if p.source>=0 or p.has("farm_site") or p.has("woodlot_site") or not integer(p.owner,0,g.players.size()-1):return bad("stock_not_initial")
		var ordinal:int=g.players[p.owner].stocks.find(id)
		if ordinal<0 or ordinal>=g.map.seats[p.owner].resources.size():return bad("stock_origin")
		var prior:int=m.stocks[id]
		var maximum:int=g.map.seats[p.owner].resources[ordinal].amount
		if prior<p.left or prior>maximum:return bad("stock_amount")
		if p.owner!=0 and not _known(g,p.pos,explored):return bad("stock_hidden")
		if (p.owner==0 or live.has(p.pos)) and prior!=p.left:return bad("stock_live")
	for id:Variant in m.keeps:
		if not integer(id,0,g.players.size()-1) or not m.keeps[id] is bool:return bad("known_keep")
		var p:Dictionary=g.players[id]
		if not g.allied(0,id) and not _known(g,p.keep,explored):return bad("keep_hidden")
		if (g.allied(0,id) or live.has(p.keep)) and m.keeps[id]!=(p.hp>0.):return bad("keep_live")
	for id:Variant in m.sites:
		if not integer(id,0,g.sites.size()-1) or not m.sites[id] is bool:return bad("known_site")
		var site:Dictionary=g.sites[id]
		if (not g.allied(0,site.owner) or (site.kind=="woodlot" and g.realm_forestry_enabled())) and not _known(g,site.pos,explored):return bad("site_hidden")
		# A remembered hostile full warehouse model can only have been
		# observed once all its occupied cells were explored. A center-only
		# marker remains separate in m.towers and does not authorize completion.
		if site.kind=="storehouse" and not g.allied(0,site.owner) and not g.site_footprint(site.kind,site.pos).all(func(q):return _known(g,q,explored)):return bad("storehouse_memory_unexplored_footprint")
		var visible:bool=_site_visible_for_memory(g,site,live)
		if _site_live_authority(g,site,live):
			if (site.kind in ["housing","farm","woodlot","siege_workshop","market","watchtower","storehouse"] or g._combat_hall(site.kind)) and site.hp<=0. and (visible or ((site.kind in ["watchtower","storehouse"] or g._combat_hall(site.kind)) and g.allied(0,site.owner))):return bad("site_destroyed_current")
			if m.sites[id]!=site.done:return bad("site_live")
	if not m.towers is Array:return bad("tower_memory_type")
	var last:=-1
	for id:Variant in m.towers:
		if not integer(id,last+1,g.sites.size()-1):return bad("tower_memory_order")
		last=id
		var site:Dictionary=g.sites[id]
		if not _center_memory_role(g,site) or g.allied(0,site.owner) or not _known(g,site.pos,explored):return bad("center_memory_hidden_or_owner")
		var full:bool=g.site_footprint(site.kind,site.pos).all(func(p):return live.has(p))
		if full and site.hp<=0:return bad("tower_currently_destroyed")
	# Completeness at the serialized render boundary. A missing current
	# observation would otherwise be silently invented during reconstruction.
	for id:int in g.outposts.size():
		if live.has(g.outposts[id].pos) and not m.flags.has(id):return bad("flag_missing_current")
	for pile:Dictionary in g.stock:
		if pile.source>=0 or pile.has("farm_site") or pile.has("woodlot_site"):continue
		if (pile.owner==0 or live.has(pile.pos)) and not m.stocks.has(pile.id):return bad("stock_missing_current")
	for player:Dictionary in g.players:
		if (g.allied(0,player.seat) or live.has(player.keep)) and not m.keeps.has(player.seat):return bad("keep_missing_current")
	for id:int in g.sites.size():
		var site:Dictionary=g.sites[id]
		var allied:bool=g.allied(0,site.owner)
		var visible:bool=_site_visible_for_memory(g,site,live)
		var gone:bool=(site.kind in ["housing","farm","woodlot","siege_workshop","market","watchtower","storehouse"] or g._combat_hall(site.kind)) and site.hp<=0. and (visible or ((site.kind in ["watchtower","storehouse"] or g._combat_hall(site.kind)) and allied))
		if not gone and _site_live_authority(g,site,live) and not m.sites.has(id):return bad("site_missing_current")
		if _center_memory_role(g,site) and not allied:
			if (m.sites.has(id) or (site.hp>0. and live.has(site.pos))) and not id in m.towers:return bad("center_missing_known")
	if not m.guide is Dictionary:return bad("guide_type")
	var practice:bool=kind=="easy"
	if not practice:return m.guide.is_empty() or bad("unexpected_guide")
	var guide:Dictionary=m.guide
	if not keys(guide,["expanded","selected_worker","direct_move","direct_gather","own_drop","tracked_gather","actual_trade"]):return bad("guide_fields")
	for k in ["expanded","selected_worker","direct_move","direct_gather","own_drop","actual_trade"]:
		if not guide[k] is bool:return bad("guide_boolean")
	if (guide.direct_move or guide.direct_gather) and not guide.selected_worker:return bad("guide_selection")
	if guide.own_drop and not guide.direct_gather:return bad("guide_deposit")
	if not guide.tracked_gather is Dictionary or (not guide.direct_gather and not guide.tracked_gather.is_empty()):return bad("guide_tracking")
	for id:Variant in guide.tracked_gather:
		if not integer(id,1,g.next_id-1) or not g.people.has(id) or g.people[id].seat!=0 or g.people[id].kind!="worker" or not integer(guide.tracked_gather[id],0,2):return bad("guide_actor")
	if guide.actual_trade and not g.sites.any(func(s):return s.kind=="market" and s.owner==0):return bad("guide_market")
	return true
