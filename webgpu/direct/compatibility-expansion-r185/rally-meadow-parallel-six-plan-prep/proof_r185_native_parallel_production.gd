extends SceneTree
## Actual native model paid construction and actual native Button signal.
## Headless fixture signal only, NOT a physical touch/browser/raster proof.
const Scene=preload("res://frontier_r51_spacing_view.tscn")
const Scope=preload("res://frontier_r51_spacing_scope.gd")
const PINS={"frontier_r51_spacing_view.gd":"0b1cb9bb4189af08d6b624747c6a07485445d7b557d6c9fee793df6832caccf6","frontier_r168_native_parallel_production.gd":"8a3e84af041f509ff72186a115276d2d5f13b17db2f3bd4536a23ed21c03987a","frontier_team_match.gd":"18b060960b238c6b30c3be3dbd8e2f663dbf620b7ecdfb97ff8148fb99a12874","frontier_team_view.gd":"061edb123de1ce803ae6a8407a4f79d98833a71ed389b158b650c07649ece7af","frontier_r50_timber_reserved_contacts_candidate.gd":"cc6b3048d8598f78ed547999f611940ebe029a08773f38f1b3a6d587940249d6","frontier_r70_native_battle_hud_layout.gd":"22d4bd1a09d4fab73521bf6500c2028cfe5bb56ab4da47f991735ff74cc7a643","frontier_r46_parallel_fronts_ai.gd":"34fc389a5f4ec23087ce54dc5ef5b52a6297b9fe36ee9bf03e2f3e463c6a953d","frontier_r134_existing_r50_ridges.gd":"5ad7b86b011cd074d93dfc55697f2235c0447f9de2f66a86d50dd299abeefbe7","frontier_r134_existing_r50_ridges.gdshader":"b31de73081ddea25ed621ce1f15707e9826839253d6f384700ed58ff93dbf80f","frontier_r173_native_direct_rally.gd":"0aaecde2917e9a8997d0c7989d451991da47c4912ae9b948d2fca0b6d6c2aba0","frontier_r178_native_meadow_understory.gd":"22b7b4e6331ec0fd420ca1c779b3d49c3d7e81be71cee2a4edca2fb2e2a3315d","frontier_r51_spacing_render_bridge.gd":"fa5b84d4179985b98f7f8e50f38658caf0f667d5e04aa1a61c19caad113df35f","frontier_r90_native_compact_aim.gd":"060a75ef672cbaf8433ad7c11d08fd1ba10779a83fb71ec3c64ab42617aa3f45"}
const MAX_BUILD_TICKS=400
const MAX_INCOME_TICKS=1000
var v
var failures:Array[String]=[]
var evidence:Dictionary={"actual_raster":false,"actual_browser":false,"actual_physical_touch":false,"fixture_native_button_signal_only":true,"fixture_grants":false,"fixture_positions":false,"fixture_fog":false,"fixture_spawn":false,"opponent_AI_progression_tested":false}
func _initialize():call_deferred("run")
func xy(p:Vector2i)->Array:return [p.x,p.y]
func check(ok:bool,label:String)->bool:
 if not ok:failures.append(label);printerr("FAIL ",label)
 return ok
func finish():
 evidence.merge({"schema":"vc-r185-native-parallel-paid-production-proof/1","pass":failures.is_empty(),"failures":failures,"phone":false,"public":false})
 print("R185_NATIVE_PARALLEL_PRODUCTION_PROOF "+JSON.stringify(evidence))
 if is_instance_valid(v) and v.is_inside_tree():root.remove_child(v);v.queue_free()
 quit(0 if failures.is_empty() else 1)
func delta(a:Array,b:Array)->Array:return [int(b[0])-int(a[0]),int(b[1])-int(a[1]),int(b[2])-int(a[2])]
func state(g)->Dictionary:
 return {"people":g.people.duplicate(true),"players":g.players.duplicate(true),"stock":g.stock.duplicate(true),"sites":g.sites.duplicate(true),"blockers":g.blockers.duplicate(true),"tick":g.ticks}
func wait_bank(g,cost:Array,max_ticks:int)->bool:
 for i:int in range(max_ticks+1):
  var b:Array=g.bank(0)
  if range(3).all(func(k):return b[k]>=cost[k]):return true
  if i<max_ticks:g.advance_ticks(1)
 return false
func paid_build(g,worker:int,plot:Vector2i)->Dictionary:
 var before:Array=g.bank(0);var id:int=g.sites.size();var start:int=g.ticks
 var mask:Array=g.site_footprint("barracks",plot)
 if not check(g._building_spec("barracks").cost==[0,70,0] and mask.size()==21 and g.preview_open_barracks(0,worker,plot),"actual original barracks placement/cost preview"):return {}
 if not check(g.build_open(0,worker,"barracks",plot),"one actual native paid build at legal visible plot"):return {}
 var debit:Array=delta(before,g.bank(0))
 if not check(g.sites.size()==id+1 and debit==[0,-70,0],"actual native original 70 wood debit and one foundation"):return {}
 var s:Dictionary=g.sites[id];var remaining:float=s.remaining;var first_work:int=-1;var violations:Array=[]
 var prior:Vector2i=g.people[worker].pos
 for i:int in range(MAX_BUILD_TICKS):
  if s.done:break
  g.advance_ticks(1)
  var a:Dictionary=g.people[worker]
  if s.owner!=0 or s.kind!="barracks" or s.pos!=plot or g.sites.size()!=id+1 or not mask.all(func(c):return g.blockers.has(c)):violations.append("site identity/footprint lost")
  if g.map.distance(a.pos-prior)>1:violations.append("noncontiguous actual builder move")
  if s.remaining<remaining-.00001:
   if first_work<0:first_work=g.ticks
   if a.pos!=s.exit or a.pos not in g.site_contact("barracks",plot) or remaining-s.remaining>g.DT+.00001:violations.append("non-native work contact/pace")
  remaining=s.remaining;prior=a.pos
 if not check(s.done and s.remaining<=.00001 and first_work>start and violations.is_empty(),"actual original paid barracks completed by ordinary native work"):return {}
 return {"site":id,"worker":worker,"plot":xy(plot),"payment_tick":start,"first_work_tick":first_work,"completed_tick":g.ticks,"actual_bank_delta":debit,"actual_footprint_cells":mask.size(),"actual_contact":xy(s.exit)}
func next_plot(g,worker:int,prior:Vector2i)->Dictionary:
 var cells:Array=g.map.area(g.players[0].entry,18)
 cells.sort_custom(func(a,b):
  var da:int=g.map.distance(a-prior)
  var db:int=g.map.distance(b-prior)
  return da<db if da!=db else (a.x<b.x if a.x!=b.x else a.y<b.y))
 var checked:int=0
 for c:Vector2i in cells:
  if c==prior or c in g.map.seats[0].yards or g.map.distance(c-prior)<5:continue
  var fp:Array=g.site_footprint("barracks",c)
  if fp.size()!=21 or not fp.all(func(x):return g._visible(0,x) and v.visible_now(x) and g._free(x) and not g.live_flag_stock_at(x) and not g.map.artery_cells.has(x)):continue
  if g.people.values().any(func(a):return a.hp>0. and a.pos in fp):continue
  checked+=1
  if g.preview_open_barracks(0,worker,c):return {"cell":c,"actual_preview_count":checked}
  if checked>=12:break
 return {}
func settle(h):
 # Layout only. Keep native fixed-tick model paused by fixture's
 # set_process(false); no state mutation/grant.
 for i:int in 3:
  v.refresh(0.);h.reflow(v);await process_frame
func button_live(b:Button,h)->bool:
 if not is_instance_valid(b) or not b.is_visible_in_tree() or b.disabled or b.pressed.get_connections().size()!=1:return false
 var rect:Rect2=b.get_global_rect();var safe:Rect2=h.root.get_meta("r70_hud_safe_rect",Rect2())
 return safe.encloses(rect) and minf(rect.size.x,rect.size.y)*float(h.cached_css_scale)>=44. and not bool(h.root.get_meta("r70_hud_geometry_hold",true))
func run():
 for rel:String in PINS:
  if not check(FileAccess.get_sha256("res://"+rel)==PINS[rel],"exact R185 source "+rel):finish();return
 root.size=Vector2i(960,540);await process_frame
 v=Scene.instantiate();root.add_child(v);await process_frame
 if not check(v.start_lab(4,true),"actual fresh native 4P opening"):finish();return
 v.set_process(false);v.refresh_sight()
 if not check(Scope.active_view(v) and v.session_seed==1 and v.r70_battle_hud!=null and v.r70_battle_hud.active(v),"actual scoped native 4P and native HUD"):finish();return
 var g=v.sim;var h=v.r70_battle_hud
 evidence["opening_bank"]=g.bank(0)
 if not check(g.sites.is_empty() and g.people.has(1) and g.people[1].seat==0 and g.people[1].kind=="worker","original actual seed1 worker and no fixture sites"):finish();return
 # Original real opening native site [67,8] independently paid in R90
 # and actual R139 browser. This is essential setup, not repeated claim.
 var first:=paid_build(g,1,Vector2i(67,8))
 if first.is_empty():finish();return
 evidence["first_paid_site"]=first
 if not check(wait_bank(g,[0,70,0],MAX_INCOME_TICKS),"natural native gathering affords second original building"):finish();return
 v.refresh_sight()
 if not check(g.people[1].mode=="idle" and g.people[1].cargo==0,"same real first builder naturally available"):finish();return
 var stable:=state(g);var plan:=next_plot(g,1,Vector2i(67,8))
 if not check(not plan.is_empty() and state(g)==stable,"second actual visible plot from bounded original native preview, no model mutation"):finish();return
 evidence["second_native_preview"]={"cell":xy(plan.cell),"actual_preview_count":plan.actual_preview_count}
 var second:=paid_build(g,1,plan.cell)
 if second.is_empty():finish();return
 evidence["second_paid_site"]=second
 if not check(wait_bank(g,[60,40,0],MAX_INCOME_TICKS),"ordinary native income affords two original spear trainings"):finish();return
 v.refresh_sight()
 var source:int=first.site;var other:int=second.site
 v.pan(v.where(g.sites[source].pos)-v.focus)
 v.refresh(0.);await settle(h)
 if not check(v.facilities.has(source) and v.facilities.has(other) and v.facilities[source].model.is_visible_in_tree() and v.facilities[other].model.is_visible_in_tree() and g.sites[source].done and g.sites[other].done and g.sites[source].queue.is_empty() and g.sites[other].queue.is_empty(),"actual current complete paid own halls mounted"):finish();return
 if not check(v.select_facility(source),"original native facility selection (fixture API, not physical tap)"):finish();return
 await settle(h)
 if not check(v.selected_facility==source and v.deck_category=="train" and v.training_buttons.size()==3 and button_live(v.training_buttons[0],h),"actual original visible spear training button"):finish();return
 var before:Array=g.bank(0);var tick:int=g.ticks
 v.training_buttons[0].pressed.emit() # genuine actual native source signal, fixture only
 if not check(g.ticks==tick and g.sites[source].queue.size()==1 and g.sites[source].queue[0].kind=="spear" and g.sites[other].queue.is_empty() and delta(before,g.bank(0))==[-30,-20,0],"original native spear FIFO and exact payment"):finish();return
 evidence["ordinary_training"]={"site":source,"role":g.sites[source].queue[0].duplicate(true),"actual_bank_delta":delta(before,g.bank(0)),"actual_native_tick":tick}
 await settle(h)
 var helper=v.r168_parallel
 var receipt:Dictionary=helper.receipt(v)
 evidence["parallel_offer"]=receipt
 # Genuine current/native diagnostic only. No alternate handler, fake
 # bridge, modified visibility or balance if presentation is denied.
 evidence["actual_parallel_scope_context"]={"native_web_feature":OS.has_feature("web"),"actual_spacing_bridge_present":v.spacing_render_bridge!=null,"actual_native_3d":not v.get_viewport().disable_3d,"actual_bank":g.bank(0).duplicate(),"actual_population_cap":g.troop_cap(0),"actual_source_queue":g.sites[source].queue.duplicate(true),"actual_other_queue":g.sites[other].queue.duplicate(true),"actual_visible_source_footprint":g.site_footprint("barracks",g.sites[source].pos).all(func(c):return v.visible_now(c) and g._visible(0,c)),"actual_visible_other_footprint":g.site_footprint("barracks",g.sites[other].pos).all(func(c):return v.visible_now(c) and g._visible(0,c)),"actual_hud_safe_rect":str(h.root.get_meta("r70_hud_safe_rect",Rect2())),"actual_hud_geometry_hold":bool(h.root.get_meta("r70_hud_geometry_hold",true)),"actual_css_scale":float(h.cached_css_scale)}
 var b:Button=helper.button
 if not check(receipt.actual_current_button and receipt.offer.actual_planned_count==1 and receipt.offer.target_ids==[other] and receipt.offer.actual_displayed_total_cost==[30,20,0] and receipt.offer.actual_one_pressed_connection and receipt.offer.actual_native_safe_touch and button_live(b,h) and not b.is_pressed(),"actual new native parallel production button current offer and safe geometry"):finish();return
 var pre_source:Array=g.sites[source].queue.duplicate(true)
 var pre_people:Dictionary=g.people.duplicate(true)
 var pre_stock:Array=g.stock.duplicate(true)
 var pre_blocks:Dictionary=g.blockers.duplicate(true)
 var pre_other:Array=g.sites[other].queue.duplicate(true)
 before=g.bank(0);tick=g.ticks
 var before_instance:int=b.get_instance_id()
 # Sole new feature invocation: genuine existing native Button signal.
 # Explicit fixture signal, not a physical input or direct helper call.
 b.pressed.emit()
 var actual:Dictionary=helper.receipt(v).last_order
 evidence["actual_parallel_callback"]=actual
 if not check(actual.get("actual_button_instance",-1)==before_instance and actual.get("actual_accepted_ids",[])==[other] and actual.get("actual_planned_ids",[])==[other] and actual.get("actual_authority_receipt_consistent",false) and actual.get("actual_total_bank_delta",[])==[-30,-20,0] and actual.get("actual_source_queue_unchanged",false) and actual.get("actual_selection_unchanged",false) and actual.get("actual_same_tick",false),"actual new native signal invokes original train once for displayed other hall"):finish();return
 if not check(g.ticks==tick and v.selected_facility==source and g.sites[source].queue==pre_source and g.sites[other].queue.size()==pre_other.size()+1 and g.sites[other].queue[-1].kind=="spear" and delta(before,g.bank(0))==[-30,-20,0] and g.people==pre_people and g.stock==pre_stock and g.blockers==pre_blocks,"actual authoritative exact new paid FIFO and no actor/stock/footprint mutation"):finish();return
 # Natural real production clock, no grant or spawn; both paid queues
 # must actually deploy in the original native mechanism.
 var troop_before:Array=g.players[0].troop_ids.duplicate()
 for i:int in range(180):
  if g.sites[source].queue.is_empty() and g.sites[other].queue.is_empty():break
  g.advance_ticks(1)
 var troop_new:Array=g.players[0].troop_ids.filter(func(id):return id not in troop_before)
 var actual_units:Array=[]
 for id:int in troop_new:
  var person:Dictionary=g.people[id]
  actual_units.append({"id":id,"kind":person.kind,"owner":person.seat,"cell":xy(person.pos)})
 evidence["ordinary_actual_deployment"]={"actual_new_units":actual_units,"actual_tick":g.ticks,"actual_elapsed_ticks":g.ticks-tick}
 if not check(g.sites[source].queue.is_empty() and g.sites[other].queue.is_empty() and actual_units.size()==2 and actual_units.all(func(a):return a.kind=="spear" and a.owner==0) and actual_units[0].cell!=actual_units[1].cell,"both actual separately paid native spear queues deploy normally"):finish();return
 finish()
