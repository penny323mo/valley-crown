extends SceneTree
## Actual paid native model fixture; no injected resources, age, completion,
## collider, sight, unit spawn or browser. The real model must pay/finish.
const Scene=preload("res://frontier_r46_parallel_fronts_view.tscn")
const Bridge=preload("res://frontier_r75_six_semantic_context_bridge.gd")
const Scope=preload("res://frontier_r46_parallel_fronts_scope.gd")
const Storehouse=preload("res://frontier_realm_storehouse_art.gd")
const PROFILE:="vc-r83-six-paid-storehouse-art/1"
var failures:Array[String]=[]
var receipt:Dictionary={"schema":"vc-r83-six-native-paid-storehouse-proof/1","actual_native_only":true,"source_only_fixture_scope":true,"browser":false,"public":false,"actual_paid_completed":false}
func _initialize():call_deferred("run")
func check(ok:bool,label:String)->bool:
 if not ok:failures.append(label);printerr("FAIL ",label)
 return ok
func finish():
 receipt.merge({"pass":failures.is_empty() and receipt.actual_paid_completed,"failures":failures})
 print("R83_SIX_PAID_STOREHOUSE_PROOF "+JSON.stringify(receipt))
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
    if kind=="storehouse" and mask.size()!=31:continue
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
 if not check(view.start_lab(6,true),"exact native six scene start"):finish();return
 view.set_process(false)
 if not check(Scope.active_view(view) and view.sim.storehouse_enabled(),"actual six storehouse native model active"):finish();return
 var sim=view.sim
 var bridge=Bridge.new(view,true)
 var initial:Dictionary=bridge.snapshot()
 if not check(initial.get("six_semantic_input",{}).get("schema")==Bridge.SEMANTIC and initial.settlement_authority.get("storehouse_profile")==PROFILE and initial.settlement_authority.rows.all(func(row):return row.kind!="storehouse"),"explicit new source marker, no prebuilt storehouse"):finish();return
 receipt["opening"]={"bank":sim.bank(0),"age":sim.players[0].age,"tick":sim.ticks}
 var barracks_cost:Array=sim._building_spec("barracks").cost
 if not check(natural_money(view,barracks_cost,1200),"natural resources for actual barracks"):finish();return
 var barracks:=find_paid(view,"barracks")
 if not check(not barracks.is_empty(),"actual paid prerequisite barracks plot"):finish();return
 receipt["barracks"]=barracks
 if not check(wait_completion(view,barracks.id,700),"native barracks completion"):finish();return
 receipt.barracks["completed_tick"]=sim.ticks
 if not check(sim.age2_available(0) and natural_money(view,sim.AGE2_COST,1800),"actual Age II prerequisite and naturally earned fee"):finish();return
 var age_bank:Array=sim.bank(0);var age_tick:int=sim.ticks
 if not check(sim.begin_age2(0) and debit(age_bank,sim.bank(0))==sim.AGE2_COST,"real Age II payment"):finish();return
 receipt["age"]= {"cost":sim.AGE2_COST,"bank_before":age_bank,"bank_after":sim.bank(0),"paid_tick":age_tick}
 for _i:int in range(0,sim.AGE2_TICKS+20,10):
  if sim.players[0].age==2:break
  advance(view,10)
 if not check(sim.players[0].age==2,"native Age II completion"):finish();return
 receipt.age["completed_tick"]=sim.ticks
 if not check(sim._building_spec("storehouse").cost==[0,65,10] and natural_money(view,[0,65,10],1800),"natural resource bank and exact storehouse fee"):finish();return
 var paid:=find_paid(view,"storehouse")
 if not check(not paid.is_empty() and paid.mask.size()==31,"actual paid 31-cell storehouse plot"):finish();return
 receipt["storehouse"]=paid
 view.refresh(0.)
 var pending:Dictionary=bridge.snapshot()
 if not check(pending.sites.any(func(r):return r.id==paid.id and r.kind=="storehouse" and not r.done) and not pending.settlement_authority.rows.any(func(r):return r.id==paid.id and r.kind=="storehouse"),"paid foundation never exported as completed model"):finish();return
 if not check(wait_completion(view,paid.id,700),"native actual storehouse construction completion"):finish();return
 view.refresh(0.)
 var p:Dictionary=bridge.snapshot()
 var a:Array=p.settlement_authority.rows.filter(func(r):return r.kind=="storehouse" and r.id==paid.id)
 var raw:Array=p.sites.filter(func(r):return r.kind=="storehouse" and r.id==paid.id)
 if not check(a.size()==1 and raw.size()==1,"actual native completed source authority and raw site simultaneously current"):finish();return
 var row:Dictionary=a[0];var site:Dictionary=raw[0]
 var holder:Node3D=view.facilities[paid.id].model
 var mesh:=holder.get_node_or_null("GranaryBody") as MeshInstance3D
 if not check(row.storehouse_profile==PROFILE and row.owner==0 and row.team==0 and row.actual_factory_mesh and row.actual_triangles==2428 and row.complete and site.done and site.owner==0 and row.cells==site.footprint and row.cells==paid.mask and row.pose.world==site.world and row.pose.yaw==site.yaw and is_instance_valid(mesh) and mesh.mesh==Storehouse.body and mesh.mesh.get_faces().size()==7284,"actual same paid completed exact visible native holder and 31-cell source"):finish();return
 if not check(sim.storehouse_count(0)==1 and sim.sites[paid.id].done and sim.sites[paid.id].hp>0 and row.cells.all(func(c):return current(view,Vector2i(c[0],c[1]))),"same single alive paid native storehouse, full exact current sight"):finish();return
 receipt.storehouse["completed_tick"]=sim.ticks;receipt.storehouse["authority"]=row;receipt.storehouse["raw"]=site
 receipt["actual_paid_completed"]=true;receipt["no_bank_or_age_mutation_fixture"]=true;finish()
