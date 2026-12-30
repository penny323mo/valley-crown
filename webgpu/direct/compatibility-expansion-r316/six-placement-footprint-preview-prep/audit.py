from pathlib import Path
import math,json,hashlib
A=Path('vc-r314-integrated-private-source'); p=A/'project/candidate-layout-balanced-r218.json'; j=json.loads(p.read_text()); sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def add(a,b):return (a[0]+b[0],a[1]+b[1])
def dist(c):return max(abs(c[0]),abs(c[1]),abs(sum(c)))
def area(c,r):return {add(c,(x,y)) for x in range(-r,r+1) for y in range(-r,r+1) if dist((x,y))<=r}
def overlap(a,b):
 for pol in (a,b):
  for i,x in enumerate(pol):
   y=pol[(i+1)%len(pol)]; dx,dy=y[0]-x[0],y[1]-x[1]; h=math.hypot(dx,dy); axis=(-dy/h,dx/h)
   sa=[x[0]*axis[0]+x[1]*axis[1] for x in a]; sb=[x[0]*axis[0]+x[1]*axis[1] for x in b]
   if max(sa)<min(sb)-1e-5 or max(sb)<min(sa)-1e-5:return False
 return True
def rotate(p,t):return p[0]*math.cos(t)-p[1]*math.sin(t),p[0]*math.sin(t)+p[1]*math.cos(t)
# Same native SAT as frontier_team_role_occupancy: 0.85 axial, six rotated rectangles.
h=.85*.5;z=.85/math.sqrt(3);tile=[(0,-z),(h,-z*.5),(h,z*.5),(0,z),(-h,z*.5),(-h,-z*.5)]
rect=[(-1.10,-.90),(1.10,-.90),(1.10,.90),(-1.10,.90)]
m=set()
for c in area((0,0),4):
 w=((c[0]+.5*c[1])*.85,c[1]*math.sqrt(3)*.5*.85)
 if any(overlap([add(x,w) for x in tile],[rotate(x,i*math.tau/6) for x in rect]) for i in range(6)):m.add(c)
assert m==set(map(tuple,j['housing_mask']))
center=(47,-119); footprint={add(center,c) for c in m};roads=set()
for row in j['seats']:
 for route in row['routes']:
  for c in route:roads |=area(c,1)
seat=j['seats'][0]; keep=seat['keep'];entry=seat['entry']
keepmask={add(keep,c) for c in j['keep_local_cells']};drive={add(entry,(x,y)) for x in range(-6,2) for y in range(-1,2)}
stock=set()
for s in j['local_stocks']:stock|=area(add(keep,s['cell']),s['radius'])
hit=sorted(footprint&roads);assert len(hit)==5 and center not in roads and not footprint&keepmask and not footprint&drive and not footprint&stock
r={'schema':'vc-r316-r315-static-road-collision-audit/1','actual_r315_receipt_sha256':sha(Path('vc-r315-six-title-paid-native-dispatch-browser-proof/receipt.json')),'r218_sha256':sha(p),'native_role_occupancy_sha256':sha(A/'project/frontier_team_role_occupancy.gd'),'source_recomputed_sat_mask_matches_authored':True,'requested_cell':center,'source_exact_footprint':sorted(footprint),'source_road_overlap':hit,'source_center_is_road':False,'source_keep_overlap':[], 'source_home_drive_overlap':[], 'source_initial_home_stock_overlap':[], 'source_sufficient_rejection':'build_open checks entire footprint against artery_cells before dynamic path or occupancy; 5/13 static overlap','actual_runtime_rejection_observed':True,'dynamic_other_denials_not_inferred':True}
Path(__file__).with_name('static-audit.json').write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
print(r)
