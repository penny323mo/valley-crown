#!/usr/bin/env python3
"""Source-only exact overlay, no runtime / export / deployment."""
from pathlib import Path
import hashlib, json, difflib
root=Path(__file__).resolve().parent.parent
here=Path(__file__).resolve().parent
base=root/'vc-r258-integrated-private-source'
source='frontier_r51_spacing_ai.gd'
old=(base/'project'/source).read_text()
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha((base/'actual-import-receipt.json').read_bytes())=='ec6525a382e20cad7e6b92fe09a1d3e0e31eedccd2f9e46502df260551e69234'
expected=json.loads((root/'vc-r262-integrated-four-loaded-compact-ibl-prep'/'source-receipt.json').read_text())
# R262 does not change the AI path; verify its original complete ledger.
r262=json.loads((root/'vc-r262-integrated-four-loaded-compact-ibl-prep'/'expected-source-files.json').read_text())
assert r262[source]==sha(old.encode())
anchor='\tR76ResearchPolicy.consider(self,seat,p,before,surplus_reserve)\n\n# R201'
replace='\tif R76ResearchPolicy.consider(self,seat,p,before,surplus_reserve):return\n\t_r266_consider_maintenance(seat,p,surplus_reserve)\n\n# R201'
assert old.count(anchor)==1
new=old.replace(anchor,replace)
addition='''

# R266: a surviving city can recover after a raid by spending its own
# timber and occupying one real worker. Mechanics and ownership, fog,
# contact routing, gradual payment/healing and save authority stay native.
# No new strategic state: actor.mode/repair_order already persist.
const R266_MAX_REPAIR_PROBES:=4
const R266_WOOD_HEADROOM:=20
const R266_MIN_OTHER_HARVESTERS:=5
const R266_TARGET_PRIORITY={"barracks":1,"stable":2,"siege_workshop":2,"storehouse":3,"market":4,"farm":5,"woodlot":5,"housing":6,"watchtower":6}

func _r266_quiet_target(seat:int,at:Vector2i)->bool:
	var g=match_state
	# Current legitimate sight only, no hidden threat/stock probe.
	for enemy:Dictionary in g.people.values():
		if enemy.hp<=0. or enemy.kind=="worker" or g.allied(seat,enemy.seat) or not g._visible(seat,enemy.pos):continue
		if g.map.distance(enemy.pos-at)<=12:return false
	return true

func _r266_target_offer(seat:int,kind:String,index:int,at:Vector2i,priority:int,margin:Array)->Dictionary:
	var g=match_state
	if not g._visible(seat,at) or not _r266_quiet_target(seat,at):return {}
	# Exact native ownership / completion / life / damage checks.
	var target:Dictionary=g._repair_target(seat,kind,index)
	if target.is_empty():return {}
	var missing:float=float(target.max_hp)-float(target.data.hp)
	if missing<24. or (kind=="facility" and missing<float(target.max_hp)*.15):return {}
	# Conservative surplus admission for recovery of currently observed
	# damage; not an escrow or a guarantee against future spending/damage.
	var fee:int=ceili(missing/g.REPAIR_HP_PER_WOOD)
	if g.bank(seat)[1]<int(margin[1])+fee+R266_WOOD_HEADROOM:return {}
	return {"kind":kind,"index":index,"at":at,"priority":priority,"missing":missing,"fee":fee}

func _r266_workers(seat:int,p:Dictionary)->Array:
	var g=match_state
	var claims:Dictionary={}
	var harvesters:=0
	for id:int in p.worker_ids:
		var a:Dictionary=g.people[id]
		if a.hp<=0. or a.mode!="gather" or a.job<0 or a.job>=g.stock.size():continue
		var stock:Dictionary=g.stock[a.job]
		if stock.owner!=seat or stock.left<=0 or not g._visible(seat,stock.pos):continue
		harvesters+=1
		if stock.source<0 and stock.id in p.stocks and not stock.has("farm_site") and not stock.has("woodlot_site"):
			claims[a.job]=int(claims.get(a.job,0))+1
	var candidates:Array=[]
	for id:int in p.worker_ids:
		var a:Dictionary=g.people[id]
		if a.hp<=0. or a.cargo!=0 or a.material!=-1 or a.has("satellite_origin") or a.has("forward_drop") or a.has("crop_origin") or a.has("woodlot_origin"):continue
		if not g._visible(seat,a.pos) or not g.home_survey[seat].has(a.pos):continue
		if a.mode=="idle":
			candidates.append({"id":id,"pos":a.pos,"rank":0});continue
		# Never interrupt a loaded shipment, active work, managed field,
		# expedition, build, sole collector or last five harvesters.
		if harvesters<=R266_MIN_OTHER_HARVESTERS or a.mode!="gather" or a.phase!="seek" or a.work>0. or a.job<0 or a.job>=g.stock.size():continue
		if int(claims.get(a.job,0))>=2:candidates.append({"id":id,"pos":a.pos,"rank":1})
	return candidates

func _r266_consider_maintenance(seat:int,p:Dictionary,ordinary_reserve:Array)->bool:
	var g=match_state
	if not _selected(seat) or seat==human_seat or not g.r76_research_scope() or not g._can_order(seat) or not g.repair_enabled():return false
	if p.age<2 or p.age_ready>0 or p.guild_ready>0 or _home_enemy(seat,p) or satellite_expeditions.has(seat) or retained_guards.has(seat):return false
	if tactical_reform==null or tactical_reform.plans.has(seat) or (budget.has(seat) and budget[seat]!=[0,0,0]) or ordinary_reserve.size()!=3:return false
	var ordinary:Dictionary=_ordinary_goal(seat,p)
	if ordinary.field<4 or _reserve_need(seat,p,ordinary.field,_farm(p),g.siege_workshop(seat)).kind!="":return false
	# No stacking, replacement, or cancellation of a real repair order.
	for id:int in p.worker_ids:
		var a:Dictionary=g.people[id]
		if a.hp>0. and a.mode=="repair":return false
	var margin:Array=ordinary_reserve.duplicate()
	for i:int in 3:margin[i]=maxi(int(margin[i]),int(ordinary.goal[i]))
	if not range(3).all(func(i):return p.bank[i]>=margin[i]):return false
	var workers:Array=_r266_workers(seat,p)
	if workers.is_empty():return false
	var offers:Array=[]
	var keep:Dictionary=_r266_target_offer(seat,"keep",seat,p.keep,0,margin)
	if not keep.is_empty():offers.append(keep)
	for i:int in g.sites.size():
		var s:Dictionary=g.sites[i]
		if s.owner!=seat or not s.done or s.hp<=0. or not R266_TARGET_PRIORITY.has(s.kind) or not g.home_survey[seat].has(s.pos):continue
		var offer:Dictionary=_r266_target_offer(seat,"facility",i,s.pos,int(R266_TARGET_PRIORITY[s.kind]),margin)
		if not offer.is_empty():offers.append(offer)
	offers.sort_custom(func(a,b):
		if a.priority!=b.priority:return a.priority<b.priority
		if not is_equal_approx(a.missing,b.missing):return a.missing>b.missing
		return a.index<b.index)
	var probes:=0
	for offer:Dictionary in offers:
		var local:Array=workers.duplicate()
		local.sort_custom(func(a,b):
			if a.rank!=b.rank:return a.rank<b.rank
			var da:int=g.map.distance(a.pos-offer.at)
			var db:int=g.map.distance(b.pos-offer.at)
			return a.id<b.id if da==db else da<db)
		for candidate:Dictionary in local:
			if probes>=R266_MAX_REPAIR_PROBES:return false
			probes+=1
			# Native accepts visible physical contact route and future
			# discrete paid work, or rejects without changing our orders.
			if not g.begin_repair(seat,candidate.id,offer.kind,offer.index):continue
			_op_record(seat,"r266_repair_"+offer.kind,offer.index,candidate.id)
			return true
	return false
'''
new+=addition
assert new.replace(addition,'').replace(replace,anchor)==old
(here/source).write_text(new)
(here/'frontier_r51_spacing_ai.patch').write_text(''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='a/'+source,tofile='b/'+source)))
receipt={'schema':'vc-r266-four-ai-native-maintenance-source/1','public':False,'source_only':True,
         'base_actual_import_receipt_sha256':sha((base/'actual-import-receipt.json').read_bytes()),
         'base_r262_candidate_receipt_sha256':sha((root/'vc-r262-integrated-four-loaded-compact-ibl-prep'/'source-receipt.json').read_bytes()),
         'exact_source_changes':{source:{'before':sha(old.encode()),'after':sha(new.encode())}},
         'source_count_delta':0,'new_raw_assets':[],'new_uid':[],'no_codec_change':True,
         'forward_inverse_exact':True,'all_other_sources_unchanged':True,'actual_runtime':False,
         'native_authority':'begin_repair existing target, worker, visible-only route, gradual actual cost and heal; no grants/teleports, no new bank state',
         'scope':'exact native 4P spacing AI only; ordinary inherited paid and research priority first; 2P/6P unchanged',
         'proof_fixture_sha256':sha((here/'proof_r266_native_maintenance.gd').read_bytes())}
(here/'source-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(sha((here/'source-receipt.json').read_bytes()))
