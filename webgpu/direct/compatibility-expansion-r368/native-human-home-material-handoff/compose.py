from pathlib import Path
import hashlib,json,difflib
D=Path(__file__).resolve().parent;W=D.parent
B=W/'vc-r361-integrated-private-source/project'
S=W/'vc-r366-integrated-product-prep/source-receipt.json'
P='frontier_team_match.gd'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
old=(B/P).read_text()
assert sha(B/P)=='f634f1099c3e40c9c4fefa2e48a2c510f4f3f93b509692a30ff89498d208517a'
r=json.loads(S.read_text())
assert P not in r['changed_source']
assert r['base_actual_import_receipt_sha256']=='176d2a89efaf241de08099160de4e939018b50b2fdc0f218b9555d23c5d6e9d1'
new=old
signal='signal resource_deposited(owner:int,worker:int,kind:int,amount:int,crop_origin:int)\n'
assert new.count(signal)==1
new=new.replace(signal,signal+'''# R368 current human home material continuation: observation of actual
# accepted native assignment only, not a harvested/deposited resource.
signal r368_home_material_handoff_committed(owner:int,worker:int,kind:int,previous_node:int,next_node:int,native_tick:int)
''')
anchor='func _continue_home_food(a:Dictionary,target:Dictionary)->bool:\n'
assert new.count(anchor)==1
helper='''# R368: same visible material handoff after a real exhausted finite
# HOME stock. No neutral capture, managed farm/woodlot, hidden stock,
# hidden travel, fee, resource grant or saved policy field.
const R368_HOME_MATERIAL_PROBES:=3
func _r368_continue_home_material(a:Dictionary,target:Dictionary)->bool:
	var seat:int=a.seat
	# Reuse the exact current 2/4/R218-6 native HUMAN scope already used
	# by R348. This only checks the model and human seat; no military order.
	if not r348_military_stop_scope(seat):return false
	var p:Dictionary=players[seat]
	if a.id not in p.worker_ids or a.kind!="worker" or a.hp<=0. or a.mode!="gather" or a.phase!="seek" or a.cargo!=0 or a.has("repair_order"):return false
	if not home_survey[seat].has(a.pos) or not _visible(seat,a.pos):return false
	var old_node:int=a.job
	if old_node<0 or old_node>=stock.size() or target.id!=old_node or old_node not in p.stocks:return false
	if not home_survey[seat].has(target.pos) or not _visible(seat,target.pos):return false
	if target.owner!=seat or target.source>=0 or target.kind not in [1,2] or target.left>0 or target.has("farm_site") or target.has("woodlot_site"):return false
	var demand:Dictionary={}
	for id:int in p.worker_ids:
		if id==a.id:continue
		var other:Dictionary=people.get(id,{})
		if other.is_empty() or other.seat!=seat or other.kind!="worker" or other.hp<=0. or other.mode!="gather" or not _visible(seat,other.pos):continue
		demand[other.job]=int(demand.get(other.job,0))+1
	var candidates:Array=[]
	var seen:Dictionary={}
	for id:int in p.stocks:
		if id==old_node or id<0 or id>=stock.size() or seen.has(id):continue
		seen[id]=true
		var n:Dictionary=stock[id]
		# Read live amount/owner only after exact current home visibility.
		if not home_survey[seat].has(n.pos) or not _visible(seat,n.pos):continue
		if n.id!=id or n.owner!=seat or n.kind!=target.kind or n.source>=0 or n.left<=0 or n.has("farm_site") or n.has("woodlot_site"):continue
		var rank:int=map.distance(a.pos-n.pos)+5*int(demand.get(id,0))
		candidates.append({"id":id,"rank":rank})
	candidates.sort_custom(func(x,y):return x.rank<y.rank if x.rank!=y.rank else x.id<y.id)
	# Only the original native gather command can change an actual job.
	# Preflight its exact normal finite-home route. Refuse an automatic
	# assignment if the entire candidate route/goal is not currently visible
	# inside surveyed home. Native R50 may still apply its ordinary visible
	# traffic-contact planner after acceptance, with no new routing rules.
	for choice:Dictionary in candidates.slice(0,R368_HOME_MATERIAL_PROBES):
		var id:int=choice.id
		var n:Dictionary=stock[id]
		var found:Dictionary=_search(a.pos,map.area(n.pos,3),_home_gather_route_seat(a,id))
		if found.is_empty() or not home_survey[seat].has(found.goal) or not _visible(seat,found.goal):continue
		if not found.cells.all(func(c):return home_survey[seat].has(c) and _visible(seat,c)):continue
		if not gather(seat,a.id,id):continue
		# Native paid-work timing/physical loading and delivery continue,
		# with no synthetic inventory or bank mutation at this event.
		r368_home_material_handoff_committed.emit(seat,a.id,n.kind,old_node,id,ticks)
		return true
	return false

'''
new=new.replace(anchor,helper+anchor)
needle='''	# Only food uses this bounded first handoff. Wood and iron can gate
	# settlement or routes; keep existing job selection for those resources.
	if a.seat!=home_food_handoff_seat or target.kind!=0 or target.source>=0 or target.owner!=a.seat or target.left>0:return false
'''
assert new.count(needle)==1
new=new.replace(needle,'''	# Existing food continuation remains byte-for-byte; authenticated
	# current human wood/iron now has its own bounded finite-home branch.
	if target.kind in [1,2]:return _r368_continue_home_material(a,target)
	if a.seat!=home_food_handoff_seat or target.kind!=0 or target.source>=0 or target.owner!=a.seat or target.left>0:return false
''')
(D/P).write_text(new)
(D/'r368-native-home-material-handoff.patch').write_text(''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='a/'+P,tofile='b/'+P)))
print(sha(D/P),sha(D/'r368-native-home-material-handoff.patch'))
