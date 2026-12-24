extends "res://frontier_compact_v2_match_checkpoint.gd"
## Same model bytes and original complete reconstruction, save-only v4 witness.
const Witness=preload("res://frontier_compact_v4_save_witness.gd")
# Diagnostic counter only; never used for validation, loading or state caching.
static var reconstruction_calls:=0
# Separate process-local origin anchor, never supplied by the witness or
# serialized data. Weak references do not retain live worlds/candidates.
# This guards accidental/internal object-field rewriting, not arbitrary
# code execution inside the engine. Entries created ONLY after strict restore.
static var _verified_origins:Dictionary={}
static func _prune_origins():
	for id:Variant in _verified_origins.keys():
		var origin:Dictionary=_verified_origins[id]
		var w=origin.witness.get_ref()
		if w==null:_verified_origins.erase(id)
		elif not w.open or w.consumed:_verified_origins[id]={"witness":origin.witness,"retired":true}
static func forget(tx):
	if tx is Witness:
		var id:int=tx.get_instance_id()
		if _verified_origins.has(id) and is_same(_verified_origins[id].witness.get_ref(),tx):_verified_origins[id]={"witness":weakref(tx),"retired":true}
func _origin_matches(tx,text:String)->bool:
	var origin:Dictionary=_verified_origins.get(tx.get_instance_id(),{})
	return not origin.is_empty() and not origin.get("retired",false) and is_same(origin.witness.get_ref(),tx) and is_same(origin.live.get_ref(),tx.live) and is_same(origin.rebuilt.get_ref(),tx.model) and origin.text_sha==text.sha256_text() and origin.payload_sha==tx.model_payload.sha256_text()
func restore_model(text:String)->Dictionary:
	reconstruction_calls+=1
	return super.restore_model(text)

func _save_model(g,tx)->Dictionary:
	if tx==null:return super._save_model(g,null)
	_prune_origins()
	if not Valley.STORAGE_READY or not tx is Witness or tx.get_script()!=Witness or not tx.valid_live(tx.view) or not tx.valid_scope(g) or not is_same(tx.live,g) or tx.model!=null or _verified_origins.has(tx.get_instance_id()):return _fail("compact_v4_witness_scope")
	if g==null or not g is Match or not Valley.valid_model(g):return _fail("compact_v2_model_scope")
	var mirror:bool=g.map.mirror_team_layout()
	var valley:bool=Valley.is_identity(g.map.mirror_layout_id)
	if valley and not Valley.valid_model(g):return _fail("valley_exclusive")
	if g.map.mirror_layout_id!="legacy" and not mirror and not valley:return _fail("unqualified_mirror_layout")
	if mirror and (g.economy_profile!="grand_estates_realm" or g.settlement_profile!="classic" or g.development_profile!="standard" or g.map.resource_pattern!=0):return _fail("mirror_exclusive")
	if g.production_halls_enabled() and not g.production_hall_combat_enabled():return _fail("unsupported_hall_profile")
	if g.forward_depot_enabled() and g.map.resource_pattern!=0:return _fail("depot_pattern_unqualified")
	error="";nodes=0
	var data:=_encode_payload(g)
	var records:Variant=_pack(data)
	if not error.is_empty():return _fail(error)
	var payload:=JSON.stringify(records)
	var depot:bool=g.forward_depot_enabled()
	var cluster:bool=g.map.resource_pattern==4
	var variant:bool=g.map.resource_pattern>0
	var hall:bool=g.production_hall_combat_enabled()
	var highland:bool=g.map.landscape_profile=="highlands"
	if highland and (variant or hall or depot):return _fail("highland_exclusive")
	var env:Dictionary={"format":DEPOT_FORMAT if depot else (HIGHLAND_FORMAT if highland else ((HALL_CLUSTER_FORMAT if cluster else (HALL_PATTERN_FORMAT if variant else HALL_FORMAT)) if hall else (CLUSTER_FORMAT if cluster else (PATTERN_FORMAT if variant else FORMAT)))),"model":DEPOT_MODEL if depot else (HIGHLAND_MODEL if highland else ((HALL_VARIANT_MODEL if variant else HALL_MODEL) if hall else (CLUSTER_MODEL if cluster else (PATTERN_MODEL if variant else MODEL)))),"map":DEPOT_MAP if depot else (HIGHLAND_MAP if highland else (HALL_MAP if hall else (CLUSTER_MAP if cluster else (PATTERN_MAP if variant else MAP)))),"footprint":DEPOT_FOOTPRINT if depot else (HIGHLAND_FOOTPRINT if highland else (HALL_FOOTPRINT if hall else FOOTPRINT)),"payload":payload,"sha256":payload.sha256_text()}
	if mirror:
		env["format"]=MIRROR_FORMAT;env["model"]=MIRROR_MODEL;env["map"]=MIRROR_MAP;env["footprint"]=MIRROR_FOOTPRINT
	if valley:
		env["format"]=VALLEY_FORMAT;env["model"]=Valley.MODEL;env["map"]=Valley.MAP;env["footprint"]=Valley.FOOTPRINT
	var text:=JSON.stringify(env)
	if text.to_utf8_buffer().size()>MAX_TEXT:return _fail("size_limit")
	# A malformed/unsupported live model is not offered as a usable save.
	var check:=restore_model(text)
	if not check.ok:return _fail("source_"+check.error)
	var rebuilt=check.model

	var same:Dictionary=_source_compare(rebuilt,g,depot)
	if not same.ok:return same
	if tx!=null:
		if not tx.open or tx.model!=null or not tx.valid_scope(g) or not is_same(tx.live,g):return _fail("transaction_scope")
		tx.model=rebuilt;tx.model_text=text;tx.model_payload=payload
		_verified_origins[tx.get_instance_id()]={"witness":weakref(tx),"live":weakref(g),"rebuilt":weakref(rebuilt),"text_sha":text.sha256_text(),"payload_sha":payload.sha256_text()}
	return {"ok":true,"text":text}

func _reuse_saved_model(text:String,tx)->Dictionary:
	if not Valley.STORAGE_READY or not tx is Witness or tx.get_script()!=Witness:return _fail("compact_v4_witness_type")
	if tx==null or not tx.valid_live(tx.view) or tx.model==null or tx.live==null or is_same(tx.model,tx.live) or text!=tx.model_text or not tx.valid_scope(tx.model) or not tx.valid_scope(tx.live):return _fail("transaction_model_scope")
	if not _origin_matches(tx,text):return _fail("v4_witness_origin")
	if not _json_safe(text,4):return _fail("v4_witness_model_limits")
	var env:Variant=JSON.parse_string(text)
	if not env is Dictionary or not _keys(env,["format","model","map","footprint","payload","sha256"]) or env.format!=VALLEY_FORMAT or env.model!=Valley.MODEL or env.map!=Valley.MAP or env.footprint!=Valley.FOOTPRINT or not env.payload is String or not env.sha256 is String or env.payload!=tx.model_payload or env.payload.sha256_text()!=env.sha256 or JSON.stringify(env)!=text:return _fail("v4_witness_model_envelope")
	var same:Dictionary=_source_compare(tx.model,tx.live,false)
	if not same.ok:return same
	error="";nodes=0
	var packed:Variant=_pack(_encode_payload(tx.model))
	if not error.is_empty() or JSON.stringify(packed)!=tx.model_payload:return _fail("transaction_model_mutated")
	error="";nodes=0
	var live_packed:Variant=_pack(_encode_payload(tx.live))
	if not error.is_empty() or JSON.stringify(live_packed)!=tx.model_payload:return _fail("transaction_live_mutated")
	return {"ok":true,"model":tx.model}

