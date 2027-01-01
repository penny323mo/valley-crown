extends RefCounted
## Independent native Six create-only local slots; no old four/legacy namespace.
## No networking, automatic save, existing record overwrite or Web path.
const Scope=preload("res://frontier_r46_parallel_fronts_scope.gd")
const ViewCodec=preload("res://frontier_native_six_view_checkpoint.gd")
const Transport=preload("res://frontier_realm_save_slot.gd")
const PREFIX="valley-crown.realm.session.six-r102-native.v1."
const DIRECTORY="user://realm-session-six-r102-native-v1"
const SUFFIX=".json"
const MAX_SLOTS=8
# Isolated prototype storage profile; never infer directory from record bytes.
const LARGE_PREFIX="valley-crown.realm.session.large-six-389-native.v1."
const LARGE_DIRECTORY="user://realm-session-large-six-389-native-v1"
const PRACTICE_DIRECTORY="user://realm-session-six-r102-practice-native-v1"
var _large_profile:=false
var _practice_profile:=false
func _init(large_profile:bool=false,practice_profile:bool=false):
	_large_profile=large_profile
	_practice_profile=practice_profile
func _directory()->String:return PRACTICE_DIRECTORY if _practice_profile else (LARGE_DIRECTORY if _large_profile else DIRECTORY)
func _codec():return ViewCodec.new(_large_profile,_practice_profile)
func _native_enabled()->bool:return _codec()._native_enabled()
func fail(why:String)->Dictionary:return {"ok":false,"error":why}
func valid_id(id:String)->bool:
	if id.length()!=32:return false
	for c:String in id:
		if not c in "0123456789abcdef":return false
	return true
func _path(id:String)->String:return _directory()+"/"+id+SUFFIX

func list_ids()->Dictionary:
	if not _native_enabled():return fail("six_native_gate")
	var ids:Array=[]
	if not DirAccess.dir_exists_absolute(ProjectSettings.globalize_path(_directory())):return {"ok":true,"ids":[]}
	var dir:=DirAccess.open(_directory())
	if dir==null:return fail("storage_unavailable")
	for file:String in dir.get_files():
		if file.ends_with(SUFFIX):ids.append(file.trim_suffix(SUFFIX))
	if ids.size()>MAX_SLOTS or not ids.all(func(id):return id is String and valid_id(id)):return fail("storage_slot_namespace")
	ids.sort()
	return {"ok":true,"ids":ids}

func _read_stored(id:String)->Dictionary:
	if not valid_id(id):return fail("storage_slot_id")
	if not _native_enabled():return fail("six_native_gate")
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
	var result:Dictionary=_codec().decode(raw.text)
	if not result.ok:return fail(result.error)
	return {"ok":true,"id":id,"text":raw.text,"sha256":raw.text.sha256_text(),"tick":result.model.ticks,"payload":result}

func _create(id:String,stored:String)->Dictionary:
	if not valid_id(id) or stored.is_empty() or stored.to_utf8_buffer().size()>Transport.MAX_STORED:return fail("storage_size")
	if not _native_enabled():return fail("six_native_gate")
	var ids:=list_ids()
	if not ids.ok or ids.ids.size()>=MAX_SLOTS:return fail("storage_full")
	var dir_path:=ProjectSettings.globalize_path(_directory())
	if DirAccess.make_dir_recursive_absolute(dir_path)!=OK and not DirAccess.dir_exists_absolute(dir_path):return fail("storage_unavailable")
	var final_path:=_path(id);var temp:=_directory()+"/"+id+".tmp"
	if FileAccess.file_exists(final_path) or FileAccess.file_exists(temp):return fail("storage_exists")
	var f:=FileAccess.open(temp,FileAccess.WRITE)
	if f==null:return fail("storage_unavailable")
	f.store_string(stored);f.flush();var err:=f.get_error();f.close()
	if err!=OK or FileAccess.get_file_as_string(temp)!=stored or FileAccess.file_exists(final_path):return fail("storage_write")
	if DirAccess.rename_absolute(ProjectSettings.globalize_path(temp),ProjectSettings.globalize_path(final_path))!=OK:return fail("storage_write")
	return {"ok":true}
func save_explicit(v)->Dictionary:
	# Actual explicit native pause button only.
	# No timer, automatic save, raw caller text, model/AI-only envelope.
	if not is_instance_valid(v) or not _codec().stable(v):return fail("save_pause_required")
	var prior:=list_ids()
	if not prior.ok:return fail(prior.error)
	if prior.ids.size()>=MAX_SLOTS:return fail("storage_full")
	var capture:Dictionary=_codec().capture(v)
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
	if _practice_profile:return {"ok":true,"id":id,"tick":checked.tick,"sha256":checked.sha256,"native_six_slot":false,"native_practice_six_slot":true}
	return {"ok":true,"id":id,"tick":checked.tick,"sha256":checked.sha256,"native_six_slot":false,"native_large_six_slot":true} if _large_profile else {"ok":true,"id":id,"tick":checked.tick,"sha256":checked.sha256,"native_six_slot":false}
