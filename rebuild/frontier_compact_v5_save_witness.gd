extends RefCounted
## Private synchronous save-only witness; never serialized or used for load.
const Storehouse=preload("res://frontier_compact_storehouse_match.gd")
const Unified=preload("res://frontier_realm_compact_unified_ai.gd")
const Scope5=preload("res://frontier_compact_v5_scope.gd")
const Layout=preload("res://frontier_realm_compact_v2_layout.gd")
var open:=true
var consumed:=false
var count:=0
var identity:=""
var view:Node
var live
var bot
var model
var model_text:=""
var model_payload:=""
var session_text:=""
var view_text:=""
var current_sight:=PackedByteArray()
# Original binding held independently of rewritable public transaction fields.
static var _bindings:Dictionary={}
static func typed_view(v)->bool:
	return v is Node and is_instance_valid(v) and v.get_script()!=null and v.get_script().resource_path=="res://frontier_team_view.gd"
static func typed_live(v)->bool:
	return typed_view(v) and Scope5.controller(v.sim,v.bots)
static func _prune_bindings():
	for id:Variant in _bindings.keys():
		if _bindings[id].witness.get_ref()==null:_bindings.erase(id)
func _bound_matches(v)->bool:
	var original:Dictionary=_bindings.get(get_instance_id(),{})
	return not original.is_empty() and not original.get("retired",false) and is_same(original.witness.get_ref(),self) and is_same(original.view.get_ref(),v) and is_same(original.live.get_ref(),live) and is_same(original.bot.get_ref(),bot)
func bind(v)->bool:
	_prune_bindings()
	if not open or consumed or _bindings.has(get_instance_id()) or view!=null or live!=null or bot!=null or not typed_live(v):return false
	view=v;live=v.sim;bot=v.bots;count=live.players.size();identity=live.map.mirror_layout_id
	_bindings[get_instance_id()]={"witness":weakref(self),"view":weakref(v),"live":weakref(live),"bot":weakref(bot)}
	return valid_live(v)
func valid_scope(g)->bool:
	return open and not consumed and Scope5.model(g) and count in [2,4,6] and g.players.size()==count and g.map.mirror_layout_id==identity
func valid_live(v)->bool:
	return Scope5.enabled() and open and not consumed and typed_live(view) and _bound_matches(v) and is_same(view,v) and is_same(live,v.sim) and is_same(bot,v.bots) and Scope5.controller(live,bot) and valid_scope(live) and Scope5.live_view(v)
# Independently seal capture bytes exactly once. Model has already
# passed strict reconstruction; session/view still must pass strict decode.
func seal_session(text:String)->bool:
	if not valid_live(view) or text.is_empty() or not session_text.is_empty():return false
	var original:Dictionary=_bindings.get(get_instance_id(),{})
	if original.has("session_sha"):return false
	original["session_sha"]=text.sha256_text()
	session_text=text
	return true
func matches_session(text:String)->bool:
	var original:Dictionary=_bindings.get(get_instance_id(),{})
	return valid_live(view) and not text.is_empty() and original.get("session_sha","")==text.sha256_text() and session_text==text
func seal_view(text:String,sight:PackedByteArray)->bool:
	if not matches_session(session_text) or text.is_empty() or not view_text.is_empty():return false
	var original:Dictionary=_bindings.get(get_instance_id(),{})
	if original.has("view_sha"):return false
	original["view_sha"]=text.sha256_text()
	original["sight"]=sight.duplicate()
	view_text=text;current_sight=sight.duplicate()
	return true
func matches_view(text:String)->bool:
	var original:Dictionary=_bindings.get(get_instance_id(),{})
	return valid_live(view) and not text.is_empty() and original.get("view_sha","")==text.sha256_text() and view_text==text and original.get("sight",PackedByteArray())==current_sight
func close():
	var original:Dictionary=_bindings.get(get_instance_id(),{})
	if not original.is_empty() and is_same(original.witness.get_ref(),self):_bindings[get_instance_id()]={"witness":weakref(self),"retired":true}
	open=false;consumed=true;count=0;identity="";view=null;live=null;bot=null;model=null;model_text="";model_payload="";session_text="";view_text="";current_sight=PackedByteArray()
