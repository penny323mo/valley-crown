extends SceneTree
const Open=preload("res://frontier_v23_crossroads_riverwood_initial.gd")
const OldOpen=preload("res://frontier_v17_civic_crossroads_timber_initial.gd")
const AI=preload("res://frontier_v23_crossroads_riverwood_ai.gd")
const OldAI=preload("res://frontier_v19_civic_crossroads_timber_secure_composition_ai.gd")
const NewSession=preload("res://frontier_v23_crossroads_riverwood_session.gd")
const OldSession=preload("res://frontier_v19_civic_crossroads_timber_secure_composition_session.gd")
var checks:=0
var failures:Array=[]
func _initialize():run.call_deferred()
func ck(ok:bool,msg:String)->bool:
 checks+=1
 if not ok:failures.append(msg);print("R217 HOLD ",msg)
 return ok
func emit(out:String,r:Dictionary):
 r.checks=checks;r.failures=failures
 var f:=FileAccess.open(out,FileAccess.WRITE)
 if f==null:quit(4);return
 f.store_string(JSON.stringify(r,"  ",true));f.close();print("R217 ",JSON.stringify({"n":r.seats,"stage":r.stage,"checks":checks,"failures":failures}));quit(0 if failures.is_empty() else 1)
func digest(c,g,b,kind:String)->String:
 c.codec.error="";c.codec.nodes=0
 var a:Variant=c.codec._pack(c.codec._encode_payload(g))
 if not c.codec.error.is_empty():return "ERR"
 c.codec.error="";c.codec.nodes=0
 var v:Variant=c.codec._pack(c._snapshot(b,kind))
 if not c.codec.error.is_empty():return "ERR"
 return JSON.stringify([a,v]).sha256_text()
func step(g,b):
 b.update();g.advance_ticks(1)
func run():
 var n:=int(OS.get_environment("VC_N"));var out:=OS.get_environment("VC_OUT")
 if n not in [2,4,6] or DisplayServer.get_name()!="headless" or not out.is_absolute_path() or FileAccess.file_exists(out):quit(2);return
 var g=Open.fresh(n);var old=OldOpen.fresh(n)
 var r:Dictionary={"schema":"vc-r217-actual-riverwood-typed-session/1","seats":n,"stage":"opening","public":false,"product_menu":false}
 if not ck(g!=null and old!=null and g.riverwood_enabled(),"actual qualified Riverwood geometry constructed"):emit(out,r);return
 var b=AI.new(g,-1,5);var ob=OldAI.new(old,-1,5);var ns:=NewSession.new();var os:=OldSession.new()
 ck(b.get_script()==AI and b.next_tick==1 and b.observed_orders.is_empty(),"separate exact AI identity starts at ordinary tick1")
 for seat:int in n:ck(b._selected(seat) and ob._selected(seat),"actual old/new explicit AI seat admitted")
 ck(not b._lab_model(old) and not ob._lab_model(g),"old/new model admission strictly separate")
 var s:Dictionary=ns.save_session(g,b,5);var prior:Dictionary=os.save_session(old,ob,5)
 if not ck(s.ok and prior.ok,"actual strict opening both lineages: "+str(s.get("error",""))):emit(out,r);return
 var cold:Dictionary=ns.restore_session(s.text)
 if not ck(cold.ok and cold.bot.get_script()==AI and ns.codec._source_compare(cold.model,g,false).ok,"actual cold separate model/AI opening"):emit(out,r);return
 ck(not os.restore_session(s.text).ok and not os.save_session(g,b,5).ok and not ns.restore_session(prior.text).ok and not ns.save_session(old,ob,5).ok,"strict old/new mutual wire and type rejection")
 r.opening_sha256=s.text.sha256_text();r.old_opening_sha256=prior.text.sha256_text();r.stage="natural_600"
 for i:int in 600:
  if g.winner>=0 or old.winner>=0:break
  step(g,b);step(old,ob)
 while g.winner<0 and g.ticks==b.next_tick:step(g,b)
 while old.winner<0 and old.ticks==ob.next_tick:step(old,ob)
 var current:Dictionary=ns.save_session(g,b,5);var oldcurrent:Dictionary=os.save_session(old,ob,5)
 r.natural_tick=g.ticks;r.actual_orders=b.observed_orders.size();r.paid_sites=g.sites.size();r.actors=g.people.size();r.winner=g.winner;r.geometry_receipt=g.riverwood_receipt
 if not ck(current.ok and oldcurrent.ok and not b.observed_orders.is_empty(),"actual autonomous orders, ordinary paid model and both strict session saves: "+str(current.get("error",""))):emit(out,r);return
 r.natural_sha256=current.text.sha256_text();r.old_natural_sha256=oldcurrent.text.sha256_text()
 var resumed:Dictionary=ns.restore_session(current.text)
 if not ck(resumed.ok and resumed.bot.get_script()==AI and resumed.model.riverwood_enabled(),"actual strict natural cold new session"):emit(out,r);return
 var a:=digest(ns,g,b,NewSession.GuardedKind)
 ck(a!="ERR" and a==digest(ns,resumed.model,resumed.bot,NewSession.GuardedKind),"actual exact authority and AI digest natural checkpoint")
 r.stage="cold_future_120";var progressed:=0
 for i:int in 120:
  if g.winner>=0 or resumed.model.winner>=0:break
  step(g,b);step(resumed.model,resumed.bot);progressed+=1
 ck(progressed==120 and g.ticks==resumed.model.ticks and digest(ns,g,b,NewSession.GuardedKind)==digest(ns,resumed.model,resumed.bot,NewSession.GuardedKind),"actual cold model/AI future 120 ticks exact")
 r.future_tick=g.ticks;r.future_exact_ticks=progressed;r.future_digest=digest(ns,g,b,NewSession.GuardedKind)
 ck(os.restore_session(oldcurrent.text).ok and not ns.restore_session(oldcurrent.text).ok and not os.restore_session(current.text).ok,"genuine old checkpoint retained and cross envelopes blocked")
 r.stage="actual_terminal";emit(out,r)
