extends RefCounted
## Private synchronous save-only witness; never serialized or used for load.
const Recovery=preload("res://frontier_realm_compact_recovery_ai.gd")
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
func bind(v):
	view=v;live=v.sim;bot=v.bots;count=live.players.size();identity=live.map.mirror_layout_id
func valid_scope(g)->bool:
	return open and not consumed and g!=null and count in [2,4,6] and g.players.size()==count and g.map.mirror_layout_id==identity and Layout.valid_model(g)
func valid_live(v)->bool:
	return open and not consumed and is_instance_valid(view) and is_same(view,v) and is_same(live,v.sim) and bot!=null and is_same(bot,v.bots) and bot.get_script()==Recovery and is_same(bot.match_state,live) and valid_scope(live) and v.match_paused and not v.title_active and not v.staff_overview and v.realm_difficulty=="normal" and v.enable_bots and v.seat==0 and live.winner<0 and live._live(0)
func close():
	open=false;consumed=true;count=0;identity="";view=null;live=null;bot=null;model=null;model_text="";model_payload="";session_text="";view_text="";current_sight=PackedByteArray()
