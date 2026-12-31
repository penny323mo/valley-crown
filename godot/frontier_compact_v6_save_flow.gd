extends RefCounted
## Isolated V6 explicit save/continue flow. No old slot, automatic save,
## world mutation or older version witness reuse.
const Witness=preload("res://frontier_compact_v6_save_witness.gd")
const FastModel=preload("res://frontier_compact_v6_match_witness.gd")
const FastView=preload("res://frontier_compact_v6_view_witness.gd")
const Scope6=preload("res://frontier_compact_v6_scope.gd")
const View6=preload("res://frontier_compact_v6_view_checkpoint.gd")
const Slot6=preload("res://frontier_compact_v6_slot.gd")
var slots:Dictionary={2:Slot6.new(2),4:Slot6.new(4),6:Slot6.new(6)}

func explicit_save(view)->Dictionary:
	if not Witness.typed_live(view) or not Scope6.live_view(view):return {"ok":false,"error":"compact_v6_explicit_scope"}
	var count:int=view.sim.players.size()
	if not slots.has(count):return {"ok":false,"error":"compact_v6_count"}
	var tx=Witness.new()
	if not tx.bind(view):tx.close();return {"ok":false,"error":"compact_v6_witness_bind"}
	var captured:Dictionary=FastView.new()._capture(view,tx)
	if not captured.get("ok",false):FastModel.forget(tx);tx.close();return captured
	var result:Dictionary=slots[count]._write_slot(captured.text,tx)
	FastModel.forget(tx);tx.close()
	return result

# This is an unverified presence hint for the selector only. It checks
# exact canonical transport and header, not model/controller/fog semantics.
# Never use it to authorize application or overwrite.
func continue_hint(count:int)->Dictionary:
	if not Scope6.enabled() or not slots.has(count):return {}
	var raw:Dictionary=slots[count].read_slot()
	if not raw.get("ok",false) or not raw.get("text","") is String or raw.text.is_empty():return {}
	return {"count":count,"sha":raw.text.sha256_text(),"verified":false}
func verified_descriptor(count:int)->Dictionary:
	if not Scope6.enabled() or not slots.has(count):return {"ok":false,"error":"compact_v6_private_gate_or_count"}
	return slots[count].read_verified()

func _expected(expected_sha:String)->bool:
	return expected_sha.length()==64 and expected_sha.is_valid_hex_number(false) and expected_sha==expected_sha.to_lower()

func still_selected(count:int,expected_sha:String)->bool:
	# Call immediately after asynchronous title-resource teardown, prior to
	# applying a private already decoded candidate. No live scene mutation.
	if not Scope6.enabled() or not slots.has(count) or not _expected(expected_sha):return false
	var raw:Dictionary=slots[count].read_slot()
	return raw.get("ok",false) and raw.get("text","") is String and not raw.text.is_empty() and raw.text.sha256_text()==expected_sha

func prepare_load(count:int,expected_sha:String)->Dictionary:
	if not Scope6.enabled() or not slots.has(count) or not _expected(expected_sha):return {"ok":false,"error":"compact_v6_load_scope"}
	var selected=slots[count]
	var raw:Dictionary=selected.read_slot()
	if not raw.get("ok",false) or not raw.get("text","") is String or raw.text.is_empty() or raw.text.sha256_text()!=expected_sha:return {"ok":false,"error":"compact_v6_stale_or_invalid"}
	var checked:Dictionary=View6.new().decode(raw.text)
	if not selected._valid_payload(checked):return {"ok":false,"error":"compact_v6_payload"}
	return checked
