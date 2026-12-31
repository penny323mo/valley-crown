extends "res://frontier_v19_civic_crossroads_timber_product_view_checkpoint.gd"
## Native default Duel exact view. Reuses validated typed V17/V19 model+AI and
## full existing current/historical memory validation; new outer identity only.
const Scope=preload("res://frontier_r62_duel_art_scope.gd")
const EXACT_FORMAT="valley-crown-duel-native-view-v1"
const EXACT_BUILD="6ef192be5c5d2cbd477e4d68fb3e94c49ca8a9e0a99d71660bbe8e1e1b196a91"
static func enabled()->bool:return not OS.has_feature("web") and OS.get_cmdline_user_args().is_empty()
func stable(v)->bool:
	return enabled() and Scope.active_view(v) and v.has_method("r_native_duel_save_mode") and v.r_native_duel_save_mode() and v.match_paused and not v.orientation_suspended and not v.staff_overview and v.debrief==null and not v.pocket_busy and not v._pocket_restoring and not v.external_viewport_recovery_active() and v.enable_bots and v.session_seed==2 and v.pending.is_empty() and not v.rally_mode and v.construction_retreat_actor<0 and not v.depot_abandon_confirm and v.touch.positions.is_empty() and not v.expanded_map_open()
func _capture(v,tx)->Dictionary:
	if tx!=null or not stable(v):return fail("duel_native_explicit_scope")
	if not is_instance_valid(v.camera) or not v.camera is Camera3D or not v.sight_then is PackedByteArray or not v.sight_now is PackedByteArray or v.sight_now.size()!=v.sim.map.width*v.sim.map.width:return fail("duel_native_render_boundary")
	var session=Session9.new()
	if session._kind(v.bots)!=Session9.GuardedKind:return fail("duel_native_controller")
	var memory:Dictionary=_live_memory(v)
	var explored:PackedByteArray=v.sight_then.duplicate()
	if not validate(v.sim,Session9.GuardedKind,memory,explored,v.sight_now):return fail(error)
	var actual:Dictionary=session._save_session(v.sim,v.bots,v.session_seed,null)
	if not actual.ok:return fail("session_"+actual.error)
	codec.error="";codec.nodes=0
	var packed:Variant=codec._pack(memory)
	if not codec.error.is_empty():return fail("memory_"+codec.error)
	var body:=JSON.stringify({"session":actual.text,"explored":explored.hex_encode(),"current":v.sight_now.hex_encode(),"memory":JSON.stringify(packed)})
	var text:=JSON.stringify({"format":EXACT_FORMAT,"build":EXACT_BUILD,"body":body,"sha256":body.sha256_text()})
	if not codec._json_safe(text,4):return fail("view_size")
	# Full detached native decode from the exact captured envelope before
	# any local commit; view remains paused and untouched.
	var roundtrip:Dictionary=_decode(text,null)
	if not roundtrip.ok:return fail("view_roundtrip_"+roundtrip.error)
	if roundtrip.memory!=memory or roundtrip.explored!=explored or roundtrip.current!=v.sight_now or v.sim.ticks!=roundtrip.model.ticks:return fail("view_live_roundtrip")
	return {"ok":true,"text":text,"tick":v.sim.ticks,"model_id":v.sim.get_instance_id(),"view_ui_qualified":false}

func _decode(text:String,tx)->Dictionary:
	if tx!=null or not enabled():return fail("duel_native_gate_or_witness")
	error=""
	if not codec._json_safe(text,4):return fail("view_limits")
	var parser:=JSON.new()
	if parser.parse(text)!=OK:return fail("view_parse")
	var env:Variant=parser.data
	if not env is Dictionary or not keys(env,["format","build","body","sha256"]) or env.format!=EXACT_FORMAT or env.build!=EXACT_BUILD:return fail("view_version")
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
	if s.kind!=Session9.GuardedKind or not Scope.controller(s.model,s.bot):return fail("controller_view_version")
	var g=s.model
	if d.explored.length()!=2*g.map.width*g.map.width or d.current.length()!=d.explored.length():return fail("explored_or_current_length")
	var explored:PackedByteArray=d.explored.hex_decode()
	var current:PackedByteArray=d.current.hex_decode()
	if explored.hex_encode()!=d.explored or current.hex_encode()!=d.current:return fail("explored_or_current_hex")
	if s.seed!=2 or s.bot.human_seat!=0 or g.home_food_handoff_seat!=0:return fail("view_human_or_seed")
	if not validate(g,s.kind,m,explored,current):return fail(error)
	return {"ok":true,"model":g,"bot":s.bot,"kind":s.kind,"seed":s.seed,"memory":m,"explored":explored,"current":current}

