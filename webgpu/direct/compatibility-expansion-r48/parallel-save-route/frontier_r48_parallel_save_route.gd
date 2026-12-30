extends Node
## R48 independent candidate route. The child is the EXACT R46 view, not a
## subclass. The existing fresh-only scene and all older routes stay untouched.
## No storage access or scene mount until an independently qualified build.
const RouteProfile="vc-r48-parallel-save-six/1"
const QUALIFICATION_SHA256=""
const Scope=preload("res://frontier_r46_parallel_fronts_scope.gd")
const Scene=preload("res://frontier_r46_parallel_fronts_view.tscn")
const Slot=preload("res://frontier_r47_parallel_slot_candidate.gd")
const RestoreMount=preload("res://frontier_r48_parallel_restore_mount.gd")
const View=preload("res://frontier_r47_parallel_view_checkpoint_candidate.gd")
const Pinned=preload("res://frontier_r47_parallel_save_source_pins.gd")
const MAX_REPLY:=Slot.MAX_STORED+4096
var view
var bridge:JavaScriptObject
var pending_callback:JavaScriptObject
var pending_token:Dictionary={}
var busy:=false
var status:Label
var save_button:Button
var continue_button:Button
var confirm:ConfirmationDialog

func _ready():
	var overlay:=CanvasLayer.new()
	overlay.layer=100
	add_child(overlay)
	var box:=VBoxContainer.new()
	overlay.add_child(box)
	box.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	box.offset_left=-300
	box.offset_right=-16
	box.offset_top=100
	status=Label.new()
	status.text="存檔候選｜尚未驗證"
	box.add_child(status)
	if not _qualified():return
	# Native canvas only: never mount the R46 Web profile in this distinct
	# candidate route or expose the old bridge's native game commands.
	bridge=JavaScriptBridge.get_interface("ValleyCrownParallelSaveR48")
	if bridge==null or bridge.profile!=RouteProfile or bridge.source!=Pinned.SOURCE_BUNDLE_SHA256 or bridge.qualification!=QUALIFICATION_SHA256:return
	view=Scene.instantiate()
	add_child(view)
	if is_instance_valid(view.web_readback_timer):view.web_readback_timer.stop()
	save_button=Button.new();save_button.text="手動儲存";box.add_child(save_button);save_button.pressed.connect(_request_save)
	continue_button=Button.new();continue_button.text="繼續獨立戰局";box.add_child(continue_button);continue_button.pressed.connect(_request_continue)
	confirm=ConfirmationDialog.new();confirm.title="霧谷王旗｜獨立存檔";overlay.add_child(confirm)
	confirm.confirmed.connect(_confirm_action)
	confirm.canceled.connect(func():pending_token.clear())
	status.text="只讀寫此六人地圖的獨立存檔"
	
func _qualified()->bool:
	# No query flag, URL toggle, public host flag or runtime enable switch.
	# Future reviewed build must replace this exact source pin together with
	# the JS pin after native codec/restore and actual browser CAS proofs.
	return OS.has_feature("web") and QUALIFICATION_SHA256.length()==64 and QUALIFICATION_SHA256.is_valid_hex_number(false)

func _process(_delta:float):
	if not is_instance_valid(save_button):return
	var blocked:bool=busy or not pending_token.is_empty()
	save_button.visible=_live_paused()
	save_button.disabled=blocked or not save_button.visible
	continue_button.visible=_title()
	continue_button.disabled=blocked or not continue_button.visible

func _title()->bool:
	return _qualified() and Scope.scene(view) and view.title_active and not view.transition_pending and not view.lab_new_pending and not view.staff_overview
func _live_paused()->bool:
	return _qualified() and Scope.active_view(view) and view.match_paused and not view.lab_new_pending and view.session_seed==6 and view.sim.winner<0 and view.sim._live(0)
func _identity()->Dictionary:
	if not _live_paused():return {}
	return {"view":view.get_instance_id(),"model":view.sim.get_instance_id(),"bot":view.bots.get_instance_id(),"tick":view.sim.ticks}
func _same_live(t:Dictionary)->bool:
	return not t.get("identity",{}).is_empty() and _identity()==t.identity
func _exact_record(r:Dictionary)->bool:
	if not r.get("ok",false) or not r.get("stored") is String or not r.get("sha") is String or not r.get("empty") is bool:return false
	if r.empty:return r.stored=="" and r.sha==""
	return r.stored.to_utf8_buffer().size()<=Slot.MAX_STORED and r.sha==r.stored.sha256_text() and not r.stored.is_empty()

func _call_slot(op:String,expected:String,stored:String,callback:Callable):
	if busy or not _qualified() or bridge==null:return
	busy=true
	pending_callback=JavaScriptBridge.create_callback(func(args):
		busy=false
		# Bridge uses JSON.stringify and passes one complete response.
		var parsed:Variant=null
		if args.size()==1 and args[0] is String and args[0].to_utf8_buffer().size()<=MAX_REPLY:parsed=JSON.parse_string(args[0])
		callback.call(parsed if parsed is Dictionary else {"ok":false,"error":"bridge_invalid_reply"})
	)
	if bridge.request(op,expected,stored,pending_callback)!=true:
		busy=false;status.text="存檔介面未能使用；無改動"

func _request_save():
	if busy or not _live_paused() or not pending_token.is_empty():return
	var identity:=_identity()
	_call_slot("read","","",func(r):
		if _identity()!=identity or not _exact_record(r):status.text="戰局或存檔已改變；無寫入";return
		# A malformed or legacy payload at this key is not overwriteable.
		if not r.empty and not Slot.new().decode_verified(r.stored).ok:status.text="存檔損壞或不相容；原資料保留";return
		pending_token={"type":"save","identity":identity,"expected":r.sha}
		confirm.dialog_text="確認覆蓋此六人存檔？" if not r.empty else "確認建立此六人存檔？"
		confirm.popup_centered()
	)

func _request_continue():
	if busy or not _title() or not pending_token.is_empty():return
	_call_slot("read","","",func(r):
		if not _title() or not _exact_record(r) or r.empty:status.text="暫無可讀取的獨立存檔";return
		if not Slot.new().decode_verified(r.stored).ok:status.text="存檔損壞或不相容；原資料保留";return
		pending_token={"type":"load","expected":r.sha}
		confirm.dialog_text="確認繼續此六人戰局？"
		confirm.popup_centered()
	)

func _confirm_action():
	var token:=pending_token.duplicate(true)
	pending_token.clear()
	if busy or token.is_empty():return
	if token.type=="save" and _same_live(token):
		# Capture exactly one paused authoritative native snapshot. The
		# browser sees only a verified packed transport, never arbitrary JSON.
		var captured:Dictionary=View.new().capture(view)
		if not captured.ok:status.text="原生狀態未能驗證；無寫入";return
		var packed:Dictionary=Slot.new().encode_verified(captured.text)
		if not packed.ok or not _same_live(token):status.text="存檔未通過驗證；無寫入";return
		var intended:String=packed.text.sha256_text()
		_call_slot("commit",token.expected,packed.text,func(r):
			if r.get("ok",false) and r.get("sha","")==intended:status.text="已儲存｜刻 "+str(token.identity.tick)
			else:status.text="未能確認儲存；請重新查閱"
		)
	elif token.type=="load" and _title():
		# Re-read exact immutable bytes after the explicit user confirmation;
		# loading never touches the slot and refuses a changed digest.
		_call_slot("read","","",func(r):
			if not _title() or not _exact_record(r) or r.empty or r.sha!=token.expected:status.text="存檔已改變；無讀取";return
			if not RestoreMount.restore_from_transport(view,r.stored):status.text="續局未通過驗證；原存檔保留";return
			status.text="已讀取｜刻 "+str(view.sim.ticks)
		)

