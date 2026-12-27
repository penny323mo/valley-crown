extends SceneTree
const NewModel=preload("res://frontier_current_timber_military_stance_match.gd")
const NewCodec=preload("res://frontier_current_timber_military_stance_checkpoint.gd")
const OldModel=preload("res://frontier_v17_civic_crossroads_timber_match.gd")
const OldCodec=preload("res://frontier_v17_civic_crossroads_timber_match_checkpoint.gd")
var checks:int=0
var failures:Array=[]
var stance_receipt:Dictionary={}
var samples:Array=[]
var adverse:Array=[]
func _initialize():run.call_deferred()
func ck(ok:bool,msg:String)->bool:
 checks+=1
 if not ok:failures.append(msg);push_error(msg)
 print("CHECK ",checks," ",ok," ",msg)
 return ok
func state_guard(g)->String:
 return Marshalls.raw_to_base64(var_to_bytes([g.ticks,g.people,g.sites,g.stock,g.players,g.blockers,g._bfs_epoch,g._bfs_seen,g._bfs_target,g._bfs_parent])).sha256_text()
func model_setup(g)->bool:
 return g.setup(4,"grand_estates_realm","stronghold","belt","plain",g.VALLEY_COMPACT_HALL_COMBAT,0,OldModel.OPEN_MODEL_PROFILE,OldModel.OPEN_MODEL_IDS[4])
func roundtrip(g,id:int,label:String)->bool:
 var c=NewCodec.new();var saved:Dictionary=c.save_model(g)
 if not ck(saved.ok,"typed source save "+label+": "+str(saved.get("error",""))):return false
 var r:Dictionary=c.restore_model(saved.text)
 if not ck(r.ok,"typed exact restore "+label+": "+str(r.get("error",""))):return false
 var restored=r.model;var again:Dictionary=c.save_model(restored)
 if not ck(again.ok and again.text==saved.text and restored.ticks==g.ticks and restored.people[id].get("military_stance",{})==g.people[id].get("military_stance",{}) and restored.bank(0)==g.bank(0),"byte exact warm/cold typed model and stance "+label):return false
 # Independent two freshly decoded candidates, one actual tick each. The original
 # ordinary native actor is not mutated for a diagnostic.
 var clone:Dictionary=c.restore_model(saved.text)
 if not ck(clone.ok,"second independent restore "+label):return false
 restored.advance_ticks(1);clone.model.advance_ticks(1)
 var l:Dictionary=c.save_model(restored);var rr:Dictionary=c.save_model(clone.model)
 if not ck(l.ok and rr.ok and l.text==rr.text and restored.ticks==g.ticks+1,"exact actual post-restore one-tick continuation "+label+": "+str(l.get("error",""))+"/"+str(rr.get("error",""))):return false
 samples.append({"label":label,"tick":g.ticks,"actor":id,"stance":json_safe(g.people[id].get("military_stance",{})),"model_sha256":saved.text.sha256_text(),"bytes":saved.text.to_utf8_buffer().size(),"next_tick_sha256":l.text.sha256_text()})
 return true
func json_safe(v:Variant)->Variant:
 if v is Vector2i:return [v.x,v.y]
 if v is Dictionary:
  var d:Dictionary={}
  for k in v:d[str(k)]=json_safe(v[k])
  return d
 return v
func adversarial(g,id:int)->bool:
 var c=NewCodec.new();var good:Dictionary=c.save_model(g)
 if not ck(good.ok,"actual valid native stance origin of adversarial typed envelopes"):return false
 for mode:String in ["bad_kind","far_anchor","stop_pursue","wrong_target","worker_stance","unknown_field","new_envelope_cross"]:
  var e:Dictionary=JSON.parse_string(good.text)
  c.error="";c.nodes=0
  var d:Dictionary=c._unpack(JSON.parse_string(e.payload));var st:Dictionary=d.people[id].military_stance
  match mode:
   "bad_kind":st["kind"]="attack"
   "far_anchor":st["anchor"]+=Vector2i(20,0)
   "stop_pursue":st["kind"]="stop";st["phase"]="pursue"
   "wrong_target":st["target"]={"kind":"unit","id":999999}
   "worker_stance":d.people[g.players[0].worker_ids[0]]["military_stance"]=st.duplicate(true)
   "unknown_field":st["invented"]=true
   "new_envelope_cross":e["format"]=OldCodec.POCKET_FORMAT
  c.error="";c.nodes=0;e["payload"]=JSON.stringify(c._pack(d));e["sha256"]=e.payload.sha256_text()
  if not ck(c.error.is_empty(),"adverse test packs typed malformed candidate "+mode):return false
  var rejected:Dictionary=c.restore_model(JSON.stringify(e))
  if not ck(not rejected.ok,"malformed stance envelope rejected "+mode):return false
  adverse.append({"mode":mode,"actual_error":rejected.error})
 var unchanged:Dictionary=c.save_model(g)
 return ck(unchanged.ok and unchanged.text==good.text,"adverse decode never mutated genuine live model")
func finish(ok:bool):
 var out:String=OS.get_environment("VC_STANCE_TYPED_OUT")
 var f=FileAccess.open(out+"/receipt.json",FileAccess.WRITE)
 if f!=null:f.store_string(JSON.stringify({"schema":"vc-private-current-typed-native-stance-model-restore/1","native_only":true,"public":false,"native_ui":false,"browser":false,"actual_model_codec_only":true,"old_scope_separate":true,"checks":checks,"failures":failures,"samples":samples,"adverse":adverse,"actual_stance":stance_receipt}, "  "))
 quit(0 if ok and failures.is_empty() else 1)
func run():
 var old=OldModel.new();var live=NewModel.new();var oc=OldCodec.new();var nc=NewCodec.new()
 if not ck(model_setup(old) and model_setup(live) and old.get_script()==OldModel and live.get_script()==NewModel and not old.current_military_stance_scope() and live.current_military_stance_scope(),"separate actual normal typed old/new opening; old stance default off"):
  finish(false);return
 if not ck(not NewModel.new().setup(2) and not NewModel.new().setup(6),"new 4P only explicitly refuses 2P/6P setup"):finish(false);return
 var oldsave:Dictionary=oc.save_model(old);var newsave:Dictionary=nc.save_model(live)
 if not ck(oldsave.ok and newsave.ok,"actual both typed opening saves "+str(oldsave.get("error",""))+"/"+str(newsave.get("error",""))):finish(false);return
 if not ck(not oc.restore_model(newsave.text).ok and not nc.restore_model(oldsave.text).ok and not oc.save_model(live).ok and not nc.save_model(old).ok,"strict old/new model and envelope cross-rejection"):finish(false);return
 var oldrest:Dictionary=oc.restore_model(oldsave.text)
 if not ck(oldrest.ok and oc.save_model(oldrest.model).text==oldsave.text and not oldrest.model.current_military_stance_scope(),"old original exact model roundtrip unchanged"):finish(false);return
 var ok:bool=run_stance_proof(live)
 var after:Dictionary=oc.save_model(old)
 ok=ck(after.ok and after.text==oldsave.text and not old.current_military_stance_scope(),"old isolated original opening never mutated by optional new stance test") and ok
 finish(ok)

func stance_exact(g,a:Dictionary,kind:String,anchor:Vector2i)->bool:
 return a.military_stance.kind==kind and a.military_stance.anchor==anchor and g.map.distance(a.pos-anchor)<=8
func arrive_pair(g,own:int,foe:int,p:Vector2i,q:Vector2i)->bool:
 var tick:int=g.ticks;var bank:Array=[g.bank(0),g.bank(2)]
 if not ck(g.order_move(0,own,p) and g.order_move(2,foe,q) and g.ticks==tick and g.bank(0)==bank[0] and g.bank(2)==bank[1],"ordinary legal own/opposing neutral moves no charge or time injection"):return false
 for i:int in 1200:
  if g.people[own].pos==p and g.people[foe].pos==q and g.people[own].mode=="idle" and g.people[foe].mode=="idle":return true
  g.advance_ticks(1)
 return ck(false,"bounded actual neutral troop arrival")
func run_stance_proof(g)->bool:
 var own:int=-1;var foe:int=-1
 for id:int in g.players[0].troop_ids:
  if g.people[id].kind=="spear":own=id;break
 for id:int in g.players[2].troop_ids:
  if g.people[id].kind=="spear":foe=id;break
 if not ck(own>=0 and foe>=0 and g.people[own].hp>0 and g.people[foe].hp>0 and not g.allied(0,2),"actual two original opposing military actors, no spawn"):return false
 var p:Vector2i=Vector2i.ZERO;var direction:Vector2i=Vector2i.ZERO
 var centers:Array=g.map.area(Vector2i.ZERO,12)
 centers.sort_custom(func(a,b):return g.map.distance(a)<g.map.distance(b))
 for c:Vector2i in centers:
  for d:Vector2i in [Vector2i.RIGHT,Vector2i.DOWN,Vector2i.LEFT,Vector2i.UP]:
   if [0,1,2,3,4,5,6].all(func(k):return g._free(c+d*k)) and g._free(c-d*2):p=c;direction=d;break
  if direction!=Vector2i.ZERO:break
 if not ck(direction!=Vector2i.ZERO,"genuine legal contiguous neutral stance target route"):return false
 var close:Vector2i=p+direction;var local:Vector2i=p+direction*3;var far:Vector2i=p+direction*6
 if not arrive_pair(g,own,foe,p,close):return false
 var a:Dictionary=g.people[own];var b_actor:Dictionary=g.people[foe]
 if not ck(g._visible(0,b_actor.pos) and g._attack_in_range("unit",g._target("unit",foe),g.unit_spec(a.kind),a.pos),"actual current opposing unit in native strike range"):return false
 var before:String=state_guard(g)
 if not ck(g.current_military_stance_scope() and g.get_script()==NewModel,"new explicit typed 4P native stance scope not QA flag"):return false
 before=state_guard(g)
 if not ck(not g.set_military_stance(2,own,"stop") and not g.set_military_stance(0,g.players[0].worker_ids[0],"stop") and not g.set_military_stance(0,own,"invented") and before==state_guard(g),"wrong owner, worker and unknown command rejected exact model"):return false
 var now:int=g.ticks;var bank:Array=g.bank(0);var hp:float=b_actor.hp
 if not ck(g.order_move(0,own,p-direction*2) and a.mode=="move" and g.set_military_stance(0,own,"stop") and stance_exact(g,a,"stop",p) and a.pos==p and a.path.is_empty() and a.attack.is_empty() and g.ticks==now and g.bank(0)==bank,"actual STOP retires real MOVE immediately at actual anchor, no fee/tick"):return false
 if not roundtrip(g,own,"stop-command"):return false
 var stop_hit:int=-1;var stop_samples:Array=[]
 for i:int in 40:
  g.advance_ticks(1)
  if not ck(a.pos==p and a.path.is_empty() and stance_exact(g,a,"stop",p),"actual native STOP never moves or queues chase"):return false
  stop_samples.append({"tick":g.ticks,"cell":[a.pos.x,a.pos.y],"hp":b_actor.hp,"cool":a.cool,"mode":a.mode})
  if b_actor.hp<hp:stop_hit=g.ticks;break
 if not ck(stop_hit>now and b_actor.hp>0 and a.cool>0 and a.mode=="attack" and a.attack.id==foe,"actual STOP stationary native committed hit and normal cooldown"):return false
 if not roundtrip(g,own,"stop-actual-hit") or not adversarial(g,own):return false
 var hp_after:float=b_actor.hp
 if not ck(g.order_move(2,foe,far),"actual opposing unit ordinary movement out of STOP range"):return false
 var out_of_range_hp:float=-1.;var escaped:bool=false
 for i:int in 100:
  g.advance_ticks(1)
  if not ck(a.pos==p and a.path.is_empty(),"actual STOP stationary while current opponent departs"):return false
  if not g._attack_in_range("unit",g._target("unit",foe),g.unit_spec(a.kind),a.pos):
   if out_of_range_hp<0:out_of_range_hp=b_actor.hp
   elif not ck(b_actor.hp==out_of_range_hp,"actual STOP no further damage out of legal range"):return false
  if b_actor.pos==far and b_actor.mode=="idle":escaped=true;break
 if not ck(escaped and out_of_range_hp>0 and b_actor.hp==out_of_range_hp,"actual STOP hostile escapes without pursuit"):return false
 stance_receipt["stop"]={"anchor":[p.x,p.y],"actor":own,"foe":foe,"command_tick":now,"hit_tick":stop_hit,"hp_before":hp,"hp_after":hp_after,"escape_tick":g.ticks,"escape_hp":out_of_range_hp,"samples":stop_samples,"actual_stationary":true}
 if not ck(g.order_move(2,foe,local),"actual current hostile approaches inside DEFEND leash but outside strike range"):return false
 for i:int in 150:
  if b_actor.pos==local and b_actor.mode=="idle":break
  g.advance_ticks(1)
 if not ck(b_actor.pos==local and b_actor.mode=="idle" and b_actor.hp>0 and g._visible(0,b_actor.pos) and g._stance_inside(p,b_actor.pos) and not g._attack_in_range("unit",g._target("unit",foe),g.unit_spec(a.kind),p),"actual current valid DEFEND local target beyond immediate native strike range"):return false
 now=g.ticks;hp=b_actor.hp;bank=g.bank(0)
 if not ck(g.set_military_stance(0,own,"defend") and stance_exact(g,a,"defend",p) and a.pos==p and g.ticks==now and g.bank(0)==bank,"actual DEFEND records local current anchor at real command, no fee/tick"):return false
 if not roundtrip(g,own,"defend-command"):return false
 var defend_samples:Array=[];var moved:bool=false;var defend_hit:int=-1;var pursuit_saved:bool=false
 for i:int in 100:
  g.advance_ticks(1)
  if not ck(g._stance_inside(p,a.pos) and a.path.all(func(c):return g._stance_inside(p,c)),"actual DEFEND pursuit within real world 3m leash"):return false
  if not pursuit_saved and a.military_stance.phase=="pursue" and not a.path.is_empty():
   if not roundtrip(g,own,"defend-actual-pursuit"):return false
   pursuit_saved=true
  if a.pos!=p:moved=true
  defend_samples.append({"tick":g.ticks,"cell":[a.pos.x,a.pos.y],"foe_cell":[b_actor.pos.x,b_actor.pos.y],"hp":b_actor.hp,"mode":a.mode,"phase":a.military_stance.phase})
  if b_actor.hp<hp:defend_hit=g.ticks;break
 if not ck(pursuit_saved and moved and defend_hit>now and b_actor.hp>0 and a.attack.id==foe,"actual DEFEND bounded pursuit then actual damage"):return false
 if not roundtrip(g,own,"defend-actual-hit"):return false
 if not ck(g.order_move(2,foe,far),"ordinary opposing movement out of actual DEFEND leash"):return false
 var left:bool=false;var returned:bool=false;var return_seen:bool=false;var outside_hp:float=-1.
 for i:int in 150:
  g.advance_ticks(1)
  if not ck(g._stance_inside(p,a.pos) and a.path.all(func(c):return g._stance_inside(p,c)),"DEFEND never leaves physical anchor leash"):return false
  if not g._stance_inside(p,b_actor.pos):
   left=true
   if outside_hp<0:outside_hp=b_actor.hp
   elif not ck(b_actor.hp==outside_hp,"actual DEFEND no damage after hostile leaves leash"):return false
  if a.military_stance.phase=="return" and not return_seen:
   if not roundtrip(g,own,"defend-actual-return"):return false
   return_seen=true
  defend_samples.append({"tick":g.ticks,"cell":[a.pos.x,a.pos.y],"foe_cell":[b_actor.pos.x,b_actor.pos.y],"hp":b_actor.hp,"mode":a.mode,"phase":a.military_stance.phase})
  if left and return_seen and a.pos==p and a.military_stance.phase=="hold" and a.path.is_empty():returned=true;break
 if not ck(left and return_seen and returned and a.attack.is_empty() and a.mode=="idle","actual DEFEND retires departing threat and returns exact original current anchor"):return false
 if not roundtrip(g,own,"defend-actual-anchor-returned"):return false
 stance_receipt["defend"]={"anchor":[p.x,p.y],"actor":own,"foe":foe,"command_tick":now,"hit_tick":defend_hit,"return_tick":g.ticks,"hp_before":hp,"hp_after":outside_hp,"samples":defend_samples,"actual_leash_metres":3.,"actual_return_exact":true}
 before=state_guard(g)
 if not ck(not g.order_move(2,own,p-direction) and before==state_guard(g) and a.has("military_stance"),"rejected explicit move retains exact existing stance"):return false
 if not ck(g.order_move(0,own,p-direction*2) and not a.has("military_stance") and a.mode=="move" and a.attack.is_empty(),"actual accepted ordinary move explicitly cancels prior stance"):return false
 if not roundtrip(g,own,"explicit-move-retired-stance"):return false
 stance_receipt["actual_explicit_move_cancels"]=true
 return true
