extends "res://frontier_realm_save_slot.gd"
## Private 6P only: compressed transport + exact typed view validation.
## Native file and optional browser localStorage namespace are separate
## from all legacy 2/4/6 and Three.js modes. No automatic save or overwrite.
const View=preload("res://frontier_v37_food_access_view_checkpoint.gd")
const Scope=preload("res://frontier_v37_food_access_scope.gd")
func slot_key()->String:return "valley-crown.realm.session.food-access-6p-private.v1"
func slot_path()->String:return "user://realm-session-food-access-6p-private-v1.json"
func slot_tmp()->String:return "user://realm-session-food-access-6p-private-v1.tmp"
func _header(text:String)->bool:
	if not valid_text(text) or not View.new().codec._json_safe(text,4):return false
	var env:Variant=JSON.parse_string(text)
	return env is Dictionary and env.size()==4 and env.get("format")==View.GUARDED_VIEW_FORMAT and env.get("build")==View.GUARDED_VIEW_BUILD and env.get("body") is String and env.get("sha256") is String and env.body.sha256_text()==env.sha256 and JSON.stringify(env)==text
func decode_slot(stored:String)->Dictionary:
	if stored.is_empty():return super.decode_slot(stored)
	if stored.to_utf8_buffer().size()>MAX_STORED:return {"ok":false,"error":"storage_size"}
	var outer:Variant=JSON.parse_string(stored)
	if not outer is Dictionary or outer.size()!=5 or outer.get("format")!=STORAGE_FORMAT or not outer.get("sha256") is String or not outer.get("packed_sha256") is String or not outer.get("z") is String:return {"ok":false,"error":"private_transport_fields"}
	if not (outer.get("bytes") is float or outer.get("bytes") is int) or not is_finite(outer.bytes) or floor(outer.bytes)!=outer.bytes or outer.bytes<1 or outer.bytes>MAX_BYTES:return {"ok":false,"error":"storage_size"}
	var canonical:=JSON.stringify({"format":STORAGE_FORMAT,"bytes":int(outer.bytes),"sha256":outer.sha256,"packed_sha256":outer.packed_sha256,"z":outer.z})
	if canonical!=stored:return {"ok":false,"error":"private_transport_noncanonical"}
	var raw:=super.decode_slot(stored)
	if not raw.ok:return raw
	return raw if _header(raw.text) else {"ok":false,"error":"private_view_header"}
func read_verified()->Dictionary:
	var raw:=read_slot()
	if not raw.ok or raw.text.is_empty():return raw
	var decoded:=View.new().decode(raw.text)
	if not decoded.ok or not Scope.controller(decoded.get("model"),decoded.get("bot")):return {"ok":false,"error":"private_view_payload"}
	return {"ok":true,"text":raw.text,"sha":raw.text.sha256_text(),"decoded":decoded}
func write_slot(text:String)->Dictionary:
	if not _header(text):return {"ok":false,"error":"private_view_header"}
	var decoded:=View.new().decode(text)
	if not decoded.ok or not Scope.controller(decoded.get("model"),decoded.get("bot")):return {"ok":false,"error":"private_view_payload"}
	return super.write_slot(text)
