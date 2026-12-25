extends "res://frontier_v10_regional_match.gd"
## Separate explicit late-economy research model, not the old bounded
## slot/model or revised Regional geometry. Current age stays III: native
## existing age==3 mechanics remain exact. New strict wire required.
const Initial=preload("res://frontier_v10_regional_initial_template.gd")
const ROYAL_PROFILE:="v10_regional_royal_council_model_v4"
const ROYAL_MODEL_IDS:={2:"v10_regional_royal_council_model_2p_v4",4:"v10_regional_royal_council_model_4p_v4",6:"v10_regional_royal_council_model_6p_v4"}
const COUNCIL_COST:=[45,40,15]
const COUNCIL_TICKS:=300
const EXCHANGE_LOT:=80
const EXCHANGE_TICKS:=140
const EXCHANGE_RATE:=.90
const FOREST_COST:=[25,0,4]
const FOREST_SECONDS:=18.
const FOREST_BATCH:=64
const FOREST_MIN_DELIVERY:=8
var royal_scope:=false
var _royal_boot:=false
var royal_councils:Array[Dictionary]=[]
var royal_plant:Dictionary={}
var royal_records:Array[Dictionary]=[] # authoritative paid project history; strict new checkpoint
var royal_events:Array=[] # diagnostic only; actual state is above and model
func setup(count:int,profile:String="classic",map_profile:String="compact",resource_profile:String="classic",landscape_profile:String="plain",requested_settlement:String="classic",map_pattern:int=0,requested_development:String="standard",requested_layout_identity:String=Layout.LEGACY_LAYOUT)->bool:
	if requested_development!=ROYAL_PROFILE or ROYAL_MODEL_IDS.get(count,"")!=requested_layout_identity:return false
	_royal_boot=true;royal_scope=false
	var ok:=super.setup(count,profile,map_profile,resource_profile,landscape_profile,requested_settlement,map_pattern,OPEN_MODEL_PROFILE,OPEN_MODEL_IDS[count])
	_royal_boot=false
	if not ok:return false
	return _royal_initialize(count)

# Codec-only independent pristine decoded value baseline. No live state,
# existing save or old model migration. Same exact 14-source template as V3.
func restore_initial(count:int)->bool:
	var pristine=Initial.fresh(count)
	if pristine==null:return false
	for key:String in Initial.MODEL_FIELDS:
		set(key,pristine.get(key))
	map=pristine.map
	return _royal_initialize(count)

func _royal_initialize(count:int)->bool:
	open_identity=ROYAL_MODEL_IDS[count];roster_identity=open_identity
	satellite_layout_identity=open_identity+"-fields"
	development_profile=ROYAL_PROFILE;royal_scope=true
	royal_councils.clear();royal_events.clear();royal_plant.clear();royal_records.clear()
	for i:int in count:royal_councils.append({"choice":"","pending":"","market":-1,"woodlot":-1,"ready":0})
	return roster_enabled()
func openlands_enabled()->bool:
	if _royal_boot:return super.openlands_enabled()
	return royal_scope and open_ready and ROYAL_MODEL_IDS.get(players.size(),"")==open_identity and map.get_script()==OpenMap and map.mirror_layout_id==OpenMap.OPENLANDS_IDS.get(players.size(),"") and development_profile==ROYAL_PROFILE and economy_profile=="grand_estates_realm" and victory_profile=="conquest" and map.profile_id=="stronghold" and map.resource_profile=="belt" and map.landscape_profile=="plain" and map.resource_pattern==0 and valley_compact_hall_combat_enabled()
func council_enabled()->bool:return royal_scope and roster_enabled() and royal_councils.size()==players.size()
func _record_project(kind:String,seat:int,site:int,before:Array,after:Array,ready:int,detail:Dictionary)->int:
	var r:Dictionary={"kind":kind,"seat":seat,"site":site,"start":ticks,"ready":ready,"before":before,"after":after,"outcome":"pending","end":-1}
	r.merge(detail);royal_records.append(r);return royal_records.size()-1
func _active_project(kind:String,seat:int,site:int)->int:
	for i:int in range(royal_records.size()-1,-1,-1):
		var r:Dictionary=royal_records[i]
		if r.kind==kind and r.seat==seat and r.site==site and r.outcome=="pending":return i
	return -1
func _end_project(index:int,outcome:String):
	if index<0 or index>=royal_records.size() or royal_records[index].outcome!="pending":return
	royal_records[index].outcome=outcome;royal_records[index].end=ticks
func _council_site(seat:int,index:int,kind:String,visible:bool)->bool:
	if index<0 or index>=sites.size():return false
	var s:Dictionary=sites[index]
	return s.owner==seat and s.kind==kind and s.done and s.hp>0. and (not visible or _visible(seat,s.pos))
func council_available(seat:int,site:int,choice:String)->bool:
	if not council_enabled() or not _can_order(seat) or choice not in ["exchequer","forestry"]:return false
	var p:Dictionary=players[seat];var row:Dictionary=royal_councils[seat]
	if p.age!=3 or p.charter_choice not in ["economy","military"] or p.charter_pending!="" or row.choice!="" or row.pending!="":return false
	if not _council_site(seat,site,"market",true) or not sites[site].market_order.is_empty():return false
	if choice=="forestry":
		var lot:int=woodlot_site(seat)
		if not _council_site(seat,lot,"woodlot",true) or p.get("managed_wood_delivered",0)<FOREST_MIN_DELIVERY:return false
	return true
func begin_royal_council(seat:int,site:int,choice:String)->bool:
	if not council_available(seat,site,choice):return false
	var before:Array=bank(seat)
	if not _pay(seat,COUNCIL_COST):return false
	var row:Dictionary=royal_councils[seat]
	row.pending=choice;row.market=site;row.woodlot=woodlot_site(seat) if choice=="forestry" else -1;row.ready=ticks+COUNCIL_TICKS
	_record_project("council",seat,site,before,bank(seat),row.ready,{"choice":choice,"woodlot":row.woodlot})
	royal_events.append({"kind":"council_paid","tick":ticks,"seat":seat,"choice":choice,"before":before,"after":bank(seat),"ready":row.ready,"market":site,"woodlot":row.woodlot})
	return true
func council_own_state(seat:int)->Dictionary:
	if not council_enabled() or seat<0 or seat>=players.size():return {}
	var r:Dictionary=royal_councils[seat]
	return {"choice":r.choice,"pending":r.pending,"market":r.market,"woodlot":r.woodlot,"left":maxi(0,r.ready-ticks)}
func _clear_council_pending(r:Dictionary):
	r.pending="";r.market=-1;r.woodlot=-1;r.ready=0
func _council_tick():
	if not council_enabled():return
	for seat:int in players.size():
		var r:Dictionary=royal_councils[seat]
		if not _live(seat):
			_end_project(_active_project("council",seat,r.market),"interrupted")
			_clear_council_pending(r);r.choice="";continue
		if r.pending=="":continue
		if not _council_site(seat,r.market,"market",false) or (r.pending=="forestry" and not _council_site(seat,r.woodlot,"woodlot",false)):
			_end_project(_active_project("council",seat,r.market),"interrupted")
			royal_events.append({"kind":"council_interrupted","tick":ticks,"seat":seat,"choice":r.pending});_clear_council_pending(r);continue
		if ticks>=r.ready:
			r.choice=r.pending
			_end_project(_active_project("council",seat,r.market),"complete")
			royal_events.append({"kind":"council_complete","tick":ticks,"seat":seat,"choice":r.choice})
			_clear_council_pending(r)
func cancel_royal_council(seat:int)->bool:
	if not council_enabled() or not _can_order(seat):return false
	var r:Dictionary=royal_councils[seat]
	if r.pending=="" or not _council_site(seat,r.market,"market",true):return false
	_end_project(_active_project("council",seat,r.market),"cancelled")
	_clear_council_pending(r);return true
func market_trade(seat:int,site_id:int,from_kind:int,to_kind:int)->bool:
	if council_enabled() and seat>=0 and seat<royal_councils.size() and royal_councils[seat].pending!="":return false
	return super.market_trade(seat,site_id,from_kind,to_kind)
func advanced_quote(seat:int,from_kind:int,to_kind:int)->Dictionary:
	if not council_enabled() or not _can_order(seat) or royal_councils[seat].choice!="exchequer" or from_kind not in [0,1,2] or to_kind not in [0,1,2] or from_kind==to_kind:return {}
	var amount:=floori(float(EXCHANGE_LOT*MARKET_WEIGHTS[from_kind])*EXCHANGE_RATE/float(MARKET_WEIGHTS[to_kind]))
	return {"from":from_kind,"to":to_kind,"paid":EXCHANGE_LOT,"amount":amount}
func advanced_market_trade(seat:int,site:int,from_kind:int,to_kind:int)->bool:
	var q:=advanced_quote(seat,from_kind,to_kind)
	if q.is_empty() or not _council_site(seat,site,"market",true) or not sites[site].market_order.is_empty():return false
	var fee:Array=[0,0,0];fee[from_kind]=q.paid
	var before:Array=bank(seat)
	if not _pay(seat,fee):return false
	q.ready=ticks+EXCHANGE_TICKS;sites[site].market_order=q
	_record_project("exchange",seat,site,before,bank(seat),q.ready,{"from":from_kind,"to":to_kind,"amount":q.amount})
	royal_events.append({"kind":"advanced_exchange_paid","tick":ticks,"seat":seat,"site":site,"order":q.duplicate(true),"before":before,"after":bank(seat)})
	return true
func cancel_advanced_market_trade(seat:int,site:int)->bool:
	if not council_enabled() or not _can_order(seat) or not _council_site(seat,site,"market",true):return false
	var i:=_active_project("exchange",seat,site)
	if i<0 or sites[site].market_order.get("paid",0)!=EXCHANGE_LOT:return false
	sites[site].market_order={};_end_project(i,"cancelled");return true
func _market_tick():
	var due:Array=[]
	for i:int in royal_records.size():
		var r:Dictionary=royal_records[i]
		if r.kind=="exchange" and r.outcome=="pending" and r.ready<=ticks and _council_site(r.seat,r.site,"market",false) and _live(r.seat):due.append(i)
	super._market_tick()
	for i:int in due:
		var r:Dictionary=royal_records[i]
		if sites[r.site].market_order.is_empty():_end_project(i,"complete")
func expanded_replant(seat:int,worker:int,index:int)->bool:
	if not council_enabled() or not _can_order(seat) or royal_councils[seat].choice!="forestry" or royal_plant.has(index):return false
	var a:=_actor(seat,worker,true)
	if a.is_empty() or a.mode=="build" or a.cargo>0 or not woodlot_replant_available(seat,index):return false
	var s:Dictionary=sites[index];var path:=_repair_path(seat,a.pos,site_contact(s.kind,s.pos,false))
	if path.is_empty():return false
	var before:Array=bank(seat)
	if not _pay(seat,FOREST_COST):return false
	_keep_path(a,path);s.done=false;s.replanting=true;s.remaining=FOREST_SECONDS;s.builder=worker;s.exit=path.goal;a.job=index;a.mode="build"
	var rec:=_record_project("forest",seat,index,before,bank(seat),-1,{"timber":s.timber,"generation":stock[s.timber].generation+1})
	royal_plant[index]={"owner":seat,"timber":s.timber,"generation":stock[s.timber].generation,"paid_tick":ticks,"record":rec}
	royal_events.append({"kind":"expanded_replant_paid","tick":ticks,"seat":seat,"site":index,"worker":worker,"before":before,"after":bank(seat),"generation":stock[s.timber].generation})
	return true
func _work_build(a:Dictionary):
	var index:int=a.job;var pending:Dictionary=royal_plant.get(index,{}).duplicate(true)
	super._work_build(a)
	if pending.is_empty() or not royal_plant.has(index):return
	var s:Dictionary=sites[index]
	if not s.done or s.hp<=0. or s.owner!=pending.owner:return
	var t:Dictionary=stock[pending.timber]
	# Exactly the ordinary real builder completed its paid reseeding job:
	# base created batch32 and incremented generation. This explicit paid
	# expanded contract produces a single batch64, never bank credit.
	if t.generation!=pending.generation+1 or t.left!=WOODLOT_BATCH:return
	t.left=FOREST_BATCH;_end_project(pending.record,"complete");royal_plant.erase(index)
	royal_events.append({"kind":"expanded_replant_complete","tick":ticks,"seat":pending.owner,"site":index,"stock":pending.timber,"generation":t.generation,"left":t.left})
func cancel_expanded_replant(seat:int,index:int)->bool:
	if not council_enabled() or not _can_order(seat) or not royal_plant.has(index):return false
	var row:Dictionary=royal_plant[index];var s:Dictionary=sites[index]
	if row.owner!=seat or s.owner!=seat or s.hp<=0. or s.done or not _visible(seat,s.pos) or stock[row.timber].left!=0:return false
	var a:Dictionary=people.get(s.builder,{})
	if not a.is_empty() and a.hp>0. and a.mode=="build" and a.job==index:_halt_construction(a,s);a.job=-1
	s.builder=-1;s.done=true;s.remaining=0.;s.replanting=false
	_end_project(row.record,"cancelled");royal_plant.erase(index);return true
func _destroy_house(index:int):
	var owner:int=sites[index].owner
	_end_project(_active_project("exchange",owner,index),"interrupted")
	super._destroy_house(index)
	if royal_plant.has(index):
		_end_project(royal_plant[index].record,"interrupted")
		royal_events.append({"kind":"expanded_replant_interrupted","tick":ticks,"site":index,"seat":royal_plant[index].owner})
		royal_plant.erase(index)
func advance_ticks(count:int=1):
	for i:int in clampi(count,0,12000):
		var before:int=ticks
		super.advance_ticks(1)
		if ticks==before:return
		_council_tick()
