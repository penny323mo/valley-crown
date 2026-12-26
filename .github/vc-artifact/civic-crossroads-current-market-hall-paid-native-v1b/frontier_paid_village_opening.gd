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
