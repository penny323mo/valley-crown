extends RefCounted
## Private actual fixture helper, not gameplay source. Caller ordinary native
## R186 Timber seat0, actual bridge opted in and model process frozen. Never
## calls payment, build_open, gather, begin_age2 or inserts sites/resources.
var v
var bridge
var g
var req_id:int=0
var trace:Array=[]
var failures:Array=[]
const PROTOCOL:="vc-crossroads-render/1"
func _init(view_,bridge_,last_request_id_:int=0):
 v=view_;bridge=bridge_;g=v.sim;req_id=last_request_id_
func ck(ok:bool,label:String)->bool:
 print("R192_PAID_RAW ","PASS " if ok else "HOLD ",label)
 if not ok:failures.append(label)
 return ok
func xy(p:Vector2)->Array:return [p.x,p.y]
func cell(p:Vector2i)->Array:return [p.x,p.y]
func actual_point(p:Vector2)->bool:
 return bridge._world_point(v,p)
func bank()->Array:return g.bank(0).duplicate()
func delta(before:Array,cost:Array)->Array:
 return [before[0]-cost[0],before[1]-cost[1],before[2]-cost[2]]
func affine_cost(cost:Array)->bool:
 var a:Array=bank()
 for i:int in 3:
  if a[i]<cost[i]:return false
 return true
func raw(label:String,p:Vector2,world:bool=true)->bool:
 if world and not actual_point(p):return false
 var pre:Array=bank();var tick:int=g.ticks;var old_sites:int=g.sites.size()
 req_id+=1
 var r:Dictionary=bridge.dispatch(JSON.stringify({"schema":PROTOCOL,"session":bridge.session(),"request_id":req_id,"type":"world_tap_px" if world else "tap_px","at":xy(p)}))
 trace.append({"label":label,"request_id":req_id,"accepted":r.get("accepted",false),"reason":r.get("reason",""),"tick_before":tick,"tick_after":g.ticks,"point":xy(p),"world":world,"bank_before":pre,"bank_after":bank(),"sites_before":old_sites,"sites_after":g.sites.size(),"pending":v.pending,"picked":v.picked_units().duplicate()})
 return ck(r.get("accepted",false) and tick==g.ticks,"actual routed raw touch "+label)
func command_action(action:String,kind:String="")->bool:
 # Actual live authorized enabled control rect, not a guessed label and
 # never call Button.pressed or v.command directly.
 var s:Dictionary=bridge.snapshot()
 var choices:Array=s.hud.commands.filter(func(c):return c.action==action and (kind.is_empty() or c.method==kind))
 if choices.size()!=1:return false
 var box:Array=choices[0].rect
 return raw("visible_button:"+action,Vector2(box[0]+box[2]*.5,box[1]+box[3]*.5),false)
func select_worker(id:int)->bool:
 if not g.people.has(id) or not v.units.has(id):return false
 var a:Dictionary=g.people[id]
 if a.seat!=0 or a.hp<=0. or a.mode=="build" or not v.visible_now(a.pos) or not g._visible(0,a.pos):return false
 var p:Vector2=v.camera.unproject_position(v.units[id].global_position+Vector3.UP*.52)
 if not actual_point(p):return false
 return raw("worker:"+str(id),p) and v.picked_units()==[id]
func select_available()->int:
 var ids:Array=g.players[0].worker_ids.duplicate();ids.sort()
 for id:int in ids:
  var a:Dictionary=g.people[id]
  if a.cargo>0 or a.mode=="build":continue
  if select_worker(id):return id
 return -1
func advance_bounded(max_ticks:int,until:Callable)->bool:
 if max_ticks<0 or max_ticks>3600:return false
 for i:int in max_ticks+1:
  if until.call():v.refresh(0.);return true
  if i==max_ticks or g.winner>=0:return false
  var prior:int=g.ticks
  v.advance_one()
  if g.ticks!=prior+1:return ck(false,"actual ordinary tick stalled")
 return false
func eligible_centers(kind:String)->Array:
 # Read exact already-current owned geometry only, no hidden occupancy probe.
 # Start with actual seat yards; bounded local current alternatives.
 var base:Vector2i=g.players[0].keep
 var centers:Array=g.map.seats[0].yards.duplicate()
 for c:Vector2i in g.map.area(base,17):
  if c not in centers:centers.append(c)
 var out:Array=[]
 for c:Vector2i in centers:
  var mask:Array=g.site_footprint(kind,c)
  if mask.is_empty() or not mask.all(func(q):return v.visible_now(q) and g._visible(0,q)):continue
  if not mask.all(func(q):return g._free(q)):continue
  if mask.any(func(q):return g.map.artery_cells.has(q)):continue
  var p:Vector2=v.camera.unproject_position(v.where(c))
  if not actual_point(p):continue
  if g.people.values().any(func(a):return a.hp>0. and a.pos in mask):continue
  out.append(c)
  if out.size()>=24:break
 return out
func build(kind:String,action:String)->Dictionary:
 var spec:Dictionary=g._building_spec(kind)
 if not ck(not spec.is_empty() and affine_cost(spec.cost),"actual affordable before bounded "+kind):return {}
 var worker:int=select_available()
 if not ck(worker>=0,"actual raw selected worker "+kind):return {}
 var pre:Array=bank()
 if not command_action(action):
  var opened:bool=command_action("build","set_deck_category")
  if not opened or not command_action(action):
   if not command_action("economy","set_deck_category") or not command_action(action):return {}
 if not ck(v.pending==kind and bank()==pre,"actual raw armed unpaid "+kind):return {}
 var centers:Array=eligible_centers(kind)
 if not ck(not centers.is_empty(),"actual current/legal-screen candidate centers "+kind):return {}
 for c:Vector2i in centers:
  var idx:int=g.sites.size()
  if not raw("place:"+kind+":"+str(c),v.camera.unproject_position(v.where(c))):return {}
  if g.sites.size()==idx:
   if not ck(bank()==pre and v.pending==kind,"rejected placement no charge "+kind):return {}
   continue
  if not ck(g.sites.size()==idx+1 and bank()==delta(pre,spec.cost),"actual single paid fee "+kind):return {}
  var site:Dictionary=g.sites[idx]
  if not ck(site.owner==0 and site.kind==kind and site.pos==c and site.builder==worker and not site.done,"actual new paid site "+kind):return {}
  var result:Dictionary={"id":idx,"kind":kind,"worker":worker,"cell":cell(c),"cost":spec.cost,"bank_before":pre,"bank_after":bank(),"payment_tick":g.ticks}
  if not ck(advance_bounded(900,func():return g.sites[idx].done),"actual naturally completed paid "+kind):return {}
  result["completion_tick"]=g.ticks
  result["actual_paid_and_done"]=true
  return result
 ck(false,"bounded visible placement attempts exhausted "+kind);return {}
func gather_worker(id:int,kind:int)->bool:
 if not select_worker(id):return false
 var a:Dictionary=g.people[id]
 if a.cargo>0:return false
 var rows:Array=[]
 for st:Dictionary in g.stock:
  if st.kind!=kind or st.left<=0 or st.owner!=0 or not v.visible_now(st.pos) or not g._visible(0,st.pos):continue
  var p:Vector2=v.camera.unproject_position(v.where(st.pos))
  if not actual_point(p):continue
  rows.append(st)
 rows.sort_custom(func(x,y):return g.map.distance(x.pos-a.pos)<g.map.distance(y.pos-a.pos))
 for i:int in mini(4,rows.size()):
  var st:Dictionary=rows[i]
  var p:Vector2=v.camera.unproject_position(v.where(st.pos))
  if not raw("context_gather:"+str(st.id),p):return false
  if g.people[id].mode=="gather" and g.people[id].job==st.id:return true
  # A different context could have selected/deselected actor; do not
  # continue unbounded with the wrong unit.
  if v.picked_units()!=[id]:return false
 return false
func enough(cost:Array)->bool:
 if affine_cost(cost):return true
 var ids:Array=g.players[0].worker_ids.duplicate();ids.sort()
 var remaining:Array=[]
 for i:int in 3:
  if bank()[i]<cost[i]:remaining.append(i)
 if remaining.is_empty():return true
 var assigned:int=0
 for id:int in ids:
  if not g.people.has(id) or g.people[id].hp<=0. or g.people[id].cargo>0 or g.people[id].mode=="build":continue
  if gather_worker(id,remaining[assigned%remaining.size()]):assigned+=1
 if not ck(assigned>=remaining.size(),"actual raw resource orders for deficits"):return false
 # This is ordinary simulation and genuine deposit time, no injected funds.
 return ck(advance_bounded(1800,func():return affine_cost(cost)),"actual finite cargo/deposit bank reaches price")
func run_house()->Dictionary:
 if not ck(bridge.input_allowed() and v.seat==0 and g.players[0].age==1,"fresh live actual native input"):return {}
 return build("housing","grand_house")
func run_after_house(house:Dictionary)->Dictionary:
 if house.is_empty() or not g.sites[house.id].done:return {}
 var barracks_cost:Array=g._building_spec("barracks").cost
 if not enough(barracks_cost):return {"house":house,"hold":"barracks economy"}
 var barracks:Dictionary=build("barracks","barracks")
 if barracks.is_empty():return {"house":house,"hold":"barracks actual placement"}
 var age_cost:Array=[80,60,30]
 # Age button must be genuine currently available; select own keep with
 # native screen touch, no direct selection.
 if not enough(age_cost):return {"house":house,"barracks":barracks,"hold":"age economy"}
 var p:Vector2=v.camera.unproject_position(v.where(g.players[0].keep))
 if not raw("select_home_for_age",p) or not ck(v.picked_units().is_empty(),"actual home selection"):return {}
 var pre:Array=bank()
 if not command_action("grand_age"):return {"house":house,"barracks":barracks,"hold":"actual age button unavailable"}
 if not ck(bank()==delta(pre,age_cost),"actual paid AgeII") or not ck(advance_bounded(900,func():return g.players[0].age>=2),"actual age completed"):return {}
 var market_cost:Array=g._building_spec("market").cost
 if not enough(market_cost):return {"house":house,"barracks":barracks,"hold":"market economy"}
 var market:Dictionary=build("market","grand_market_build")
 if market.is_empty():return {"house":house,"barracks":barracks,"hold":"actual market placement"}
 return {"house":house,"barracks":barracks,"market":market,"final_tick":g.ticks,"actual_paid_and_done":true}
