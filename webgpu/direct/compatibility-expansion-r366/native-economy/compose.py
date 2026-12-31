from pathlib import Path
import hashlib,difflib,json
root=Path(__file__).resolve().parents[1]
out=Path(__file__).resolve().parent
base=root/'vc-r361-integrated-private-source/project'
pins={'frontier_r135_parallel_growth.gd':'34317af2cd405a6929f5e101fb4c04bc2eecd22ddc163b4061bf7b4865ef6487','frontier_r46_parallel_fronts_ai.gd':'e68224d2128c383bd8ce4c13648275e7bba28a1a2b875c74d61ce20ecee99cac'}
def sha(data):return hashlib.sha256(data).hexdigest()
old={p:(base/p).read_bytes() for p in pins}
assert all(sha(old[p])==s for p,s in pins.items())
new={p:old[p].decode() for p in pins}
p='frontier_r135_parallel_growth.gd'
anchor='func _stock(g,seat:int,p:Dictionary)->Dictionary:\n'
helper='''# R366: authenticate ONE already-paid and actually producing native
# timber plantation worker. The native plantation is single-worker;
# neither its 32-unit batch nor hypothetical reseed creates new slots.
# No second worker, virtual harvest, distant or invisible job is counted.
func r366_managed_timber(g,seat:int,p:Dictionary)->Dictionary:
	if not g.has_method("r218_identity") or not g.r218_identity() or not g.realm_forestry_enabled() or seat<0 or seat>=6 or p.seat!=seat:return {}
	if int(p.get("managed_wood_delivered",0))<=0:return {}
	var index:int=g.woodlot_site(seat)
	if index<0 or index>=g.sites.size():return {}
	var site:Dictionary=g.sites[index]
	if not g._visible(seat,site.pos) or not g.home_survey[seat].has(site.pos):return {}
	if site.owner!=seat or site.kind!="woodlot" or not site.done or site.hp<=0. or site.get("replanting",false) or not site.has("timber"):return {}
	var mask:Array=g.site_footprint("woodlot",site.pos)
	if mask.is_empty() or not mask.all(func(c):return g.home_survey[seat].has(c) and g._visible(seat,c)):return {}
	var node:int=site.timber
	if node<0 or node>=g.stock.size():return {}
	var n:Dictionary=g.stock[node]
	if not g._visible(seat,n.pos) or n.id!=node or n.pos!=site.pos or n.owner!=seat or n.kind!=1 or n.source>=0:return {}
	if n.get("woodlot_site",-1)!=index or n.get("woodlot_owner",-1)!=seat or int(n.get("generation",0))<1 or int(n.get("produced",0))<=0:return {}
	if n.left<=0 or n.left>g.WOODLOT_BATCH:return {}
	var ids:Array[int]=[]
	for id:int in p.worker_ids:
		var a:Dictionary=g.people.get(id,{})
		if a.is_empty() or a.seat!=seat or a.kind!="worker" or a.hp<=0. or a.mode!="gather" or a.job!=node:continue
		ids.append(id)
	if ids.size()!=1:return {} # Native exclusive assignment, fail closed.
	var actor:Dictionary=g.people[ids[0]]
	if not g._visible(seat,actor.pos) or not g.home_survey[seat].has(actor.pos):return {}
	if actor.phase=="seek":
		if actor.cargo!=0 or not actor.goal in g.site_contact("woodlot",site.pos) or not g.home_survey[seat].has(actor.goal) or not g._visible(seat,actor.goal) or not g._free(actor.goal):return {}
	elif actor.phase=="deliver":
		if actor.cargo<=0 or actor.material!=1 or actor.get("woodlot_origin",-1)!=node:return {}
	else:return {}
	return {"worker":ids[0],"node":node,"site":index,"remaining":int(n.left),"generation":int(n.generation),"produced":int(n.produced),"phase":String(actor.phase)}

'''
assert new[p].count(anchor)==1
new[p]=new[p].replace(anchor,helper+anchor)
needle='\tvar result:Dictionary=super._stock(g,seat,p)\n'
assert new[p].count(needle)==1
new[p]=new[p].replace(needle,needle+'''	# The inherited total/active census already included managed labour.
	# Credit only its real timber material category, never extra capacity.
	var managed_timber:Dictionary=r366_managed_timber(g,seat,p)
	var timber_slots:int=1 if not managed_timber.is_empty() and int(result.managed)>0 else 0
	result.material_slots[1]+=timber_slots
''')
new[p]=new[p].replace('result.material_slots[0]+=mini(paid_food_slots,int(result.managed))','result.material_slots[0]+=mini(paid_food_slots,maxi(0,int(result.managed)-timber_slots))')
p='frontier_r46_parallel_fronts_ai.gd'
needle='\tvar fee:Array=g.WORKER_COST.duplicate()\n'
assert new[p].count(needle)==1
new[p]=new[p].replace(needle,'''	# R366: the same authenticated existing plantation provides real
	# remaining timber and one worker. Cargo was ALREADY counted in the
	# worker loop above; do not add it again or count future reseeding.
	var managed_timber:Dictionary=parallel_growth.r366_managed_timber(g,seat,p)
	if not managed_timber.is_empty() and int(work.managed)>0:
		wood_remaining+=int(managed_timber.remaining)
		wood_collectors+=1
	if g.r218_identity():info["actual_managed_timber"]=managed_timber.duplicate(true)
'''+needle)
needle='''					if not quote.is_empty() and p.bank[k]>=ordinary.goal[k]+quote.paid and p.bank[1]+quote.amount>=ordinary.goal[1]:
						_r186_note_forestry(seat,"native_market_alternative",info);return
'''
# Verify original exact indentation rather than guessed; lines nested under loop.
if needle not in new[p]:
    needle=needle.replace('\t\t\t\t\t','\t\t\t\t').replace('\t\t\t\t\t\t','\t\t\t\t\t')
assert new[p].count(needle)==1,repr(needle)
indent=needle.split('if not')[0]
replacement=indent+'''if not quote.is_empty() and p.bank[k]>=ordinary.goal[k]+quote.paid and p.bank[1]+quote.amount>=ordinary.goal[1] and p.bank[2 if k==0 else 0]>=ordinary.goal[2 if k==0 else 0]:
'''+''.join(indent+'\t'+line+'\n' for line in '''# R366: the old "alternative" only returned; no actual
# order was sent when ordinary recruitment was stalled.
# Trade once through the real native queue, never grant timber.
if not g.r218_identity():
	_r186_note_forestry(seat,"native_market_alternative",info);return
if m.owner!=seat or m.kind!="market" or m.hp<=0. or not g.site_footprint("market",m.pos).all(func(c):return g.home_survey[seat].has(c) and g._visible(seat,c)):
	_r186_note_forestry(seat,"market_not_current_home",info);return
var before_trade:Array=g.bank(seat)
r186_forestry_due[seat]=g.ticks+R186_FORESTRY_PLOT_TICKS
if not g.market_trade(seat,market,k,1):
	_r186_note_forestry(seat,"native_wood_exchange_rejected",info);return
var actual_order:Dictionary=m.market_order.duplicate(true)
_civic(seat,"realm_market_trade",market)
market_receipts.append({"tick":g.ticks,"seat":seat,"kind":"exchange","before":before_trade,"after":g.bank(seat),"site":market,"quote":actual_order})
_r186_record_forestry(seat,"r366_paid_market_wood_exchange",{"site":market,"before":before_trade,"after":g.bank(seat),"quote":actual_order,"ordinary_goal":ordinary.goal.duplicate(),"wood_arrived":false})
_r186_note_forestry(seat,"actual_native_wood_exchange_queued",info);return'''.splitlines())
new[p]=new[p].replace(needle,replacement)
patch=''.join(''.join(difflib.unified_diff(old[p].decode().splitlines(True),new[p].splitlines(True),fromfile='a/'+p,tofile='b/'+p)) for p in pins)
for p in pins:
    (out/p).write_text(new[p])
(out/'r366-native-managed-timber-market.patch').write_text(patch)
print(patch)
