extends RefCounted
## Explicit Web presentation-only title bridge. Never reads save bytes,
## creates matches, invokes model methods, or guesses an available route.
## Only the existing visible named native Button's exact callback is emitted.
const PROTOCOL="vc-crossroads-title/1"
const HOST="ValleyCrownTitleBridge"
const PRODUCT="res://frontier_v15_civic_crossroads_product_landscape_view.gd"
const Versions=preload("res://frontier_v19_civic_crossroads_product_versions.gd")
const SaveScope=preload("res://frontier_v15_civic_crossroads_product_save_scope.gd")
const MAX_REQUEST=2048
const MAX_PACKET=32768
var owner:WeakRef
var host
var callback
var lease:=""
var generation:=0
var sequence:=0
var last_request:=0
var last_signature:=""
var last_publish_ms:=-10000
var busy:=false
var applying:=false
var disposed:=false

func _init(view=null):
	if is_instance_valid(view):
		owner=weakref(view)
		lease="title:"+str(view.get_instance_id())+":"+str(Time.get_ticks_usec())

func v():
	return owner.get_ref() if owner!=null else null

func scope()->bool:
	var g=v()
	return not disposed and is_instance_valid(g) and g.get_script()!=null and g.get_script().resource_path==PRODUCT and SaveScope.ordinary_active_for(g) and g.title_active and is_instance_valid(g.lab_menu) and g.lab_menu.is_inside_tree()

func current_state()->String:
	var g=v()
	if not scope():return "inactive"
	if g.orientation_suspended:return "orientation"
	if g.transition_pending or g.pocket_busy or not g.hero_route_pending.is_empty():return "busy"
	if is_instance_valid(g.pocket_picker):
		if not g.pocket_picker.is_visible_in_tree():return "busy"
		if g.pocket_picker.name=="CrossroadsNewVariantPicker":return "new_variant"
		if g.pocket_picker.name=="CrossroadsSavePicker":return "continue_variant"
		return "unsupported_native_modal"
	return "crossroads_title"

func _rect(g,c:Control)->Rect2:
	var r:Rect2=c.get_global_rect().intersection(g.get_viewport().get_visible_rect())
	var p:Node=c.get_parent()
	while is_instance_valid(p):
		if p is Control and p.clip_contents:r=r.intersection(p.get_global_rect())
		p=p.get_parent()
	return r

func _unique(root:Node,n:String,typ:String):
	if not is_instance_valid(root):return null
	var matches:=root.find_children(n,typ,true,false)
	return matches[0] if matches.size()==1 else null

func _label(g,root:Node,n:String)->String:
	var l=_unique(root,n,"Label")
	if not is_instance_valid(l) or not l.is_visible_in_tree():return ""
	var r:=_rect(g,l)
	return l.text if r.size.x>0 and r.size.y>0 else ""

func _add(g,out:Array,root:Node,n:String,action:String,count:int,ver:int,method:String,args:Array):
	var b=_unique(root,n,"Button")
	if not is_instance_valid(b) or not b.is_inside_tree() or not b.is_visible_in_tree():return
	var r:=_rect(g,b)
	if r.size.x<1 or r.size.y<1:return
	var connections:Array=b.pressed.get_connections()
	# A name alone is not authority; require one precisely expected native
	# pressed connection with its exact actual argument bindings.
	if connections.size()!=1:return
	var c:Callable=connections[0].get("callable",Callable())
	if not c.is_valid() or not is_same(c.get_object(),g) or String(c.get_method())!=method or c.get_bound_arguments()!=args:return
	var row:Dictionary={"token":"title_button:"+str(b.get_instance_id()),"name":n,"action":action,"count":count,"lineage":ver,"label":b.text,"enabled":not b.disabled,"rect":[r.position.x,r.position.y,r.size.x,r.size.y],"button":b}
	if action in ["new","continue"]:
		var p=b.get_parent()
		row["mode_label"]=_label(g,p,"MatchMode")
		row["count_label"]=_label(g,p,"MatchCount")
	out.append(row)

func _rows(state:String)->Array:
	var g=v();var rows:Array=[]
	if state=="crossroads_title":
		for n:int in [2,4,6]:
			_add(g,rows,g.lab_menu,"NewPockets"+str(n),"new",n,0,"show_new_variant_picker",[n])
			_add(g,rows,g.lab_menu,"ContinuePockets"+str(n),"continue",n,0,"request_pocket_continue",[n])
		_add(g,rows,g.lab_menu,"RegionalBackToMaps","back",0,0,"request_regional_back",[])
	elif state=="new_variant":
		var n:int=g.pocket_picker_count
		if n not in [2,4,6]:return rows
		_add(g,rows,g.pocket_picker,"CrossroadsNewStandard","new_variant",n,Versions.NEW,"request_new_variant",[n,Versions.NEW])
		_add(g,rows,g.pocket_picker,"CrossroadsNewTimber","new_variant",n,Versions.TIMBER,"request_new_variant",[n,Versions.TIMBER])
		_add(g,rows,g.pocket_picker,"CrossroadsCancelPicker","cancel",n,0,"request_cancel_picker",[])
	elif state=="continue_variant":
		var n:int=g.pocket_picker_count
		if n not in [2,4,6]:return rows
		for ver:int in [Versions.OLD,Versions.NEW,Versions.TIMBER]:
			_add(g,rows,g.pocket_picker,"CrossroadsContinueVersion"+str(ver),"continue_variant",n,ver,"request_version_continue",[n,ver])
		_add(g,rows,g.pocket_picker,"CrossroadsCancelPicker","cancel",n,0,"request_cancel_picker",[])
	return rows

func _labels(state:String)->Dictionary:
	var g=v();var labels:Dictionary={}
	if not scope():return labels
	if state in ["crossroads_title","busy","orientation"]:
		for n:String in ["PocketTitle","PocketSubtitle","PocketMode","PocketSlotStatus"]:
			var s:=_label(g,g.lab_menu,n)
			if not s.is_empty():labels[n]=s
	elif state in ["new_variant","continue_variant"]:
		for n:String in ["NewVariantHeading","StandardVariantDetail","TimberVariantDetail","SavePickerHeading"]:
			var s:=_label(g,g.pocket_picker,n)
			if not s.is_empty():labels[n]=s
	return labels

func _packet()->Dictionary:
	var g=v();var state:=current_state()
	var internal:=_rows(state);var rows:Array=[]
	for r:Dictionary in internal:
		var a:=r.duplicate();a.erase("button");rows.append(a)
	var vp:Array=[0,0]
	var menu_id:=0;var picker_id:=0
	if scope():
		var size:Vector2=g.get_viewport().get_visible_rect().size;vp=[size.x,size.y]
		menu_id=g.lab_menu.get_instance_id()
		if is_instance_valid(g.pocket_picker):picker_id=g.pocket_picker.get_instance_id()
	var sig:=JSON.stringify([state,menu_id,picker_id,rows])
	if sig!=last_signature:
		last_signature=sig;generation+=1;last_request=0
	sequence+=1
	return {"schema":PROTOCOL,"lease":lease,"generation":generation,"sequence":sequence,"active":state!="inactive","state":state,"viewport":vp,"labels":_labels(state),"rows":rows,"picker_count":g.pocket_picker_count if scope() and is_instance_valid(g.pocket_picker) else 0}

func _reply(ok:bool,reason:String,req:int=0)->Dictionary:
	return {"schema":PROTOCOL,"type":"reply","lease":lease,"request_id":req,"accepted":ok,"reason":reason,"snapshot":_packet()}

func _integer(n)->bool:
	return (typeof(n) in [TYPE_INT,TYPE_FLOAT]) and is_finite(float(n)) and float(n)==floorf(float(n)) and float(n)>=1 and float(n)<=2147483647

func dispatch(raw:String)->Dictionary:
	if disposed or busy or applying or raw.to_utf8_buffer().size()>MAX_REQUEST:return _reply(false,"title_request_unavailable")
	var q=JSON.parse_string(raw)
	if not q is Dictionary:return _reply(false,"bad_title_request")
	for k in q.keys():
		if k not in ["schema","lease","generation","sequence","request_id","type","token"]:return _reply(false,"unknown_title_request_field")
	if q.get("schema")!=PROTOCOL or q.get("lease")!=lease or q.get("type")!="title_button" or not _integer(q.get("request_id")) or not _integer(q.get("generation")) or not _integer(q.get("sequence")) or not q.get("token") is String:return _reply(false,"invalid_title_request")
	var req:=int(q.request_id);var snap:=_packet()
	if int(q.generation)!=generation or int(q.sequence)>sequence or req<=last_request:return _reply(false,"stale_title_request",req)
	last_request=req
	if snap.state not in ["crossroads_title","new_variant","continue_variant"]:return _reply(false,"title_controls_unavailable",req)
	var state:=current_state()
	for a:Dictionary in _rows(state):
		if a.token!=q.token:continue
		if not a.enabled:return _reply(false,"title_button_disabled",req)
		var b:Button=a.button
		applying=true
		b.pressed.emit()
		applying=false
		return _reply(true,"routed_existing_native_title_button",req)
	return _reply(false,"title_button_not_current_visible_enabled",req)

func _on_request(args:Array):
	if disposed or busy or applying or args.size()!=1 or not args[0] is String:return
	_send(dispatch(args[0]))

func _send(payload:Dictionary):
	if host==null or disposed:return
	var raw:=JSON.stringify(payload)
	if raw.to_utf8_buffer().size()>MAX_PACKET:return
	busy=true;host.receive(raw,lease);busy=false

func mount_web()->bool:
	if disposed or not OS.has_feature("web"):return false
	# Missing/disabled optional feature hosts are normal in native opt-out and title-only modes.
	var host_enabled:Variant=JavaScriptBridge.eval("(function(){try{var h=window["+JSON.stringify(HOST)+"];return !!h&&h.enabled===true&&h.protocol==="+JSON.stringify(PROTOCOL)+"?'enabled':'absent';}catch(e){return 'absent';}})()",true)
	if str(host_enabled)!="enabled":return false
	host=JavaScriptBridge.get_interface(HOST)
	if host==null or str(host.protocol)!=PROTOCOL or host.enabled!=true:
		host=null;return false
	callback=JavaScriptBridge.create_callback(_on_request)
	host.attach(callback,lease)
	var g=v()
	if is_instance_valid(g) and g.is_inside_tree() and not g.get_tree().process_frame.is_connected(publish):g.get_tree().process_frame.connect(publish)
	publish(true)
	return true

func publish(force:bool=false):
	if host==null or disposed or applying or busy:return
	var now:=Time.get_ticks_msec()
	if not force and now-last_publish_ms<100:return
	last_publish_ms=now
	_send({"schema":PROTOCOL,"type":"snapshot","lease":lease,"snapshot":_packet()})

func dispose():
	if disposed:return
	disposed=true
	var g=v()
	if is_instance_valid(g) and g.is_inside_tree() and g.get_tree().process_frame.is_connected(publish):g.get_tree().process_frame.disconnect(publish)
	if host!=null:host.detach(lease)
	host=null;callback=null;owner=null
