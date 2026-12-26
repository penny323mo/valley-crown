extends RefCounted
## Optional scenario research controller. Only ordinary actual model orders;
## no mutations of bank, stock, actor, site, geometry, tick or save identity.
const FEES:={"housing":[0,45,0],"barracks":[0,70,0],"market":[0,90,25]}
const PREF:={"housing":Vector2i(-5,-8),"barracks":Vector2i(-10,8),"market":Vector2i(7,-6)}
const BOUND:=1500
var g
var state:="pristine"
var orders:Array=[]
var failures:Array=[]
var centers:Dictionary={}
var completion:Dictionary={}
var builder_ids:Dictionary={}
var source_jobs:Dictionary={}
var steps:Array=[]
var used_stock_deposit:Array=[]
var deposit_callback:Callable
var actual_stable_paid_construction_callback:Callable
var age_orders:Array=[]
var market_final_accounting:Array=[]
func _init(model):g=model
func xy(c:Vector2i)->Array:return [c.x,c.y]
func fail(reason:String)->bool:failures.append(reason);state="hold";return false
func allowed(kind:String,seat:int,center:Vector2i,worker:int)->bool:
 var m=g.map;var p:Dictionary=g.players[seat]
 if not g.home_survey[seat].has(center) or not g._visible(seat,center):return false
 var fp:Array=g.site_footprint(kind,center)
 for c:Vector2i in fp:
  if not g.home_survey[seat].has(c) or not g._visible(seat,c) or not g._free(c) or m.artery_cells.has(c) or g.live_flag_stock_at(c):return false
  for d:Vector2i in m.area(c,1):
   if m.artery_cells.has(d):return false
  for a:Dictionary in g.people.values():
   if a.hp>0.0 and a.pos==c:return false
 for f:Dictionary in g.outposts:
  if m.distance(center-f.pos)<=m.yard_radius+2:return false
 for player:Dictionary in g.players:
  if m.distance(center-player.entry)<=m.yard_radius+1 and (player.seat!=seat or not g._clears_home_drive(player,fp)):return false
 var contacts:Array=g.site_contact(kind,center)
 return contacts.any(func(c):return g.home_survey[seat].has(c) and g._visible(seat,c) and g._free(c))
func plan(kind:String,ids:Array)->Array:
 var m=g.map
 var choices:Array[Vector2i]=[]
 for z:int in range(-18,19):
  for x:int in range(-18,19):choices.append(Vector2i(x,z))
 var pref:Vector2i=PREF[kind]
 choices.sort_custom(func(a,b):
  var da:int=m.distance(a-pref);var db:int=m.distance(b-pref)
  return da<db or (da==db and (a.y<b.y or (a.y==b.y and a.x<b.x))))
 for local:Vector2i in choices:
  var row:Array[Vector2i]=[]
  for p:Dictionary in g.players:
   var c:Vector2i=p.keep+m.seat_local(local,p.seat)
   if not allowed(kind,p.seat,c,ids[p.seat]):break
   row.append(c)
  if row.size()==g.players.size():return row
 return []
func choose_builders()->Array:
 # Same roster index across every seat, living and available now. Preserve
 # exact original gather assignments, not whichever unit happens to be first.
 for j:int in [6,5,4,3,2,1,0]:
  var ids:Array=[]
  for p:Dictionary in g.players:
   var id:int=p.worker_ids[j];var a:Dictionary=g.people[id]
   if a.hp<=0.0 or a.cargo!=0 or a.mode=="build":break
   ids.append(id)
  if ids.size()==g.players.size():return ids
 return []
func only_charge(kind:String,seat:int,worker:int,at:Vector2i)->bool:
 var bank:Array=g.bank(seat).duplicate();var dep:Array=g.players[seat].deposited.duplicate();var old_sites:int=g.sites.size();var tick:int=g.ticks;var fee:Array=FEES[kind]
 var ok:bool=g.build_open(seat,worker,kind,at)
 var after:Array=g.bank(seat).duplicate()
 orders.append({"kind":kind,"seat":seat,"worker":worker,"tick":tick,"cell":xy(at),"accepted":ok,"site":old_sites if ok else -1,"pre_bank":bank,"post_bank":after,"deposited":dep})
 if not ok or after!=[bank[0]-fee[0],bank[1]-fee[1],bank[2]-fee[2]] or g.sites.size()!=old_sites+1 or g.ticks!=tick or g.players[seat].deposited!=dep:return false
 var s:Dictionary=g.sites[old_sites]
 return s.owner==seat and s.kind==kind and s.pos==at and s.builder==worker and not s.done and s.remaining>0.0 and s.hp>0.0
func issue(kind:String)->bool:
 var ids:=choose_market_builders() if kind=="market" else choose_builders()
 if ids.is_empty():return fail("no equal relative idle/no-cargo builder for "+kind)
 var rows:=plan(kind,ids)
 if rows.is_empty():return fail("no common legal mirrored paid layout for "+kind)
 centers[kind]=rows.map(func(c):return xy(c));builder_ids[kind]=ids.duplicate()
 for i:int in ids.size():
  var a:Dictionary=g.people[ids[i]]
  if kind=="market" or not source_jobs.has(ids[i]):
   if a.mode!="gather" or a.job<0:return fail("design does not discard a prior non-gather assignment")
   source_jobs[ids[i]]=a.job
 for seat:int in ids.size():
  if not only_charge(kind,seat,ids[seat],rows[seat]):return fail("actual ordinary paid order rejected or accounting changed: "+str([kind,seat]))
 return true
func all_done(kind:String)->bool:
 var rows:Array=orders.filter(func(o):return o.kind==kind)
 if rows.size()!=g.players.size():return false
 for o:Dictionary in rows:
  var s:Dictionary=g.sites[o.site]
  if s.hp<=0.0 or not s.done:return false
 return true
func actual_ready(kind:String)->bool:
 var fee:Array=FEES[kind]
 for p:Dictionary in g.players:
  for i:int in 3:
   if p.bank[i]<fee[i]:return false
  if kind=="barracks" and p.deposited[1]<=0:return false
 return true
func record_done():
 for o:Dictionary in orders:
  if g.sites[o.site].done and not completion.has(o.site):completion[o.site]=g.ticks
func restore_jobs(kind:String)->bool:
 for id:int in builder_ids[kind]:
  var a:Dictionary=g.people[id];var j:int=source_jobs[id]
  if a.hp<=0 or g.stock[j].left<=0 or not g.gather(a.seat,id,j):return fail("actual return to original live finite gather denied "+str(id))
 return true
func advance_one()->bool:
 if g.ticks>=BOUND or g.winner>=0:return fail("no common actual completion within bound")
 var before:int=g.ticks;g.advance_ticks(1)
 if g.ticks!=before+1:return fail("actual tick authority")
 record_done();return true
func run()->bool:
 if g.ticks!=0 or not g.sites.is_empty() or not g.roster_enabled():return fail("not pristine typed match")
 for p:Dictionary in g.players:
  if p.bank!=[115,110,24] or p.deposited!=[0,0,0] or p.worker_ids.size()!=7 or p.troop_ids.size()!=2:return fail("ordinary opener not exact")
 deposit_callback=func(s:int,w:int,k:int,amt:int,origin:int):
  used_stock_deposit.append({"seat":s,"worker":w,"kind":k,"amount":amt,"origin":origin,"tick":g.ticks})
 g.resource_deposited.connect(deposit_callback)
 state="housing"
 if not issue("housing"):return false
 while not all_done("housing"):
  if not advance_one():return false
 if not restore_jobs("housing"):return false
 state="earn_barracks"
 # No direct bank modification or instant construction. All seats need
 # real earned positive wood delivery; common issue tick only.
 while not actual_ready("barracks") or choose_builders().is_empty():
  if not advance_one():return false
 state="barracks"
 if not issue("barracks"):return false
 while not all_done("barracks"):
  if not advance_one():return false
 if not restore_jobs("barracks"):return false
 g.resource_deposited.disconnect(deposit_callback)
 deposit_callback=Callable()
 state="complete"
 return true

# Separate real controlled economic continuation after exact earlier paid prelude.
# No AI replay, no arbitrary bank/age/site/geometry mutation, actual ordinary orders.
func choose_market_builders()->Array:
 for j:int in [6,5,4,3,2,1,0]:
  var ids:Array=[]
  for p:Dictionary in g.players:
   var id:int=p.worker_ids[j];var a:Dictionary=g.people[id]
   if a.hp<=0.0 or a.cargo!=0 or a.mode!="gather" or a.job<0 or a.job>=g.stock.size() or g.stock[a.job].left<=0:break
   ids.append(id)
  if ids.size()==g.players.size():return ids
 return []

func run_market_after_paid()->bool:
 if state!="complete" or g.ticks!=350 or g.sites.size()!=8 or not g.market_enabled() or not g.guild_enabled():return fail("exact real paid prelude and actual market/AgeII profile required")
 var starts:Array=[]
 for p:Dictionary in g.players:
  if p.age!=1 or p.age_ready!=0 or p.bank!=[219,115,64] or p.deposited!=[104,120,40] or not g.age2_available(p.seat):return fail("actual prior barracks/age/economy not exact")
  starts.append({"bank":p.bank.duplicate(),"deposited":p.deposited.duplicate(),"workers":p.worker_ids.duplicate(),"troops":p.troop_ids.duplicate()})
 deposit_callback=func(s:int,w:int,k:int,amt:int,origin:int):
  used_stock_deposit.append({"seat":s,"worker":w,"kind":k,"amount":amt,"origin":origin,"tick":g.ticks})
 g.resource_deposited.connect(deposit_callback)
 state="age2"
 for p:Dictionary in g.players:
  var seat:int=p.seat
  var bank:Array=g.bank(seat).duplicate()
  var dep:Array=p.deposited.duplicate()
  var tick:int=g.ticks
  var ok:bool=g.begin_age2(seat)
  var after:Array=g.bank(seat).duplicate()
  age_orders.append({"seat":seat,"tick":tick,"accepted":ok,"pre_bank":bank,"post_bank":after,"ready_tick":p.age_ready})
  if not ok or after!=[bank[0]-80,bank[1]-60,bank[2]-30] or dep!=p.deposited or g.ticks!=tick or p.age_ready!=tick+180:return fail("ordinary actual AgeII debit/tick mismatch")
 while not g.players.all(func(p):return p.age==2 and p.age_ready==0):
  if not advance_one():return false
 if g.ticks!=530:return fail("actual AgeII completion tick mismatch")
 state="earn_market"
 while not actual_ready("market") or choose_market_builders().is_empty():
  if not advance_one():return false
 state="market"
 if not issue("market"):return false
 while not all_done("market"):
  if not advance_one():return false
 # Keep the exact real completed builder state, do not issue a new gather
 # assignment against possibly depleted source as a fixture shortcut.
 for p:Dictionary in g.players:
  var i:int=p.seat
  var st:Dictionary=starts[i]
  var dep:Array=p.deposited.duplicate()
  var bank:Array=p.bank.duplicate()
  var fees:Array=[80,150,55]
  var expected:Array=[]
  for k:int in 3:expected.append(int(st.bank[k])+int(dep[k])-int(st.deposited[k])-int(fees[k]))
  market_final_accounting.append({"seat":i,"bank":bank,"expected":expected,"deposited":dep,"market_count":g.market_count(i),"age":p.age,"worker_ids":p.worker_ids,"troop_ids":p.troop_ids})
  if bank!=expected or g.market_count(i)!=1 or p.age!=2 or p.worker_ids!=st.workers or p.troop_ids!=st.troops:return fail("actual deposited resources/age/market accounting mismatch")
 g.resource_deposited.disconnect(deposit_callback)
 deposit_callback=Callable()
 state="market_complete"
 return true

# Additional real ordinary AgeII armour and AgeIII guild/crew benchmark.
# No fake bank, stock, crop, unit, age, queue, placement, or model tick.
var advanced_orders:Array=[]
var advanced_units:Dictionary={}
var advanced_crops:Array=[]
var advanced_deposits:Array=[]
var advanced_movement:Array=[]
var advanced_final_accounting:Array=[]
var advanced_starts:Array=[]
const ADV_BOUND:=4800
func adv_tick()->bool:
 if g.ticks>=ADV_BOUND or g.winner>=0:return fail("actual advanced role bounded time")
 var before:int=g.ticks
 g.advance_ticks(1)
 if g.ticks!=before+1:return fail("actual advanced tick inexact")
 record_done()
 return true
func have_fee(fee:Array)->bool:
 for p:Dictionary in g.players:
  for k:int in 3:
   if p.bank[k]<fee[k]:return false
 return true
func stock_workers(kind:int)->bool:
 # Actual prior bench reached paid workshop4093, no 65W crew before4800
 # under one wood worker. Assign at most two active genuine wood gatherers
 # when shortage, only existing no-cargo idle/exhausted workers and positive
 # current finite stock; do not abandon active farm or other working jobs.
 var target_workers:int=2 if kind==1 else 1
 for p:Dictionary in g.players:
  var seat:int=p.seat
  var active:int=0
  var assigned:Dictionary={}
  for id:int in p.worker_ids:
   var a:Dictionary=g.people[id]
   if a.hp>0 and a.mode=="gather" and a.job>=0 and g.stock[a.job].kind==kind and g.stock[a.job].left>0 and not g.stock[a.job].has("farm_site"):
    active+=1;assigned[a.job]=true
  if active>=target_workers:continue
  var targets:Array=[]
  for j:int in p.stocks:
   var q:Dictionary=g.stock[j]
   if q.kind==kind and q.owner==seat and q.left>0 and g._visible(seat,q.pos) and not q.has("farm_site"):targets.append(j)
  if targets.is_empty() and active==0:return fail("actual no current positive own finite stock "+str([seat,kind]))
  targets.sort_custom(func(a,b):
   if assigned.has(a)!=assigned.has(b):return not assigned.has(a)
   return int(g.stock[a].left)>int(g.stock[b].left) if g.stock[a].left!=g.stock[b].left else int(a)<int(b))
  for id:int in p.worker_ids:
   if active>=target_workers:break
   var a:Dictionary=g.people[id]
   if a.hp<=0 or a.cargo!=0 or a.mode=="build":continue
   if a.mode=="gather" and a.job>=0 and g.stock[a.job].has("farm_site"):continue
   if a.mode=="gather" and a.job>=0 and g.stock[a.job].left>0:continue
   for j:int in targets:
    if g.gather(seat,id,j):
     active+=1;assigned[j]=true
     advanced_orders.append({"kind":"ordinary_gather","seat":seat,"worker":id,"stock":j,"resource_kind":kind,"tick":g.ticks,"active_after":active});break
 return true
func wait_fee(fee:Array)->bool:
 while not have_fee(fee):
  for k:int in 3:
   if g.players.any(func(p):return p.bank[k]<fee[k]) and not stock_workers(k):return false
  if not adv_tick():return false
 return true
func adv_place(kind:String,fee:Array,pref:Vector2i)->bool:
 if not wait_fee(fee):return false
 var ids:Array=[]
 while ids.size()!=g.players.size():
  ids.clear()
  for p:Dictionary in g.players:
   var chosen:int=-1
   for j:int in [6,5,4,3,2,1,0]:
    var id:int=p.worker_ids[j];var a:Dictionary=g.people[id]
    if a.hp>0 and a.cargo==0 and a.mode=="idle":
     chosen=id;break
   if chosen<0:
    for j:int in [6,5,4,3,2,1,0]:
     var id:int=p.worker_ids[j];var a:Dictionary=g.people[id]
     if a.hp>0 and a.cargo==0 and a.mode=="gather" and a.job>=0 and not g.stock[a.job].has("farm_site"):
      chosen=id;break
   if chosen<0:break
   ids.append(chosen)
  if ids.size()!=g.players.size():
   if not adv_tick():return false
 var m=g.map
 var choices:Array[Vector2i]=[]
 for z:int in range(-18,19):
  for x:int in range(-18,19):choices.append(Vector2i(x,z))
 choices.sort_custom(func(a,b):
  var da:int=m.distance(a-pref);var db:int=m.distance(b-pref)
  return da<db or (da==db and (a.y<b.y or (a.y==b.y and a.x<b.x))))
 var row:Array[Vector2i]=[]
 for q:Vector2i in choices:
  row.clear()
  for p:Dictionary in g.players:
   var c:Vector2i=p.keep+m.seat_local(q,p.seat)
   if not allowed(kind,p.seat,c,ids[p.seat]):break
   row.append(c)
  if row.size()==g.players.size():break
 if row.size()!=g.players.size():return fail("no legal mirrored actual advanced footprint "+kind)
 var first:int=g.sites.size()
 for seat:int in ids.size():
  var bank:Array=g.bank(seat).duplicate();var dep:Array=g.players[seat].deposited.duplicate();var before:int=g.ticks
  var accepted:bool=g.build_open(seat,ids[seat],kind,row[seat]);var after:Array=g.bank(seat).duplicate()
  advanced_orders.append({"kind":kind,"seat":seat,"site":first+seat,"worker":ids[seat],"cell":xy(row[seat]),"pre_bank":bank,"post_bank":after,"tick":before,"accepted":accepted})
  if not accepted or after!=[bank[0]-fee[0],bank[1]-fee[1],bank[2]-fee[2]] or g.sites.size()!=first+seat+1 or g.ticks!=before or g.players[seat].deposited!=dep:return fail("actual advanced build accounting "+kind)
  var site:Dictionary=g.sites[first+seat]
  if site.owner!=seat or site.kind!=kind or site.done or site.builder!=ids[seat] or not g.site_footprint(kind,site.pos).all(func(c):return g.blockers.has(c)):return fail("actual advanced site ownership/footprint "+kind)
 if kind=="stable" and actual_stable_paid_construction_callback.is_valid():
  if not actual_stable_paid_construction_callback.call():return fail("actual paid construction source witness HOLD")
 while not range(first,first+ids.size()).all(func(i):return g.sites[i].done and g.sites[i].hp>0):
  if not adv_tick():return false
 for i:int in range(first,first+ids.size()):
  advanced_orders.append({"kind":kind+"_complete","site":i,"seat":g.sites[i].owner,"tick":g.ticks,"hp":g.sites[i].hp,"cells":g.site_footprint(kind,g.sites[i].pos).size()})
  completion[i]=g.ticks
 return true
func advance_train(kind:String,fee:Array,facility_kind:String)->bool:
 if not wait_fee(fee):return false
 var ids_before:Array=[]
 for p:Dictionary in g.players:
  var seat:int=p.seat;var facility:int=-1
  for i:int in g.sites.size():
   if g.sites[i].owner==seat and g.sites[i].kind==facility_kind and g.sites[i].done:
    facility=i;break
  if facility<0:return fail("actual missing trained facility "+kind)
  var roster:Array=p.troop_ids.duplicate();ids_before.append(roster)
  var bank:Array=g.bank(seat).duplicate();var dep:Array=p.deposited.duplicate();var before:int=g.ticks
  var accepted:bool=g.train(seat,facility,kind);var after:Array=g.bank(seat).duplicate()
  advanced_orders.append({"kind":"train_"+kind,"seat":seat,"facility":facility,"tick":before,"pre_bank":bank,"post_bank":after,"accepted":accepted})
  if not accepted or after!=[bank[0]-fee[0],bank[1]-fee[1],bank[2]-fee[2]] or p.deposited!=dep or p.troop_ids!=roster or g.ticks!=before:return fail("actual exact training debit "+kind)
 while not g.players.all(func(p):return p.troop_ids.size()==ids_before[p.seat].size()+1):
  if not adv_tick():return false
 var ids:Array=[]
 for p:Dictionary in g.players:
  var n:Array=p.troop_ids.filter(func(id):return not ids_before[p.seat].has(id))
  if n.size()!=1:return fail("actual exactly one trained actor "+kind)
  var a:Dictionary=g.people[n[0]]
  if a.kind!=kind or a.seat!=p.seat or a.hp!=g.unit_spec(kind).hp:return fail("actual same trained actor hp/role/owner "+kind)
  ids.append(n[0]);advanced_orders.append({"kind":"complete_"+kind,"seat":p.seat,"actor":n[0],"cell":xy(a.pos),"tick":g.ticks,"hp":a.hp})
 advanced_units[kind]=ids
 return true
func advanced_state()->Array:
 var rows:Array=[]
 for p:Dictionary in g.players:
  var actors:Array=[]
  for id:int in p.worker_ids:
   var a:Dictionary=g.people[id]
   actors.append({"id":id,"mode":a.mode,"job":a.job,"cargo":a.cargo,"cell":xy(a.pos),"actual_stock_left":g.stock[a.job].left if a.mode=="gather" and a.job>=0 and a.job<g.stock.size() else -1})
  rows.append({"seat":p.seat,"bank":p.bank.duplicate(),"deposited":p.deposited.duplicate(),"age":p.age,"crop_delivered":p.crop_delivered,"actors":actors})
 return rows
func run_advanced_armour_after_market()->bool:
 if state!="market_complete" or g.ticks!=751 or g.sites.size()!=12 or not g.armory_enabled() or not g.siege_enabled() or not g.guild_enabled():return fail("exact real market prelude and advanced profile")
 for p:Dictionary in g.players:advanced_starts.append({"bank":p.bank.duplicate(),"deposited":p.deposited.duplicate(),"troops":p.troop_ids.duplicate(),"workers":p.worker_ids.duplicate()})
 deposit_callback=func(seat:int,worker:int,kind:int,amount:int,origin:int):advanced_deposits.append({"seat":seat,"worker":worker,"kind":kind,"amount":amount,"origin":origin,"tick":g.ticks})
 g.resource_deposited.connect(deposit_callback)
 if not advance_train("armour",[55,18,32],"barracks"):return false
 state="armour_complete"
 return true
func run_advanced_roles_after_armour()->bool:
 if state!="armour_complete" or advanced_units.get("armour",[]).size()!=4 or g.ticks!=866:return fail("real paid native armour stage prerequisite")
 if not adv_place("farm",[0,100,0],Vector2i(8,8)):return false
 for p:Dictionary in g.players:
  var seat:int=p.seat;var site:int=12+seat
  var farm:Dictionary=g.sites[site]
  if farm.kind!="farm" or farm.crop<0 or not g.stock[farm.crop].has("farm_site") or g.stock[farm.crop].farm_site!=site:return fail("actual completed native crop source")
  var id:int=farm.builder
  if not g.gather(seat,id,farm.crop):return fail("actual ordinary farm gather denied")
  advanced_crops.append({"seat":seat,"farm":site,"stock":farm.crop,"worker":id,"actual_start_crop_delivered":p.crop_delivered})
 while not g.players.all(func(p):return p.crop_delivered>=24):
  if not adv_tick():return false
 if not wait_fee([0,0,40]):return false
 for p:Dictionary in g.players:
  var seat:int=p.seat;var bank:Array=g.bank(seat).duplicate();var before:int=g.ticks
  var accepted:bool=g.begin_guild(seat,12+seat);var after:Array=g.bank(seat).duplicate()
  advanced_orders.append({"kind":"guild_age3","seat":seat,"farm":12+seat,"tick":before,"actual_crop_delivered":p.crop_delivered,"accepted":accepted,"pre_bank":bank,"post_bank":after,"ready_tick":p.guild_ready})
  if not accepted or after!=[bank[0],bank[1],bank[2]-40] or p.guild_ready!=before+240:return fail("actual guild payment/ready tick")
 while not g.players.all(func(p):return p.age==3 and p.guild_ready==0):
  if not adv_tick():return false
 if not adv_place("siege_workshop",[0,100,30],Vector2i(-8,-12)):return false
 if not advance_train("siege_crew",[45,65,30],"siege_workshop"):return false
 # Actual orders into ordinary free visible cells, no teleport.
 for kind:String in ["armour","siege_crew"]:
  for seat:int in advanced_units[kind].size():
   var id:int=advanced_units[kind][seat];var actor:Dictionary=g.people[id];var start:Vector2i=actor.pos
   var candidates:Array=g.map.area(g.players[seat].entry,5).filter(func(c):return c!=start and g._free(c) and g._visible(seat,c))
   candidates.sort_custom(func(a,b):
    var da:int=g.map.distance(a-g.players[seat].entry);var db:int=g.map.distance(b-g.players[seat].entry)
    return da<db or (da==db and (a.y<b.y or (a.y==b.y and a.x<b.x))))
   var ok:=false
   for c:Vector2i in candidates:
    if g.order_move(seat,id,c):
     advanced_movement.append({"kind":kind,"seat":seat,"actor":id,"start":xy(start),"goal":xy(c),"tick":g.ticks});ok=true;break
   if not ok:return fail("actual advanced ordinary movement denied")
 while not advanced_movement.all(func(o):return g.people[o.actor].pos==Vector2i(o.goal[0],o.goal[1])):
  if not adv_tick():return false
 for o:Dictionary in advanced_movement:o["end_tick"]=g.ticks;o["actual_end"]=xy(g.people[o.actor].pos)
 for p:Dictionary in g.players:
  var i:int=p.seat;var st:Dictionary=advanced_starts[i];var fee:Array=[100,283,132]
  var expected:Array=[]
  for k:int in 3:expected.append(st.bank[k]+p.deposited[k]-st.deposited[k]-fee[k])
  advanced_final_accounting.append({"seat":i,"bank":p.bank,"expected":expected,"deposited":p.deposited,"actual_age":p.age,"crop_delivered":p.crop_delivered})
  if p.bank!=expected or p.worker_ids!=st.workers or p.troop_ids.size()!=st.troops.size()+2:return fail("actual advanced paid/deposit stock accounting")
 g.resource_deposited.disconnect(deposit_callback)
 deposit_callback=Callable()
 state="advanced_complete"
 return true
