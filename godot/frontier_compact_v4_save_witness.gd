extends RefCounted
## Private synchronous save-only witness; never serialized or used for load.
const Match=preload("res://frontier_team_match.gd")
const Fortification=preload("res://frontier_realm_compact_fortification_ai.gd")
const Scope4=preload("res://frontier_compact_v4_scope.gd")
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
	return typed_view(v) and v.sim is Match and v.sim.get_script()==Match and v.bots is Fortification and v.bots.get_script()==Fortification
static func _prune_bindings():
	for id:Variant in _bindings.keys():
		if _bindings[id].witness.get_ref()==null:_bindings.erase(id)
func _bound_matches(v)->bool:
	var original:Dictionary=_bindings.get(get_instance_id(),{})
	return not original.is_empty() and is_same(original.witness.get_ref(),self) and is_same(original.view.get_ref(),v) and is_same(original.live.get_ref(),live) and is_same(original.bot.get_ref(),bot)
func bind(v)->bool:
	_prune_bindings()
	if not open or consumed or _bindings.has(get_instance_id()) or view!=null or live!=null or bot!=null or not typed_live(v):return false
	view=v;live=v.sim;bot=v.bots;count=live.players.size();identity=live.map.mirror_layout_id
	_bindings[get_instance_id()]={"witness":weakref(self),"view":weakref(v),"live":weakref(live),"bot":weakref(bot)}
	return valid_live(v)
func valid_scope(g)->bool:
	return open and not consumed and g is Match and g.get_script()==Match and count in [2,4,6] and g.players.size()==count and g.map.mirror_layout_id==identity and Layout.valid_model(g)
func valid_live(v)->bool:
	return Scope4.enabled() and open and not consumed and typed_live(view) and _bound_matches(v) and is_same(view,v) and is_same(live,v.sim) and bot is Fortification and is_same(bot,v.bots) and bot.get_script()==Fortification and is_same(bot.match_state,live) and valid_scope(live) and v.compact_v4_slot_active() and v.match_paused and not v.title_active and not v.staff_overview and v.realm_difficulty=="normal" and v.enable_bots and v.seat==0 and live.winner<0 and live._live(0)
func close():
	open=false;consumed=true;count=0;identity="";view=null;live=null;bot=null;model=null;model_text="";model_payload="";session_text="";view_text="";current_sight=PackedByteArray()
