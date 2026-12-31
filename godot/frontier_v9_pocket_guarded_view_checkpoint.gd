extends "res://frontier_v9_pocket_view_checkpoint.gd"
## Explicit guarded controller envelope. Same exact older memory/fog rules.
const GuardedScope=preload("res://frontier_v9_pocket_guarded_save_scope.gd")
const GuardedSession=preload("res://frontier_v9_pocket_opportunity_guard_typed_session_checkpoint.gd")
const GUARDED_VIEW_FORMAT="valley-crown-view-openlands-opportunity-guard-r018-v2"
const GUARDED_SESSION_SHA="c6e258a1b05f20781d1ef24f87eae386826cd5271f6ece4314e64180592b1bac"
const PRIOR_VIEW_SHA="364d7f8b0d043ab4b149ff7ba665f14cc8fb1f5c020801c8707781737ff36f38"
const GUARDED_VIEW_BUILD="openlands-pocket-opportunity-guard-view-r018-v2-"+GuardedSession.GuardedBuild+"-"+GUARDED_SESSION_SHA+"-"+PRIOR_VIEW_SHA
func validate(g,kind:String,m:Dictionary,explored:PackedByteArray,current:=PackedByteArray())->bool:
	if kind!=GuardedSession.GuardedKind or not GuardedScope.model(g):return bad("guarded_pocket_memory_profile")
	return super.validate(g,Session9.SatelliteKind,m,explored,current)

func _capture(v,tx)->Dictionary:
	if tx!=null or not GuardedScope.live_view(v):return fail("guarded_pocket_explicit_scope")
	if not is_instance_valid(v.camera) or not v.camera is Camera3D or not v.sight_then is PackedByteArray or not v.sight_now is PackedByteArray or v.sight_now.size()!=v.sim.map.width*v.sim.map.width:return fail("guarded_pocket_render_boundary")
	var session=GuardedSession.new()
	if session._kind(v.bots)!=GuardedSession.GuardedKind:return fail("guarded_pocket_controller")
	var memory:Dictionary=_live_memory(v)
	var explored:PackedByteArray=v.sight_then.duplicate()
	if not validate(v.sim,GuardedSession.GuardedKind,memory,explored,v.sight_now):return fail(error)
	var actual:Dictionary=session._save_session(v.sim,v.bots,1,null)
	if not actual.ok:return fail("session_"+actual.error)
	codec.error="";codec.nodes=0
	var packed:Variant=codec._pack(memory)
	if not codec.error.is_empty():return fail("memory_"+codec.error)
	var body:=JSON.stringify({"session":actual.text,"explored":explored.hex_encode(),"current":v.sight_now.hex_encode(),"memory":JSON.stringify(packed)})
	var text:=JSON.stringify({"format":GUARDED_VIEW_FORMAT,"build":GUARDED_VIEW_BUILD,"body":body,"sha256":body.sha256_text()})
	if not codec._json_safe(text,4):return fail("view_size")
	return {"ok":true,"text":text}

func _decode(text:String,tx)->Dictionary:
	if not GuardedScope.enabled() or tx!=null:return fail("guarded_pocket_private_gate_or_witness")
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
	var s:Dictionary=GuardedSession.new()._restore_session(d.session,null)
	if not s.ok:return fail("session_"+s.error)
	if s.kind!=GuardedSession.GuardedKind or not GuardedScope.controller(s.model,s.bot):return fail("controller_view_version")
	var g=s.model
	if d.explored.length()!=2*g.map.width*g.map.width or d.current.length()!=d.explored.length():return fail("explored_or_current_length")
	var explored:PackedByteArray=d.explored.hex_decode()
	var current:PackedByteArray=d.current.hex_decode()
	if explored.hex_encode()!=d.explored or current.hex_encode()!=d.current:return fail("explored_or_current_hex")
	if s.seed!=1 or s.bot.human_seat!=0 or g.home_food_handoff_seat!=0:return fail("view_human_or_seed")
	if not validate(g,s.kind,m,explored,current):return fail(error)
	return {"ok":true,"model":g,"bot":s.bot,"kind":s.kind,"memory":m,"explored":explored,"current":current}

