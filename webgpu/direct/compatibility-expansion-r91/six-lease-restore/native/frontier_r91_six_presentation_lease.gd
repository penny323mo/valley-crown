extends "res://frontier_r75_six_semantic_context_bridge.gd"
## Separate presentation-only protocol, existing ordinary and semantic input unchanged.
## Real GPU frame evidence is attested by explicitly opted-in same-page
## host, not independently verified by Godot. No model mutations or save changes.
const LEASE_WIRE="vc-r90-six-presentation-lease/1"
const LEASE_PROFILE="vc-r90-six-native-3d-lease/1"
const OFFER_MAX_MS=1350
const ARM_MAX_MS=1100
const LEASE_MAX_MS=2200
const MAX_SEQUENCE_LAG=2

var lease_host_enabled:=false
var offers:Dictionary={}
var state:="native"
var reason:="initial"
var lease_id:=""
var lease_session:=0
var lease_model:=""
var lease_seq:=0
var lease_deadline:=0
var last_lease_request:=0
var request_epoch:=0
var viewport_ref:WeakRef
var changed_viewport:=false
var prior_disable:=false
var last_actual_restore:Dictionary={}

func _actual_model()->String:
	return str(v().sim.get_instance_id()) if scope() else ""

func _lease_scope()->bool:
	if not scope():return false
	var g=v()
	return lease_host_enabled and g.pending.is_empty() and not g.rally_mode and g.construction_retreat_actor<0 and not g.orientation_suspended and not g.match_paused and g.debrief==null and not g.match_menu_open() and not g.expanded_map_open() and not is_instance_valid(g.realm_lobby.layer) and g.sim.winner<0 and g.sim._live(g.seat)

func _vp()->Viewport:
	var g=v()
	if not is_instance_valid(g) or not is_instance_valid(g.camera):return null
	return g.camera.get_viewport()

func _restore(why:String):
	if changed_viewport and viewport_ref!=null:
		var viewport=viewport_ref.get_ref()
		var restored:=false
		if is_instance_valid(viewport):
			viewport.disable_3d=prior_disable
			restored=viewport.disable_3d==prior_disable and not prior_disable
		last_actual_restore={"lease_session":lease_session,"lease_model_instance":lease_model,"lease_id":lease_id,"actual_saved_viewport_restored":restored,"actual_prior_disable_3d":prior_disable,"reason":why}
	changed_viewport=false
	viewport_ref=null
	state="native";reason=why;lease_id="";lease_session=0;lease_model="";lease_seq=0;lease_deadline=0

func _watchdog():
	var now:=Time.get_ticks_msec()
	for key in offers.keys():
		if now-int(offers[key].issued_ms)>OFFER_MAX_MS:offers.erase(key)
	if state=="native":return
	var sid:=session()
	if now>=lease_deadline or not _lease_scope() or sid!=lease_session or _actual_model()!=lease_model:
		_restore("lease_expired" if now>=lease_deadline else "scope_or_model_changed")
	elif changed_viewport and (_vp()==null or viewport_ref==null or _vp()!=viewport_ref.get_ref() or not _vp().disable_3d):
		_restore("actual_viewport_changed")

func _status()->Dictionary:
	var p:=_vp()
	return {"schema":LEASE_PROFILE,"state":state,"reason":reason,"lease_id":lease_id,"lease_session":lease_session,"lease_model_instance":lease_model,"ack_frame_sequence":lease_seq,"remaining_ms":maxi(0,lease_deadline-Time.get_ticks_msec()) if state!="native" else 0,"actual_viewport_present":is_instance_valid(p),"actual_viewport_disable_3d":p.disable_3d if is_instance_valid(p) else false,"last_actual_restore":last_actual_restore.duplicate(true),"native_changed_3d":changed_viewport,"native_canvas_retained":true,"native_simulation_mutation":false,"gpu_evidence":"same_page_host_attestation_not_native_pixel_verification"}

func snapshot(force_art:bool=false)->Dictionary:
	_watchdog()
	var packet:=super.snapshot(force_art)
	# Heavy art/sight snapshot must not return an expired active ACK.
	_watchdog()
	if not lease_host_enabled:
		offers.clear();return packet
	if not bool(packet.get("active",false)):
		offers.clear();packet["presentation_lease_six"]=_status();return packet
	var sid:int=packet.session
	if request_epoch!=sid:
		request_epoch=sid;last_lease_request=0;offers.clear()
	var model:=_actual_model()
	var issued:=Time.get_ticks_msec()
	var token:=("%s:%s:%s:%s"%[sid,packet.sequence,model,issued]).sha256_text()
	var offer:Dictionary={"session":sid,"model_instance":model,"sequence":packet.sequence,"tick":packet.tick,"issued_ms":issued,"token":token}
	if _lease_scope():offers[packet.sequence]=offer
	# Bounded exact native sequence lineage, never reused across sessions.
	for key in offers.keys():
		if int(key)<int(packet.sequence)-MAX_SEQUENCE_LAG:offers.erase(key)
	var status:=_status()
	if _lease_scope():status["offer"]=offer
	packet["presentation_lease_six"]=status
	return packet

func _lease_reply(ok:bool,why:String,id:int)->Dictionary:
	return {"schema":PROTOCOL,"type":"lease_ack","lease_ack":{"schema":LEASE_WIRE,"session":session(),"lease_request_id":id,"accepted":ok,"reason":why},"snapshot":snapshot()}

func _verify_offer(q:Dictionary)->bool:
	if not _integer(q.get("session")) or not _integer(q.get("sequence")) or not _integer(q.get("tick")):return false
	var sequence:=int(q.sequence)
	var offer:Dictionary=offers.get(sequence,{})
	return not offer.is_empty() and int(q.session)==session() and int(q.session)==int(offer.session) and str(q.get("model_instance"))==_actual_model() and str(q.model_instance)==str(offer.model_instance) and sequence>=seq-MAX_SEQUENCE_LAG and sequence<=seq and int(q.tick)==int(offer.tick) and str(q.get("token"))==str(offer.token) and Time.get_ticks_msec()-int(offer.issued_ms)<=OFFER_MAX_MS

func _frame_ready(q:Dictionary)->bool:
	var proof=q.get("frame")
	return proof is Dictionary and proof.size()==7 and proof.get("source_session")==q.session and proof.get("source_sequence")==q.sequence and proof.get("source_tick")==q.tick and proof.get("backend")=="webgl2" and proof.get("context_confirmed")==true and proof.get("frame_submitted")==true and proof.get("gpu_completion_observed")==true

func dispatch(raw:String)->Dictionary:
	_watchdog()
	# Separate outer schema, never rewrite an ordinary semantic/raw command.
	if raw.to_utf8_buffer().size()>MAX_REQUEST:return super.dispatch(raw)
	var q=JSON.parse_string(raw)
	if not q is Dictionary or q.get("schema")!=LEASE_WIRE:return super.dispatch(raw)
	if not lease_host_enabled or disposed or busy or applying or raw.to_utf8_buffer().size()>MAX_REQUEST:return _lease_reply(false,"busy_or_bad_size",0)
	var action:=str(q.get("type",""))
	if action not in ["lease_acquire","lease_activate","lease_renew","lease_release"]:return _lease_reply(false,"bad_six_lease_type",0)
	if not _integer(q.get("request_id")):return _lease_reply(false,"invalid_request_id",0)
	var id:=int(q.request_id)
	var fields:Array=["schema","type","request_id","session","model_instance","lease_id"]
	if action!="lease_release":fields.append_array(["sequence","tick","token","frame"])
	if action=="lease_activate":fields.append("overlay_visible")
	if q.size()!=fields.size() or not fields.all(func(k):return q.has(k)):return _lease_reply(false,"invalid_lease_fields",id)
	if id<=last_lease_request or id<=0 or not _integer(q.session) or int(q.session)!=session() or q.model_instance!=_actual_model():return _lease_reply(false,"stale_lease_identity",id)
	last_lease_request=id
	if action=="lease_release":
		if state!="native" and q.lease_id==lease_id:
			_restore("host_release");return _lease_reply(true,"restored_native",id)
		return _lease_reply(false,"lease_not_bound",id)
	if not _lease_scope() or not _verify_offer(q) or not _frame_ready(q):return _lease_reply(false,"current_frame_not_eligible",id)
	var p:=_vp()
	if not is_instance_valid(p):return _lease_reply(false,"no_actual_viewport",id)
	var selected_seq:=int(q.sequence)
	# Consume token for each accepted distinct frame. A mere passive read or
	# repeated proof cannot extend the wall-clock expiry.
	if action=="lease_acquire":
		if state!="native" or q.lease_id!="" or p.disable_3d:return _lease_reply(false,"native_not_available",id)
		last_actual_restore.clear()
		lease_id=("%s:%s:%s"%[q.token,id,Time.get_ticks_usec()]).sha256_text()
		lease_session=int(q.session);lease_model=q.model_instance;lease_seq=selected_seq
		state="armed";reason="frame_attested_native_not_suspended";lease_deadline=Time.get_ticks_msec()+ARM_MAX_MS
	elif action=="lease_activate":
		if state!="armed" or q.lease_id!=lease_id or q.overlay_visible!=true or selected_seq<=lease_seq or p.disable_3d:return _lease_reply(false,"activation_not_ready",id)
		viewport_ref=weakref(p);prior_disable=p.disable_3d;p.disable_3d=true
		changed_viewport=true;state="active";reason="native_ack_3d_only";lease_seq=selected_seq;lease_deadline=Time.get_ticks_msec()+LEASE_MAX_MS
	elif action=="lease_renew":
		if state!="active" or q.lease_id!=lease_id or selected_seq<=lease_seq or not changed_viewport or not p.disable_3d:return _lease_reply(false,"renewal_not_ready",id)
		lease_seq=selected_seq;reason="new_frame_attested";lease_deadline=Time.get_ticks_msec()+LEASE_MAX_MS
	offers.erase(selected_seq)
	return _lease_reply(true,reason,id)

func mount_web(pre_camera:bool=false)->bool:
	# Existing exact six native bridge and semantic host attachment retained.
	# Separate opt-in only; old hosts never acquire this lease.
	if not OS.has_feature("web"):return false
	var ready:Variant=JavaScriptBridge.eval("(function(){try{var h=window.ValleyCrownRenderBridge;return h&&h.six_presentation_lease_profile==='vc-r90-six-native-3d-lease/1'?'ready':'absent';}catch(e){return 'absent';}})()",true)
	lease_host_enabled=str(ready)=="ready"
	if not super.mount_web(pre_camera):
		lease_host_enabled=false;return false
	return true

func publish():
	# Watchdog runs before old 100ms publication throttle and while JS is busy.
	_watchdog()
	super.publish()

func dispose():
	_restore("bridge_disposed")
	offers.clear()
	lease_host_enabled=false
	super.dispose()
