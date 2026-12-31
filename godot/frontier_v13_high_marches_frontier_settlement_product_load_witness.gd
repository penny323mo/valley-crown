extends RefCounted
## Private synchronous one-shot strict Continue. No storage/renderer
## mutation, no cached cross-command candidate, exact old codec remains.
const Route=preload("res://frontier_v13_high_marches_frontier_settlement_product_route_gate.gd")
const Scope=preload("res://frontier_v13_high_marches_frontier_settlement_product_save_scope.gd")
const Slot=preload("res://frontier_v13_high_marches_frontier_settlement_product_slot.gd")
const View=preload("res://frontier_v13_high_marches_frontier_settlement_product_view_checkpoint.gd")
const Session=preload("res://frontier_v13_high_marches_frontier_settlement_session_checkpoint.gd")
const Codec=preload("res://frontier_v13_high_marches_frontier_settlement_match_checkpoint.gd")
var _decoded:Dictionary={}
var _closed:=false
var _text_sha:=""
var _count:=0
var _seal:=""
# Separate internal origin anchor, not a serialized/cache-supplied or
# rewritable instance field. A token is registered only after full
# strict original View.decode and exact slot identity validation.
static var _origins:Dictionary={}
static func _prune():
	for id:Variant in _origins.keys():
		if _origins[id].token.get_ref()==null:_origins.erase(id)
static func _title_live(v)->bool:
	return v is Node3D and is_instance_valid(v) and v.get_script()!=null and v.get_script().resource_path==Route.PRODUCT and Scope.enabled() and (Route.explicit() or Route.ordinary_active_for(v)) and v.title_active and not v.transition_pending and not v.staff_overview and not v.orientation_suspended
static func _route_token(v)->Variant:
	if not _title_live(v):return null
	if Route.explicit():return v # exact explicit title instance itself
	var owner:Variant=Route.host(v)
	return owner.get("_high_marches_frontier_product_active_ticket") if is_instance_valid(owner) else null
func _origin_matches(count:int,sha:String,v,route)->bool:
	var o:Dictionary=_origins.get(get_instance_id(),{})
	return not o.is_empty() and not o.get("retired",false) and is_same(o.token.get_ref(),self) and is_same(o.model.get_ref(),_decoded.get("model")) and is_same(o.bot.get_ref(),_decoded.get("bot")) and o.count==count and o.sha==sha and o.seal==_seal and is_same(o.title.get_ref(),v) and is_same(o.route.get_ref(),route)
func _retire():
	var o:Dictionary=_origins.get(get_instance_id(),{})
	if not o.is_empty() and is_same(o.token.get_ref(),self):_origins[get_instance_id()]={"token":weakref(self),"retired":true}
func _signature(r:Dictionary)->String:
	if not r.get("ok",false) or not Scope.controller(r.get("model"),r.get("bot")):return ""
	var g=r.model;var bot=r.bot;var codec=Codec.new();var session=Session.new()
	var m:Variant=codec._pack(codec._encode_payload(g))
	if not codec.error.is_empty():return ""
	codec.error="";codec.nodes=0
	var a:Variant=codec._pack(session._snapshot(bot,r.kind))
	if not codec.error.is_empty():return ""
	codec.error="";codec.nodes=0
	var mem:Variant=codec._pack(r.memory)
	if not codec.error.is_empty():return ""
	return JSON.stringify({"m":JSON.stringify(m).sha256_text(),"a":JSON.stringify(a).sha256_text(),"v":JSON.stringify(mem).sha256_text(),"current":r.current.hex_encode().sha256_text(),"explored":r.explored.hex_encode().sha256_text(),"kind":r.kind}).sha256_text()
func verify(text:String,count:int,v)->bool:
	_prune()
	var route:Variant=_route_token(v)
	if route==null:return false
	if _closed or not _decoded.is_empty() or _origins.has(get_instance_id()) or not Scope.count_allowed(count) or not Scope.enabled():return false
	var slot:=Slot.new(count)
	var checked:Dictionary=View.new().decode(text)
	if not slot._valid_payload(checked):_closed=true;return false
	_seal=_signature(checked)
	if _seal.is_empty():_closed=true;return false
	_decoded=checked;_count=count;_text_sha=text.sha256_text()
	_origins[get_instance_id()]={"token":weakref(self),"model":weakref(checked.model),"bot":weakref(checked.bot),"count":count,"sha":_text_sha,"seal":_seal,"title":weakref(v),"route":weakref(route)}
	return true
func take(count:int,sha:String,v)->Dictionary:
	var route:Variant=_route_token(v)
	if route==null or _closed or _decoded.is_empty() or count!=_count or sha!=_text_sha or not _origin_matches(count,sha,v,route) or _signature(_decoded)!=_seal or not Slot.new(count)._valid_payload(_decoded):
		_retire();_closed=true;_decoded.clear();return {"ok":false}
	var r:Dictionary=_decoded
	_retire();_decoded={};_closed=true;_seal="";_text_sha="";_count=0
	return r
