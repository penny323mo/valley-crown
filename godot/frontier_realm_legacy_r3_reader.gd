extends RefCounted
## Read-only old-slot transport. Title may validate the old slot to decide
## whether an explicit Import action exists, but no conversion or view
## mutation occurs before the player chooses that action. Never writes slots.
const Transport=preload("res://frontier_realm_save_slot.gd")
const IMPORT_PATH:="res://frontier_realm_r3_import.gd"
const OLD_VIEW_PATH:="res://r3_frozen/frontier_realm_view_checkpoint.gd"
const OLD_KEY:="valley-crown.realm.session.r3.v1"
const OLD_PATH:="user://realm-session-r3-v1.json"
func has_valid_r3()->bool:
	var raw:=_read_old()
	if not raw.ok or raw.text.is_empty():return false
	# Lazy old source load only if bytes exist. Strict old validation
	# authorizes presence; never creates a new R4 candidate at this point.
	var old:Script=load(OLD_VIEW_PATH)
	return old!=null and old.new().decode(raw.text).get("ok",false)
func prepare_explicit_import()->Dictionary:
	var raw:=_read_old()
	if not raw.ok:return raw
	if raw.text.is_empty():return {"ok":false,"error":"no_previous_r3_save"}
	var importer:Script=load(IMPORT_PATH)
	if importer==null:return {"ok":false,"error":"import_unavailable"}
	return importer.new().import_r3_view(raw.text)
func _read_old()->Dictionary:
	var transport:=Transport.new()
	if OS.has_feature("web"):
		var reply:Variant=JavaScriptBridge.eval("(function(){try{var v=localStorage.getItem("+JSON.stringify(OLD_KEY)+");return JSON.stringify({ok:true,text:v||''});}catch(e){return JSON.stringify({ok:false,error:'storage_unavailable'});}})()",true)
		var result:=transport._web_result(reply)
		return transport.decode_slot(result.text) if result.ok else result
	if not FileAccess.file_exists(OLD_PATH):return {"ok":true,"text":""}
	var file:=FileAccess.open(OLD_PATH,FileAccess.READ)
	if file==null:return {"ok":false,"error":"storage_unavailable"}
	if file.get_length()>Transport.MAX_STORED:
		file.close();return {"ok":false,"error":"storage_size"}
	var text:=file.get_as_text()
	file.close()
	return transport.decode_slot(text)
