#!/usr/bin/env python3
"""Source-only R329 exact R218 active managed food capacity correction."""
from pathlib import Path
import hashlib,json,difflib
D=Path(__file__).resolve().parent;W=D.parent;B=W/'vc-r329-integrated-private-source';P=B/'project'
def need(v,m):
 if not v:raise RuntimeError('HOLD '+m)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(p,h):
 need(sha(p)==h,'pin '+str(p));return json.loads(p.read_text())
def dump(p,o):p.write_text(json.dumps(o,sort_keys=True,indent=2)+'\n')
b=load(B/'source-receipt.json','6eecfb62cba0acbdc3b2964d72d3486f158af7a131ecd981dcbe10c4c7744bb8')
a=load(B/'actual-import-receipt.json','37d0eda661528b52407f02f1f501d13d9b1248d482e4c6c463f20ed2b9313b00')
need(a['source_receipt_sha256']==sha(B/'source-receipt.json') and a['actual_import_exit']==0 and a['changed_imports']=={} and b['actual_materialization'],'exact actual R329')
src=load(B/'actual-source-files.json',a['source_files_sha256']);imp=load(B/'actual-import-files.json',a['import_files_sha256']);full=load(B/'actual-full-files.json',a['full_files_sha256'])
need(len(src)==2643 and len(imp)==810 and len(full)==3545,'actual exact counts')
files=['frontier_r135_parallel_growth.gd','frontier_r76_competitive_growth.gd','frontier_r46_parallel_fronts_ai.gd','frontier_team_match.gd','frontier_realm_ai.gd','frontier_v45_civic_parallel_fronts_match_candidate.gd','frontier_v45_civic_parallel_fronts_geometry_candidate.gd','candidate-layout-balanced-r218.json']
need(all(src[k]==sha(P/k) for k in files),'critical actual source files')
target=files[0];old=(P/target).read_text()
growth=(P/files[1]).read_text();ai=(P/files[2]).read_text();model=(P/files[3]).read_text()
need('managed+=1;active+=1;continue' in growth and 'material_slots[n.kind]+=slots' in growth and 'if work.material_slots[0]<2 or work.material_slots[1]<2:return' in growth and 'work.material_slots[0]<2 or work.material_slots[1]<2' in ai,'actual accounting/gate')
need('func farm_capacity()->int:return 2 if estate_enabled() else 1' in model and 'var crop:=_create_stock(site.pos,0,GRAND_BUNDLE,site.owner,-1)' in model and 'target.produced+=a.cargo' in model and 'players[a.seat].crop_delivered+=a.cargo' in model,'actual native managed farm contract')
needle='func _house(g,seat:int,p:Dictionary,workers:Array,reserve:Array,work:Dictionary,target:int,accepted:Callable)->bool:'
assert old.count(needle)==1
patch='''# R330: a completed estate farm is real food employment, even after
# the last finite berry pile is exhausted. The inherited stock census
# ALREADY includes active managed labour in slots/active, but drops it
# from material_slots[0]. That causes both safe paid-growth gates to
# reject two actually working farmers as "no sustainable food".
# Count only authenticated CURRENT native farm assignments, not a
# virtual crop sentinel amount, forecast yield, new worker or new bank.
# Keep inherited total slots, active/assigned, nodes and wood/iron
# material slots byte-for-byte; R102 and all other modes are untouched.
func _stock(g,seat:int,p:Dictionary)->Dictionary:
	var result:Dictionary=super._stock(g,seat,p)
	if not g.has_method("r218_identity") or not g.r218_identity() or not g.estate_enabled() or seat<0 or seat>=6 or p.seat!=seat:return result
	var capacity:int=g.farm_capacity()
	if capacity!=2 or p.crop_delivered<=0:return result
	var per_farm:Dictionary={}
	var seen_contacts:Dictionary={}
	var paid_food_slots:int=0
	for id:int in p.worker_ids:
		var a:Dictionary=g.people.get(id,{})
		if a.is_empty() or a.seat!=seat or a.kind!="worker" or a.hp<=0. or a.mode!="gather" or a.job<0 or a.job>=g.stock.size() or not g._visible(seat,a.pos):continue
		var n:Dictionary=g.stock[a.job]
		if n.id!=a.job or n.kind!=0 or n.owner!=seat or n.source>=0 or n.left<=0 or not n.has("farm_site") or n.get("farm_owner",-1)!=seat or n.get("produced",0)<=0 or not g._visible(seat,n.pos):continue
		var site_id:int=n.farm_site
		if site_id<0 or site_id>=g.sites.size():continue
		var site:Dictionary=g.sites[site_id]
		if site.kind!="farm" or site.owner!=seat or not site.done or site.hp<=0. or site.get("crop",-1)!=n.id or site.pos!=n.pos or not g._visible(seat,site.pos):continue
		var count:int=per_farm.get(site_id,0)
		if count>=capacity or not a.has("farm_contact"):continue
		var contact:Vector2i=a.farm_contact
		# Exact current approach, no duplicate slot or stale/blocked contact.
		if seen_contacts.has(contact) or not g.home_survey[seat].has(contact) or not g._visible(seat,contact) or not g._free(contact) or not contact in g.site_contact("farm",site.pos):continue
		if not g.site_footprint("farm",site.pos).all(func(c):return g.home_survey[seat].has(c) and g._visible(seat,c)):continue
		per_farm[site_id]=count+1
		seen_contacts[contact]=true
		paid_food_slots+=1
	# The inherited managed count includes confirmed active farm and
	# woodlot workers. Never add more than that real already-counted
	# capacity and never count prospective empty farm positions.
	result.material_slots[0]+=mini(paid_food_slots,int(result.managed))
	return result

'''
new=old.replace(needle,patch+needle)
need(new.replace(patch,'',1)==old and new.count('func _stock(')==1,'single insertion only')
f=D/target;f.write_text(new)
diff=''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='a/'+target,tofile='b/'+target))
(D/'managed-farm-growth.patch').write_text(diff)
changed=src|{target:sha(f)};changed_full=full|{target:sha(f)}
dump(D/'expected-source-files.json',changed);dump(D/'expected-full-files.json',changed_full)
receipt={'schema':'vc-r330-r218-real-managed-food-capacity-source-only/1','actual_base_source_receipt_sha256':sha(B/'source-receipt.json'),'actual_base_import_receipt_sha256':sha(B/'actual-import-receipt.json'),'actual_base_source_files_sha256':a['source_files_sha256'],'actual_base_import_files_sha256':a['import_files_sha256'],'actual_base_full_files_sha256':a['full_files_sha256'],'critical_actual_source_pins':{k:src[k] for k in files},'forward_existing_source_changes':{target:{'old':src[target],'new':sha(f)}},'inverse_existing_source_changes':{target:{'old':sha(f),'new':src[target]}},'expected_source_files_sha256':sha(D/'expected-source-files.json'),'expected_full_files_sha256':sha(D/'expected-full-files.json'),'expected_counts':{'source':2643,'imports':810,'full':3545,'new_uid':0},'source_only':True,'actual_materialization':False,'actual_import':False,'actual_runtime':False,'actual_paid_growth_proof':False,'actual_source_reason':'R76 stock census counts all active managed workers in total+active but skips material_slots for managed farm, while R76 normal growth and R165 reserve both require food>=2 and wood>=2. R218 completed two-slot estate farm is actual renewable labour, not virtual stock quantity. Current role/paid rules unchanged. Earlier R189 (pre-R218 geometry, not current qualification) real ageIII/forestry proof had 8-worker bots and one actual home food-slot diagnostic. No claim current R329 runtime reproduced stall.','mechanism':'Only R218 native identity and estate profile. Current paid completed alive own farm matching crop node, actual previous deposited crop+produced, live visible assigned workers, unique visible/free/authored home farm contact and full visible home footprint, max actual native farm_capacity 2/site, no more than existing inherited managed count. Add only food material_slots (not total capacity, bank, fees, quantities, nodes, wood/iron or direct recruitment). Only genuine existing workers, no unoccupied prospect slots.','example_static_not_runtime':'finite food slots0 + two actual eligible assigned estate farmers => previously material_slots[0]=0, now2; total slots unchanged. If only one eligible farmer + one finite food slot =>2. Other paid-growth gates (wood, current throughput, native reserve/field/guard/civic, actual hire fee/queue) remain in original exact sources. If no current valid assigned farm, result identical.','unchanged_scope':'R102 historical and every 2/4P route unchanged; no new persistent AI field/wire/scene/UI/render or resource. Existing future dormant save candidate requires exact new solver pin/requalification but no new canonical state fields.','patch_sha256':sha(D/'managed-farm-growth.patch'),'source_recipe_sha256':sha(Path(__file__)),'earlier_native_receipt_sha256':sha(W/'vc-r189-native-six-forestry-actual'/'actual-native-receipt.json'),'static_only':True}
dump(D/'source-receipt.json',receipt);print(sha(D/'source-receipt.json'),sha(f),receipt['patch_sha256'])
