from pathlib import Path
import hashlib,json,math,random
C=.85; S=math.sqrt(3)*.5
def where(c):x,y=c;return ((x+.5*y)*C,y*S*C)
def cell_at(p):
 x,y=p; yy=y/C/S; xx=x/C-.5*yy; c=(round(xx),round(yy))
 around=[(c[0]+a,c[1]+b) for a,b in [(0,0),(-1,0),(1,0),(0,-1),(0,1),(1,-1),(-1,1)]]
 return min(around,key=lambda q:(where(q)[0]-x)**2+(where(q)[1]-y)**2)
tile=[(0,-C/math.sqrt(3)),(.5*C,-C/math.sqrt(3)*.5),(.5*C,C/math.sqrt(3)*.5),(0,C/math.sqrt(3)),(-.5*C,C/math.sqrt(3)*.5),(-.5*C,-C/math.sqrt(3)*.5)]
def overlap(a,b):
 for poly in [a,b]:
  for i,p in enumerate(poly):
   q=poly[(i+1)%len(poly)]
   axis=(-(q[1]-p[1]),q[0]-p[0])
   project=lambda w:w[0]*axis[0]+w[1]*axis[1]
   ap=[project(w) for w in a]; bp=[project(w) for w in b]
   if max(ap)<min(bp)-1e-5 or max(bp)<min(ap)-1e-5:return False
 return True
rng=random.Random(368)
max_cells=0;max_scan=0
for i in range(32):
 x0,y0=-rng.uniform(.5,2),-rng.uniform(.5,2); x1,y1=rng.uniform(.5,2),rng.uniform(.5,2); h=rng.uniform(2.2,3.76)
 elevation=math.radians(47); bearing=math.radians(40)
 mx,mz=-(h+.35)/math.tan(elevation)*math.sin(bearing),-(h+.35)/math.tan(elevation)*math.cos(bearing)
 lo=(x0+min(0,mx)-1.70,y0+min(0,mz)-1.70);hi=(x1+max(0,mx)+1.70,y1+max(0,mz)+1.70)
 corners=[lo,(hi[0],lo[1]),hi,(lo[0],hi[1])]
 center=(rng.randint(-116,116),rng.randint(-116,116)); origin=where(center)
 ids=[cell_at((origin[0]+q[0],origin[1]+q[1])) for q in corners]
 lower=(min(q[0] for q in ids)-2,min(q[1] for q in ids)-2); upper=(max(q[0] for q in ids)+2,max(q[1] for q in ids)+2)
 def touched(x,y):
  p=where((x,y))
  cp=[(w[0]+p[0]-origin[0],w[1]+p[1]-origin[1]) for w in tile]
  return overlap(corners,cp)
 candidate={(x,y) for x in range(lower[0],upper[0]+1) for y in range(lower[1],upper[1]+1) if touched(x,y)}
 exhaustive={(x,y) for x in range(center[0]-20,center[0]+21) for y in range(center[1]-20,center[1]+21) if touched(x,y)}
 assert candidate==exhaustive
 assert len(candidate)<=256
 max_cells=max(max_cells,len(candidate)); max_scan=max(max_scan,(upper[0]-lower[0]+1)*(upper[1]-lower[1]+1))
p=Path('vc-r368-woodland-composition-prep/source-receipt.json')
r=json.loads(p.read_text())
r['static_projection_arithmetic']={'sample_count':32,'bounded_candidate_vs_exhaustive_hex_overlap':'exact equal in deterministic synthetic AABB cases, not actual runtime grove projection','max_touched_cells_observed':max_cells,'max_candidate_scan_cells_observed':max_scan,'no_runtime_claim':True}
p.write_text(json.dumps(r,indent=2)+'\n')
print(r['static_projection_arithmetic'])
