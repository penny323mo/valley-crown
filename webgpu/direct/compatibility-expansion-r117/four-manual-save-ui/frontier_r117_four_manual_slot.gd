extends RefCounted
## Independent create-only local slot. No networking, old keys, automatic
## saves, existing slot overwrite or game-state application. Only an explicit
## future Save control may call save_explicit; not yet wired into R116 view.
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const ViewCodec=preload("res://frontier_r117_four_view_checkpoint.gd")
const Transport=preload("res://frontier_realm_save_slot.gd")
const PREFIX="valley-crown.realm.session.four-r117-private.v1."
const DIRECTORY="user://realm-session-four-r117-private-v1"
const SUFFIX=".json"
const MAX_SLOTS=8
func fail(why:String)->Dictionary:return {"ok":false,"error":why}
func valid_id(id:String)->bool:
	if id.length()!=32:return false
	for c:String in id:
		if not c in "0123456789abcdef":return false
	return true
func _web_reply(raw:Variant)->Dictionary:
	if not raw is String:return fail("storage_unavailable")
	var v:Variant=JSON.parse_string(raw)
	if not v is Dictionary or not v.get("ok",false) is bool:return fail("storage_unavailable")
	return v
func _key(id:String)->String:return PREFIX+id
func _path(id:String)->String:return DIRECTORY+"/"+id+SUFFIX

func list_ids()->Dictionary:
	# Read only names matching this exact new namespace. No old slot values
	# or unrelated app storage are read. Invalid or excess entries fail closed.
	var ids:Array=[]
	if OS.has_feature("web"):
		var js:="(function(){try{var p="+JSON.stringify(PREFIX)+",ids=[];for(var i=0;i<localStorage.length;i++){var k=localStorage.key(i);if(k&&k.indexOf(p)===0)ids.push(k.slice(p.length));}return JSON.stringify({ok:true,ids:ids});}catch(e){return JSON.stringify({ok:false,error:'storage_unavailable'});}})()"
		var result:=_web_reply(JavaScriptBridge.eval(js,true))
		if not result.get("ok",false) or not result.get("ids") is Array:return fail("storage_unavailable")
		ids=result.ids
	else:
		if not DirAccess.dir_exists_absolute(ProjectSettings.globalize_path(DIRECTORY)):return {"ok":true,"ids":[]}
		var dir:=DirAccess.open(DIRECTORY)
		if dir==null:return fail("storage_unavailable")
		for file:String in dir.get_files():
			if file.ends_with(SUFFIX):ids.append(file.trim_suffix(SUFFIX))
	if ids.size()>MAX_SLOTS or not ids.all(func(id):return id is String and valid_id(id)):return fail("storage_slot_namespace")
	ids.sort()
	return {"ok":true,"ids":ids}

func _read_stored(id:String)->Dictionary:
	if not valid_id(id):return fail("storage_slot_id")
	if OS.has_feature("web"):
		var js:="(function(){try{var v=localStorage.getItem("+JSON.stringify(_key(id))+");return JSON.stringify({ok:true,found:v!==null,text:v||''});}catch(e){return JSON.stringify({ok:false,error:'storage_unavailable'});}})()"
		return _web_reply(JavaScriptBridge.eval(js,true))
	if not FileAccess.file_exists(_path(id)):return {"ok":true,"found":false,"text":""}
	var f:=FileAccess.open(_path(id),FileAccess.READ)
	if f==null:return fail("storage_unavailable")
	if f.get_length()>Transport.MAX_STORED:f.close();return fail("storage_size")
	var stored:String=f.get_as_text();f.close()
	return {"ok":true,"found":true,"text":stored}

func read_verified(id:String)->Dictionary:
	var got:=_read_stored(id)
	if not got.get("ok",false) or not got.get("found",false):return fail(got.get("error","storage_missing"))
	if not got.get("text") is String or got.text.to_utf8_buffer().size()>Transport.MAX_STORED:return fail("storage_size")
	var meta:Variant=JSON.parse_string(got.text)
	if not meta is Dictionary or meta.get("format","")!=Transport.STORAGE_FORMAT:return fail("storage_exact_transport")
	var raw:Dictionary=Transport.new().decode_slot(got.text)
	if not raw.ok:return fail(raw.error)
	var result:Dictionary=ViewCodec.new().decode(raw.text)
	if not result.ok:return fail(result.error)
	return {"ok":true,"id":id,"text":raw.text,"sha256":raw.text.sha256_text(),"tick":result.model.ticks,"payload":result}

func _create(id:String,stored:String)->Dictionary:
	if not valid_id(id) or stored.is_empty() or stored.to_utf8_buffer().size()>Transport.MAX_STORED:return fail("storage_size")
	if OS.has_feature("web"):
		# Fixed new prefix + cryptographic random ID. No compare-and-swap claim:
		# an occupied key rejects; independent random IDs avoid routine conflicts.
		var js:="(function(){try{var k="+JSON.stringify(_key(id))+",v="+JSON.stringify(stored)+",p="+JSON.stringify(PREFIX)+",n=0;for(var i=0;i<localStorage.length;i++){var q=localStorage.key(i);if(q&&q.indexOf(p)===0)n++;}if(n>=8||localStorage.getItem(k)!==null)return JSON.stringify({ok:false,error:'storage_full_or_exists'});localStorage.setItem(k,v);return JSON.stringify({ok:localStorage.getItem(k)===v,error:'storage_readback'});}catch(e){return JSON.stringify({ok:false,error:'storage_quota_or_unavailable'});}})()"
		var w:=_web_reply(JavaScriptBridge.eval(js,true))
		return {"ok":true} if w.get("ok",false) else fail(w.get("error","storage_unavailable"))
	var dir_path:=ProjectSettings.globalize_path(DIRECTORY)
	if DirAccess.make_dir_recursive_absolute(dir_path)!=OK and not DirAccess.dir_exists_absolute(dir_path):return fail("storage_unavailable")
	var final_path:=_path(id);var temp:=DIRECTORY+"/"+id+".tmp"
	if FileAccess.file_exists(final_path) or FileAccess.file_exists(temp):return fail("storage_exists")
	var f:=FileAccess.open(temp,FileAccess.WRITE)
	if f==null:return fail("storage_unavailable")
	f.store_string(stored);f.flush();var err:=f.get_error();f.close()
	if err!=OK or FileAccess.get_file_as_string(temp)!=stored or FileAccess.file_exists(final_path):return fail("storage_write")
	if DirAccess.rename_absolute(ProjectSettings.globalize_path(temp),ProjectSettings.globalize_path(final_path))!=OK:return fail("storage_write")
	return {"ok":true}
func save_explicit(v)->Dictionary:
	# Future button calls once, only while actual native game is paused.
	# No timer, automatic save, raw caller text, model/AI-only envelope.
	if not is_instance_valid(v) or not ViewCodec.new().stable(v):return fail("save_pause_required")
	var prior:=list_ids()
	if not prior.ok:return fail(prior.error)
	if prior.ids.size()>=MAX_SLOTS:return fail("storage_full")
	var capture:Dictionary=ViewCodec.new().capture(v)
	if not capture.ok:return fail(capture.error)
	if not Scope.active_view(v) or not v.match_paused or v.sim.get_instance_id()!=capture.model_id or v.sim.ticks!=capture.tick:return fail("save_changed_boundary")
	var stored:String=Transport.new().encode_slot(capture.text)
	if stored.is_empty():return fail("storage_size")
	var id:String=Crypto.new().generate_random_bytes(16).hex_encode()
	if not valid_id(id):return fail("storage_random_id")
	var made:=_create(id,stored)
	if not made.ok:return fail(made.error)
	var checked:=read_verified(id)
	if not checked.ok or checked.text!=capture.text:return fail("storage_readback")
	return {"ok":true,"id":id,"tick":checked.tick,"sha256":checked.sha256,"view_ui_qualified":false}
