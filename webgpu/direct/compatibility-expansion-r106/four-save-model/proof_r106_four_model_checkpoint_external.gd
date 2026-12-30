extends SceneTree
## One future real model-only save-roundtrip test; no view/session/IO/phone.
const Entry=preload("res://frontier_r51_spacing_entry.gd")
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const Codec=preload("res://frontier_r106_four_model_checkpoint.gd")
var failures:Array[String]=[]
var r:Dictionary={"schema":"vc-r106-native-model-checkpoint-proof/1","pass":false,"fixture_grants":false,"ai_restored":false,"fog_restored":false,"local_slot":false,"actual_web":false}
func _initialize():call_deferred("run")
func check(ok:bool,why:String)->bool:
 if not ok:failures.append(why);printerr("FAIL ",why)
 return ok
func finish():
 r["pass"]=failures.is_empty();r["failures"]=failures
 print("R106_FOUR_MODEL_CHECKPOINT_PROOF ",JSON.stringify(r));quit(0 if failures.is_empty() else 1)
func wait_bank(g,cost:Array,limit:int)->bool:
 for i:int in limit:
  var b:Array=g.bank(0)
  if range(3).all(func(k):return b[k]>=cost[k]):return true
  g.advance_ticks(1)
 return false
func paid(before:Array,after:Array,cost:Array)->bool:
 return range(3).all(func(i):return before[i]-after[i]==cost[i])
func run():
 var opened:Dictionary=Entry.start(Scope.PRESET,4,1)
 if not check(opened.get("ok",false),"actual fresh native entry"):finish();return
 var g=opened.model
 if not check(Scope.controller(g,opened.bot) and g.ticks==0 and g.bank(0)==[115,110,24],"normal starts no grants"):finish();return
 var worker:=1
 var before:Array=g.bank(0)
 if not check(g.build_open(0,worker,"barracks",Vector2i(67,8)) and paid(before,g.bank(0),g._building_spec("barracks").cost),"actual ordinary paid barracks"):finish();return
 for i:int in 400:
  if g.sites[0].done:break
  g.advance_ticks(1)
 if not check(g.sites[0].done and wait_bank(g,g.AGE2_COST,1000),"native construction and income before ageII"):finish();return
 before=g.bank(0)
 if not check(g.begin_age2(0) and paid(before,g.bank(0),g.AGE2_COST),"actual paid ageII"):finish();return
 g.advance_ticks(g.AGE2_TICKS)
 if not check(g.players[0].age==2 and wait_bank(g,g._building_spec("farm").cost,1200),"native ageII and earned farm funds"):finish();return
 before=g.bank(0)
 if not check(g.build_open(0,worker,"farm",Vector2i(61,10)) and paid(before,g.bank(0),g._building_spec("farm").cost),"actual ordinary paid farm on prior source-authorized plot"):finish();return
 for i:int in 400:
  if g.sites[1].done:break
  g.advance_ticks(1)
 if not check(g.sites[1].done and g.sites[1].has("crop") and g.gather(0,worker,g.sites[1].crop),"real completed crop gathering"):finish();return
 var research:Dictionary=g.r76_research_offer(0,0)
 if not check(not research.is_empty() and wait_bank(g,research.cost,800),"earned research funds"):finish();return
 before=g.bank(0)
 if not check(g.r76_begin_research(0,0) and paid(before,g.bank(0),research.cost),"one real paid research pending"):finish();return
 # Save actual pending research and crop actor after real labor. No bot
 # updates in this model proof; AI session equivalence is separate.
 var ready:int=g.r76_research_jobs[0].ready_tick
 for i:int in range(mini(120,ready-g.ticks-1)):
  if g.people[worker].cargo>0:break
  g.advance_ticks(1)
 var source_worker:Dictionary=g.people[worker].duplicate(true)
 var model:Dictionary=Codec.new().save_model(g)
 r["actual_source"]={"tick":g.ticks,"bank":g.bank(0),"sites":g.sites.size(),"crop":g.sites[1].crop,"crop_delivered":g.players[0].crop_delivered,"worker":{"job":source_worker.job,"phase":source_worker.phase,"cargo":source_worker.cargo,"farm_contact":str(source_worker.get("farm_contact",""))},"actual_research":g.r76_research_jobs[0],"traffic_states":g.traffic_states.size()}
 if not check(model.get("ok",false),"exact detached model checkpoint "+str(model.get("error",""))):finish();return
 var rebuilt:Dictionary=Codec.new().restore_model(model.text)
 if not check(rebuilt.ok and Scope.model(rebuilt.model) and not is_same(g,rebuilt.model),"actual reconstructed separate model"):finish();return
 var h=rebuilt.model
 r["checkpoint_sha256"]=model.text.sha256_text()
 r["checkpoint_bytes"]=model.text.to_utf8_buffer().size()
 if not check(h.bank(0)==g.bank(0) and h.players==g.players and h.sites==g.sites and h.stock==g.stock and h.people[worker]==source_worker and h.r76_research_jobs==g.r76_research_jobs and h.traffic_states==g.traffic_states,"same actual native payment, cargo/path and research state"):finish();return
 var bad:Dictionary=Codec.new().restore_model(model.text.replace(Codec.EXACT_FORMAT,"wrong-old-format"))
 check(not bad.ok,"old or wrong envelope fails closed")
 var count:int=ready-g.ticks+2
 g.advance_ticks(count);h.advance_ticks(count)
 var left:Dictionary=Codec.new().save_model(g)
 var right:Dictionary=Codec.new().save_model(h)
 check(left.ok and right.ok and left.text==right.text and g.r76_research_level(0,"infantry")==1 and h.r76_research_level(0,"infantry")==1,"same native ticks through actual researched completion, no second payment")
 r["actual_after_ticks"]={"ticks":count,"native_tick":g.ticks,"research":g.r76_research_level(0,"infantry"),"bank":g.bank(0),"same_payload":left.get("text","")!="" and left.get("text","")==right.get("text","")}
 finish()
