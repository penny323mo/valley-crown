extends "res://frontier_compact_v3_session_checkpoint.gd"
## Private source-only; exact R129b controller. No v3 witness, UI or slot reuse.
## Receipts are structural consistency evidence, not authenticated history.
const V4Witness=preload("res://frontier_compact_v4_save_witness.gd")
const V4FastCodec=preload("res://frontier_compact_v4_match_witness.gd")
func _init():codec=V4FastCodec.new()
const ExactV4Match=preload("res://frontier_team_match.gd")
const FortAI=preload("res://frontier_realm_compact_fortification_ai.gd")
const V4Format="valley-crown-session-city-compact-territorial-fortification-v4"
const V4AIHash="45b5b786c5d63ed363adcbaed2a9439f16d6b1d89cea44c03158924ced8e93a8"
const V4Build="city-compact-territorial-fortification-v4-r129b-"+NewBuild+"-"+V4AIHash
const V4Kind="compact_territorial_fortification"
const FIELDS=["fortification_orders","fortification_paid","counter_siege_orders","counter_moves","counter_active","counter_visited"]
func _kind(bot)->String:return V4Kind if bot is FortAI and bot.get_script()==FortAI else ""
func _profile(g,kind:String)->bool:return kind==V4Kind and g is ExactV4Match and g.get_script()==ExactV4Match and Valley.valid_model(g)
func _snapshot(bot,kind:String)->Dictionary:
	var d:Dictionary=super._snapshot(bot,NewKind)
	for f:String in FIELDS:d[f]=bot.get(f)
	return d
func _validate(g,bot,d:Dictionary,kind:String)->bool:
	if kind!=V4Kind:return _bad("v4_kind")
	var old:Dictionary=d.duplicate()
	for f:String in FIELDS:
		if not old.has(f):return _bad("v4_missing_field")
		old.erase(f)
	if not super._validate(g,bot,old,NewKind):return false
	for f:String in FIELDS.slice(0,4):
		if not d[f] is Array or d[f].size()>MAX_ROWS:return _bad("v4_row_limit")
	return _fortification(g,d) and _counter(g,d)
func _ref(g,id:Variant,seat:int,kind:String)->bool:
	return _int(id,1,g.next_id-1) and g.people.has(id) and g.people[id].seat==seat and g.people[id].kind==kind
func _tower(g,id:Variant,seat:int,own:bool)->bool:
	return _int(id,0,g.sites.size()-1) and g.sites[id].kind=="watchtower" and (g.sites[id].owner==seat if own else not g.allied(seat,g.sites[id].owner))
func _cell(g,c:Variant)->bool:
	return c is Vector2i and g.map.distance(c)<=g.map.radius
func _key(t:int,s:int,k:String,target:int)->String:return JSON.stringify([t,s,k,target])
func _fortification(g,d:Dictionary)->bool:
	var civic:Dictionary={};var fees:Dictionary={};var build:Dictionary={}
	for r:Array in d.civic_orders:
		if not r[2].begins_with("compact_tower_"):continue
		var k:=_key(r[0],r[1],r[2],r[3])
		if civic.has(k) or r[2] not in ["compact_tower_build","compact_tower_resume"]:return _bad("v4_civic_duplicate")
		civic[k]=r[4]
	for r:Dictionary in d.civic_receipts:
		if not r.kind.begins_with("compact_tower_"):continue
		var k:=_key(r.tick,r.seat,r.kind,r.target)
		if fees.has(k) or r.kind!="compact_tower_build":return _bad("v4_fee_duplicate")
		fees[k]=r
	var seen:Dictionary={};var sites:Dictionary={};var prev:=0
	for r:Variant in d.fortification_orders:
		if not _record_time(g,r,prev) or r.seat==d.human or not r.has("kind") or r.kind not in ["build","resume"]:return _bad("v4_tower_order")
		var fields:Array=["tick","seat","kind","site","flag","worker"]
		fields.append_array(["before","after","cost","reserve","empty_worker","full_visible"] if r.kind=="build" else ["remaining_before","bank_before","bank_after"])
		if not _keys(r,fields) or not _tower(g,r.site,r.seat,true) or not _ref(g,r.worker,r.seat,"worker") or not _int(r.flag,1,g.outposts.size()-1):return _bad("v4_tower_refs")
		var dist:int=g.map.distance(g.sites[r.site].pos-g.outposts[r.flag].pos)
		if dist<3 or dist>5:return _bad("v4_tower_hub")
		var k:=_key(r.tick,r.seat,"compact_tower_"+r.kind,r.site)
		if seen.has(k) or not civic.has(k):return _bad("v4_tower_civic")
		seen[k]=true
		if r.kind=="build":
			if sites.has(r.site) or not fees.has(k) or not _trip(r.before) or not _trip(r.after) or not _trip(r.cost) or not _trip(r.reserve) or r.reserve not in [[45,45,0],[35,63,0]] or r.cost!=g.WATCHTOWER_SPEC.cost or not range(3).all(func(i):return r.before[i]-r.after[i]==r.cost[i] and r.after[i]>=r.reserve[i]) or not r.empty_worker is bool or not r.empty_worker or not r.full_visible is bool or not r.full_visible:return _bad("v4_tower_fee")
			var f:Dictionary=fees[k]
			if f.before!=r.before or f.after!=r.after or f.cost!=r.cost or civic[k]!=r.after:return _bad("v4_tower_fee_link")
			build[k]=r;sites[r.site]=true
		else:
			# Foundations may have been paid by a human or by older controller
			# actions in fixtures; the R129b resume itself charges zero.
			if not r.remaining_before is float or not is_finite(r.remaining_before) or r.remaining_before<=0.0 or r.remaining_before>g.WATCHTOWER_SPEC.seconds or not _trip(r.bank_before) or not _trip(r.bank_after) or r.bank_before!=r.bank_after or civic[k]!=r.bank_after or fees.has(k):return _bad("v4_tower_resume")
		prev=r.tick
	if seen.size()!=civic.size() or build.size()!=fees.size():return _bad("v4_unlinked_tower")
	prev=0
	for r:Variant in d.fortification_paid:
		if not _record_time(g,r,prev) or not _keys(r,["tick","seat","kind","site","flag","worker","before","after","cost","reserve","empty_worker","full_visible"]) or r.kind!="build" or not _int(r.site,0,g.sites.size()-1):return _bad("v4_paid_schema")
		var k:=_key(r.tick,r.seat,"compact_tower_build",r.site)
		if not build.has(k) or not _tower(g,r.site,r.seat,true) or not _ref(g,r.worker,r.seat,"worker") or not _int(r.flag,1,g.outposts.size()-1) or not _trip(r.before) or not _trip(r.after) or not _trip(r.cost) or not _trip(r.reserve) or not r.empty_worker is bool or not r.full_visible is bool or build[k]!=r:return _bad("v4_paid_reciprocal")
		build.erase(k);prev=r.tick
	if not build.is_empty():return _bad("v4_missing_paid")
	return true
func _escort(g,seat:int,ids:Variant,crew:int)->bool:
	if not _owned_units(g,seat,ids) or ids.size()<3 or crew in ids:return false
	return ids.all(func(i):return g.people[i].kind!="siege_crew") and ids.any(func(i):return g.people[i].kind=="spear") and ids.any(func(i):return g.people[i].kind=="bow")
func _counter(g,d:Dictionary)->bool:
	var campaign:Dictionary={}
	for r:Array in d.campaign_orders:
		if r[2]!="compact_counter_tower":continue
		var k:=JSON.stringify([r[0],r[1],r[3],r[4]])
		if campaign.has(k):return _bad("v4_campaign_duplicate")
		campaign[k]=true
	var decisions:Dictionary={}
	for f:String in ["counter_siege_orders","counter_moves"]:
		var seen:Dictionary={};var prev:=0
		for r:Variant in d[f]:
			var fields:Array=["tick","seat","site","crew","escort"]
			fields.append_array(["visible"] if f=="counter_siege_orders" else ["from","to"])
			if not _record_time(g,r,prev) or not _keys(r,fields) or r.seat==d.human or not _tower(g,r.site,r.seat,false) or not _ref(g,r.crew,r.seat,"siege_crew") or not _escort(g,r.seat,r.escort,r.crew):return _bad("v4_counter_refs")
			var k:=JSON.stringify([r.tick,r.seat,r.site,r.crew])
			var decision:=JSON.stringify([r.tick,r.seat])
			if seen.has(k) or decisions.has(decision):return _bad("v4_counter_duplicate")
			seen[k]=true;decisions[decision]=true
			if f=="counter_siege_orders":
				if not r.visible is bool or not r.visible or not campaign.has(k):return _bad("v4_campaign_link")
				campaign.erase(k)
			elif not _cell(g,r.from) or not _cell(g,r.to) or g.map.distance(r.to-r.from)!=1 or g.map.distance(r.from-g.sites[r.site].pos)>=13:return _bad("v4_counter_step")
			prev=r.tick
	if not campaign.is_empty():return _bad("v4_unlinked_campaign")
	if not d.counter_active is Dictionary or d.counter_active.size()>g.people.size() or not d.counter_visited is Dictionary or d.counter_visited.size()>g.players.size():return _bad("v4_counter_state")
	for id:Variant in d.counter_active:
		if not _int(id,1,g.next_id-1) or not g.people.has(id):return _bad("v4_active_id")
		var a:Dictionary=g.people[id];var r:Variant=d.counter_active[id]
		if a.seat==d.human or a.kind!="siege_crew" or not r is Dictionary or not _keys(r,["mode","site","goal"]) or r.mode not in ["move","attack"] or not _tower(g,r.site,a.seat,false) or not _cell(g,r.goal):return _bad("v4_active_state")
		var target:Dictionary=g.sites[r.site]
		if r.mode=="attack" and not g._attack_in_range("facility",{"data":target,"owner":target.owner,"pos":target.pos},g.unit_spec(a.kind),r.goal):return _bad("v4_active_attack_geometry")
		if r.mode=="move" and g.map.distance(r.goal-target.pos)>13:return _bad("v4_active_move_geometry")
		# Active ownership legitimately becomes stale between decisions.
		# Do not reject dead crew, destroyed towers, or a superseded goal.
	if not _truths(d.counter_visited,0,g.players.size()-1) or d.counter_visited.has(d.human):return _bad("v4_visited")
	return true
func _save_session(g,bot,seed:int,tx)->Dictionary:
	if (tx!=null and (not tx is V4Witness or tx.get_script()!=V4Witness or not tx.valid_live(tx.view) or not is_same(g,tx.live) or not is_same(bot,tx.bot) or not tx.session_text.is_empty())) or _kind(bot)!=V4Kind or not is_same(g,bot.match_state) or not _profile(g,V4Kind) or bot.human_seat!=g.home_food_handoff_seat:return _fail("v4_controller_scope")
	error=""
	var m:Dictionary=codec._save_model(g,tx)
	if not m.ok:return _fail("model_"+m.error)
	codec.error="";codec.nodes=0
	var a:Variant=codec._pack(_snapshot(bot,V4Kind))
	if not codec.error.is_empty():return _fail("v4_ai_"+codec.error)
	var body:=JSON.stringify({"kind":V4Kind,"seed":str(seed),"model":m.text,"ai":JSON.stringify(a)})
	var text:=JSON.stringify({"format":V4Format,"build":V4Build,"body":body,"sha256":body.sha256_text()})
	if text.to_utf8_buffer().size()>C.MAX_TEXT:return _fail("v4_size")
	# The V4-only save transaction MUST subsequently pass full slot view/session
	# decode before any write. Null callers retain their original round-trip.
	if tx!=null:
		tx.session_text=text
		return {"ok":true,"text":text}
	var restored:Dictionary=_restore_session(text,null)
	if not restored.ok:return _fail("v4_roundtrip_"+restored.error)
	return {"ok":true,"text":text}
func _restore_session(text:String,tx)->Dictionary:
	if tx!=null and (not tx is V4Witness or tx.get_script()!=V4Witness or not tx.valid_live(tx.view) or text!=tx.session_text):return _fail("v4_witness_session")
	error=""
	if not codec._json_safe(text,4):return _fail("v4_limits")
	var parser:=JSON.new()
	if parser.parse(text)!=OK:return _fail("v4_parse")
	var env:Variant=parser.data
	if not env is Dictionary or not _keys(env,["format","build","body","sha256"]) or env.format!=V4Format or env.build!=V4Build or not env.body is String or not env.sha256 is String or env.body.sha256_text()!=env.sha256 or JSON.stringify(env)!=text:return _fail("v4_envelope")
	if not codec._json_safe(env.body,4) or parser.parse(env.body)!=OK:return _fail("v4_body")
	var body:Variant=parser.data
	if not body is Dictionary or not _keys(body,["kind","seed","model","ai"]) or body.kind!=V4Kind or not body.model is String or not body.ai is String or not codec._integer(body.seed) or JSON.stringify(body)!=env.body:return _fail("v4_body_schema")
	var m:Dictionary=codec.restore_model(body.model) if tx==null else codec._reuse_saved_model(body.model,tx)
	if not m.ok or not _profile(m.get("model"),V4Kind):return _fail("v4_model")
	var g=m.model
	if not codec._json_safe(body.ai,C.MAX_DEPTH*3) or parser.parse(body.ai)!=OK or JSON.stringify(parser.data)!=body.ai:return _fail("v4_ai_parse")
	codec.error="";codec.nodes=0
	var d:Variant=codec._unpack(parser.data)
	if not codec.error.is_empty() or not d is Dictionary or not d.has("human") or not _int(d.human,-1,g.players.size()-1) or d.human!=g.home_food_handoff_seat:return _fail("v4_ai_human")
	var seed:=int(body.seed)
	var bot=FortAI.new(g,d.human,seed)
	if not _validate(g,bot,d,V4Kind):return _fail(error)
	bot.next_tick=d.next_tick;bot.plans=d.plans;bot.campaigns=d.campaigns;bot.supply=d.supply
	bot.budget=d.budget;bot.committed=d.committed;bot.observed_orders=d.observed_orders;bot.campaign_orders=d.campaign_orders
	bot.civic_orders=d.civic_orders;bot.siege_proofs=d.siege_proofs;bot.military_receipts=d.military_receipts
	bot.market_receipts=d.market_receipts;bot.civic_receipts=d.civic_receipts
	bot.recovery_orders=d.recovery_orders;bot.recovery_paid=d.recovery_paid
	bot.fortification_orders=d.fortification_orders;bot.fortification_paid=d.fortification_paid
	bot.counter_siege_orders=d.counter_siege_orders;bot.counter_moves=d.counter_moves
	bot.counter_active=d.counter_active;bot.counter_visited=d.counter_visited
	codec.error="";codec.nodes=0
	var again:Variant=codec._pack(_snapshot(bot,V4Kind))
	if not codec.error.is_empty() or JSON.stringify(again)!=body.ai:return _fail("v4_reencode")
	if tx!=null:
		if not tx.valid_live(tx.view) or not is_same(tx.bot.match_state,tx.live) or _kind(tx.bot)!=V4Kind:return _fail("v4_witness_live_controller")
		codec.error="";codec.nodes=0
		if JSON.stringify(codec._pack(_snapshot(tx.bot,V4Kind)))!=body.ai or not codec.error.is_empty():return _fail("v4_witness_live_ai")
		var recheck:Dictionary=codec._reuse_saved_model(body.model,tx)
		if not recheck.ok:return _fail("v4_witness_post_controller_"+recheck.error)
	return {"ok":true,"model":g,"bot":bot,"kind":V4Kind,"seed":seed}
