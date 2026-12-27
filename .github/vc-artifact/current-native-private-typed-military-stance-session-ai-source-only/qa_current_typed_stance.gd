extends SceneTree
const OldModel=preload("res://frontier_v17_civic_crossroads_timber_match.gd")
const NewModel=preload("res://frontier_current_timber_military_stance_match.gd")
const OldCodec=preload("res://frontier_v17_civic_crossroads_timber_match_checkpoint.gd")
const NewCodec=preload("res://frontier_current_timber_military_stance_checkpoint.gd")
const OldAI=preload("res://frontier_v19_civic_crossroads_timber_secure_composition_ai.gd")
const NewAI=preload("res://frontier_current_timber_military_stance_ai.gd")
const OldSession=preload("res://frontier_v19_civic_crossroads_timber_secure_composition_session.gd")
const NewSession=preload("res://frontier_current_timber_military_stance_session.gd")
const Stationary=preload("res://frontier_v9_stationary_defense.gd")
const SEED:int=1
var checks:int=0
var failures:Array=[]
var phases:Array=[]
var equivalence:Array=[]
func _initialize():run.call_deferred()
func ck(ok:bool,reason:String)->bool:
 checks+=1
 if not ok:failures.append(reason);push_error(reason)
 print("CHECK ",checks," ",ok," ",reason)
 return ok
func normal_setup(g)->bool:
 if not g.setup(4,"grand_estates_realm","stronghold","belt","plain",g.VALLEY_COMPACT_HALL_COMBAT,0,OldModel.OPEN_MODEL_PROFILE,OldModel.OPEN_MODEL_IDS[4]):return false
 g.enable_home_food_handoff(0)
 return g.home_food_handoff_seat==0
func step(g,bot):
 g.advance_ticks(1)
 bot.update()
func encoded(c,v:Variant)->String:
 c.error="";c.nodes=0
 var r:Variant=c._pack(v)
 return JSON.stringify(r) if c.error.is_empty() else ""
func parity(old,ob,live,nb)->bool:
 var oc=OldCodec.new();var nc=NewCodec.new()
 var a:Dictionary=oc._encode_payload(old);var b:Dictionary=nc._encode_payload(live)
 if not ck(a.layout_variant==OldModel.VARIANT_ID and b.layout_variant==NewModel.STANCE_LAYOUT_VARIANT,"distinct actual typed layout discriminators at tick "+str(old.ticks)):return false
 b["layout_variant"]=a.layout_variant
 var ca:String=encoded(oc,a);var cb:String=encoded(nc,b)
 var os=OldSession.new();var ns=NewSession.new()
 var ap:String=encoded(oc,os._snapshot(ob,OldSession.GuardedKind));var bp:String=encoded(nc,ns._snapshot(nb,NewSession.GuardedKind))
 if not ck(not ca.is_empty() and ca==cb and not ap.is_empty() and ap==bp and old.ticks==live.ticks and not old.current_military_stance_scope() and live.current_military_stance_scope(),"actual identical old/new native model and AI policy state at same tick, except explicit layout version"):return false
 equivalence.append({"tick":old.ticks,"actual_common_model_sha256":ca.sha256_text(),"actual_common_ai_sha256":ap.sha256_text(),"actual_banks":old.players.map(func(p):return p.bank.duplicate())})
 return true
func roundtrip(g,bot,id:int,label:String,advance:bool=true)->bool:
 var c=NewSession.new();var saved:Dictionary=c._save_session(g,bot,SEED,null)
 if not ck(saved.ok,"new exact typed native session save "+label+": "+str(saved.get("error",""))):return false
 var x:Dictionary=c._restore_session(saved.text,null)
 if not ck(x.ok and x.model.get_script()==NewModel and x.bot.get_script()==NewAI and is_same(x.model,x.bot.match_state) and x.seed==SEED and x.kind==NewSession.GuardedKind,"exact current session restore and typed AI/model identity "+label+": "+str(x.get("error",""))):return false
 var ss:Dictionary=c._save_session(x.model,x.bot,SEED,null)
 if not ck(ss.ok and ss.text==saved.text and x.model.people[id].get("military_stance",{})==g.people[id].get("military_stance",{}) and x.model.ticks==g.ticks,"exact session and stance byte reencode "+label):return false
 var before:int=g.ticks;var st:Dictionary=g.people[id].get("military_stance",{}).duplicate(true)
 var next_sha:String=""
 if advance:
  step(g,bot);step(x.model,x.bot)
  var direct:Dictionary=c._save_session(g,bot,SEED,null);var resumed:Dictionary=c._save_session(x.model,x.bot,SEED,null)
  if not ck(direct.ok and resumed.ok and direct.text==resumed.text and g.ticks==before+1 and g.ticks==x.model.ticks,"actual uninterrupted vs restored normal AI+model next tick byte exact "+label+": "+str(direct.get("error",""))+"/"+str(resumed.get("error",""))):return false
  next_sha=direct.text.sha256_text()
 phases.append({"label":label,"tick":before,"bytes":saved.text.to_utf8_buffer().size(),"sha256":saved.text.sha256_text(),"next_tick_sha256":next_sha,"stance":json_safe(st),"actor":id})
 return true
func json_safe(v:Variant)->Variant:
 if v is Vector2i:return [v.x,v.y]
 if v is Dictionary:
  var d:Dictionary={}
  for k in v:d[str(k)]=json_safe(v[k])
  return d
 return v
func finish(ok:bool):
 var out:String=OS.get_environment("VC_STANCE_TYPED_OUT")
 var f=FileAccess.open(out+"/receipt.json",FileAccess.WRITE)
 if f!=null:f.store_string(JSON.stringify({"schema":"vc-private-current-typed-native-stance-session-ai/1","native_only":true,"actual_native_session_model_ai_only":true,"view_slot_ui_browser_not_qualified":true,"public":false,"checks":checks,"failures":failures,"phases":phases,"equivalence":equivalence}, "  "))
 quit(0 if ok and failures.is_empty() else 1)
func proof()->bool:
 var old=OldModel.new();var live=NewModel.new()
 if not ck(normal_setup(old) and normal_setup(live) and not Stationary.active(old) and not Stationary.active(live),"ordinary exact old/new scenario setup; legacy external defense not active in either"):return false
 var ob=OldAI.new(old,0,SEED);var nb=NewAI.new(live,0,SEED);var os=OldSession.new();var ns=NewSession.new()
 if not ck(ob.get_script()==OldAI and nb.get_script()==NewAI and os._kind(ob)==OldSession.GuardedKind and ns._kind(nb)==NewSession.GuardedKind and os._kind(nb)=="" and ns._kind(ob)=="" and ob._lab_model(old) and nb._lab_model(live) and not ob._lab_model(live) and not nb._lab_model(old),"strict distinct controller kind and inherited policy only"):return false
 if not parity(old,ob,live,nb):return false
 for i:int in 120:
  step(old,ob);step(live,nb)
  if (i+1)%60==0 and not parity(old,ob,live,nb):return false
 if not ck(ob.next_tick>0 and nb.next_tick==ob.next_tick and equivalence[-1].actual_common_ai_sha256!=equivalence[0].actual_common_ai_sha256,"actual normal AI policy advanced in both exact model scopes, not inert"):return false
 var op:Dictionary=os._save_session(old,ob,SEED,null);var np:Dictionary=ns._save_session(live,nb,SEED,null)
 if not ck(op.ok and np.ok,"actual ordinary AI state session saves "+str(op.get("error",""))+"/"+str(np.get("error",""))):return false
 if not ck(not os._restore_session(np.text,null).ok and not ns._restore_session(op.text,null).ok and not os._save_session(live,nb,SEED,null).ok and not ns._save_session(old,ob,SEED,null).ok,"exact old/new AI session and model cross-rejected"):return false
 var restore_old:Dictionary=os._restore_session(op.text,null)
 if not ck(restore_old.ok and os._save_session(restore_old.model,restore_old.bot,SEED,null).text==op.text,"legacy old session exact roundtrip unchanged"):return false
 var own:int=-1
 for id:int in live.players[0].troop_ids:
  if live.people[id].kind=="spear" and live.people[id].hp>0:own=id;break
 if not ck(own>0 and live._visible(0,live.people[own].pos),"genuine original own current live military after ordinary AI ticks"):return false
 var a:Dictionary=live.people[own];var anchor:Vector2i=a.pos;var money:Array=live.bank(0);var tick:int=live.ticks
 if not ck(live.set_military_stance(0,own,"stop") and a.military_stance.kind=="stop" and a.military_stance.anchor==anchor and live.ticks==tick and live.bank(0)==money,"actual ordinary current human STOP no fee or clock change"):return false
 if not roundtrip(live,nb,own,"stop-current-native-session"):return false
 for i:int in 30:
  step(live,nb)
  if not ck(a.pos==anchor and a.path.is_empty() and a.military_stance.kind=="stop","actual uninterrupted native STOP remains stationary with ordinary AI active"):return false
 if not roundtrip(live,nb,own,"stop-after-ordinary-ai"):return false
 if not ck(live.set_military_stance(0,own,"defend") and a.military_stance.kind=="defend" and a.military_stance.anchor==a.pos,"actual current human DEFEND with ordinary AI active"):return false
 if not roundtrip(live,nb,own,"defend-current-native-session"):return false
 for i:int in 30:
  step(live,nb)
  if not ck(live._stance_inside(anchor,a.pos) and a.path.all(func(c):return live._stance_inside(anchor,c)),"actual native DEFEND leash with ordinary AI active"):return false
 if not roundtrip(live,nb,own,"defend-after-ordinary-ai"):return false
 var moved:bool=false
 for c:Vector2i in live.map.area(a.pos,3):
  if c!=a.pos and live._visible(0,c) and live._free(c) and live.order_move(0,own,c):moved=true;break
 if not ck(moved and a.mode=="move" and not a.has("military_stance"),"actual accepted current ordinary MOVE clears previous stance with AI active"):return false
 if not roundtrip(live,nb,own,"ordinary-move-retired-stance-session"):return false
 if not ck(os._save_session(old,ob,SEED,null).text==op.text and not old.current_military_stance_scope(),"unchanged old separate live session throughout optional stance test"):return false
 return true
func run():
 finish(proof())
