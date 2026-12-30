"""Static native-authority manifest-derived axial analysis only, no engine."""
from pathlib import Path
from collections import deque
import json,hashlib,itertools
D=Path(__file__).resolve().parent; P=D.parent/'vc-r214-integrated-private-source/project/candidate-layout-balanced-r102.json'
original=P.read_bytes();old=json.loads(original)
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(original)=='c7fa574901421f4dfe15f4d37d30956362c8204cd01a8dc6625680ec69c441c2'
new=json.loads(original)
new['schema']='v218_parallel_fronts_equal_service_geometry_v1'
new['model_identity']='v218_parallel_fronts_equal_service_model_v1'
new['base_manifest_sha256']=sha(original)
new['scope']='R218 distinct native-only six-player objective iron service equality; every starting keep/entry/worker, road, home stock, other stock, terrain and fee unchanged'
changed=[]
targets={1:[0,-116],6:[0,154]}
for row in new['neutral_stocks']:
 if row['flag'] in targets and row['amount']==65 and row['kind']==2:
  before=row['cell'];row['cell']=targets[row['flag']];changed.append({'flag':row['flag'],'before':before,'after':row['cell'],'kind':2,'amount':65,'radius':row['radius']})
assert len(changed)==2
dist=lambda p:max(abs(p[0]),abs(p[1]),abs(p[0]+p[1]))
add=lambda p,q:(p[0]+q[0],p[1]+q[1])
dirs=((1,0),(0,1),(-1,1),(-1,0),(0,-1),(1,-1))
def area(c,r):return {add(c,(x,y)) for x in range(-r,r+1) for y in range(-r,r+1) if dist((x,y))<=r}
def reflect(p):return(-p[0],p[0]+p[1])
def t(p,s):return p if s<3 else reflect(p)
def board(data):
 blocked=set(map(tuple,data['terrain_ridge_cells']));homes=[];roads=[]
 for s in data['seats']:
  i=s['seat'];k=tuple(s['keep']);home={add(k,t(tuple(p),i)) for p in data['home_local_polygon_cells']}
  assert not any(home & h for h in homes);homes.append(home)
  keep={add(k,t(tuple(p),i)) for p in data['keep_local_cells']};assert not blocked&keep;blocked|=keep
  for stock in data['local_stocks']:
   mask=area(add(k,t(tuple(stock['cell']),i)),stock['radius']);assert not blocked&mask and mask<=home;blocked|=mask
  roads.append({q for path in s['routes'] for p in path for q in area(tuple(p),1)})
 for row in data['neutral_stocks']:
  mask=area(tuple(row['cell']),row['radius']);assert not blocked&mask and not any(mask&h for h in homes) and all(dist(p)<168 for p in mask);blocked|=mask
 assert not any(r&blocked for r in roads)
 return blocked,homes,roads
def bfs(entry,blocked,domain=None):
 q=deque([entry]);d={entry:0}
 assert entry not in blocked
 while q:
  p=q.popleft();n=d[p]+1
  for z in dirs:
   c=add(p,z)
   if c not in d and dist(c)<168 and c not in blocked and (domain is None or c in domain):d[c]=n;q.append(c)
 return d
def contact(d,r):
 c=tuple(r['cell']);return min(d[p] for p in area(c,r['radius']+1)-area(c,r['radius']) if p in d)
ob,oh,op=board(old);nb,nh,np=board(new)
assert oh==nh and op==np and all(reflect(p) in nb for p in nb)
assert len(ob-nb)==len(nb-ob)==14
def total(data):
 sums=[[0,0,0] for _ in data['flags']]
 for r in data['neutral_stocks']:sums[r['flag']][r['kind']]+=r['amount']
 return sums
assert total(old)==total(new)==[[230,260,85]]*7
assert all(old[k]==new[k] for k in old if k not in {'schema','model_identity','base_manifest_sha256','scope','neutral_stocks'})
flag_ids={tuple(f):i for i,f in enumerate(old['flags'])}
old_bonus={r['flag']:r for r in old['neutral_stocks'] if r['kind']==2 and r['amount']==65}
new_bonus={r['flag']:r for r in new['neutral_stocks'] if r['kind']==2 and r['amount']==65}
rows=[];other_delta=[]
for s,home,road in zip(old['seats'],oh,op):
 i=s['seat'];e=tuple(s['entry']);a=bfs(e,ob);z=bfs(e,nb)
 assert set(a)-set(z)==nb-ob and set(z)-set(a)==ob-nb
 flags_old=[a[tuple(f)] for f in old['flags']];flags_new=[z[tuple(f)] for f in new['flags']]
 assert flags_old==flags_new
 lanes=[flag_ids[tuple(p[-1])] for p in s['routes']]
 old_steps=[contact(a,old_bonus[j]) for j in lanes];new_steps=[contact(z,new_bonus[j]) for j in lanes]
 assert new_steps==[43,44,87]
 for ix,(o,n) in enumerate(zip(old['neutral_stocks'],new['neutral_stocks'])):
  if o!=n:continue
  p=contact(a,o);q=contact(z,n)
  if p!=q:other_delta.append({'seat':i,'stock_index':ix,'flag':o['flag'],'before':p,'after':q})
 old_home=bfs(e,ob,home);new_home=bfs(e,nb,home);assert old_home==new_home
 padmask={p for c in s['pads'] for p in area(tuple(c),4)}
 before_yard=bfs(e,ob,home-padmask);after_yard=bfs(e,nb,home-padmask);assert before_yard==after_yard and len(after_yard)==2699
 for stock in old['local_stocks']:
  center=add(tuple(s['keep']),t(tuple(stock['cell']),i));assert area(center,3)&after_yard.keys()
 rows.append({'seat':i,'team':s['team'],'actual_manifest_entry':s['entry'],'old_iron_contact_steps_by_own_lanes':old_steps,'new_iron_contact_steps_by_own_lanes':new_steps,'old_flag_shortest_steps':flags_old,'new_flag_shortest_steps':flags_new,'own_lane_ids':lanes,'authored_route_steps':[len(p)-1 for p in s['routes']],'home_reached':len(new_home),'home_after_all_yards':len(after_yard),'reachable_dry_count':len(z),'ally_keep_direct_axial_steps':[dist((s['keep'][0]-k['keep'][0],s['keep'][1]-k['keep'][1])) for k in old['seats'] if k['team']==s['team'] and k['seat']!=i],'opposing_counterpart_entry_direct_axial_steps':dist((e[0]-old['seats'][(i+3)%6]['entry'][0],e[1]-old['seats'][(i+3)%6]['entry'][1]))})
assert not other_delta,other_delta
assert all(rows[i]['new_iron_contact_steps_by_own_lanes']==rows[i+3]['new_iron_contact_steps_by_own_lanes'] for i in range(3))
manifest=(json.dumps(new,sort_keys=True,separators=(',',':'))+'\n').encode()
(D/'candidate-layout-balanced-r218.json').write_bytes(manifest)
receipt={'schema':'vc-r218-static-axial-geometry-fairness/1','source_only':True,'actual_godot_runtime':False,'old_manifest_sha256':sha(original),'new_manifest_sha256':sha(manifest),'old_new_stock_count':49,'each_neutral_totals':[230,260,85],'each_home_totals':[660,840,240],'changed_stocks':changed,'old_masks_released':sorted(ob-nb),'new_masks_blocked':sorted(nb-ob),'all_282_unchanged_stock_service_distances_equal':not other_delta,'all_42_flag_shortest_steps_unchanged':True,'all_18_authored_roads_unchanged':True,'all_homes_and_spawn_positions_unchanged':True,'all_prior_dry_ground_except_new_masks_connected':True,'rows':rows}
(D/'static-audit.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
print('static source-only',sha(manifest),sha((D/'static-audit.json').read_bytes()))
