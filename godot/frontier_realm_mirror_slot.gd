extends "res://frontier_realm_save_slot.gd"
## Independent explicit local mirrored-region namespace. No migration,
## auto-save, credentials, network, or writes to any historic slot.
## The future title/paused flow must call read_verified() before use;
## read_slot() exposes only a bounded typed transport/header witness.
const MirrorViewCodec=preload("res://frontier_realm_view_checkpoint.gd")
const MIRROR_KEY:="valley-crown.realm.session.mirrored-regions.v1"
const MIRROR_PATH:="user://realm-session-mirrored-regions-v1.json"
const MIRROR_TMP:="user://realm-session-mirrored-regions-v1.tmp"
func slot_key()->String:return MIRROR_KEY
func slot_path()->String:return MIRROR_PATH
func slot_tmp()->String:return MIRROR_TMP
func _header(text:String)->bool:
	if not valid_text(text) or not MirrorViewCodec.new().codec._json_safe(text,4):return false
	var env:Variant=JSON.parse_string(text)
	return env is Dictionary and env.size()==4 and env.has("format") and env.has("build") and env.has("body") and env.has("sha256") and env.format==MirrorViewCodec.MIRROR_FORMAT and env.build==MirrorViewCodec.MIRROR_VIEW_BUILD and env.body is String and env.sha256 is String and env.body.sha256_text()==env.sha256 and JSON.stringify(env)==text
func read_slot()->Dictionary:
	var raw:Dictionary=super.read_slot()
	if not raw.ok or raw.text.is_empty():return raw
	return raw if _header(raw.text) else {"ok":false,"text":"","error":"mirror_slot_header"}
func read_verified()->Dictionary:
	var raw:Dictionary=read_slot()
	if not raw.ok or raw.text.is_empty():return raw
	var checked:Dictionary=MirrorViewCodec.new().decode(raw.text)
	if not checked.ok or not checked.model.map.mirror_team_layout() or checked.kind not in ["normal","easy"]:return {"ok":false,"text":"","error":"mirror_slot_payload"}
	var g=checked.model
	return {"ok":true,"text":raw.text,"sha":raw.text.sha256_text(),"identity":g.map.mirror_layout_id,"count":g.players.size(),"landscape":g.map.landscape_profile,"kind":checked.kind}
func write_slot(text:String)->Dictionary:
	return _write_slot(text,null)

func _write_slot(text:String,tx)->Dictionary:
	if tx!=null and (not tx.open or tx.scope!="mirror"):return {"ok":false,"error":"transaction_slot_scope"}
	if not _header(text):return {"ok":false,"error":"mirror_slot_header"}
	var checked:Dictionary=MirrorViewCodec.new()._decode(text,tx)
	if not checked.ok or not checked.model.map.mirror_team_layout() or checked.kind not in ["normal","easy"]:return {"ok":false,"error":"mirror_slot_payload"}
	return super.write_slot(text)
