"""Source-only geometry audit of pinned R88 parallel 6P manifest.
No engine invocation or assertion of runtime path, performance, or playability.
"""
from pathlib import Path
from collections import deque
import json,hashlib,sys,math
b=Path(sys.argv[1]);out=Path(sys.argv[2]);source=(b/'candidate-layout.json').read_bytes();old=json.loads(source)
sha=lambda x:hashlib.sha256(x).hexdigest()
assert sha(source)=='f409c27601949bf32303b4f949947f8433d7c911fa90f45a8225add3743b3557'
dist=lambda p:max(abs(p[0]),abs(p[1]),abs(p[0]+p[1]))
add=lambda p,q:(p[0]+q[0],p[1]+q[1])
sub=lambda p,q:(p[0]-q[0],p[1]-q[1])
dirs=((1,0),(0,1),(-1,1),(-1,0),(0,-1),(1,-1))
def area(c,r):return {add(c,(x,y)) for x in range(-r,r+1) for y in range(-r,r+1) if dist((x,y))<=r}
def reflect(p):return (-p[0],p[0]+p[1])
def trans(p,s):return p if s<3 else reflect(p)
def masks(data):
 blocked=set(map(tuple,data['terrain_ridge_cells']));homes=[];routes=[];all_masks=set(blocked)
 for s in data['seats']:
  i=s['seat'];k=tuple(s['keep'])
  home={add(k,trans(tuple(p),i)) for p in data['home_local_polygon_cells']};homes.append(home)
  keep={add(k,trans(tuple(p),i)) for p in data['keep_local_cells']};assert not keep&all_masks;all_masks|=keep;blocked|=keep
  for stock in data['local_stocks']:
   mask=area(add(k,trans(tuple(stock['cell']),i)),stock['radius']);assert not mask&all_masks and mask<=home;all_masks|=mask;blocked|=mask
  route={q for path in s['routes'] for p in path for q in area(tuple(p),1)};routes.append(route)
 for row in data['neutral_stocks']:
  mask=area(tuple(row['cell']),row['radius']);assert not mask&all_masks and not any(mask&home for home in homes);all_masks|=mask;blocked|=mask
 for route in routes:assert not route&blocked
 return blocked,homes,routes
def walk(c,blocked):return dist(c)<168 and c not in blocked
def bfs(start,blocked,domain=None):
 assert walk(start,blocked)
 q=deque([start]);d={start:0}
 while q:
  p=q.popleft()
  for off in dirs:
   c=add(p,off)
   if c in d or not walk(c,blocked) or (domain is not None and c not in domain):continue
   d[c]=d[p]+1;q.append(c)
 return d
def totals(data):
 t=[[0,0,0] for _ in data['flags']]
 for r in data['neutral_stocks']:t[r['flag']][r['kind']]+=r['amount']
 return t
new=json.loads(source);new['schema']='v102_parallel_fronts_equal_neutral_geometry_v1';new['model_identity']='v102_parallel_fronts_equal_neutral_model_v1';new['base_manifest_sha256']=sha(source);new['scope']='R102 distinct fresh source-only balanced neutral objectives, existing six-player parallel home and roads retained'
for r in new['neutral_stocks']:
 if r['flag']==0:r['amount']=[115,130,10][r['kind']]
# Append, never reorder any of the old 48 node rows. One actual new stock,
# exactly on team reflection axis, outside all home/road/stock/keep/ridge.
new['neutral_stocks'].append({'amount':65,'cell':[0,-21],'flag':0,'kind':2,'radius':1})
old_blocked,homes,roads=masks(old);new_blocked,new_homes,new_roads=masks(new)
extra=area((0,-21),1);assert new_blocked-old_blocked==extra and old_blocked-new_blocked==set()
assert new_homes==homes and new_roads==roads
assert all(reflect(c) in new_blocked for c in new_blocked)
assert not extra&set(map(tuple,old['flags']))
flag_old=totals(old);flag_new=totals(new);assert flag_new==[[230,260,85]]*7
flags={tuple(p):i for i,p in enumerate(old['flags'])};rows=[]
for s,home,road in zip(old['seats'],homes,roads):
 entry=tuple(s['entry']);a=bfs(entry,old_blocked);z=bfs(entry,new_blocked)
 old_flag=[a[tuple(f)] for f in old['flags']];new_flag=[z[tuple(f)] for f in old['flags']]
 assert old_flag==new_flag,(s['seat'],old_flag,new_flag)
 for r in old['neutral_stocks']:
  c=tuple(r['cell']);contact=area(c,r['radius']+1)-area(c,r['radius'])
  assert min(a[p] for p in contact if p in a)==min(z[p] for p in contact if p in z)
 home_reached=bfs(entry,new_blocked,home);occupied={p for pad in s['pads'] for p in area(tuple(pad),4)}
 assert len(occupied)==366 and not occupied&new_blocked and not occupied&road
 after=bfs(entry,new_blocked,home-occupied);assert len(after)==2699
 for r in old['local_stocks']:
  c=add(tuple(s['keep']),trans(tuple(r['cell']),s['seat']))
  assert area(c,3)&after.keys()
 order=[flags[tuple(path[-1])] for path in s['routes']]
 aggregate=lambda ts:[sum(ts[i][k] for i in order) for k in range(3)]
 rows.append({'seat':s['seat'],'team':s['team'],'entry':s['entry'],'direct_route_steps':[len(path)-1 for path in s['routes']],'flag_ids':order,'old_route_target_total':aggregate(flag_old),'new_route_target_total':aggregate(flag_new),'old_shortest_flag_steps':old_flag,'new_shortest_flag_steps':new_flag,'new_extra_iron_nearest_contact_steps':min(z[p] for p in area((0,-21),2)-extra if p in z),'home_cells':len(home),'walkable_home_cells_reached':len(home_reached),'post_six_yard_home_cells_reached':len(after),'six_yard_cells':len(occupied)})
assert all(row['new_route_target_total']==[690,780,255] for row in rows)
assert all(rows[i]['new_extra_iron_nearest_contact_steps']==rows[i+3]['new_extra_iron_nearest_contact_steps'] for i in range(3))
home_stock_totals=[sum(r['amount'] for r in old['local_stocks'] if r['kind']==i) for i in range(3)]
manifest=(json.dumps(new,sort_keys=True,separators=(',',':'))+'\n').encode();(out/'candidate-layout-balanced-r102.json').write_bytes(manifest)
receipt={'schema':'vc-r102-static-manifest-layout-audit/1','source_only':True,'actual_runtime':False,'old_manifest_sha256':sha(source),'new_manifest_sha256':sha(manifest),'old_neutral_nodes':len(old['neutral_stocks']),'new_neutral_nodes':len(new['neutral_stocks']),'old_flag_resource_totals':flag_old,'new_flag_resource_totals':flag_new,'home_stock_totals_each_seat':home_stock_totals,'new_center_stock':new['neutral_stocks'][-1],'extra_mask_cells':sorted(extra),'candidate_static_path_note':'Python source-derived hex BFS from immutable manifest; not an actual Godot run or gameplay result. Existing all 18 authored route paths, all 42 shortest flag paths and all 288 old neutral stock nearest contacts unchanged in this static audit.','seats':rows}
(out/'static-layout-audit.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt,indent=2))
