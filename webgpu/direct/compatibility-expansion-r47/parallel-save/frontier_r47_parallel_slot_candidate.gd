extends RefCounted
## Reserved future namespace only. Never inherits the legacy I/O class;
## no FileAccess.open, JavaScriptBridge, localStorage, or DirAccess calls.
## Actual storage/restore route is deliberately unavailable by default.
const ParallelScope=preload("res://frontier_r46_parallel_fronts_scope.gd")
const ViewCodec=preload("res://frontier_r47_parallel_view_checkpoint_candidate.gd")
const Pinned=preload("res://frontier_r47_parallel_save_source_pins.gd")
const SLOT_FORMAT="valley-crown-slot-parallel-fronts-6p-candidate-zlib-v1"
const MAX_BYTES:=8*1024*1024
const MAX_STORED:=MAX_BYTES
const STORAGE_QUALIFIED:=false

func slot_key()->String:return ParallelScope.FUTURE_SLOT_KEY
func slot_path()->String:return ParallelScope.FUTURE_SLOT_PATH
func slot_tmp()->String:return ParallelScope.FUTURE_SLOT_TMP
func read_slot()->Dictionary:return {"ok":false,"error":"parallel_storage_not_qualified"}
func read_verified()->Dictionary:return {"ok":false,"error":"parallel_storage_not_qualified"}
func write_slot(_text:String)->Dictionary:return {"ok":false,"error":"parallel_storage_not_qualified"}

# These are explicit offline in-memory codec entry points only. No write to
# the reserved namespace, implicit migration, or model installation.
func encode_verified(text:String)->Dictionary:
	if text.is_empty() or text.to_utf8_buffer().size()>MAX_BYTES:return {"ok":false,"error":"parallel_slot_size"}
	var decoded:Dictionary=ViewCodec.new().decode(text)
	if not decoded.ok or not ParallelScope.controller(decoded.get("model"),decoded.get("bot")):return {"ok":false,"error":"parallel_slot_view_payload"}
	var raw:=text.to_utf8_buffer()
	var packed:=raw.compress(FileAccess.COMPRESSION_DEFLATE)
	if packed.is_empty() or packed.size()>MAX_BYTES:return {"ok":false,"error":"parallel_slot_compress"}
	var storage:=JSON.stringify({"format":SLOT_FORMAT,"source":Pinned.SOURCE_BUNDLE_SHA256,"bytes":raw.size(),"sha256":text.sha256_text(),"packed_sha256":packed.hex_encode().sha256_text(),"z":Marshalls.raw_to_base64(packed)})
	if storage.to_utf8_buffer().size()>MAX_STORED:return {"ok":false,"error":"parallel_slot_storage_size"}
	return {"ok":true,"text":storage}
func decode_verified(stored:String)->Dictionary:
	if stored.is_empty() or stored.to_utf8_buffer().size()>MAX_STORED:return {"ok":false,"error":"parallel_slot_size"}
	# Storage metadata has only six flat keys. Strict shape before bounded
	# decompression; unlike old transport, no raw-text or old-format fallback.
	var parser:=JSON.new()
	if not ViewCodec.new().codec._json_safe(stored,4):return {"ok":false,"error":"parallel_slot_limits"}
	if parser.parse(stored)!=OK:return {"ok":false,"error":"parallel_slot_parse"}
	var e:Variant=parser.data
	if not e is Dictionary or e.size()!=6 or not ["format","source","bytes","sha256","packed_sha256","z"].all(func(k):return e.has(k)) or e.format!=SLOT_FORMAT or e.source!=Pinned.SOURCE_BUNDLE_SHA256 or not e.sha256 is String or not e.packed_sha256 is String or not e.z is String:return {"ok":false,"error":"parallel_slot_header"}
	if not (e.bytes is float or e.bytes is int) or not is_finite(e.bytes) or floor(e.bytes)!=e.bytes or e.bytes<1 or e.bytes>MAX_BYTES:return {"ok":false,"error":"parallel_slot_size"}
	var normalized:=JSON.stringify({"format":SLOT_FORMAT,"source":Pinned.SOURCE_BUNDLE_SHA256,"bytes":int(e.bytes),"sha256":e.sha256,"packed_sha256":e.packed_sha256,"z":e.z})
	if normalized!=stored:return {"ok":false,"error":"parallel_slot_noncanonical"}
	var packed:=Marshalls.base64_to_raw(e.z)
	if packed.is_empty() or packed.size()>MAX_BYTES or Marshalls.raw_to_base64(packed)!=e.z or packed.hex_encode().sha256_text()!=e.packed_sha256:return {"ok":false,"error":"parallel_slot_packed_checksum"}
	var raw:=packed.decompress(int(e.bytes),FileAccess.COMPRESSION_DEFLATE)
	if raw.size()!=int(e.bytes):return {"ok":false,"error":"parallel_slot_size"}
	var text:=raw.get_string_from_utf8()
	if text.to_utf8_buffer()!=raw or text.sha256_text()!=e.sha256:return {"ok":false,"error":"parallel_slot_raw_checksum"}
	var decoded:Dictionary=ViewCodec.new().decode(text)
	if not decoded.ok or not ParallelScope.controller(decoded.get("model"),decoded.get("bot")):return {"ok":false,"error":"parallel_slot_view_payload"}
	return {"ok":true,"text":text,"sha":text.sha256_text(),"decoded":decoded}
