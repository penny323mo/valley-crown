extends "res://frontier_realm_save_slot.gd"
const Witness=preload("res://frontier_compact_v3_save_witness.gd")
const Valley=preload("res://frontier_realm_compact_v2_layout.gd")
const ValleyViewCodec=preload("res://frontier_compact_v3_view_checkpoint.gd")
var count:=0
func _init(expected_count:int=0):count=expected_count
func slot_key()->String:return "valley-crown.realm.session.city-compact-sustainable-timber.v3.%d"%count
func slot_path()->String:return "user://realm-session-city-compact-sustainable-timber-v3-%d.json"%count
func slot_tmp()->String:return "user://realm-session-city-compact-sustainable-timber-v3-%d.tmp"%count
func _header(text:String)->bool:
	if count not in [2,4,6] or not valid_text(text) or not ValleyViewCodec.new().codec._json_safe(text,4):return false
	var env:Variant=JSON.parse_string(text)
	return env is Dictionary and env.size()==4 and env.has("format") and env.has("build") and env.has("body") and env.has("sha256") and env.format==ValleyViewCodec.VALLEY_FORMAT and env.build==ValleyViewCodec.VALLEY_VIEW_BUILD and env.body is String and env.sha256 is String and env.body.sha256_text()==env.sha256 and JSON.stringify(env)==text
func decode_slot(stored:String)->Dictionary:
	if not Valley.STORAGE_READY:return {"ok":false,"text":"","error":"compact_v3_private_gate"}
	if stored.is_empty():return super.decode_slot(stored)
	if stored.to_utf8_buffer().size()>MAX_STORED:return {"ok":false,"text":"","error":"storage_size"}
	var outer:Variant=JSON.parse_string(stored)
	if not outer is Dictionary or outer.get("format","")!=STORAGE_FORMAT:return {"ok":false,"text":"","error":"compact_v3_transport_only"}
	return super.decode_slot(stored)
func read_slot()->Dictionary:
	if not Valley.STORAGE_READY:return {"ok":false,"text":"","error":"compact_v3_private_gate"}
	if count not in [2,4,6]:return {"ok":false,"text":"","error":"valley_slot_count"}
	var raw:Dictionary=super.read_slot()
	if not raw.ok or raw.text.is_empty():return raw
	return raw if _header(raw.text) else {"ok":false,"text":"","error":"valley_slot_header"}
func _valid_payload(checked:Dictionary)->bool:
	return checked.get("ok",false) and checked.kind=="compact_sustainable_timber" and checked.model.players.size()==count and Valley.valid_identity(checked.model.map.mirror_layout_id,count) and Valley.valid_model(checked.model)
func read_verified()->Dictionary:
	var raw:Dictionary=read_slot()
	if not raw.ok or raw.text.is_empty():return raw
	var checked:Dictionary=ValleyViewCodec.new().decode(raw.text)
	if not _valid_payload(checked):return {"ok":false,"text":"","error":"valley_slot_payload"}
	return {"ok":true,"text":raw.text,"sha":raw.text.sha256_text(),"count":count,"identity":checked.model.map.mirror_layout_id,"landscape":"plain","kind":"compact_sustainable_timber"}
func write_slot(text:String)->Dictionary:
	return _write_slot(text,null)

func _write_slot(text:String,tx)->Dictionary:
	if not Valley.STORAGE_READY or (tx!=null and (not tx is Witness or tx.get_script()!=Witness or not tx.valid_live(tx.view) or tx.count!=count or tx.view_text!=text)):return {"ok":false,"error":"compact_v3_private_gate_or_transaction"}
	if not _header(text):return {"ok":false,"error":"valley_slot_header"}
	var checked:Dictionary=ValleyViewCodec.new()._decode(text,tx)
	if not _valid_payload(checked):return {"ok":false,"error":"valley_slot_payload"}
	if tx!=null:tx.consumed=true
	return super.write_slot(text)
