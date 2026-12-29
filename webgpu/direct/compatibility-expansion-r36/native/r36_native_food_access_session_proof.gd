extends SceneTree
const Private=preload("res://frontier_v36_civic_crossroads_food_access_private.gd")
const Codec=preload("res://frontier_v36_civic_crossroads_food_access_session.gd")
const ModelCodec=preload("res://frontier_v36_civic_crossroads_food_access_match_checkpoint.gd")
const PriorSession=preload("res://frontier_v19_civic_crossroads_timber_secure_composition_session.gd")
const PriorModel=preload("res://frontier_v17_civic_crossroads_timber_match_checkpoint.gd")
var checks:=0
var failures:Array=[]
func _initialize():call_deferred("run")
func check(test:bool,label:String)->bool:
	checks+=1
	if not test:
		failures.append(label);printerr("FAIL ",label)
	return test
func flow(g,bot,n:int)->void:
	for i in n:
		g.advance_ticks(1)
		bot.update()
func state(g,bot,codec)->Dictionary:
	var m=codec.codec
	m.error="";m.nodes=0
	var game:=JSON.stringify(m._pack(m._encode_payload(g))).sha256_text()
	var game_error: String=m.error
	m.error="";m.nodes=0
	var ai:=JSON.stringify(m._pack(codec._snapshot(bot,Codec.GuardedKind))).sha256_text()
	return {"game":game,"ai":ai,"game_encode_error":game_error,"ai_encode_error":m.error,"ticks":g.ticks,"bank":g.players.map(func(p):return p.bank.duplicate()),"deposit":g.players.map(func(p):return p.deposited.duplicate()),"sites":g.sites.size(),"orders":bot.observed_orders.size(),"ai_next_tick":bot.next_tick}
func finish(data:Dictionary):
	data["checks"]=checks;data["failures"]=failures
	data["schema"]="vc-r36-private-native-six-p-session-proof/1";data["active_pck_changed"]=false;data["web_playable"]=false
	print("R36_RESULT ",JSON.stringify(data))
	quit(0 if failures.is_empty() else 1)
func run():
	var data:Dictionary={}
	check(not Private.start(Private.PRESET,2,6).ok,"two-player cannot select new preset")
	check(not Private.start(Private.PRESET,4,6).ok,"four-player cannot select new preset")
	check(not Private.start("crossroads_timber_frontier",6,6).ok,"old preset cannot select")
	check(not Private.resume(Private.PRESET,4,"{}").ok,"four-player cannot resume")
	var session=Private.start(Private.PRESET,6,6)
	if not check(session.ok,"actual new private start "+session.get("error","")):finish(data);return
	var g=session.model;var bot=session.bot;var codec=Codec.new()
	check(g.players.size()==6 and g.open_identity==Private.Model.OPEN_MODEL_IDS[6],"actual correct identity")
	check(g.roster_enabled() and g.satellite_enabled() and codec.codec._typed_scope(g),"actual native typed geometry")
	check(bot.human_seat==0 and g.home_food_handoff_seat==0,"actual human handoff and AI seat")
	check(range(1,6).all(func(i):return bot._selected(i)) and not bot._selected(0),"AI scope only five seats")
	print("R36 Started native; advancing 90 ticks")
	flow(g,bot,90)
	data["before"]=state(g,bot,codec)
	check(g.ticks==90 and g.winner==-1,"advancing live native match")
	check(data.before.orders>0,"native AI recorded actual paid/normal orders")
	check(data.before.deposit.all(func(a):return a[0]>0),"all seats ordinary food deposits")
	check(data.before.game_encode_error=="" and data.before.ai_encode_error=="","canonical source payload encode")
	print("R36 saving at ",g.ticks)
	var saved=codec.save_session(g,bot,session.seed)
	if not check(saved.ok,"full private save "+saved.get("error","")):finish(data);return
	var text:String=saved.text;data["saved_bytes"]=text.to_utf8_buffer().size();data["saved_sha256"]=text.sha256_text()
	check(not PriorSession.new().restore_session(text).ok,"old session codec rejects R36 envelope")
	var body:Dictionary=JSON.parse_string(JSON.parse_string(text).body)
	check(not PriorModel.new().restore_model(body.model).ok,"old model codec rejects R36 envelope")
	var env:Dictionary=JSON.parse_string(text);env.sha256="0".repeat(64)
	check(not codec.restore_session(JSON.stringify(env)).ok,"tampered canonical hash rejected")
	check(not Private.resume("crossroads_timber_frontier",6,text).ok,"wrong preset cannot restore R36")
	print("R36 restoring ",data.saved_bytes," bytes")
	var restored=Private.resume(Private.PRESET,6,text)
	if not check(restored.ok,"private cold restore "+restored.get("error","")):finish(data);return
	var g2=restored.model;var bot2=restored.bot
	check(not is_same(g,g2) and not is_same(bot,bot2),"fresh distinct restored native model/controller")
	check(restored.seed==session.seed and restored.preset==Private.PRESET,"seed and preset unchanged")
	data["restored"]=state(g2,bot2,codec)
	check(data.before==data.restored,"exact native and AI canonical state on restore")
	check(g2.map.stock_mask==g.map.stock_mask and g2.map.crossroads_ridges==g.map.crossroads_ridges,"exact real stock and terrain masks")
	check(g2.people.values().all(func(a):return a.path.is_empty() or a.path.get_typed_builtin()==TYPE_VECTOR2I),"restored moving actor typed paths")
	print("R36 deterministic continuation")
	flow(g,bot,80);flow(g2,bot2,80)
	data["continuous"]=state(g,bot,codec);data["resumed"]=state(g2,bot2,codec)
	check(data.continuous==data.resumed,"80 further ticks exact native and AI continuation")
	check(data.continuous.ticks==170 and data.continuous.orders>data.before.orders,"continued AI commands")
	check(g2.players[0].bank==g.players[0].bank and g2.players[0].deposited==g.players[0].deposited,"human economy same")
	finish(data)
