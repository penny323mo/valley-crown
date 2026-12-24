extends "res://frontier_realm_save_slot.gd"
const V4Model=preload("res://frontier_compact_v4_match_witness.gd")
const V4Witness=preload("res://frontier_compact_v4_save_witness.gd")
const Scope4=preload("res://frontier_compact_v4_scope.gd")
const Valley=preload("res://frontier_realm_compact_v2_layout.gd")
const ExactV4Match=preload("res://frontier_team_match.gd")
const FortAI=preload("res://frontier_realm_compact_fortification_ai.gd")
const ValleyViewCodec=preload("res://frontier_compact_v4_view_checkpoint.gd")
var count:=0
func _init(expected_count:int=0):count=expected_count
func slot_key()->String:return "valley-crown.realm.session.city-compact-territorial-fortification.v4.%d"%count
func slot_path()->String:return "user://realm-session-city-compact-territorial-fortification-v4-%d.json"%count
func slot_tmp()->String:return "user://realm-session-city-compact-territorial-fortification-v4-%d.tmp"%count
func _header(text:String)->bool:
	if count not in [2,4,6] or not valid_text(text) or not ValleyViewCodec.new().codec._json_safe(text,4):return false
	var env:Variant=JSON.parse_string(text)
	return env is Dictionary and env.size()==4 and env.has("format") and env.has("build") and env.has("body") and env.has("sha256") and env.format==ValleyViewCodec.V4_VIEW_FORMAT and env.build==ValleyViewCodec.V4_VIEW_BUILD and env.body is String and env.sha256 is String and env.body.sha256_text()==env.sha256 and JSON.stringify(env)==text
func decode_slot(stored:String)->Dictionary:
	if not Scope4.enabled():return {"ok":false,"text":"","error":"compact_v4_private_gate"}
	if stored.is_empty():return super.decode_slot(stored)
	if stored.to_utf8_buffer().size()>MAX_STORED:return {"ok":false,"text":"","error":"storage_size"}
	var outer:Variant=JSON.parse_string(stored)
	if not outer is Dictionary or outer.get("format","")!=STORAGE_FORMAT:return {"ok":false,"text":"","error":"compact_v4_transport_only"}
	# Godot's JSON parser represents numeric values as floats. The base
	# encoder emitted a real int for bytes; normalize ONLY after checking
	# exact shape and a finite, integral, bounded byte count. Reconstruct
	# the encoder's canonical JSON, not a permissive parsed dictionary.
	if outer.size()!=5 or not outer.has("bytes") or not outer.has("sha256") or not outer.has("packed_sha256") or not outer.has("z") or not outer.sha256 is String or not outer.packed_sha256 is String or not outer.z is String:return {"ok":false,"text":"","error":"compact_v4_transport_fields"}
	if not (outer.bytes is float or outer.bytes is int) or not is_finite(outer.bytes) or floor(outer.bytes)!=outer.bytes or outer.bytes<1 or outer.bytes>MAX_BYTES:return {"ok":false,"text":"","error":"compact_v4_transport_size"}
	var canonical:=JSON.stringify({"format":STORAGE_FORMAT,"bytes":int(outer.bytes),"sha256":outer.sha256,"packed_sha256":outer.packed_sha256,"z":outer.z})
	if canonical!=stored:return {"ok":false,"text":"","error":"compact_v4_transport_noncanonical"}
	var raw:Dictionary=super.decode_slot(stored)
	if not raw.ok or raw.text.is_empty():return raw
	return raw if _header(raw.text) else {"ok":false,"text":"","error":"compact_v4_transport_header"}
func read_slot()->Dictionary:
	if not Scope4.enabled():return {"ok":false,"text":"","error":"compact_v4_private_gate"}
	if count not in [2,4,6]:return {"ok":false,"text":"","error":"valley_slot_count"}
	var raw:Dictionary=super.read_slot()
	if not raw.ok or raw.text.is_empty():return raw
	return raw if _header(raw.text) else {"ok":false,"text":"","error":"valley_slot_header"}
func _valid_payload(checked:Dictionary)->bool:
	return checked.get("ok",false) and checked.get("kind","")=="compact_territorial_fortification" and checked.get("bot") is FortAI and checked.bot.get_script()==FortAI and checked.get("model") is ExactV4Match and checked.model.get_script()==ExactV4Match and checked.model.players.size()==count and Valley.valid_identity(checked.model.map.mirror_layout_id,count) and Valley.valid_model(checked.model)
func read_verified()->Dictionary:
	var raw:Dictionary=read_slot()
	if not raw.ok or raw.text.is_empty():return raw
	var checked:Dictionary=ValleyViewCodec.new().decode(raw.text)
	if not _valid_payload(checked):return {"ok":false,"text":"","error":"valley_slot_payload"}
	return {"ok":true,"text":raw.text,"sha":raw.text.sha256_text(),"count":count,"identity":checked.model.map.mirror_layout_id,"landscape":"plain","kind":"compact_territorial_fortification"}
func write_slot(text:String)->Dictionary:
	return _write_slot(text,null)

func _write_slot(text:String,tx)->Dictionary:
	if not Scope4.enabled() or (tx!=null and (not tx is V4Witness or tx.get_script()!=V4Witness or not tx.valid_live(tx.view) or tx.count!=count or tx.view_text!=text)):return {"ok":false,"error":"compact_v4_private_gate_or_transaction"}
	if not _header(text):return {"ok":false,"error":"valley_slot_header"}
	var checked:Dictionary=ValleyViewCodec.new()._decode(text,tx)
	if not _valid_payload(checked):return {"ok":false,"error":"valley_slot_payload"}
	if tx!=null:tx.consumed=true;V4Model.forget(tx)
	return super.write_slot(text)
