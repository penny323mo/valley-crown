import json,itertools
from pathlib import Path
from collections import deque
D=Path(__file__).resolve().parent
P=D.parent/'vc-r214-integrated-private-source/project/candidate-layout-balanced-r102.json'
x=json.loads(P.read_text())
dist=lambda p:max(abs(p[0]),abs(p[1]),abs(p[0]+p[1])); add=lambda p,q:(p[0]+q[0],p[1]+q[1])
dirs=((1,0),(0,1),(-1,1),(-1,0),(0,-1),(1,-1))
def area(p,r):return {add(p,(i,j)) for i in range(-r,r+1) for j in range(-r,r+1) if dist((i,j))<=r}
ref=lambda p:(-p[0],p[0]+p[1])
b=set(map(tuple,x['terrain_ridge_cells']));home=set();road=set()
for s in x['seats']:
 k=tuple(s['keep']);t=lambda p:p if s['seat']<3 else ref(p)
 home|={add(k,t(tuple(v))) for v in x['home_local_polygon_cells']}
 b|={add(k,t(tuple(v))) for v in x['keep_local_cells']}
 for r in x['local_stocks']:b|=area(add(k,t(tuple(r['cell']))),r['radius'])
 road|={c for route in s['routes'] for q in route for c in area(tuple(q),1)}
extra={r['flag']:tuple(r['cell']) for r in x['neutral_stocks'] if r['amount']==65 and r['kind']==2}
for r in x['neutral_stocks']:
 if r['flag'] not in extra or tuple(r['cell'])!=extra[r['flag']]:b|=area(tuple(r['cell']),r['radius'])
flags=set(map(tuple,x['flags']));flag_ids={tuple(f):i for i,f in enumerate(x['flags'])}
routes=[[flag_ids[tuple(r[-1])] for r in s['routes']] for s in x['seats']]
def bfs(start,bk):
 q=deque([start]);d={start:0}
 while q:
  p=q.popleft();n=d[p]+1
  for off in dirs:
   c=add(p,off)
   if c not in d and dist(c)<168 and c not in bk:d[c]=n;q.append(c)
 return d
def near(d,c):
 return min(d.get(p,10000) for p in area(c,2)-area(c,1))
obs=[bfs(tuple(s['entry']),b|{c for p in extra.values() for c in area(p,1)}) for s in x['seats']]
print('actual derived old',[[near(d,extra[j]) for j in routes[i]] for i,d in enumerate(obs)])
base=[bfs(tuple(s['entry']),b) for s in x['seats'][:3]]
choices={}
for i,f in enumerate(x['flags']):
 y=f[1];rows=[]
 for q in range(-22,23):
  c=(0,y+q);a=area(c,1)
  if abs(q)>=5 and all(dist(p)<=167 for p in a) and not a&(b|home|road|flags):
   vals=[near(z,c) for z in base]
   rows.append((c,vals))
 choices[i]=rows
 print('flag',i,'count',len(rows),'rank',[(c[1]-y,vals) for c,vals in rows])
# Compress candidate signatures by three nearest observer distances.
opt={}
for i,rows in choices.items():
 groups={}
 for c,v in rows:
  signature=tuple(v[j] for j in range(3) if i in routes[j])
  if signature not in groups or abs(c[1]-extra[i][1])<abs(groups[signature][0][1]-extra[i][1]):groups[signature]=(c,v)
 opt[i]=list(groups.values())
print('sizes',[len(opt[i]) for i in range(7)])
# Need avoid combinatorial explosion. First find equality per assigned
# lane role individually; choose primary flags and secondary/tertiary coupled.
for i,lane in enumerate(['primary','second','third']):
 print(lane,[[min(v[j] for c,v in choices[routes[j][i]]),max(v[j] for c,v in choices[routes[j][i]])] for j in range(3)])
# best pair/group per shared flags: roles primary independent; choose values equal
# if possible, then two outer paired groups with shared flag3/4.
def cost(rows):
 vals=[[rows[j][1][i] for j in routes[i]] for i in range(3)]
 ranges=[max(v[k] for v in vals)-min(v[k] for v in vals) for k in range(3)]
 totals=[sum(v) for v in vals]
 moved=sum(abs(rows[i][0][1]-extra[i][1]) for i in rows)
 return (max(ranges),sum(ranges),max(totals)-min(totals),sum(totals),moved),vals
# Primary flags distinct [2,0,5] and only in corresponding role.
prim=[2,0,5];other=[1,3,4,6]
bestp=None
for cs in itertools.product(*(opt[i] for i in prim)):
 rows=dict(zip(prim,cs));v=[rows[prim[i]][1][i] for i in range(3)]
 score=(max(v)-min(v),sum(v),sum(abs(rows[i][0][1]-extra[i][1]) for i in rows))
 if bestp is None or score<bestp[0]:bestp=(score,rows)
best=None
for cs in itertools.product(*(opt[i] for i in other)):
 rows=bestp[1]|dict(zip(other,cs));coords=[row[0] for row in rows.values()]
 if any(dist((a[0]-b[0],a[1]-b[1]))<3 for a,b in itertools.combinations(coords,2)):continue
 score,vals=cost(rows)
 if best is None or score<best[0]:best=(score,vals,rows)
print('best',best)
if best:
 centers={i:row[0] for i,row in best[2].items()};newb=b|{p for c in centers.values() for p in area(c,1)}
 exact=[bfs(tuple(s['entry']),newb) for s in x['seats']]
 print('real static BFS new',[[near(d,centers[j]) for j in routes[i]] for i,d in enumerate(exact)])
 print('flags old/new',[([obs[i][tuple(f)] for f in x['flags']],[exact[i][tuple(f)] for f in x['flags']]) for i in range(3)])
 (D/'explore-result.json').write_text(json.dumps({'old':extra,'new':centers,'old_lanes':[[near(d,extra[j]) for j in routes[i]] for i,d in enumerate(obs)],'new_lanes':[[near(d,centers[j]) for j in routes[i]] for i,d in enumerate(exact)]},indent=2))
