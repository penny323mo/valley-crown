extends RefCounted
## A single explicit local slot. No network, auto-save, read of other app data,
## migration, deserialization or approval of the game-state payload here.
## Save caller must provide a validated canonical session.
const KEY:="valley-crown.realm.session.forestry.v1"
const PATH:="user://realm-session-forestry-v1.json"
const TMP:="user://realm-session-forestry-v1.tmp"
var variant:=false
var combat:=false
var highlands:=false
var recovery:=false
func _init(pattern_slot:bool=false,combat_slot:bool=false,highland_slot:bool=false,recovery_slot:bool=false):variant=pattern_slot;combat=combat_slot;highlands=highland_slot;recovery=recovery_slot
func slot_key()->String:return "valley-crown.realm.session.forestry.recovery.v3" if recovery else ("valley-crown.realm.session.highlands.v1" if highlands else ("valley-crown.realm.session.production-halls-combat.v1" if combat else ("valley-crown.realm.session.forestry.pattern.v1" if variant else KEY)))
func slot_path()->String:return "user://realm-session-forestry-recovery-v3.json" if recovery else ("user://realm-session-highlands-v1.json" if highlands else ("user://realm-session-production-halls-combat-v1.json" if combat else ("user://realm-session-forestry-pattern-v1.json" if variant else PATH)))
func slot_tmp()->String:return "user://realm-session-forestry-recovery-v3.tmp" if recovery else ("user://realm-session-highlands-v1.tmp" if highlands else ("user://realm-session-production-halls-combat-v1.tmp" if combat else ("user://realm-session-forestry-pattern-v1.tmp" if variant else TMP)))
const MAX_BYTES:=8*1024*1024
const STORAGE_FORMAT:="valley-crown-slot-zlib-v1"
const MAX_STORED:=MAX_BYTES*2

func valid_text(value:Variant)->bool:
	return value is String and not value.is_empty() and value.to_utf8_buffer().size()<=MAX_BYTES

func encode_slot(text:String)->String:
	if not valid_text(text):return ""
	var raw:=text.to_utf8_buffer()
	var packed:=raw.compress(FileAccess.COMPRESSION_DEFLATE)
	if packed.is_empty() or packed.size()>MAX_BYTES:return ""
	return JSON.stringify({"format":STORAGE_FORMAT,"bytes":raw.size(),"sha256":text.sha256_text(),"packed_sha256":packed.hex_encode().sha256_text(),"z":Marshalls.raw_to_base64(packed)})

func decode_slot(stored:String)->Dictionary:
	if stored.is_empty():return {"ok":true,"text":""}
	if stored.to_utf8_buffer().size()>MAX_STORED:return {"ok":false,"error":"storage_size"}
	# Previous explicitly saved R3 view envelope remains readable; actual
	# session validator, not this transport helper, owns game-state validity.
	if not stored.begins_with("{"):return {"ok":true,"text":stored} if valid_text(stored) else {"ok":false,"error":"storage_size"}
	var j:Variant=JSON.parse_string(stored)
	if not j is Dictionary or j.get("format","")!=STORAGE_FORMAT:
		return {"ok":true,"text":stored} if valid_text(stored) else {"ok":false,"error":"storage_invalid"}
	if j.size()!=5 or not j.has("bytes") or not j.has("sha256") or not j.has("packed_sha256") or not j.has("z") or not j.sha256 is String or not j.packed_sha256 is String or not j.z is String:
		return {"ok":false,"error":"storage_invalid"}
	if not (j.bytes is float or j.bytes is int) or not is_finite(j.bytes) or floor(j.bytes)!=j.bytes or j.bytes<1 or j.bytes>MAX_BYTES:
		return {"ok":false,"error":"storage_size"}
	var zipped:=Marshalls.base64_to_raw(j.z)
	if zipped.is_empty() or zipped.size()>MAX_BYTES or Marshalls.raw_to_base64(zipped)!=j.z or zipped.hex_encode().sha256_text()!=j.packed_sha256:return {"ok":false,"error":"storage_invalid"}
	var raw:=zipped.decompress(int(j.bytes),FileAccess.COMPRESSION_DEFLATE)
	if raw.size()!=int(j.bytes):return {"ok":false,"error":"storage_invalid"}
	var text:=raw.get_string_from_utf8()
	if text.to_utf8_buffer()!=raw or text.sha256_text()!=j.sha256:return {"ok":false,"error":"storage_checksum"}
	return {"ok":true,"text":text}

# Explicit immutable new-renderer host namespace, default legacy unchanged.
# This is only the native game slot's Web storage key; no Storage prototype
# rewriting, enumeration, reading other app data or automatic migration.
func _web_slot_key()->String:
	var mode:Variant=JavaScriptBridge.eval("(function(){try{var h=window.ValleyCrownRenderBridge,g=Object.getOwnPropertyDescriptor(window,'ValleyCrownNewEngineSaveNamespace'),d=h&&Object.getOwnPropertyDescriptor(h,'save_namespace');if(!g&&!d)return 'legacy';return g&&d&&g.value==='vc-three-v1'&&d.value===g.value&&g.writable===false&&g.configurable===false&&d.writable===false&&d.configurable===false?'three':'hold';}catch(e){return 'hold';}})()",true)
	var key:String=slot_key()
	if mode=="legacy":return key
	if mode=="three" and key.begins_with("valley-crown.realm.session."):
		return "valley-crown.three.v1."+key.substr("valley-crown.".length())
	return ""

func read_slot()->Dictionary:
	if recovery and (variant or combat or highlands):return {"ok":false,"error":"slot_conflict"}
	if OS.has_feature("web"):
		var key:String=_web_slot_key()
		if key.is_empty():return {"ok":false,"error":"save_namespace_invalid"}
		var reply:Variant=JavaScriptBridge.eval("(function(){try{var v=localStorage.getItem("+JSON.stringify(key)+");return JSON.stringify({ok:true,text:v||''});}catch(e){return JSON.stringify({ok:false,error:'storage_unavailable'});}})()",true)
		var result:=_web_result(reply)
		return decode_slot(result.text) if result.ok else result
	if not FileAccess.file_exists(slot_path()):return {"ok":true,"text":""}
	var file:=FileAccess.open(slot_path(),FileAccess.READ)
	if file==null:return {"ok":false,"error":"storage_unavailable"}
	if file.get_length()>MAX_STORED:
		file.close();return {"ok":false,"error":"storage_size"}
	var text:=file.get_as_text()
	file.close()
	return decode_slot(text)

func _web_result(value:Variant)->Dictionary:
	if not value is String:return {"ok":false,"error":"storage_unavailable"}
	var j:Variant=JSON.parse_string(value)
	if not j is Dictionary or not j.has("ok") or not j.ok is bool:return {"ok":false,"error":"storage_unavailable"}
	if not j.ok:return {"ok":false,"error":"storage_unavailable"}
	if not j.has("text") or not j.text is String or j.text.to_utf8_buffer().size()>MAX_STORED:return {"ok":false,"error":"storage_size"}
	return {"ok":true,"text":j.text}

func write_slot(text:String)->Dictionary:
	if recovery and (variant or combat or highlands):return {"ok":false,"error":"slot_conflict"}
	if not valid_text(text):return {"ok":false,"error":"storage_size"}
	var stored:=encode_slot(text)
	if stored.is_empty() or stored.to_utf8_buffer().size()>MAX_STORED:return {"ok":false,"error":"storage_size"}
	if OS.has_feature("web"):
		# Key fixed; JSON encoding makes the payload a JS string literal, not code.
		# setItem is an all-or-nothing browser storage operation on quota failure.
		var key:String=_web_slot_key()
		if key.is_empty():return {"ok":false,"error":"save_namespace_invalid"}
		var code:="(function(){try{var k="+JSON.stringify(key)+",v="+JSON.stringify(stored)+";localStorage.setItem(k,v);return JSON.stringify({ok:true,text:localStorage.getItem(k)||''});}catch(e){return JSON.stringify({ok:false,error:'storage_unavailable'});}})()"
		var result:=_web_result(JavaScriptBridge.eval(code,true))
		return {"ok":true} if result.ok and result.text==stored else {"ok":false,"error":"storage_unavailable"}
	var temp:=FileAccess.open(slot_tmp(),FileAccess.WRITE)
	if temp==null:return {"ok":false,"error":"storage_unavailable"}
	temp.store_string(stored);temp.flush()
	var error:=temp.get_error();temp.close()
	if error!=OK or FileAccess.get_file_as_string(slot_tmp())!=stored:return {"ok":false,"error":"storage_write"}
	# Same-directory atomic rename; no removal of the existing valid slot.
	var moved:=DirAccess.rename_absolute(ProjectSettings.globalize_path(slot_tmp()),ProjectSettings.globalize_path(slot_path()))
	if moved!=OK:return {"ok":false,"error":"storage_write"}
	var read:=read_slot()
	return {"ok":true} if read.ok and read.text==text else {"ok":false,"error":"storage_readback"}
