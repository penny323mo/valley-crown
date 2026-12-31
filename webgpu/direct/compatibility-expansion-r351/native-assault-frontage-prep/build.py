from pathlib import Path
import hashlib,json,difflib,subprocess
root=Path.cwd(); out=root/'vc-r351-native-assault-frontage-prep'; base=root/'vc-r348-native-military-stop-context-prep'
r349=root/'vc-r349-integrated-apron-beech-military-stop-prep/source-receipt.json'
receipt=json.loads(r349.read_text()); files=['frontier_team_match.gd','frontier_team_view.gd']
sha=lambda b: hashlib.sha256(b).hexdigest()
def insert(text,needle,new):
    assert text.count(needle)==1,needle
    return text.replace(needle,new+needle)
model="""# R351: bring the existing four-seat assault-frontage behavior to the
# exact human two/six native routes. Never alter damage, range, target
# selection or normal acceptance. The extra courtesy routing is local,
# bounded, current-visible and only used after an ordinary accepted order.
func _r351_assault_alt(a:Dictionary,target:Dictionary,kind:String,spec:Dictionary,shown:Callable,known:Dictionary,budget:Dictionary)->Dictionary:
	var steps:int=a.path.size()-a.cursor
	if steps<0 or steps>50 or int(budget.left)<=0:return {}
	var reserved:Dictionary={}
	# Own roster only. Never reserve hostile or hidden actor goals.
	for id:int in players[a.seat].worker_ids+players[a.seat].troop_ids:
		if id==a.id:continue
		var other:Dictionary=_actor(a.seat,id)
		if other.is_empty():continue
		if known.has(other.pos):reserved[other.pos]=true
		if other.mode!="idle" and known.has(other.goal):reserved[other.goal]=true
	if not reserved.has(a.goal):return {}
	var goals:Dictionary={}
	for p:Vector2i in _attack_land(kind,target,spec):
		if not known.has(p) or reserved.has(p) or not bool(shown.call(p)) or not _free(p):continue
		if _attack_in_range(kind,target,spec,p):goals[p]=true
	if goals.is_empty() or not known.has(a.pos):return {}
	# Native geometry chooses square or axial hex adjacency; bound each
	# detour to six extra cells and total work across this one group tap.
	var bound:int=mini(56,steps+6)
	var dirs:Array=Layout.HEX_DIRS if map.hex else Layout.SQUARE_DIRS
	var q:Array[Vector2i]=[a.pos]
	var previous:Dictionary={a.pos:a.pos};var depth:Dictionary={a.pos:0}
	var head:=0
	while head<q.size() and int(budget.left)>0:
		var at:Vector2i=q[head];head+=1;budget.left=int(budget.left)-1
		var length:int=int(depth[at])+1
		if length>bound:continue
		for d:Vector2i in dirs:
			var cell:Vector2i=at+d
			if previous.has(cell) or reserved.has(cell) or not known.has(cell) or not bool(shown.call(cell)) or not _free(cell):continue
			previous[cell]=at;depth[cell]=length
			if goals.has(cell):
				var route:Array[Vector2i]=[]
				var p:Vector2i=cell
				while p!=a.pos:
					route.append(p);p=previous[p]
				route.reverse()
				return {"goal":cell,"cells":route}
			q.append(cell)
	return {}

func r351_structure_group_attack(seat:int,ids:Array,kind:String,target_id:int,shown:Callable)->Dictionary:
	# The four-seat R232 path remains exactly as before. Single military,
	# workers/mixed cohorts, unit pursuit and old modes use old dispatch.
	if players.size() not in [2,6] or ids.size()<2 or kind not in ["keep","facility","outpost"] or not shown.is_valid():return {}
	var offer:=r348_military_stop_offer(seat,ids)
	if offer.is_empty():return {}
	for id:int in offer.ids:
		if not bool(shown.call(people[id].pos)):return {}
	var target:=_target(kind,target_id)
	if target.is_empty() or not _visible(seat,target.pos) or not bool(shown.call(target.pos)):return {}
	if allied(seat,target.owner) or target.data.hp<=0.0:return {}
	var ordered:Array=offer.ids.duplicate()
	# Short-range troops pick the contested close frontage before archers.
	# Normal attack() retains each actual role, cost, reach and cooldown.
	ordered.sort_custom(func(x:int,y:int):
		var xr:int=int(unit_spec(people[x].kind).range);var yr:int=int(unit_spec(people[y].kind).range)
		return xr<yr or (xr==yr and x<y))
	var result:Dictionary={"accepted":[],"spread":[]}
	var known:Dictionary={}
	var known_ready:=false
	var budget:Dictionary={"left":18000}
	for id:int in ordered:
		if not attack(seat,id,kind,target_id):continue
		result.accepted.append(id)
		var a:=_actor(seat,id)
		if a.is_empty() or a.mode!="attack" or a.attack!={"kind":kind,"id":target_id}:continue
		var spec:=unit_spec(a.kind)
		# Already in actual range: keep current physical position and firing.
		if _attack_in_range(kind,target,spec,a.pos):continue
		if not known_ready:
			known=_repair_visible_cells(seat);known_ready=true
		var route:=_r351_assault_alt(a,target,kind,spec,shown,known,budget)
		# No extra route? Keep ordinary accepted attack and its original path.
		if route.is_empty():continue
		var pace:float=a.pace
		if _keep_path(a,route,false):
			a.pace=pace;result.spread.append(id)
	return result

"""
view="""	# R351 scopes only exact active current two/six product military.
	# Four-player R232 override, unit pursuit and ordinary context hit
	# classification remain unchanged.
	if kind in ["keep","facility","outpost"] and sim.players.size() in [2,6] and selected_group.size()>=2:
		var context:=r348_military_command_context()
		if not context.is_empty():
			var admitted:Dictionary=sim.r351_structure_group_attack(seat,context.ids,kind,target,visible_now)
			if not admitted.is_empty():
				if admitted.accepted.is_empty():return false
				var foe:Dictionary=sim._target(kind,target)
				if not foe.is_empty():show_order_feedback("attack",foe.pos)
				return true
"""
patch=''; pins={}
for fn in files:
    before=(base/fn).read_bytes()
    assert sha(before)==receipt['changed_source'][fn]['after']
    text=before.decode()
    if fn=='frontier_team_match.gd':
        after=insert(text,'func _lose_outpost(j:int):',model)
    else:
        needle='func group_attack(kind:String,target:int)->bool:\n'
        assert text.count(needle)==1
        after=text.replace(needle,needle+view)
    b=after.encode()
    (out/fn).write_bytes(b)
    diff=''.join(difflib.unified_diff(text.splitlines(keepends=True),after.splitlines(keepends=True),fromfile='a/'+fn,tofile='b/'+fn))
    assert diff
    patch+=diff
    pins[fn]={'before':sha(before),'after':sha(b),'bytes':len(b)}
(out/'r351-assault-frontage.patch').write_text(patch)
# Dry-run exact R349 overlay forward and inverse without source writes.
p=out/'r351-assault-frontage.patch'
for reverse in [False,True]:
    cp=subprocess.run(['patch','--dry-run','--batch','--fuzz=0','-p1','-i',str(p)]+(['-R'] if reverse else []),cwd=out if reverse else base,capture_output=True,text=True)
    assert cp.returncode==0,cp.stdout+cp.stderr
data={'schema':'vc-r351-native-assault-frontage-source/1','state':'SOURCE_ONLY','actual_base_import': receipt['base_actual_import_receipt_sha256'],'exact_r349_source_receipt_sha256':sha(r349.read_bytes()),'files':pins,'patch_sha256':sha(p.read_bytes()),'new_uid':False,'static_zero_fuzz_forward_reverse':'PASS','actual_parse':False,'actual_runtime':False,'actual_capture':False,
'change':['Current two/six native groups attacking visible hostile structures: ordinary attack admission and existing physical role ranges first, shortest-range troops first, stable ID tie.','Only when accepted approach goal is reserved by an owned current position/goal, seek a distinct current-visible free contact with native square/axial hex topology; per-actor detour at most accepted route + 6 cells, total 18000 BFS expansions per tap.','If no legal alternative, leave accepted normal path untouched. Actor already in physical attack range remains in position; no new damage, HP, cooldown, charge, resource, fog, save fields, artificial attack mode or target.','4P existing R232 unchanged; units use existing R341 moving-enemy pursuit; mixed/single/old route selection retains original dispatch.'],
'limitation':'Source-only, no claim all alternate contacts always exist, no actual engine parse or proof. This is bounded improvement of contested approach, not a new damage rule or full path collision fix.',
'future_witness':'One actual 2P or 6P battle, select >=2 owned military, tap current visible enemy keep/building. Compare native order goals/paths (distinct where free current legal alternate exists), actual HP/cooldowns and paid economy, old route unchanged if no alternate. Inspect raw current screenshot of actual approach. No iPhone or release claim.'}
(out/'source-receipt.json').write_text(json.dumps(data,indent=2)+'\n')
print(json.dumps(data,indent=2)); print('receipt SHA256',sha((out/'source-receipt.json').read_bytes()))
