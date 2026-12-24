extends RefCounted
## Private v2 codec/slot exercise only. No attachment to TeamView, title or pause.
## No migration, no old slot references, no automatic save or load.
const Layout=preload("res://frontier_realm_compact_v2_layout.gd")
const Codec=preload("res://frontier_compact_v2_view_checkpoint.gd")
const Slot=preload("res://frontier_compact_v2_slot.gd")
var slots:Dictionary={2:Slot.new(2),4:Slot.new(4),6:Slot.new(6)}
func explicit_save(view)->Dictionary:
	if not Layout.STORAGE_READY or view==null or not view.match_paused or view.title_active or view.staff_overview or view.realm_difficulty!="normal" or not Layout.valid_model(view.sim):return {"ok":false,"error":"compact_v2_explicit_scope"}
	var count:int=view.sim.players.size()
	if not slots.has(count):return {"ok":false,"error":"compact_v2_count"}
	var captured:Dictionary=Codec.new().capture(view)
	if not captured.get("ok",false):return captured
	# Baseline validate-and-write, intentionally no R105 transaction witness yet.
	return slots[count].write_slot(captured.text)
func verified_descriptor(count:int)->Dictionary:
	if not Layout.STORAGE_READY or not slots.has(count):return {"ok":false,"error":"compact_v2_private_gate_or_count"}
	return slots[count].read_verified()
func prepare_load(count:int,expected_sha:String)->Dictionary:
	if not Layout.STORAGE_READY or not slots.has(count) or expected_sha.length()!=64:return {"ok":false,"error":"compact_v2_load_scope"}
	var selected=slots[count]
	var raw:Dictionary=selected.read_slot()
	if not raw.get("ok",false) or not raw.get("text","") is String or raw.text.is_empty() or raw.text.sha256_text()!=expected_sha:return {"ok":false,"error":"compact_v2_stale_or_invalid"}
	var checked:Dictionary=Codec.new().decode(raw.text)
	if not selected._valid_payload(checked):return {"ok":false,"error":"compact_v2_payload"}
	# Private newly decoded model/controller/memory only; no live scene mutation.
	return checked
