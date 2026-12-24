extends RefCounted
## Connects the qualified view session with one explicit local user slot.
## Session helper retains validation authority; this class never parses model.
const Slot=preload("res://frontier_realm_save_slot.gd")
const DepotSlot=preload("res://frontier_realm_depot_slot.gd")
const ViewCodec=preload("res://frontier_realm_view_checkpoint.gd")
const MirrorSlot=preload("res://frontier_realm_mirror_slot.gd")
const FAST_MIRROR_SAVE_READY:=true
const FAST_CITY_SAVE_READY:=true
# Private synchronous save-only witness. No persistent cache, no user/load path.
class SaveTransaction extends RefCounted:
	const Layout=preload("res://frontier_realm_valley_layout.gd")
	var open:=true
	var scope:=""
	var identity:=""
	var count:=0
	var live
	var model
	var model_text:=""
	var model_payload:=""
	var session_text:=""
	var view_text:=""
	func valid_scope(g)->bool:
		if not open or g==null or g.players.size()!=count or g.map.mirror_layout_id!=identity:return false
		return g.map.mirror_team_layout() if scope=="mirror" else (scope=="city" and Layout.valid_identity(identity,count) and Layout.valid_model(g))
	func close():
		open=false;scope="";identity="";count=0;live=null;model=null;model_text="";model_payload="";session_text="";view_text=""
const Valley=preload("res://frontier_realm_valley_layout.gd")
const ValleySlot=preload("res://frontier_realm_valley_slot.gd")
const FAST_VALLEY_LOAD_READY:=true
var slot:=Slot.new()
var pattern_slot:=Slot.new(true)
var combat_slot:=Slot.new(false,true)
var highland_slot:=Slot.new(false,false,true)
var depot_slot:=DepotSlot.new()
var recovery_slot:=Slot.new(false,false,false,true)
var mirror_slot:=MirrorSlot.new()
var valley_slots:Dictionary={2:ValleySlot.new(2),4:ValleySlot.new(4),6:ValleySlot.new(6)}
func selected_slot(variant:bool,combat:bool=false,highlands:bool=false,depot:bool=false,recovery:bool=false):return recovery_slot if recovery else (depot_slot if depot else (highland_slot if highlands else (combat_slot if combat else (pattern_slot if variant else slot))))

func has_saved(variant:bool=false,combat:bool=false,highlands:bool=false,depot:bool=false,recovery:bool=false)->bool:
	if (highlands and (variant or combat or depot)) or (depot and (variant or combat)) or (recovery and (variant or combat or highlands or depot)):return false
	var result:Dictionary=selected_slot(variant,combat,highlands,depot,recovery).read_slot()
	if (depot or recovery) and result.ok and not result.text.is_empty():
		var env:Variant=JSON.parse_string(result.text)
		return env is Dictionary and env.get("format","")== (ViewCodec.RECOVERY_FORMAT if recovery else ViewCodec.DEPOT_FORMAT)
	if not result.ok or result.text.is_empty():return false
	var ordinary_env:Variant=JSON.parse_string(result.text)
	return ordinary_env is Dictionary and ordinary_env.get("format","") not in [ViewCodec.RECOVERY_FORMAT,ViewCodec.MIRROR_FORMAT,ViewCodec.VALLEY_FORMAT]

func save(view)->bool:
	if not view.match_paused or not is_instance_valid(view.pause_ui) or view.sim.map.mirror_team_layout() or Valley.is_identity(view.sim.map.mirror_layout_id):return false
	var captured:Dictionary=view.capture_realm_session()
	var ok:=false
	var recovery:bool=view.realm_difficulty=="recovery"
	if captured.get("ok",false) and captured.get("text") is String:
		var env:Variant=JSON.parse_string(captured.text)
		if env is Dictionary and (env.get("format","")==ViewCodec.RECOVERY_FORMAT)==recovery and (not recovery or (view.sim.map.resource_pattern==0 and not view.sim.production_hall_combat_enabled() and view.sim.map.landscape_profile=="plain" and not view.sim.forward_depot_enabled())):
			ok=selected_slot(view.sim.map.resource_pattern>0,view.sim.production_hall_combat_enabled(),view.sim.map.landscape_profile=="highlands",view.sim.forward_depot_enabled(),recovery).write_slot(captured.text).ok
	view.pause_ui.show_save_result(ok,has_saved(view.sim.map.resource_pattern>0,view.sim.production_hall_combat_enabled(),view.sim.map.landscape_profile=="highlands",view.sim.forward_depot_enabled(),recovery))
	return ok

func load_saved(view,variant:bool=false,combat:bool=false,highlands:bool=false,depot:bool=false,recovery:bool=false)->bool:
	if (highlands and (variant or combat or depot)) or (depot and (variant or combat)) or (recovery and (variant or combat or highlands or depot)):return false
	var result:Dictionary=selected_slot(variant,combat,highlands,depot,recovery).read_slot()
	if result.ok and not result.text.is_empty():
		var env:Variant=JSON.parse_string(result.text)
		if not env is Dictionary or env.get("format","") in [ViewCodec.MIRROR_FORMAT,ViewCodec.VALLEY_FORMAT]:result={"ok":false,"text":""}
		else:
			var stored_combat:bool=env.get("format","") in [ViewCodec.HALL_FORMAT,ViewCodec.HALL_PATTERN_FORMAT,ViewCodec.HALL_CLUSTER_FORMAT]
			var stored_variant:bool=env.get("format","") in [ViewCodec.PATTERN_FORMAT,ViewCodec.CLUSTER_FORMAT]
			if (env.get("format","")==ViewCodec.RECOVERY_FORMAT)!=recovery or (env.get("format","")==ViewCodec.HIGHLAND_FORMAT)!=highlands or (env.get("format","")==ViewCodec.DEPOT_FORMAT)!=depot or stored_combat!=combat or (not combat and stored_variant!=variant):result={"ok":false,"text":""}
	if not result.ok or result.text.is_empty() or not view.restore_realm_session(result.text):
		# Failure never replaces the ongoing match.
		view.status="未能讀取，現有對局不變。"
		if view.has_method("refresh"):view.refresh(0.0)
		return false
	if is_instance_valid(view.pause_ui):view.pause_ui.show_load_result()
	return true

# Separate deliberate fixed namespace; never call selected_slot for mirror.
func mirror_has_header()->bool:
	var raw:Dictionary=mirror_slot.read_slot()
	return raw.ok and not raw.text.is_empty()

func mirror_verified()->Dictionary:
	return mirror_slot.read_verified()

func save_mirror(view)->bool:
	if not view.MIRROR_SLOT_READY or not view.MIRROR_UI_READY or not view.match_paused or not is_instance_valid(view.pause_ui) or view.title_active or not view.sim.map.mirror_team_layout():return false
	var tx:SaveTransaction=null
	if FAST_MIRROR_SAVE_READY:
		tx=SaveTransaction.new();tx.live=view.sim;tx.scope="mirror";tx.identity=view.sim.map.mirror_layout_id;tx.count=view.sim.players.size()
	var captured:Dictionary=view.capture_realm_session() if tx==null else view._capture_realm_session_for_save(tx)
	var ok:=false
	if captured.get("ok",false) and captured.get("text") is String:
		ok=(mirror_slot.write_slot(captured.text) if tx==null else mirror_slot._write_slot(captured.text,tx)).ok
	if tx!=null:tx.close()
	view.pause_ui.show_save_result(ok,mirror_has_header())
	return ok

func load_mirror(view,expected_sha:String)->bool:
	if not view.MIRROR_SLOT_READY or not view.MIRROR_UI_READY or not view.title_active:return false
	# Read the actual slot again after transition. A changed byte or invalid
	# typed header must reject rather than silently load a newer match.
	var raw:Dictionary=mirror_slot.read_slot()
	if not raw.ok or raw.text.is_empty() or raw.text.sha256_text()!=expected_sha:return false
	# The originally displayed and independently rechecked descriptor was
	# fully decoded. Restore still validates exact typed model/session/view.
	if not view.restore_realm_session(raw.text):return false
	if is_instance_valid(view.pause_ui):view.pause_ui.show_load_result()
	return true

# Three separate size-specific fixed namespaces; never touch any old slot.
func valley_has_header(count:int)->bool:
	if not Valley.PRODUCT_READY or not valley_slots.has(count):return false
	var raw:Dictionary=valley_slots[count].read_slot()
	return raw.ok and not raw.text.is_empty()
func valley_verified(count:int)->Dictionary:
	if not Valley.PRODUCT_READY or not valley_slots.has(count):return {}
	return valley_slots[count].read_verified()
func save_valley(view)->bool:
	if not Valley.PRODUCT_READY or not view.match_paused or not is_instance_valid(view.pause_ui) or view.title_active or view.realm_difficulty!="normal" or not Valley.valid_model(view.sim):return false
	var count:int=view.sim.players.size()
	var tx:SaveTransaction=null
	if FAST_CITY_SAVE_READY:
		tx=SaveTransaction.new();tx.live=view.sim;tx.scope="city";tx.identity=view.sim.map.mirror_layout_id;tx.count=count
	var captured:Dictionary=view.capture_realm_session() if tx==null else view._capture_realm_session_for_save(tx)
	var ok:=false
	if captured.get("ok",false) and captured.get("text") is String:
		ok=(valley_slots[count].write_slot(captured.text) if tx==null else valley_slots[count]._write_slot(captured.text,tx)).ok
	if tx!=null:tx.close()
	view.pause_ui.show_save_result(ok,valley_has_header(count))
	return ok
# One private exact typed read. No cache, decode, write, or model mutation.
func _valley_load_bytes(count:int,expected_sha:String)->Dictionary:
	if not FAST_VALLEY_LOAD_READY or not Valley.PRODUCT_READY or count not in [2,4,6] or not valley_slots.has(count):return {}
	var selected=valley_slots[count]
	if selected.count!=count:return {}
	var raw:Dictionary=selected.read_slot()
	if not raw.get("ok",false) or not raw.get("text") is String or raw.text.is_empty() or raw.text.sha256_text()!=expected_sha:return {}
	return raw

# Match the original count-specific slot's full payload gate. The caller
# owns only a freshly decoded, private candidate and no persisted witness.
func _valley_load_payload(count:int,checked:Dictionary)->bool:
	if not FAST_VALLEY_LOAD_READY or not Valley.PRODUCT_READY or count not in [2,4,6] or not valley_slots.has(count):return false
	var selected=valley_slots[count]
	return selected.count==count and selected._valid_payload(checked)

func load_valley(view,count:int,expected_sha:String)->bool:
	if not Valley.PRODUCT_READY or not view.title_active or not valley_slots.has(count):return false
	var raw:Dictionary=valley_slots[count].read_verified()
	if not raw.get("ok",false) or raw.text.is_empty() or raw.sha!=expected_sha:return false
	if not view.restore_realm_session(raw.text):return false
	if is_instance_valid(view.pause_ui):view.pause_ui.show_load_result()
	return true
