extends "res://frontier_compact_v7_fortified_session_checkpoint.gd"
## New exact session identity for unchanged V7 model and staged-siege AI.
## Existing V7 session codec remains untouched; never silently migrates.
const SequentialAI=preload("res://frontier_realm_compact_fortified_sequential_ai.gd")
const SequentialFormat="valley-crown-session-city-compact-fortified-v7-sequential-siege-r215-typed-paths"
const SequentialKind="compact_unified_fortified_keep_sequential_siege_typed_paths_v215"
const SequentialAIHash="ed9a5c38f90e59304f3359c2ae8be84ea8fbfd1effc907bdcca59839c1b046d7"
const V7ParentSessionHash="eb7b0d5121224a9d6093de5fc256f9d00864f321a4aa1d65174631f3034085a6"
const SequentialBuild=V7Build+"-sequential-siege-r215-typed-paths-"+V7ParentSessionHash+"-"+SequentialAIHash

func _kind(bot)->String:return SequentialKind if bot is SequentialAI and bot.get_script()==SequentialAI else ""
func _profile(g,kind:String)->bool:return kind==SequentialKind and codec._typed_scope(g)
func _paid_probes(bot)->Array:
	# Only immutable diagnostic evidence linked to actual paid workshop
	# commands is durable. Unpaid reserve probes are not game decisions;
	# their in-memory tape may restart on resume. Avoid growing every
	# failed affordability probe into the 300k-node / 8MiB save limit.
	var keys:Dictionary={}
	for row:Dictionary in bot.military_receipts:
		if row.kind=="workshop":keys[JSON.stringify([row.tick,row.seat])]=true
	return bot.sequential_probes.filter(func(r):return keys.has(JSON.stringify([r.tick,r.seat])))
func _expected_path_ids(g)->Array:
	# The exact V7 model produces non-empty routes exclusively from its
	# three BFS path builders, which return Array[Vector2i]. Empty
	# start==goal/clear routes are ordinary untyped []. Old V7 model codec
	# serializes values but discards the container type. R214 proved that
	# single difference on the actual opening and old V7 control.
	var ids:Array=[]
	for id:int in g.people:
		if not g.people[id].path.is_empty():ids.append(id)
	ids.sort()
	return ids

func _typed_path_ids(g)->Array:
	var ids:Array=[]
	for id:int in g.people:
		if g.people[id].path.is_typed():ids.append(id)
	ids.sort()
	return ids

func _source_path_types(g)->bool:
	if _typed_path_ids(g)!=_expected_path_ids(g):return false
	for id:int in _typed_path_ids(g):
		if g.people[id].path.get_typed_builtin()!=TYPE_VECTOR2I:return false
	return true

func _restore_path_types(g,ids:Array)->bool:
	# Validate exact deterministic type metadata, not arbitrary classes
	# or objects. The unchanged V7 decoder has already verified every
	# route coordinate. Preserve the same ordered cells and cursor.
	if ids!=_expected_path_ids(g):return false
	for id:int in ids:
		var original:Array=g.people[id].path
		if not original.all(func(q):return q is Vector2i):return false
		var typed:Array[Vector2i]=[]
		typed.assign(original)
		g.people[id]["path"]=typed
	return _source_path_types(g)

func _snapshot(bot,kind:String)->Dictionary:
	var d:Dictionary=super._snapshot(bot,V7Kind)
	d["sequential_probes"]=_paid_probes(bot)
	d["sequential_scope"]=bot._sequential_scope
	d["model_typed_paths"]=_typed_path_ids(bot.match_state)
	return d

func _sequential_proof(g,row:Dictionary)->bool:
	var p:Variant=row.proof
	return p is Dictionary and _keys(p,["flag","guard","escort","age"]) and p.age==3 and _int(p.flag,0,g.outposts.size()-1) and _int(p.escort,4,g.players[row.seat].troop_ids.size()) and _owned_units(g,row.seat,[p.guard]) and g.people[p.guard].kind!="siege_crew"

func _validate(g,bot,d:Dictionary,kind:String)->bool:
	if kind!=SequentialKind:return _bad("v7_seq_kind")
	if not d.has("sequential_probes") or not d.has("sequential_scope") or not d.has("model_typed_paths"):return _bad("v7_seq_schema")
	if not d.model_typed_paths is Array or not d.model_typed_paths.all(func(i):return _int(i,1,g.next_id-1) and g.people.has(i)) or d.model_typed_paths!=_expected_path_ids(g):return _bad("v7_seq_typed_paths")
	var prior:Dictionary=d.duplicate()
	prior.erase("sequential_probes");prior.erase("sequential_scope");prior.erase("model_typed_paths")
	if not super._validate(g,bot,prior,V7Kind):return false
	if not d.sequential_scope is int or d.sequential_scope!=-1 or not d.sequential_probes is Array or d.sequential_probes.size()>MAX_ROWS:return _bad("v7_seq_unstable_or_size")
	var probes:Dictionary={};var previous:=0
	for row:Variant in d.sequential_probes:
		if not _record_time(g,row,previous) or not _keys(row,["tick","seat","bank","combined","fee","proof","urgent"]) or row.seat==d.human or not _trip(row.bank) or row.combined!=[45,165,60] or row.fee!=g.SIEGE_WORKSHOP_SPEC.cost or not row.urgent is bool or not _sequential_proof(g,row):return _bad("v7_seq_probe")
		var key:=JSON.stringify([row.tick,row.seat])
		if probes.has(key):return _bad("v7_seq_duplicate_probe")
		probes[key]=row;previous=row.tick
	var paid_sites:Dictionary={};var paid_crews:Dictionary={}
	for row:Dictionary in d.military_receipts:
		if row.kind not in ["workshop","siege_crew"]:continue
		if not _sequential_proof(g,row) or g.sites[row.site].owner!=row.seat or g.sites[row.site].kind!="siege_workshop":return _bad("v7_seq_paid_site_proof")
		var fee:Array=g.SIEGE_WORKSHOP_SPEC.cost if row.kind=="workshop" else g.SIEGE_CREW_SPEC.cost
		if not range(3).all(func(i):return row.before[i]-row.after[i]==fee[i]):return _bad("v7_seq_exact_fee")
		if row.kind=="workshop":
			var key:=JSON.stringify([row.tick,row.seat])
			if paid_sites.has(row.site) or not probes.has(key):return _bad("v7_seq_paid_probe_link")
			var probe:Dictionary=probes[key]
			if probe.urgent or probe.bank!=row.before or probe.proof!=row.proof:return _bad("v7_seq_paid_probe_reciprocal")
			paid_sites[row.site]=row
		else:
			# A human fixture may hand the bot an existing paid workshop; do
			# not fabricate an AI receipt where no AI purchased the building.
			var key:=JSON.stringify([row.tick,row.seat,row.site])
			if paid_crews.has(key) or (paid_sites.has(row.site) and row.tick<paid_sites[row.site].tick):return _bad("v7_seq_crew_order")
			paid_crews[key]=true
	if paid_sites.size()!=probes.size():return _bad("v7_seq_unlinked_paid_probe")
	return true

func _save_session(g,bot,seed:int,tx)->Dictionary:
	if tx!=null or _kind(bot)!=SequentialKind or bot._sequential_scope!=-1 or bot._unified_economy_active or bot._unified_ordinary_resume or bot._doctrine_economy_active or bot._doctrine_ordinary_resume or not is_same(g,bot.match_state) or not _profile(g,SequentialKind) or bot.human_seat!=g.home_food_handoff_seat:return _fail("v7_seq_controller_scope")
	error=""
	if not _source_path_types(g):return _fail("v7_seq_source_path_types")
	var m:Dictionary=codec._save_model(g,null)
	if not m.ok:return _fail("model_"+m.error)
	codec.error="";codec.nodes=0
	var a:Variant=codec._pack(_snapshot(bot,SequentialKind))
	if not codec.error.is_empty():return _fail("v7_seq_ai_"+codec.error)
	var body:=JSON.stringify({"kind":SequentialKind,"seed":str(seed),"model":m.text,"ai":JSON.stringify(a)})
	var text:=JSON.stringify({"format":SequentialFormat,"build":SequentialBuild,"body":body,"sha256":body.sha256_text()})
	if text.to_utf8_buffer().size()>C.MAX_TEXT:return _fail("v7_seq_size")
	var restored:Dictionary=_restore_session(text,tx)
	if not restored.ok:return _fail("v7_seq_roundtrip_"+restored.error)
	return {"ok":true,"text":text}
func _restore_session(text:String,tx)->Dictionary:
	if tx!=null:return _fail("v7_seq_witness_session")
	error=""
	if not codec._json_safe(text,4):return _fail("v7_seq_limits")
	var parser:=JSON.new()
	if parser.parse(text)!=OK:return _fail("v7_seq_parse")
	var env:Variant=parser.data
	if not env is Dictionary or not _keys(env,["format","build","body","sha256"]) or env.format!=SequentialFormat or env.build!=SequentialBuild or not env.body is String or not env.sha256 is String or env.body.sha256_text()!=env.sha256 or JSON.stringify(env)!=text:return _fail("v7_seq_envelope")
	if not codec._json_safe(env.body,4) or parser.parse(env.body)!=OK:return _fail("v7_seq_body")
	var body:Variant=parser.data
	if not body is Dictionary or not _keys(body,["kind","seed","model","ai"]) or body.kind!=SequentialKind or not body.model is String or not body.ai is String or not codec._integer(body.seed) or JSON.stringify(body)!=env.body:return _fail("v7_seq_body_schema")
	var m:Dictionary=codec.restore_model(body.model)
	if not m.ok or not _profile(m.get("model"),SequentialKind):return _fail("v7_seq_model")
	var g=m.model
	if not codec._json_safe(body.ai,C.MAX_DEPTH*3) or parser.parse(body.ai)!=OK or JSON.stringify(parser.data)!=body.ai:return _fail("v7_seq_ai_parse")
	codec.error="";codec.nodes=0
	var d:Variant=codec._unpack(parser.data)
	if not codec.error.is_empty() or not d is Dictionary or not d.has("human") or not _int(d.human,-1,g.players.size()-1) or d.human!=g.home_food_handoff_seat:return _fail("v7_seq_ai_human")
	var seed:=int(body.seed)
	var bot=SequentialAI.new(g,d.human,seed)
	if not _validate(g,bot,d,SequentialKind):return _fail(error)
	if not _restore_path_types(g,d.model_typed_paths):return _fail("v7_seq_path_reconstruction")
	bot.next_tick=d.next_tick;bot.plans=d.plans;bot.campaigns=d.campaigns;bot.supply=d.supply
	bot.budget=d.budget;bot.committed=d.committed;bot.observed_orders=d.observed_orders;bot.campaign_orders=d.campaign_orders
	bot.civic_orders=d.civic_orders;bot.siege_proofs=d.siege_proofs;bot.military_receipts=d.military_receipts
	bot.market_receipts=d.market_receipts;bot.civic_receipts=d.civic_receipts
	bot.recovery_orders=d.recovery_orders;bot.recovery_paid=d.recovery_paid
	bot.fortification_orders=d.fortification_orders;bot.fortification_paid=d.fortification_paid
	bot.counter_siege_orders=d.counter_siege_orders;bot.counter_moves=d.counter_moves
	bot.counter_active=d.counter_active;bot.counter_visited=d.counter_visited
	bot.storehouse_orders=d.storehouse_orders;bot.storehouse_paid=d.storehouse_paid
	bot.storehouse_next_probe=d.storehouse_next_probe;bot.storehouse_fallback_probes=d.storehouse_fallback_probes
	# Synchronous economy scratch is never resumed mid-call.
	bot._unified_economy_active=false;bot._unified_ordinary_resume=false
	for f:String in DOCTRINE_FIELDS.slice(0,5):bot.set(f,d[f])
	bot._doctrine_economy_active=false;bot._doctrine_ordinary_resume=false
	bot.sequential_probes=d.sequential_probes;bot._sequential_scope=-1
	codec.error="";codec.nodes=0
	var again:Variant=codec._pack(_snapshot(bot,SequentialKind))
	if not codec.error.is_empty() or JSON.stringify(again)!=body.ai:return _fail("v7_seq_reencode")
	return {"ok":true,"model":g,"bot":bot,"kind":SequentialKind,"seed":seed}
