extends RefCounted
## Offline canonical view envelope. The checksum detects corrupted bytes;
## it is not an authentication secret or proof of untrusted save history.
## No storage, credentials, arbitrary object deserialization or model mutation.
const Session=preload("res://r3_frozen/frontier_session_checkpoint.gd")
const Codec=preload("res://r3_frozen/frontier_match_checkpoint.gd")
const FORMAT:="valley-crown-view-session-r3-v1"
const VIEW_BUILD:="realm-r32-glyph-memory-v1"
const CELL:=0.85
const DT:=0.1
var codec:=Codec.new()
var error:=""

func fail(why:String)->Dictionary:return {"ok":false,"error":why}
func bad(why:String)->bool:
	error=why
	return false
func keys(d:Dictionary,a:Array)->bool:return codec._keys(d,a)
func number(v:Variant,lo:float,hi:float)->bool:return codec._number(v,lo,hi)
func integer(v:Variant,lo:int,hi:int)->bool:return codec._int_range(v,lo,hi)

func _guide(v)->Dictionary:
	var p=v.practice_guide
	if p==null:return {}
	return {"expanded":p.expanded,"selected_worker":p.selected_worker,"direct_move":p.direct_move,"direct_gather":p.direct_gather,"own_drop":p.own_drop,"tracked_gather":p.tracked_gather.duplicate(),"actual_trade":p.actual_trade}

func capture(v)->Dictionary:
	if v.staff_overview or v.seat!=0 or v.bots==null or not v.enable_bots or v.sim.winner>=0 or not v.sim._live(0) or v.realm_difficulty not in ["practice","normal"]:return fail("view_not_supported")
	if v.sim.economy_profile not in ["grand_estates_realm","grand_estates_realm_charter"]:return fail("view_profile")
	var session=Session.new()
	var kind:String=session._kind(v.bots)
	if kind.is_empty() or (v.realm_difficulty=="practice")!=kind.ends_with("easy"):return fail("controller_difficulty")
	var known:Array=v.enemy_tower_memory.keys()
	known.sort()
	var memory:Dictionary={"seat":0,"focus":[v.focus.x,v.focus.z],"zoom":v.camera.size,"remainder":v.clock_remainder,"flags":v.seen_flags.duplicate(),"stocks":v.seen_stocks.duplicate(),"sites":v.seen_sites.duplicate(),"keeps":v.seen_keeps.duplicate(),"towers":known,"guide":_guide(v)}
	var explored:PackedByteArray=v.sight_then.duplicate()
	if not validate(v.sim,kind,memory,explored,v.sight_now):return fail(error)
	# Model and AI helper validates exact live source and round-trip before
	# providing the ordinary authoritative model session.
	var actual:Dictionary=session.save_session(v.sim,v.bots,1)
	if not actual.ok:return fail("session_"+actual.error)
	codec.error="";codec.nodes=0
	var p:Variant=codec._pack(memory)
	if not codec.error.is_empty():return fail("memory_"+codec.error)
	var body:=JSON.stringify({"session":actual.text,"explored":explored.hex_encode(),"memory":JSON.stringify(p)})
	var text:=JSON.stringify({"format":FORMAT,"build":VIEW_BUILD,"body":body,"sha256":body.sha256_text()})
	if not codec._json_safe(text,4):return fail("view_size")
	return {"ok":true,"text":text}

func decode(text:String)->Dictionary:
	error=""
	if not codec._json_safe(text,4):return fail("view_limits")
	var parser:=JSON.new()
	if parser.parse(text)!=OK:return fail("view_parse")
	var env:Variant=parser.data
	if not env is Dictionary or not keys(env,["format","build","body","sha256"]) or env.format!=FORMAT or env.build!=VIEW_BUILD:return fail("view_version")
	if not env.body is String or not env.sha256 is String or env.body.sha256_text()!=env.sha256 or JSON.stringify(env)!=text or not codec._json_safe(env.body,4):return fail("view_checksum_or_canonical")
	if parser.parse(env.body)!=OK:return fail("view_body")
	var d:Variant=parser.data
	if not d is Dictionary or not keys(d,["session","explored","memory"]) or not d.session is String or not d.explored is String or not d.memory is String or JSON.stringify(d)!=env.body:return fail("view_fields")
	if not codec._json_safe(d.memory,Codec.MAX_DEPTH*3) or parser.parse(d.memory)!=OK or JSON.stringify(parser.data)!=d.memory:return fail("memory_parse")
	codec.error="";codec.nodes=0
	var m:Variant=codec._unpack(parser.data)
	if not m is Dictionary or not codec.error.is_empty():return fail("memory_schema")
	codec.error="";codec.nodes=0
	if JSON.stringify(codec._pack(m))!=d.memory or not codec.error.is_empty():return fail("memory_canonical")
	var s:Dictionary=Session.new().restore_session(d.session)
	if not s.ok:return fail("session_"+s.error)
	var g=s.model
	if d.explored.length()!=2*g.map.width*g.map.width:return fail("explored_length")
	var explored:PackedByteArray=d.explored.hex_decode()
	if explored.hex_encode()!=d.explored:return fail("explored_hex")
	if s.seed!=1 or s.bot.human_seat!=0 or g.home_food_handoff_seat!=0:return fail("view_human_or_seed")
	if not validate(g,s.kind,m,explored):return fail(error)
	return {"ok":true,"model":g,"bot":s.bot,"kind":s.kind,"memory":m,"explored":explored}

func _known(g,p:Vector2i,explored:PackedByteArray)->bool:
	return g.map.distance(p)<g.map.radius and explored[g.map.index(p)]==128

func validate(g,kind:String,m:Dictionary,explored:PackedByteArray,current:=PackedByteArray())->bool:
	error=""
	if g.winner>=0 or not g._live(0) or g.home_food_handoff_seat!=0:return bad("inactive_match")
	if not keys(m,["seat","focus","zoom","remainder","flags","stocks","sites","keeps","towers","guide"]) or not integer(m.seat,0,0):return bad("memory_fields")
	var bound:float=g.map.radius*CELL
	if not m.focus is Array or m.focus.size()!=2 or not m.focus.all(func(x):return number(x,-bound,bound)) or not number(m.zoom,12.,145.) or not number(m.remainder,0.,DT) or float(m.remainder)>=DT:return bad("camera_or_clock")
	if explored.size()!=g.map.width*g.map.width or (not current.is_empty() and current.size()!=explored.size()):return bad("explored_size")
	var live:Dictionary=g._repair_visible_cells(0)
	for i:int in explored.size():
		var p:Vector2i=g.map.decode(i)
		var inside:bool=g.map.distance(p)<g.map.radius
		if explored[i] not in [0,128] or (not inside and explored[i]!=0):return bad("explored_byte_or_boundary")
		var visible:bool=inside and live.has(p)
		if visible and explored[i]!=128:return bad("current_not_explored")
		if not current.is_empty() and current[i]!=(255 if visible else 0):return bad("stale_view_sight")
	for name:String in ["flags","stocks","sites","keeps"]:
		if not m[name] is Dictionary:return bad("memory_dict")
	for id:Variant in m.flags:
		if not integer(id,0,g.outposts.size()-1) or not integer(m.flags[id],-1,g.players.size()-1):return bad("known_flag")
		var f:Dictionary=g.outposts[id]
		if not _known(g,f.pos,explored) or (live.has(f.pos) and m.flags[id]!=f.owner):return bad("flag_sight_or_live")
	for id:Variant in m.stocks:
		if not integer(id,0,g.stock.size()-1) or not integer(m.stocks[id],0,1000000):return bad("known_stock")
		var p:Dictionary=g.stock[id]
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
		if not g.allied(0,site.owner) and not _known(g,site.pos,explored):return bad("site_hidden")
		var full:bool=g.site_footprint(site.kind,site.pos,site.get("legacy_pad",false)).all(func(p):return live.has(p))
		var visible:bool=live.has(site.pos) if site.kind!="watchtower" or g.allied(0,site.owner) else full
		if visible or g.allied(0,site.owner):
			if site.kind in ["housing","farm","woodlot","siege_workshop","market","watchtower"] and site.hp<=0. and (visible or (site.kind=="watchtower" and g.allied(0,site.owner))):return bad("site_destroyed_current")
			if m.sites[id]!=site.done:return bad("site_live")
	if not m.towers is Array:return bad("tower_memory_type")
	var last:=-1
	for id:Variant in m.towers:
		if not integer(id,last+1,g.sites.size()-1):return bad("tower_memory_order")
		last=id
		var site:Dictionary=g.sites[id]
		if site.kind!="watchtower" or g.allied(0,site.owner) or not _known(g,site.pos,explored):return bad("tower_memory_hidden_or_owner")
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
		var full:bool=g.site_footprint(site.kind,site.pos,site.get("legacy_pad",false)).all(func(p):return live.has(p))
		var visible:bool=live.has(site.pos) if site.kind!="watchtower" or allied else full
		var gone:bool=site.kind in ["housing","farm","woodlot","siege_workshop","market","watchtower"] and site.hp<=0. and (visible or (site.kind=="watchtower" and allied))
		if not gone and (visible or allied) and not m.sites.has(id):return bad("site_missing_current")
		if site.kind=="watchtower" and not allied:
			if (m.sites.has(id) or (site.hp>0. and live.has(site.pos))) and not id in m.towers:return bad("tower_missing_known")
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
