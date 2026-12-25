extends "res://frontier_realm_save_slot.gd"
const Scope9=preload("res://frontier_v13_high_marches_frontier_settlement_product_save_scope.gd")
const Geometry=preload("res://frontier_v13_high_marches_frontier_settlement_match.gd")
const View9=preload("res://frontier_v13_high_marches_frontier_settlement_product_view_checkpoint.gd")
const Session9=preload("res://frontier_v13_high_marches_frontier_settlement_session_checkpoint.gd")
const RegionalWitness=preload("res://frontier_v13_high_marches_frontier_settlement_product_save_witness.gd")
const FastModel=preload("res://frontier_v13_high_marches_frontier_settlement_product_match_witness.gd")
const FastView=preload("res://frontier_v13_high_marches_frontier_settlement_product_view_witness.gd")
var count:=0
func _init(expected_count:int=0):count=expected_count
func slot_key()->String:return "valley-crown.realm.session.high-marches-frontier-settlement.v3.%d"%count
func slot_path()->String:return "user://realm-session-high-marches-frontier-settlement-v3-%d.json"%count
func slot_tmp()->String:return "user://realm-session-high-marches-frontier-settlement-v3-%d.tmp"%count
func _header(text:String)->bool:
	if not Scope9.count_allowed(count) or not valid_text(text) or not View9.new().codec._json_safe(text,4):return false
	var env:Variant=JSON.parse_string(text)
	return env is Dictionary and env.size()==4 and env.has("format") and env.has("build") and env.has("body") and env.has("sha256") and env.format==View9.GUARDED_VIEW_FORMAT and env.build==View9.GUARDED_VIEW_BUILD and env.body is String and env.sha256 is String and env.body.sha256_text()==env.sha256 and JSON.stringify(env)==text
func decode_slot(stored:String)->Dictionary:
	if not Scope9.enabled() or not Scope9.count_allowed(count):return {"ok":false,"text":"","error":"bounded_haul_private_gate_or_count"}
	if stored.is_empty():return super.decode_slot(stored)
	if stored.to_utf8_buffer().size()>MAX_STORED:return {"ok":false,"text":"","error":"storage_size"}
	var outer:Variant=JSON.parse_string(stored)
	if not outer is Dictionary or outer.get("format","")!=STORAGE_FORMAT:return {"ok":false,"text":"","error":"bounded_haul_transport_only"}
	# Godot's JSON parser represents numeric values as floats. The base
	# encoder emitted a real int for bytes; normalize ONLY after checking
	# exact shape and a finite, integral, bounded byte count. Reconstruct
	# the encoder's canonical JSON, not a permissive parsed dictionary.
	if outer.size()!=5 or not outer.has("bytes") or not outer.has("sha256") or not outer.has("packed_sha256") or not outer.has("z") or not outer.sha256 is String or not outer.packed_sha256 is String or not outer.z is String:return {"ok":false,"text":"","error":"bounded_haul_transport_fields"}
	if not (outer.bytes is float or outer.bytes is int) or not is_finite(outer.bytes) or floor(outer.bytes)!=outer.bytes or outer.bytes<1 or outer.bytes>MAX_BYTES:return {"ok":false,"text":"","error":"bounded_haul_transport_size"}
	var canonical:=JSON.stringify({"format":STORAGE_FORMAT,"bytes":int(outer.bytes),"sha256":outer.sha256,"packed_sha256":outer.packed_sha256,"z":outer.z})
	if canonical!=stored:return {"ok":false,"text":"","error":"bounded_haul_transport_noncanonical"}
	var raw:Dictionary=super.decode_slot(stored)
	if not raw.ok or raw.text.is_empty():return raw
	return raw if _header(raw.text) else {"ok":false,"text":"","error":"bounded_haul_transport_header"}
func read_slot()->Dictionary:
	if not Scope9.enabled() or not Scope9.count_allowed(count):return {"ok":false,"text":"","error":"bounded_haul_private_gate_or_count"}
	if not Scope9.count_allowed(count):return {"ok":false,"text":"","error":"bounded_haul_slot_count"}
	var raw:Dictionary=super.read_slot()
	if not raw.ok or raw.text.is_empty():return raw
	return raw if _header(raw.text) else {"ok":false,"text":"","error":"bounded_haul_slot_header"}
func _valid_payload(checked:Dictionary)->bool:
	return Scope9.count_allowed(count) and checked.get("ok",false) and checked.get("kind","")==Session9.GuardedKind and Scope9.controller(checked.get("model"),checked.get("bot")) and checked.model.players.size()==count and Geometry.MARCHES_SETTLEMENT_IDS.get(count,"")+"-fields"==checked.model.satellite_layout_identity
func read_verified()->Dictionary:
	var raw:Dictionary=read_slot()
	if not raw.ok or raw.text.is_empty():return raw
	var checked:Dictionary=View9.new().decode(raw.text)
	if not _valid_payload(checked):return {"ok":false,"text":"","error":"bounded_haul_slot_payload"}
	return {"ok":true,"text":raw.text,"sha":raw.text.sha256_text(),"count":count,"identity":checked.model.satellite_layout_identity,"landscape":"plain","kind":Session9.GuardedKind}
func write_slot(text:String)->Dictionary:
	return _write_slot(text,null)

func _write_slot(text:String,tx)->Dictionary:
	if not Scope9.enabled():return {"ok":false,"error":"bounded_haul_private_gate_or_witness"}
	if tx!=null and (not tx is RegionalWitness or tx.get_script()!=RegionalWitness or not tx.matches_view(text) or tx.count!=count):return {"ok":false,"error":"regional_witness_slot_scope"}
	if not _header(text):return {"ok":false,"error":"bounded_haul_slot_header"}
	var checked:Dictionary=View9.new().decode(text) if tx==null else FastView.new()._decode(text,tx)
	if not _valid_payload(checked):return {"ok":false,"error":"bounded_haul_slot_payload"}
	# Exact inherited transport/atomic write verifies raw readback in the
	# new namespace only. No old profile/witness or generic fallback.
	if tx!=null:
		FastModel.forget(tx);tx.close()
	return super.write_slot(text)
