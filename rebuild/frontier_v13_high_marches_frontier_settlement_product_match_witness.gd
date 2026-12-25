extends "res://frontier_v13_high_marches_frontier_settlement_match_checkpoint.gd"
## Dedicated Regional original-model proof. Original strict public codec is unmodified.
const Witness=preload("res://frontier_v13_high_marches_frontier_settlement_product_save_witness.gd")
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
	if not Valley.STORAGE_READY or not tx is Witness or tx.get_script()!=Witness or not tx.valid_live(tx.view) or not tx.valid_scope(g) or not is_same(tx.live,g) or tx.model!=null or _verified_origins.has(tx.get_instance_id()) or not _typed_scope(g):return _fail("regional_exact_model_witness_scope")
	error="";nodes=0
	var packed:Variant=_pack(_encode_payload(g))
	if not error.is_empty():return _fail(error)
	var payload:=JSON.stringify(packed)
	var text:=JSON.stringify({"format":POCKET_FORMAT,"model":POCKET_MODEL,"map":POCKET_MAP,"footprint":POCKET_FOOTPRINT,"payload":payload,"sha256":payload.sha256_text()})
	if text.to_utf8_buffer().size()>MAX_TEXT:return _fail("regional_size")
	var checked:Dictionary=restore_model(text)
	if not checked.ok:return _fail("regional_source_"+checked.error)
	var same:Dictionary=_source_compare(checked.model,g,false)
	if not same.ok:return same
	if not tx.valid_live(tx.view) or tx.model!=null or not is_same(tx.live,g):return _fail("regional_model_witness_post_scope")
	tx.model=checked.model;tx.model_text=text;tx.model_payload=payload
	_verified_origins[tx.get_instance_id()]={"witness":weakref(tx),"live":weakref(g),"rebuilt":weakref(checked.model),"text_sha":text.sha256_text(),"payload_sha":payload.sha256_text()}
	return {"ok":true,"text":text}

func _reuse_saved_model(text:String,tx)->Dictionary:
	if not Valley.STORAGE_READY or not tx is Witness or tx.get_script()!=Witness:return _fail("compact_regional_witness_type")
	if tx==null or not tx.valid_live(tx.view) or tx.model==null or tx.live==null or is_same(tx.model,tx.live) or text!=tx.model_text or not tx.valid_scope(tx.model) or not tx.valid_scope(tx.live):return _fail("transaction_model_scope")
	if not _origin_matches(tx,text):return _fail("regional_witness_origin")
	if not _json_safe(text,4):return _fail("regional_witness_model_limits")
	var env:Variant=JSON.parse_string(text)
	if not env is Dictionary or not _keys(env,["format","model","map","footprint","payload","sha256"]) or env.format!=POCKET_FORMAT or env.model!=POCKET_MODEL or env.map!=POCKET_MAP or env.footprint!=POCKET_FOOTPRINT or not env.payload is String or not env.sha256 is String or env.payload!=tx.model_payload or env.payload.sha256_text()!=env.sha256 or JSON.stringify(env)!=text:return _fail("regional_witness_model_envelope")
	var same:Dictionary=_source_compare(tx.model,tx.live,false)
	if not same.ok:return same
	error="";nodes=0
	var packed:Variant=_pack(_encode_payload(tx.model))
	if not error.is_empty() or JSON.stringify(packed)!=tx.model_payload:return _fail("transaction_model_mutated")
	error="";nodes=0
	var live_packed:Variant=_pack(_encode_payload(tx.live))
	if not error.is_empty() or JSON.stringify(live_packed)!=tx.model_payload:return _fail("transaction_live_mutated")
	return {"ok":true,"model":tx.model}

