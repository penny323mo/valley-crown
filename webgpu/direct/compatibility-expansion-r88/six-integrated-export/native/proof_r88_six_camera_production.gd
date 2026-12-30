extends SceneTree
## Actual paid native model fixture; no injected resources, age, completion,
## collider, sight, unit spawn or browser. The real model must pay/finish.
const Scene=preload("res://frontier_r46_parallel_fronts_view.tscn")
const Bridge=preload("res://frontier_r75_six_semantic_context_bridge.gd")
const Scope=preload("res://frontier_r46_parallel_fronts_scope.gd")
const Storehouse=preload("res://frontier_realm_storehouse_art.gd")
const PROFILE:="vc-r84-six-paid-production-art/1"
var failures:Array[String]=[]
var receipt:Dictionary={"schema":"vc-r88-six-integrated-camera-production-proof/1","actual_native_only":true,"source_only_fixture_scope":true,"browser":false,"public":false,"actual_both_paid_completed":false}
func _initialize():call_deferred("run")
func check(ok:bool,label:String)->bool:
 if not ok:failures.append(label);printerr("FAIL ",label)
 return ok
func finish():
 receipt.merge({"pass":failures.is_empty() and receipt.actual_both_paid_completed,"failures":failures})
 print("R88_SIX_INTEGRATED_CAMERA_PRODUCTION_PROOF "+JSON.stringify(receipt))
 quit(0 if receipt.pass else 1)
func can_pay(bank:Array,cost:Array)->bool:
 return bank.size()==3 and cost.size()==3 and bank[0]>=cost[0] and bank[1]>=cost[1] and bank[2]>=cost[2]
func debit(before:Array,after:Array)->Array:
 return [before[0]-after[0],before[1]-after[1],before[2]-after[2]]
func current(v,c:Vector2i)->bool:return v.visible_now(c) and v.sim._visible(0,c)
func xy(c:Vector2i)->Array:return [c.x,c.y]
func advance(v,n:int)->void:
 v.sim.advance_ticks(n)
func natural_money(v,cost:Array,limit:int)->bool:
 for _i:int in range(0,limit,10):
  if can_pay(v.sim.bank(0),cost):return true
  if v.sim.winner>=0:return false
  advance(v,10)
 return can_pay(v.sim.bank(0),cost)
func wait_completion(v,id:int,limit:int)->bool:
 for _i:int in range(0,limit,10):
  if v.sim.sites[id].done:return true
  if v.sim.winner>=0 or v.sim.sites[id].hp<=0 or v.sim.sites[id].builder<0:return false
  advance(v,10)
 return v.sim.sites[id].done
func find_paid(v,kind:String)->Dictionary:
 # Only native visible, legal, unoccupied actual plots with unloaded workers.
 # The live native build_open call conducts remaining global route checks.
 # Every rejected trial explicitly proves no fee and no site append.
 var sim=v.sim
 var entry:Vector2i=sim.players[0].entry
 var cost:Array=sim._building_spec(kind).cost
 var cells:Array=sim.map.area(entry,18)
 cells.sort_custom(func(a,b):
  var da:int=sim.map.distance(a-entry);var db:int=sim.map.distance(b-entry)
  return da<db if da!=db else (a.x<b.x if a.x!=b.x else a.y<b.y))
 var trials:=0
 for _window:int in 8:
  v.refresh(0.)
  for id:int in sim.players[0].worker_ids:
   var worker:Dictionary=sim.people[id]
   if worker.hp<=0. or worker.mode=="build" or worker.cargo>0:continue
   for c:Vector2i in cells:
    if trials>=12:return {}
    if not current(v,c):continue
    if kind=="storehouse" and not sim._visible_source_near(0,c):continue
    var mask:Array=sim.site_footprint(kind,c,false)
    if mask.size()!=(19 if kind=="barracks" else 31):continue
    if mask.is_empty() or not mask.all(func(q):return current(v,q) and sim._free(q) and not sim.live_flag_stock_at(q) and not sim.map.artery_cells.has(q)):continue
    if sim.people.values().any(func(p):return p.hp>0. and p.pos in mask):continue
    if sim.players.any(func(p):return sim.map.distance(c-p.entry)<=sim.map.yard_radius+1 and (p.seat!=0 or not sim._clears_home_drive(p,mask))):continue
    if sim.outposts.any(func(f):return sim.map.distance(c-f.pos)<=sim.map.yard_radius+2):continue
    if sim._repair_path(0,worker.pos,sim.site_contact(kind,c,false)).is_empty():continue
    if not can_pay(sim.bank(0),cost):return {}
    var before:Array=sim.bank(0);var count:int=sim.sites.size()
    trials+=1
    if sim.build_open(0,id,kind,c):
     if not check(sim.sites.size()==count+1 and debit(before,sim.bank(0))==cost and sim.sites[count].builder==id and not sim.sites[count].done,"actual native paid single "+kind):return {}
     return {"id":count,"worker":id,"cell":xy(c),"mask":mask.map(xy),"cost":cost,"bank_before":before,"bank_after":sim.bank(0),"placement_tick":sim.ticks,"attempts":trials}
    if not check(sim.bank(0)==before and sim.sites.size()==count,"rejected plot mutates neither payment nor site count"):return {}
  advance(v,10)
 return {}
func run():
 var view=Scene.instantiate();root.add_child(view);await process_frame
 if not check(view.start_lab(6,true),"exact native six scene starts"):finish();return
 view.set_process(false)
 if not check(Scope.active_view(view),"actual six native scope"):finish();return
 var camera_receipt:Dictionary=view.r86_tactical_camera_receipt.duplicate(true)
 if not check(not camera_receipt.is_empty(),"actual native R86 camera receipt"):finish();return
 if camera_receipt.get("applied",false):
  if not check(camera_receipt.get("basis_unchanged",false) and camera_receipt.get("input_projection_unchanged",false) and camera_receipt.new_size<camera_receipt.old_size and is_equal_approx(view.camera.size,camera_receipt.new_size),"actual closer native camera exact source projection"):finish();return
 else:
  if not check(not str(camera_receipt.get("reason","")).is_empty() and is_equal_approx(view.camera.size,31.),"native camera explicit safe original fallback"):finish();return
 receipt["actual_native_camera"]=camera_receipt
 var sim=view.sim;var bridge=Bridge.new(view,true);var initial:Dictionary=bridge.snapshot()
 if not check(initial.settlement_authority.get("production_profile")==PROFILE and initial.settlement_authority.rows.all(func(r):return r.kind not in ["barracks","stable"]),"new production source marker, no prebuilt sites"):finish();return
 receipt["opening"]={"bank":sim.bank(0),"tick":sim.ticks}
 for kind:String in ["barracks","stable"]:
  var cost:Array=[0,70,0] if kind=="barracks" else [0,84,0]
  if not check(sim._building_spec(kind).cost==cost and natural_money(view,cost,1800),"natural resource bank for native paid "+kind):finish();return
  var paid:=find_paid(view,kind)
  if not check(not paid.is_empty() and paid.mask.size()==(19 if kind=="barracks" else 31),"actual native paid placement "+kind):finish();return
  receipt[kind]=paid
  view.refresh(0.)
  var pending:Dictionary=bridge.snapshot()
  if not check(pending.sites.any(func(r):return r.id==paid.id and not r.done and r.kind==kind) and not pending.settlement_authority.rows.any(func(r):return r.id==paid.id and r.kind==kind),"actual paid unfinished foundation does not export complete source "+kind):finish();return
  if not check(wait_completion(view,paid.id,850),"actual native construction completion "+kind):finish();return
  view.refresh(0.);var p:Dictionary=bridge.snapshot()
  var a:Array=p.settlement_authority.rows.filter(func(r):return r.kind==kind and r.id==paid.id)
  var raw:Array=p.sites.filter(func(r):return r.kind==kind and r.id==paid.id)
  if not check(a.size()==1 and raw.size()==1,"current finished actual source "+kind):finish();return
  var row:Dictionary=a[0];var site:Dictionary=raw[0]
  var holder:Node3D=view.facilities[paid.id].model
  if not check(row.production_profile==PROFILE and row.owner==0 and row.team==0 and row.actual_native_authentic_paid_factory and row.actual_native_factory_role==kind and row.complete and site.done and site.owner==0 and row.cells==site.footprint and row.cells==paid.mask and row.pose.world==site.world and row.pose.yaw==site.yaw and holder.get_meta("compact_architecture_role","")==kind and holder.get_meta("compact_architecture_paid_footprint",false) and sim.sites[paid.id].hp>0 and row.cells.all(func(c):return current(view,Vector2i(c[0],c[1]))),"exact same complete current native factory owner/mask/pose "+kind):finish();return
  receipt[kind]["completed_tick"]=sim.ticks;receipt[kind]["authority"]=row;receipt[kind]["raw"]=site
 receipt["actual_both_paid_completed"]=true;receipt["no_bank_or_age_mutation_fixture"]=true;finish()
