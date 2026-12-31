extends RefCounted
## Isolated V8 explicit save/continue flow. No old slot, automatic save,
## world mutation or older version witness reuse.
const Scope8=preload("res://frontier_compact_v8_scope.gd")
const View8=preload("res://frontier_compact_v8_view_checkpoint.gd")
const Slot8=preload("res://frontier_compact_v8_slot.gd")
var slots:Dictionary={2:Slot8.new(2),4:Slot8.new(4),6:Slot8.new(6)}

func explicit_save(view)->Dictionary:
	if not Scope8.live_view(view):return {"ok":false,"error":"compact_v8_explicit_scope"}
	var count:int=view.sim.players.size()
	if not slots.has(count):return {"ok":false,"error":"compact_v8_count"}
	var captured:Dictionary=View8.new().capture(view)
	if not captured.get("ok",false):return captured
	# Re-decode authoritative full V8 payload before atomic write.
	# No V5 witness, stale cache or permission to overwrite old bytes.
	return slots[count].write_slot(captured.text)

# This is an unverified presence hint for the selector only. It checks
# exact canonical transport and header, not model/controller/fog semantics.
# Never use it to authorize application or overwrite.
func continue_hint(count:int)->Dictionary:
	if not Scope8.enabled() or not slots.has(count):return {}
	var raw:Dictionary=slots[count].read_slot()
	if not raw.get("ok",false) or not raw.get("text","") is String or raw.text.is_empty():return {}
	return {"count":count,"sha":raw.text.sha256_text(),"verified":false}
func verified_descriptor(count:int)->Dictionary:
	if not Scope8.enabled() or not slots.has(count):return {"ok":false,"error":"compact_v8_private_gate_or_count"}
	return slots[count].read_verified()

func _expected(expected_sha:String)->bool:
	return expected_sha.length()==64 and expected_sha.is_valid_hex_number(false) and expected_sha==expected_sha.to_lower()

func still_selected(count:int,expected_sha:String)->bool:
	# Call immediately after asynchronous title-resource teardown, prior to
	# applying a private already decoded candidate. No live scene mutation.
	if not Scope8.enabled() or not slots.has(count) or not _expected(expected_sha):return false
	var raw:Dictionary=slots[count].read_slot()
	return raw.get("ok",false) and raw.get("text","") is String and not raw.text.is_empty() and raw.text.sha256_text()==expected_sha

func prepare_load(count:int,expected_sha:String)->Dictionary:
	if not Scope8.enabled() or not slots.has(count) or not _expected(expected_sha):return {"ok":false,"error":"compact_v8_load_scope"}
	var selected=slots[count]
	var raw:Dictionary=selected.read_slot()
	if not raw.get("ok",false) or not raw.get("text","") is String or raw.text.is_empty() or raw.text.sha256_text()!=expected_sha:return {"ok":false,"error":"compact_v8_stale_or_invalid"}
	var checked:Dictionary=View8.new().decode(raw.text)
	if not selected._valid_payload(checked):return {"ok":false,"error":"compact_v8_payload"}
	return checked
