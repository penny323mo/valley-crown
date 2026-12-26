extends SceneTree
const Model=preload("res://frontier_v24_crossroads_paid_village_match.gd")
const Open=preload("res://frontier_v24_crossroads_paid_village_initial.gd")
const OldOpen=preload("res://frontier_v17_civic_crossroads_timber_initial.gd")
const AI=preload("res://frontier_v24_crossroads_paid_village_ai.gd")
const OldAI=preload("res://frontier_v19_civic_crossroads_timber_secure_composition_ai.gd")
const NewModel=preload("res://frontier_v24_crossroads_paid_village_match_checkpoint.gd")
const OldModel=preload("res://frontier_v17_civic_crossroads_timber_match_checkpoint.gd")
const NewSession=preload("res://frontier_v24_crossroads_paid_village_session.gd")
const OldSession=preload("res://frontier_v19_civic_crossroads_timber_secure_composition_session.gd")
var checks:=0
var failures:Array=[]
func _initialize():run.call_deferred()
func ck(ok:bool,msg:String)->bool:
 checks+=1
 if not ok:failures.append(msg);print("R214 HOLD ",msg)
 return ok
func emit(out:String,r:Dictionary):
 r.checks=checks;r.failures=failures
 var f:=FileAccess.open(out,FileAccess.WRITE)
 if f==null:quit(4);return
 f.store_string(JSON.stringify(r,"  ",true));f.close();print("R214 ",JSON.stringify({"n":r.seats,"stage":r.stage,"checks":checks,"failures":failures}));quit(0 if failures.is_empty() else 1)
func model_digest(g)->String:
 return JSON.stringify([g.ticks,g.players,g.people,g.stock,g.sites,g.outposts,g.blockers,g.map.solid,g.map.reclaimed],"",true).sha256_text()
func session_digest(c,g,b,kind:String)->String:
 c.codec.error="";c.codec.nodes=0
 var a:Variant=c.codec._pack(c.codec._encode_payload(g))
 if not c.codec.error.is_empty():return "ERR"
 c.codec.error="";c.codec.nodes=0
 var v:Variant=c.codec._pack(c._snapshot(b,kind))
 if not c.codec.error.is_empty():return "ERR"
 return JSON.stringify([a,v]).sha256_text()
func actual_reveal(g,seat:int,actor:int,id:int)->bool:
 var target:Dictionary=g.sites[id];var cells:Array=g.map.area(target.pos,4).filter(func(c):return g._free(c))
 cells.sort_custom(func(a,b):return g.map.distance(g.people[actor].pos-a)<g.map.distance(g.people[actor].pos-b))
 for c:Vector2i in cells:
  if not g.order_move(seat,actor,c):continue
  for i:int in 1800:
   if g._visible(seat,target.pos):return true
   if g.people[actor].hp<=0 or g.winner>=0:return false
   g.advance_ticks(1)
  return false
 return false
func run():
 var n:=int(OS.get_environment("VC_N"));var out:=OS.get_environment("VC_OUT")
 if n not in [2,4,6] or DisplayServer.get_name()!="headless" or not out.is_absolute_path() or FileAccess.file_exists(out):quit(2);return
 var g=Open.pristine(n);var original=OldOpen.fresh(n)
 var r:Dictionary={"schema":"vc-r214-actual-paid-village-typed-model-session/1","seats":n,"stage":"pristine","public":false,"product_menu":false}
 if not ck(g!=null and original!=null and g.get_script()==Model and model_digest(g)==model_digest(original) and not g.village_ready,"actual separate pristine model equals unchanged ordinary default"):emit(out,r);return
 var nc:=NewModel.new();var oc:=OldModel.new();var ns:=NewSession.new();var os:=OldSession.new()
 var original_digest:=model_digest(original)
 var old_save:Dictionary=oc.save_model(original)
 if not ck(old_save.ok and not nc.save_model(g).ok and not nc.save_model(original).ok and not oc.save_model(g).ok,"old default strict model saves, new incomplete and both cross-type saves rejected"):emit(out,r);return
 r.stage="actual_paid_prelude"
 if not ck(g.complete_paid_village(),"actual deterministic paid opening: "+g.village_failure):emit(out,r);return
 var start:int=g.ticks;r.actual_start_tick=start;r.opening_fingerprint=g.village_fingerprint;r.opening_sites=g.sites.size();r.opening_bank=g.bank(0)
 ck(g.village_enabled() and g.sites.size()==2*n and g.people.size()==9*n and not g.complete_paid_village(),"actual exactly two paid sites/player no repeated prelude")
 var start_model:Dictionary=nc.save_model(g)
 if not ck(start_model.ok,"strict standalone paid opening save: "+str(start_model.get("error",""))):emit(out,r);return
 ck(not oc.restore_model(start_model.text).ok and not oc.save_model(g).ok and not nc.restore_model(old_save.text).ok,"old/new model lineage mutual rejection")
 var cold:Dictionary=nc.restore_model(start_model.text)
 if not ck(cold.ok and cold.model.village_enabled() and nc._source_compare(cold.model,g,false).ok,"actual cold paid village start exact separate model"):emit(out,r);return
 r.start_model_sha256=start_model.text.sha256_text();r.old_model_sha256=old_save.text.sha256_text()
 r.stage="actual_natural_AI_after_paid_opening"
 # Existing unchanged qualified AI is created ONLY after actual paid
 # start tick. Old controller continues its own original model separately.
 var bot=AI.new(g,-1,5);var oldbot=OldAI.new(original,-1,5)
 if not ck(bot.next_tick==start+1 and bot.observed_orders.is_empty() and is_same(bot.match_state,g),"actual new AI begins after real prelude, not stale tick0"):emit(out,r);return
 for seat:int in n:ck(bot._selected(seat) and oldbot._selected(seat),"actual separate paid-village and old AI seats admitted")
 ck(not bot._lab_model(original) and not oldbot._lab_model(g),"actual old/new exact model admissions strictly separate")
 bot.update()
 ck(bot.observed_orders.is_empty() and g.ticks==start,"no actual AI decision before normal first tick")
 var opening_session:Dictionary=ns.save_session(g,bot,5)
 if not ck(opening_session.ok,"strict fresh optional session at correct actual tick: "+str(opening_session.get("error",""))):emit(out,r);return
 r.start_session_sha256=opening_session.text.sha256_text()
 for i:int in 400:
  oldbot.update();original.advance_ticks(1)
 while original.ticks==oldbot.next_tick:oldbot.update();original.advance_ticks(1)
 var old_session:Dictionary=os.save_session(original,oldbot,5)
 if not ck(old_session.ok,"genuine old unchanged session save: "+str(old_session.get("error",""))):emit(out,r);return
 ck(not os.restore_session(opening_session.text).ok and not os.save_session(g,bot,5).ok and not ns.restore_session(old_session.text).ok and not ns.save_session(original,oldbot,5).ok,"strict mutual session wire and model rejection")
 for i:int in 400:
  if g.winner>=0:break
  bot.update();g.advance_ticks(1)
 while g.winner<0 and g.ticks==bot.next_tick:bot.update();g.advance_ticks(1)
 var natural:Dictionary=ns.save_session(g,bot,5)
 r.natural_tick=g.ticks;r.actual_natural_orders=bot.observed_orders.duplicate(true);r.actual_natural_site_count=g.sites.size();r.actual_natural_actors=g.people.size();r.old_session_sha256=old_session.text.sha256_text()
 if not ck(natural.ok and not bot.observed_orders.is_empty(),"actual natural AI commands after paid village and strict session: "+str(natural.get("error",""))):emit(out,r);return
 var resumed:Dictionary=ns.restore_session(natural.text)
 if not ck(resumed.ok and resumed.model.village_enabled() and nc._source_compare(resumed.model,g,false).ok and resumed.bot.get_script()==AI,"actual cold exact new typed session/controller"):emit(out,r);return
 var d:=session_digest(ns,g,bot,NewSession.GuardedKind)
 ck(d!="ERR" and d==session_digest(ns,resumed.model,resumed.bot,NewSession.GuardedKind),"actual exact model+AI natural checkpoint digest")
 for i:int in 120:
  if g.winner>=0 or resumed.model.winner>=0:break
  bot.update();resumed.bot.update();g.advance_ticks(1);resumed.model.advance_ticks(1)
 ck(session_digest(ns,g,bot,NewSession.GuardedKind)==session_digest(ns,resumed.model,resumed.bot,NewSession.GuardedKind),"actual natural future 120 model+AI ticks exact")
 r.natural_session_sha256=natural.text.sha256_text();r.future_tick=g.ticks
 r.stage="actual_original_site_combat_and_destroyed_cold"
 var fighting=Open.fresh(n)
 if not ck(fighting!=null and fighting.village_enabled(),"independent actual completed paid scenario for ordinary combat"):emit(out,r);return
 # Controlled legal ordinary orders against a real visible enemy starting
 # house, never direct HP writes. No claim that natural AI chose this fight.
 var opposing:int=int(n/2);var id:int=opposing;var scout:int=fighting.players[0].troop_ids[1]
 if not ck(actual_reveal(fighting,0,scout,id) and fighting._visible(0,fighting.sites[id].pos) and fighting.attack(0,scout,"facility",id),"ordinary movement reveals real paid enemy house, actual attack allowed"):emit(out,r);return
 var hurt:=false
 for i:int in 1200:
  if fighting.sites[id].hp<180.0 and fighting.sites[id].hp>0.0:hurt=true;break
  fighting.advance_ticks(1)
 if not ck(hurt,"actual real ordinary attack damages original paid house"):emit(out,r);return
 var damaged:Dictionary=nc.save_model(fighting)
 if not ck(damaged.ok,"strict damaged original paid building model save: "+str(damaged.get("error",""))):emit(out,r);return
 var wounded:Dictionary=nc.restore_model(damaged.text)
 if not ck(wounded.ok and wounded.model.sites[id].hp==fighting.sites[id].hp and nc._source_compare(wounded.model,fighting,false).ok,"actual damaged original site cold exact"):emit(out,r);return
 r.actual_damaged_hp=fighting.sites[id].hp;r.actual_damaged_tick=fighting.ticks;r.damaged_save_sha256=damaged.text.sha256_text()
 for i:int in 1200:
  if fighting.sites[id].hp<=0.0:break
  fighting.advance_ticks(1);wounded.model.advance_ticks(1)
 if not ck(fighting.sites[id].hp==0.0 and wounded.model.sites[id].hp==0.0 and model_digest(fighting)==model_digest(wounded.model),"actual normal combat destroys original paid building, cold future exact"):emit(out,r);return
 ck(fighting.site_footprint("housing",fighting.sites[id].pos).all(func(c):return not fighting.blockers.has(c)),"actual destroyed paid building releases exact occupied footprint")
 var destroyed:Dictionary=nc.save_model(fighting)
 if not ck(destroyed.ok,"strict destroyed original paid site save: "+str(destroyed.get("error",""))):emit(out,r);return
 var gone:Dictionary=nc.restore_model(destroyed.text)
 ck(gone.ok and gone.model.sites[id].hp==0.0 and gone.model.village_enabled() and nc._source_compare(gone.model,fighting,false).ok,"actual destroyed original site cold restore never resurrects")
 r.actual_destroyed_site=id;r.actual_destroyed_tick=fighting.ticks;r.destroyed_save_sha256=destroyed.text.sha256_text()
 ck(oc.restore_model(old_save.text).ok and os.restore_session(old_session.text).ok and not ns.restore_session(old_session.text).ok,"original model/session bytes still independently accepted only by old codecs")
 r.stage="actual_terminal";emit(out,r)
