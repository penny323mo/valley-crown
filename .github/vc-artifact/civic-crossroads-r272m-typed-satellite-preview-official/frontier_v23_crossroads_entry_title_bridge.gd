extends RefCounted
## Separate authority for existing ordinary entry buttons. No direct route
## launch, no legacy saves, no shortcut: each real named visible native
## primary -> selector -> Civic -> Crossroads button must actually be pressed.
const PROTOCOL="vc-crossroads-entry-title/1"
const HOST="ValleyCrownEntryTitleBridge"
const ROOT="res://frontier_realm_launch.gd"
const TEAM="res://frontier_team_view.gd"
const SELECTOR="res://frontier_compact_v5_title.gd"
const CivicRoute=preload("res://frontier_v14_civic_product_route_gate.gd")
const MAX_REQUEST=2048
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

func _init(root=null):
	if is_instance_valid(root):
		owner=weakref(root);lease="entry:"+str(root.get_instance_id())+":"+str(Time.get_ticks_usec())

func launch():
	return owner.get_ref() if owner!=null else null

func view():
	var g=launch()
	if disposed or not is_instance_valid(g) or g.get_script()==null or g.get_script().resource_path!=ROOT or not OS.get_cmdline_user_args().is_empty() or g.blocked:return null
	var v=g.match_view
	if not is_instance_valid(v) or not v.is_inside_tree() or v.get_script()==null or not v.title_active or v.orientation_suspended:return null
	return v

func state()->String:
	var g=launch();var v=view()
	if not is_instance_valid(v):return "inactive"
	var source:String=v.get_script().resource_path
	if source==TEAM:
		if v.transition_pending:return "busy"
		if not is_instance_valid(v.title_screen) or not is_instance_valid(v.title_screen.menu) or not v.title_screen.menu.is_visible_in_tree() or is_instance_valid(v.realm_lobby.layer):return "inactive"
		if is_instance_valid(v.title_screen.save_drawer) or is_instance_valid(v.title_screen.credits_panel):return "inactive"
		var selector=v.compact_v5_title
		if not is_instance_valid(selector) or selector.get_script()==null or selector.get_script().resource_path!=SELECTOR:return "inactive"
		if is_instance_valid(selector.overlay):
			if not selector.overlay.is_visible_in_tree() or not is_instance_valid(selector.civic_button):return "inactive"
			return "map_selector"
		return "primary"
	if source==CivicRoute.PRODUCT and CivicRoute.ordinary_active_for(v):
		if v.transition_pending or v.pocket_busy or not v.hero_route_pending.is_empty():return "busy"
		if is_instance_valid(v.pocket_picker) or not is_instance_valid(v.lab_menu):return "inactive"
		return "civic_title"
	return "inactive"

func _rect(g,c:Control)->Rect2:
	var r:Rect2=c.get_global_rect().intersection(g.get_viewport().get_visible_rect())
	var p:Node=c.get_parent()
	while is_instance_valid(p):
		if p is Control and p.clip_contents:r=r.intersection(p.get_global_rect())
		p=p.get_parent()
	return r

func _unique(root:Node,n:String,typ:String):
	if not is_instance_valid(root):return null
	var nodes:=root.find_children(n,typ,true,false)
	return nodes[0] if nodes.size()==1 else null

func _label(g,root:Node,n:String)->String:
	var l=_unique(root,n,"Label")
	if not is_instance_valid(l) or not l.is_visible_in_tree():return ""
	var r:=_rect(g,l)
	return l.text if r.size.x>0 and r.size.y>0 else ""

func _add(out:Array,root:Node,name_:String,action:String,expected_button,expected_owner,method:String,args:Array):
	var g=launch();var b=_unique(root,name_,"Button")
	if not is_instance_valid(b) or not b.is_inside_tree() or not b.is_visible_in_tree() or (expected_button!=null and not is_same(b,expected_button)):return
	var r:=_rect(g,b)
	if r.size.x<1 or r.size.y<1:return
	var con:Array=b.pressed.get_connections()
	if con.size()!=1:return
	var c:Callable=con[0].get("callable",Callable())
	if not c.is_valid() or not is_same(c.get_object(),expected_owner) or String(c.get_method())!=method or c.get_bound_arguments()!=args:return
	out.append({"token":"entry_button:"+str(b.get_instance_id()),"name":name_,"action":action,"label":b.text,"enabled":not b.disabled,"rect":[r.position.x,r.position.y,r.size.x,r.size.y],"button":b})

func _rows(st:String)->Array:
	var g=launch();var v=view();var out:Array=[]
	if st=="primary":
		var selector=v.compact_v5_title
		_add(out,v.title_screen.menu,"TitleCompactV5","open_maps",selector.launcher,selector,"show_selector",[])
	elif st=="map_selector":
		var selector=v.compact_v5_title
		_add(out,selector.overlay,"CompactV5CivicProduct","open_civic",selector.civic_button,selector,"request_civic_choice",[])
		_add(out,selector.overlay,"CompactV5Back","back",null,selector,"close_selector",[])
	elif st=="civic_title":
		var b=_unique(v.lab_menu,"OpenCrossroads","Button")
		if is_instance_valid(b):_add(out,v.lab_menu,"OpenCrossroads","open_crossroads",b,g,"request_crossroads_product",[v,b])
		_add(out,v.lab_menu,"RegionalBackToMaps","back",null,v,"request_regional_back",[])
	return out

func _labels(st:String)->Dictionary:
	var g=launch();var v=view();var out:Dictionary={}
	if st=="primary":
		var s:=_label(g,v.title_screen.menu,"TitleStatus")
		if not s.is_empty():out["TitleStatus"]=s
	elif st=="map_selector":
		var s:=_label(g,v.compact_v5_title.overlay,"SelectorDescription")
		if not s.is_empty():out["SelectorDescription"]=s
	elif st=="civic_title":
		for n:String in ["PocketTitle","PocketSubtitle","PocketMode","PocketSlotStatus"]:
			var s:=_label(g,v.lab_menu,n)
			if not s.is_empty():out[n]=s
	return out

func packet()->Dictionary:
	var st:=state();var v=view();var rows:Array=[]
	for row:Dictionary in _rows(st):
		var a:=row.duplicate();a.erase("button");rows.append(a)
	var id:=int(v.get_instance_id()) if is_instance_valid(v) else 0
	var sig:=JSON.stringify([st,id,rows])
	if sig!=last_signature:last_signature=sig;generation+=1;last_request=0
	sequence+=1
	return {"schema":PROTOCOL,"lease":lease,"generation":generation,"sequence":sequence,"active":st!="inactive","state":st,"labels":_labels(st),"rows":rows}

func _reply(ok:bool,reason:String,id:int=0)->Dictionary:
	return {"schema":PROTOCOL,"type":"reply","lease":lease,"request_id":id,"accepted":ok,"reason":reason,"snapshot":packet()}

func _integer(n)->bool:
	return (typeof(n) in [TYPE_INT,TYPE_FLOAT]) and is_finite(float(n)) and float(n)==floorf(float(n)) and float(n)>=1 and float(n)<=2147483647

func dispatch(raw:String)->Dictionary:
	if disposed or busy or applying or raw.to_utf8_buffer().size()>MAX_REQUEST:return _reply(false,"entry_unavailable")
	var q=JSON.parse_string(raw)
	if not q is Dictionary:return _reply(false,"bad_entry_request")
	for k in q.keys():
		if k not in ["schema","lease","generation","sequence","request_id","type","token"]:return _reply(false,"unknown_entry_field")
	if q.get("schema")!=PROTOCOL or q.get("lease")!=lease or q.get("type")!="entry_button" or not _integer(q.get("request_id")) or not _integer(q.get("generation")) or not _integer(q.get("sequence")) or not q.get("token") is String:return _reply(false,"invalid_entry_request")
	var id:=int(q.request_id);var snap:=packet()
	if int(q.generation)!=generation or int(q.sequence)>sequence or id<=last_request:return _reply(false,"stale_entry_request",id)
	last_request=id
	if snap.state not in ["primary","map_selector","civic_title"]:return _reply(false,"entry_controls_unavailable",id)
	for a:Dictionary in _rows(state()):
		if a.token!=q.token:continue
		if not a.enabled:return _reply(false,"entry_button_disabled",id)
		var b:Button=a.button
		applying=true;b.pressed.emit();applying=false
		return _reply(true,"routed_existing_native_entry_button",id)
	return _reply(false,"entry_button_not_current_visible_enabled",id)

func _on_request(args:Array):
	if disposed or busy or applying or args.size()!=1 or not args[0] is String:return
	_send(dispatch(args[0]))

func _send(payload:Dictionary):
	if host==null or disposed:return
	var raw:=JSON.stringify(payload)
	if raw.to_utf8_buffer().size()>32768:return
	busy=true;host.receive(raw,lease);busy=false

func mount_web()->bool:
	if disposed or not OS.has_feature("web"):return false
	# Missing/disabled optional feature hosts are normal in native opt-out and title-only modes.
	var host_enabled:Variant=JavaScriptBridge.eval("(function(){try{var h=window["+JSON.stringify(HOST)+"];return !!h&&h.enabled===true&&h.protocol==="+JSON.stringify(PROTOCOL)+"?'enabled':'absent';}catch(e){return 'absent';}})()",true)
	if str(host_enabled)!="enabled":return false
	host=JavaScriptBridge.get_interface(HOST)
	if host==null or str(host.protocol)!=PROTOCOL or host.enabled!=true:host=null;return false
	callback=JavaScriptBridge.create_callback(_on_request)
	host.attach(callback,lease)
	var g=launch()
	if is_instance_valid(g) and g.is_inside_tree() and not g.get_tree().process_frame.is_connected(publish):g.get_tree().process_frame.connect(publish)
	publish(true)
	return true

func publish(force:bool=false):
	if host==null or disposed or applying or busy:return
	var now:=Time.get_ticks_msec()
	if not force and now-last_publish_ms<100:return
	last_publish_ms=now;_send({"schema":PROTOCOL,"type":"snapshot","lease":lease,"snapshot":packet()})

func dispose():
	if disposed:return
	disposed=true
	var g=launch()
	if is_instance_valid(g) and g.is_inside_tree() and g.get_tree().process_frame.is_connected(publish):g.get_tree().process_frame.disconnect(publish)
	if host!=null:host.detach(lease)
	host=null;callback=null;owner=null
