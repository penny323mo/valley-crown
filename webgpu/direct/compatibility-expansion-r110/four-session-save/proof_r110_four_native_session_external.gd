extends SceneTree
## Future standalone native session test; no view, storage, grants or
## fixture-generated AI plan. The opponent can act only through bot.update.
const Entry=preload("res://frontier_r51_spacing_entry.gd")
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const Codec=preload("res://frontier_r110_four_native_session.gd")
var r:Dictionary={"schema":"vc-r110-four-native-session-proof/1","pass":false,"fixture_grants":false,"actual_web":false,"fog_restored":false,"local_slot":false}
var failures:Array[String]=[]
func _initialize():call_deferred("run")
func check(ok:bool,why:String)->bool:
 if not ok:failures.append(why);printerr("FAIL ",why)
 return ok
func finish():
 r["pass"]=failures.is_empty();r["failures"]=failures
 print("R110_NATIVE_SESSION_PROOF ",JSON.stringify(r))
 quit(0 if failures.is_empty() else 1)
func step(g,bot):
 g.advance_ticks(1);bot.update()
func wait_bank(g,bot,cost:Array,limit:int)->bool:
 for i:int in limit:
  var b:Array=g.bank(0)
  if range(3).all(func(k):return b[k]>=cost[k]):return true
  if g.winner>=0:return false
  step(g,bot)
 return false
func paid(before:Array,after:Array,cost:Array)->bool:
 return range(3).all(func(i):return before[i]-after[i]==cost[i])
func counts(g,bot)->Dictionary:
 return {"tick":g.ticks,"bank":g.bank(0),"actors":g.people.size(),"sites":g.sites.size(),"ai_orders":bot.observed_orders.size(),"campaign_orders":bot.campaign_orders.size(),"paid_military":bot.military_receipts.size(),"tactical_plans":bot.tactical_reform.plans.size(),"growth_due":bot.competitive_growth.due.size(),"growth_receipts":bot.competitive_growth.receipts.size(),"active_guarded":bot.retained_guards.size(),"active_expeditions":bot.satellite_expeditions.size(),"research_pending":g.r76_research_jobs.size()}
func run():
 var opened:Dictionary=Entry.start(Scope.PRESET,4,1)
 if not check(opened.get("ok",false),"actual exact entry"):finish();return
 var g=opened.model
 var bot=opened.bot
 if not check(Scope.controller(g,bot) and g.bank(0)==[115,110,24],"normal native bank"):finish();return
 var before:Array=g.bank(0)
 if not check(g.build_open(0,1,"barracks",Vector2i(67,8)) and paid(before,g.bank(0),g._building_spec("barracks").cost),"native paid barracks"):finish();return
 for i:int in 400:
  if g.sites[0].done:break
  step(g,bot)
 if not check(g.sites[0].done and wait_bank(g,bot,g.AGE2_COST,1000),"actual construction and earned ageII"):finish();return
 before=g.bank(0)
 if not check(g.begin_age2(0) and paid(before,g.bank(0),g.AGE2_COST),"paid ageII"):finish();return
 for i:int in g.AGE2_TICKS:step(g,bot)
 if not check(g.players[0].age==2 and wait_bank(g,bot,g._building_spec("farm").cost,1200),"actual ageII and farm funds"):finish();return
 before=g.bank(0)
 if not check(g.build_open(0,1,"farm",Vector2i(61,10)) and paid(before,g.bank(0),g._building_spec("farm").cost),"native paid farm"):finish();return
 # Real AI sites may have been inserted between human buildings. Find
 # the actual new native site, never assume human site number 1.
 var farm:int=g.sites.size()-1
 for i:int in 400:
  if g.sites[farm].done:break
  step(g,bot)
 if not check(g.sites[farm].done and g.sites[farm].has("crop") and g.gather(0,1,g.sites[farm].crop),"native crop labor"):finish();return
 var offer:Dictionary=g.r76_research_offer(0,0)
 if not check(not offer.is_empty() and wait_bank(g,bot,offer.cost,800),"earned infantry funds"):finish();return
 before=g.bank(0)
 if not check(g.r76_begin_research(0,0) and paid(before,g.bank(0),offer.cost),"native paid technology"):finish();return
 var ready:int=g.r76_research_jobs[0].ready_tick
 for i:int in mini(120,ready-g.ticks-1):
  if g.people[1].cargo>0:break
  step(g,bot)
 r["before"]=counts(g,bot)
 if not check(bot.campaign_orders.size()>0 and bot.observed_orders.size()>0 and g.winner<0,"normal live opponent decisions"):finish();return
 var source:Dictionary=Codec.new().save_session(g,bot,1)
 if not check(source.get("ok",false),"session capture "+str(source.get("error",""))):finish();return
 var decoded:Dictionary=Codec.new().restore_session(source.text)
 if not check(decoded.get("ok",false) and Scope.controller(decoded.model,decoded.bot) and not is_same(decoded.model,g) and not is_same(decoded.bot,bot),"detached reconstructed opponent"):finish();return
 var h=decoded.model
 var other=decoded.bot
 r["checkpoint_sha256"]=source.text.sha256_text()
 r["checkpoint_bytes"]=source.text.to_utf8_buffer().size()
 check(not Codec.new().restore_session(source.text.replace(Codec.EXACT_FORMAT,"wrong-old-session")).ok,"old format rejected")
 for i:int in 300:
  if g.winner>=0 or h.winner>=0:break
  step(g,bot);step(h,other)
 r["after_original"]=counts(g,bot)
 r["after_restored"]=counts(h,other)
 var left:Dictionary=Codec.new().save_session(g,bot,1)
 var right:Dictionary=Codec.new().save_session(h,other,1)
 r["left_error"]=left.get("error","");r["right_error"]=right.get("error","")
 check(g.ticks>=ready and g.ticks>=r.before.tick+300 and g.r76_research_level(0,"infantry")==1 and h.r76_research_level(0,"infantry")==1,"same actual paid tech completion over 300 ticks")
 check(left.get("ok",false) and right.get("ok",false) and left.get("text","")!="" and left.text==right.text,"canonical model and AI continuation match "+str(r.left_error)+" "+str(r.right_error))
 finish()
