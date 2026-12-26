extends SceneTree
const Template=preload("res://frontier_v17_civic_crossroads_timber_initial.gd")
const Model=preload("res://frontier_v17_civic_crossroads_timber_match.gd")
const Controller=preload("res://frontier_paid_village_opening.gd")
var checks:=0
var failures:Array=[]
func ck(ok:bool,msg:String)->bool:
 checks+=1
 if not ok:failures.append(msg);print("R207 HOLD ",msg)
 return ok
func _initialize():run.call_deferred()
func emit(out:String,r:Dictionary):
 r.checks=checks;r.failures=failures
 var f:=FileAccess.open(out,FileAccess.WRITE)
 if f==null:quit(4);return
 f.store_string(JSON.stringify(r,"  ",true));f.close();print("R207 ",JSON.stringify({"n":r.seats,"stage":r.stage,"checks":checks,"failures":failures}));quit(0 if failures.is_empty() else 1)
func digest(g)->String:
 return JSON.stringify([g.ticks,g.players,g.people,g.stock,g.outposts,g.sites,g.blockers,g.map.solid,g.map.static_solid,g.map.stock_mask,g.map.artery_paths],"",true).sha256_text()
func xy(c:Vector2i)->Array:return [c.x,c.y]
func run():
 var n:=int(OS.get_environment("VC_N"));var out:=OS.get_environment("VC_OUT")
 if n not in [2,4,6] or DisplayServer.get_name()!="headless" or not out.is_absolute_path() or FileAccess.file_exists(out):quit(2);return
 var base=Template.fresh(n);var g=Template.fresh(n)
 var r:Dictionary={"schema":"vc-r207-actual-paid-village-opening-research/1","seats":n,"stage":"actual_pristine","public":false,"new_save_codec":false,"actual_product_scenario":false}
 if not ck(base!=null and g!=null and g.get_script()==Model and g.ticks==0 and digest(g)==digest(base),"exact ordinary fresh model and immutable baseline"):emit(out,r);return
 var old:=digest(base);var q:=Controller.new(g)
 var ok:=q.run()
 r.stage=q.state;r.orders=q.orders;r.centers=q.centers;r.completion=q.completion;r.deposit_events=q.used_stock_deposit;r.ticks=g.ticks;r.controller_failures=q.failures
 if not ck(ok,"actual ordinary paid construction prelude completed for all seats"):
  ck(digest(base)==old,"original separate pristine model unchanged on actual HOLD");emit(out,r);return
 ck(g.sites.size()==2*n and g.people.size()==9*n and g.winner<0 and g.ticks>0 and g.ticks<=700,"actual exactly two paid sites per seat, original actors and bounded elapsed time")
 ck(g.map.solid==base.map.solid and g.map.static_solid==base.map.static_solid and g.map.stock_mask==base.map.stock_mask and g.map.artery_paths==base.map.artery_paths,"actual underlying map geometry unchanged")
 var rows:Array=[]
 for p:Dictionary in g.players:
  var seat:int=p.seat;var bank:Array=g.bank(seat);var dep:Array=p.deposited.duplicate()
  var known:Dictionary=base.players[seat];var initial:Array=known.bank
  ck(bank==[initial[0]+dep[0],initial[1]+dep[1]-115,initial[2]+dep[2]],"actual exact bank ledger, only45W+70W genuine charges")
  ck(dep[1]>0 and p.age==1 and p.hp==known.hp and p.worker_ids==known.worker_ids and p.troop_ids==known.troop_ids and p.stocks==known.stocks,"natural timber delivery and immutable roster, age, HP, stock identities")
  var paid:Array=q.orders.filter(func(o):return o.seat==seat)
  ck(paid.size()==2 and paid[0].tick==0 and paid[1].tick>0 and paid[1].deposited[1]>0,"common actual paid chronology after earned wood")
  var done:Array=[];var cells:Array=[]
  for o:Dictionary in paid:
   var s:Dictionary=g.sites[o.site]
   ck(s.done and s.hp==(180.0 if s.kind=="housing" else 220.0) and s.owner==seat and s.kind==o.kind and q.completion[o.site]>o.tick,"actual paid completed building with real elapsed time and normal HP")
   var fp:Array=g.site_footprint(s.kind,s.pos)
   ck(fp.all(func(c):return g.blockers.has(c) and not g.map.artery_cells.has(c) and g._visible(seat,c)),"actual completed site occupies real currently visible footprint, no artery intruded")
   done.append(q.completion[o.site]-o.tick);cells.append(fp.size())
  ck(g._open_routes_survive(p.entry,seat),"actual existing complete world route and finite contact invariant")
  var e:Array=q.used_stock_deposit.filter(func(a):return a.seat==seat)
  var deposited:=[0,0,0]
  for a:Dictionary in e:deposited[a.kind]+=a.amount
  ck(deposited==dep,"ordinary actual deposit signal totals equal bank ledger")
  var finite_before:=[0,0,0];var finite_after:=[0,0,0];var cargo:=[0,0,0]
  for id:int in p.stocks:
   var a:Dictionary=base.stock[id];var b:Dictionary=g.stock[id]
   ck(a.id==b.id and a.pos==b.pos and a.kind==b.kind and a.owner==b.owner and b.left>=0 and b.left<=a.left,"actual finite original source identity/depletion")
   finite_before[a.kind]+=a.left;finite_after[b.kind]+=b.left
  for id:int in p.worker_ids:
   var a:Dictionary=g.people[id]
   ck(a.hp>0.0 and a.mode=="gather","actual original worker restored to gather")
   if a.cargo>0:cargo[a.material]+=a.cargo
  ck(finite_before==[finite_after[0]+dep[0]+cargo[0],finite_after[1]+dep[1]+cargo[1],finite_after[2]+dep[2]+cargo[2]],"actual finite stock debit equals bank deposits and carried cargo")
  var routes:Array=[]
  for route:Array in g.map.artery_paths[seat]:
   ck(route.all(func(c):return g._free(c)),"actual original route still unblocked")
   routes.append(route.size())
  rows.append({"seat":seat,"bank":bank,"deposited":dep,"finite_remaining":finite_after,"cargo":cargo,"paid_ticks":paid.map(func(o):return o.tick),"completed_elapsed":done,"footprint_cells":cells,"routes":routes})
 # Strict symmetry, not compensating edits. A timing difference will HOLD
 # and preserve exact receipts for the next geometry refinement.
 for i:int in range(1,n):
  for k:String in ["bank","deposited","finite_remaining","cargo","paid_ticks","completed_elapsed","footprint_cells","routes"]:
   ck(rows[i][k]==rows[0][k],"all rotated seats equal actual opening metric "+k+" seat"+str(i))
 r.seat_rows=rows;r.old_digest=old;r.new_digest=digest(g)
 ck(digest(base)==old,"original immutable model and separate default opening unchanged")
 emit(out,r)
