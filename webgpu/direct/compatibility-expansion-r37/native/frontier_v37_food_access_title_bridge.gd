extends RefCounted
## Private title protocol. Exact current visible button and callback;
## neither setting game state directly nor reading storage through bridge.
const PROTOCOL="vc-food-access-private-title/1"
var owner:WeakRef
var lease:=""
var generation:=0
var sequence:=0
var last_request:=0
var last_signature:=""
var applying:=false
func _init(view=null):
	if is_instance_valid(view):
		owner=weakref(view);lease="food-access:"+str(view.get_instance_id())+":"+str(Time.get_ticks_usec())
func _view():
	return owner.get_ref() if owner!=null else null
func rows()->Array:
	var v=_view();var result:Array=[]
	if not is_instance_valid(v) or not v.title_active or v.transition_pending or v.lab_new_pending or not is_instance_valid(v.lab_menu):return result
	for row:Array in [[v.title_new,"new","request_lab_new",[6,true]],[v.title_continue,"continue","request_private_continue",[]]]:
		var b:Button=row[0]
		if not is_instance_valid(b) or not b.is_inside_tree() or not b.is_visible_in_tree():continue
		var rect:=b.get_global_rect().intersection(v.get_viewport().get_visible_rect())
		if rect.size.x<1 or rect.size.y<1:continue
		var con:=b.pressed.get_connections()
		if con.size()!=1:continue
		var cb:Callable=con[0].callable
		if not cb.is_valid() or not is_same(cb.get_object(),v) or String(cb.get_method())!=row[2] or cb.get_bound_arguments()!=row[3]:continue
		result.append({"token":"food-access:"+str(b.get_instance_id()),"action":row[1],"count":6,"label":b.text,"enabled":not b.disabled,"rect":[rect.position.x,rect.position.y,rect.size.x,rect.size.y],"button":b})
	return result
func snapshot()->Dictionary:
	var v=_view();var published:Array=[]
	for row:Dictionary in rows():
		var p:=row.duplicate();p.erase("button");published.append(p)
	var state:String="inactive" if not is_instance_valid(v) else ("busy" if v.transition_pending or v.lab_new_pending else ("private_title" if v.title_active else "private_battle"))
	var sig:=JSON.stringify([state,published])
	if sig!=last_signature:last_signature=sig;generation+=1;last_request=0
	sequence+=1
	return {"schema":PROTOCOL,"lease":lease,"generation":generation,"sequence":sequence,"state":state,"rows":published}
func integer(x)->bool:return typeof(x) in [TYPE_INT,TYPE_FLOAT] and is_finite(float(x)) and floorf(float(x))==float(x) and float(x)>=1 and float(x)<=2147483647
func reply(ok:bool,reason:String,id:int=0)->Dictionary:return {"schema":PROTOCOL,"accepted":ok,"reason":reason,"request_id":id,"snapshot":snapshot()}
func dispatch(raw:String)->Dictionary:
	if applying or raw.to_utf8_buffer().size()>2048:return reply(false,"unavailable")
	var q=JSON.parse_string(raw)
	if not q is Dictionary or q.size()!=7 or q.get("schema")!=PROTOCOL or q.get("lease")!=lease or q.get("type")!="title_button" or not integer(q.get("generation")) or not integer(q.get("sequence")) or not integer(q.get("request_id")) or not q.get("token") is String:return reply(false,"invalid_request")
	var packet:=snapshot();var id:=int(q.request_id)
	if q.generation!=packet.generation or q.sequence>packet.sequence or id<=last_request:return reply(false,"stale_request",id)
	last_request=id
	for row:Dictionary in rows():
		if row.token!=q.token:continue
		if not row.enabled:return reply(false,"disabled",id)
		applying=true;row.button.pressed.emit();applying=false
		return reply(true,"routed_current_native_title_button",id)
	return reply(false,"not_current_visible_button",id)
