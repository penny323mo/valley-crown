extends "res://frontier_realm_save_slot.gd"
const Scope9=preload("res://frontier_compact_v9_scope.gd")
const Geometry=preload("res://frontier_satellite_geometry_contract.gd")
const View9=preload("res://frontier_compact_v9_view_checkpoint.gd")
const Session9=preload("res://frontier_compact_satellite_session_checkpoint.gd")
var count:=0
func _init(expected_count:int=0):count=expected_count
# The explicit recovery preview gets independent transport addresses.
# Original V9 remains byte-compatible and never probes the preview slot.
# Preview never probes/copies legacy bytes. The strict V9 payload stays
# identical; only where an explicit Save/Continue reads/writes changes.
func slot_key()->String:
	return ("valley-crown.realm.session.city-compact-satellite-layout.v9.recovery-preview.%d" if Scope9.preview_enabled() else "valley-crown.realm.session.city-compact-satellite-layout.v9.%d")%count
func slot_path()->String:
	return ("user://realm-session-city-compact-satellite-layout-v9-recovery-preview-%d.json" if Scope9.preview_enabled() else "user://realm-session-city-compact-satellite-layout-v9-%d.json")%count
func slot_tmp()->String:
	return ("user://realm-session-city-compact-satellite-layout-v9-recovery-preview-%d.tmp" if Scope9.preview_enabled() else "user://realm-session-city-compact-satellite-layout-v9-%d.tmp")%count
func _header(text:String)->bool:
	if count not in [2,4,6] or not valid_text(text) or not View9.new().codec._json_safe(text,4):return false
	var env:Variant=JSON.parse_string(text)
	return env is Dictionary and env.size()==4 and env.has("format") and env.has("build") and env.has("body") and env.has("sha256") and env.format==View9.V9_VIEW_FORMAT and env.build==View9.V9_VIEW_BUILD and env.body is String and env.sha256 is String and env.body.sha256_text()==env.sha256 and JSON.stringify(env)==text
func decode_slot(stored:String)->Dictionary:
	if not Scope9.enabled() or count not in [2,4,6]:return {"ok":false,"text":"","error":"compact_v9_private_gate_or_count"}
	if stored.is_empty():return super.decode_slot(stored)
	if stored.to_utf8_buffer().size()>MAX_STORED:return {"ok":false,"text":"","error":"storage_size"}
	var outer:Variant=JSON.parse_string(stored)
	if not outer is Dictionary or outer.get("format","")!=STORAGE_FORMAT:return {"ok":false,"text":"","error":"compact_v9_transport_only"}
	# Godot's JSON parser represents numeric values as floats. The base
	# encoder emitted a real int for bytes; normalize ONLY after checking
	# exact shape and a finite, integral, bounded byte count. Reconstruct
	# the encoder's canonical JSON, not a permissive parsed dictionary.
	if outer.size()!=5 or not outer.has("bytes") or not outer.has("sha256") or not outer.has("packed_sha256") or not outer.has("z") or not outer.sha256 is String or not outer.packed_sha256 is String or not outer.z is String:return {"ok":false,"text":"","error":"compact_v9_transport_fields"}
	if not (outer.bytes is float or outer.bytes is int) or not is_finite(outer.bytes) or floor(outer.bytes)!=outer.bytes or outer.bytes<1 or outer.bytes>MAX_BYTES:return {"ok":false,"text":"","error":"compact_v9_transport_size"}
	var canonical:=JSON.stringify({"format":STORAGE_FORMAT,"bytes":int(outer.bytes),"sha256":outer.sha256,"packed_sha256":outer.packed_sha256,"z":outer.z})
	if canonical!=stored:return {"ok":false,"text":"","error":"compact_v9_transport_noncanonical"}
	var raw:Dictionary=super.decode_slot(stored)
	if not raw.ok or raw.text.is_empty():return raw
	return raw if _header(raw.text) else {"ok":false,"text":"","error":"compact_v9_transport_header"}
func read_slot()->Dictionary:
	if not Scope9.enabled() or count not in [2,4,6]:return {"ok":false,"text":"","error":"compact_v9_private_gate_or_count"}
	if count not in [2,4,6]:return {"ok":false,"text":"","error":"compact_v9_slot_count"}
	var raw:Dictionary=super.read_slot()
	if not raw.ok or raw.text.is_empty():return raw
	return raw if _header(raw.text) else {"ok":false,"text":"","error":"compact_v9_slot_header"}
func _valid_payload(checked:Dictionary)->bool:
	return count in [2,4,6] and checked.get("ok",false) and checked.get("kind","")==Session9.SatelliteKind and Scope9.controller(checked.get("model"),checked.get("bot")) and checked.model.players.size()==count and Geometry.IDENTITIES.get(count,"")==checked.model.satellite_layout_identity and Geometry.ORIGINAL.get(count,"")==checked.model.map.mirror_layout_id
func read_verified()->Dictionary:
	var raw:Dictionary=read_slot()
	if not raw.ok or raw.text.is_empty():return raw
	var checked:Dictionary=View9.new().decode(raw.text)
	if not _valid_payload(checked):return {"ok":false,"text":"","error":"compact_v9_slot_payload"}
	return {"ok":true,"text":raw.text,"sha":raw.text.sha256_text(),"count":count,"identity":checked.model.satellite_layout_identity,"landscape":"plain","kind":Session9.SatelliteKind}
func write_slot(text:String)->Dictionary:
	return _write_slot(text,null)

func _write_slot(text:String,tx)->Dictionary:
	if not Scope9.enabled() or tx!=null:return {"ok":false,"error":"compact_v9_private_gate_or_witness"}
	if not _header(text):return {"ok":false,"error":"compact_v9_slot_header"}
	var checked:Dictionary=View9.new().decode(text)
	if not _valid_payload(checked):return {"ok":false,"error":"compact_v9_slot_payload"}
	# Exact inherited transport/atomic write verifies raw readback in the
	# new namespace only. No old profile/witness or generic fallback.
	return super.write_slot(text)
