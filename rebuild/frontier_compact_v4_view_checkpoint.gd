extends "res://frontier_compact_v3_view_checkpoint.gd"
## Private v4 view envelope: reuse exact R123 memory/fog validation only.
## No V3 transaction or witness may enter this path.
const V4Witness=preload("res://frontier_compact_v4_save_witness.gd")
const Scope4=preload("res://frontier_compact_v4_scope.gd")
const Session4=preload("res://frontier_compact_v4_session_checkpoint.gd")
const V4_VIEW_FORMAT="valley-crown-view-city-compact-territorial-fortification-v4"
const V4_VIEW_BUILD="city-compact-territorial-fortification-view-v4-"+Session4.V4Build

func _capture(v,tx)->Dictionary:
	if (tx!=null and (not tx is V4Witness or tx.get_script()!=V4Witness or not tx.valid_live(v) or not tx.view_text.is_empty())) or not V4Witness.typed_live(v) or not Scope4.enabled() or not v.compact_v4_slot_active() or not v.match_paused or v.title_active or v.staff_overview or v.seat!=0 or not v.enable_bots or v.sim.winner>=0 or not v.sim._live(0) or not Valley.valid_model(v.sim):return fail("compact_v4_explicit_scope")
	var session=Session4.new()
	if session._kind(v.bots)!=Session4.V4Kind:return fail("compact_v4_controller")
	var memory:Dictionary=_live_memory(v)
	var explored:PackedByteArray=v.sight_then.duplicate()
	if not validate(v.sim,Session4.V4Kind,memory,explored,v.sight_now):return fail(error)
	var actual:Dictionary=session._save_session(v.sim,v.bots,1,tx)
	if not actual.ok:return fail("session_"+actual.error)
	codec.error="";codec.nodes=0
	var packed:Variant=codec._pack(memory)
	if not codec.error.is_empty():return fail("memory_"+codec.error)
	var body:=JSON.stringify({"session":actual.text,"explored":explored.hex_encode(),"memory":JSON.stringify(packed)})
	var text:=JSON.stringify({"format":V4_VIEW_FORMAT,"build":V4_VIEW_BUILD,"body":body,"sha256":body.sha256_text()})
	if not codec._json_safe(text,4):return fail("view_size")
	if tx!=null:tx.view_text=text;tx.current_sight=v.sight_now.duplicate()
	return {"ok":true,"text":text}

func _decode(text:String,tx)->Dictionary:
	if not Scope4.enabled():return fail("compact_v4_private_gate")
	if tx!=null and (not tx is V4Witness or tx.get_script()!=V4Witness or not tx.valid_live(tx.view) or tx.view_text!=text):return fail("v4_transaction_view_scope")
	error=""
	if not codec._json_safe(text,4):return fail("view_limits")
	var parser:=JSON.new()
	if parser.parse(text)!=OK:return fail("view_parse")
	var env:Variant=parser.data
	if not env is Dictionary or not keys(env,["format","build","body","sha256"]) or env.format!=V4_VIEW_FORMAT or env.build!=V4_VIEW_BUILD:return fail("view_version")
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
	var s:Dictionary=Session4.new()._restore_session(d.session,tx)
	if not s.ok:return fail("session_"+s.error)
	if s.kind!=Session4.V4Kind or not Valley.valid_model(s.model):return fail("controller_view_version")
	var g=s.model
	if d.explored.length()!=2*g.map.width*g.map.width:return fail("explored_length")
	var explored:PackedByteArray=d.explored.hex_decode()
	if explored.hex_encode()!=d.explored:return fail("explored_hex")
	if s.seed!=1 or s.bot.human_seat!=0 or g.home_food_handoff_seat!=0:return fail("view_human_or_seed")
	if not validate(g,s.kind,m,explored):return fail(error)
	if tx!=null:
		var v=tx.view
		if not tx.valid_live(v) or v.sight_then!=explored or v.sight_now!=tx.current_sight or not validate(v.sim,s.kind,_live_memory(v),v.sight_then,v.sight_now):return fail("v4_transaction_live_view_scope")
		codec.error="";codec.nodes=0
		if JSON.stringify(codec._pack(_live_memory(v)))!=d.memory or not codec.error.is_empty():return fail("v4_transaction_live_view_mutated")
	return {"ok":true,"model":g,"bot":s.bot,"kind":s.kind,"memory":m,"explored":explored}
