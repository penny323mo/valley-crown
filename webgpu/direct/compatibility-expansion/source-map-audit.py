#!/usr/bin/env python3
"""Static audit of actual source constants, not a native playtest."""
from pathlib import Path
import re, sys, math, json
root=Path(sys.argv[1])/'rebuild'
geom=(root/'frontier_v15_civic_crossroads_geometry.gd').read_text()
base=(root/'frontier_map_layout.gd').read_text()
spec=re.search(r'const OPENLANDS_SPEC:=\{([^\n]+)\}',geom).group(1)
def rotate(x,z,n,hex):
 for _ in range(n):x,z=(-z,x+z) if hex else (-z,x)
 return x,z
def world(p,hex):
 x,z=p
 return ((x+.5*z)*.85,z*.85*math.sqrt(3)/2) if hex else (x*.85,z*.85)
rows=[]
for n,h,r,ring,inner,yard in re.findall(r'(\d):\[(true|false),(\d+),(\d+),(\d+),(\d+)\]',spec):
 n,r,ring,inner,yard=map(int,(n,r,ring,inner,yard));h=h=='true'
 turns=[2*i if n==2 else i for i in range(n)]
 keeps=[world(rotate(ring,0,t,h),h) for t in turns]
 separation=[min(math.dist(p,q) for j,q in enumerate(keeps) if j!=i) for i,p in enumerate(keeps)]
 assert max(separation)-min(separation)<1e-8
 # First six PILES have 2 food, 2 wood, 2 iron; belt adds 4 wood.
 assert '[330,140,120][row.kind]' in geom and '"kind":1,"amount":140' in geom
 rows.append({'players':n,'lattice':'hex' if h else 'square','board_array_width_cells':2*r+1,'physical_map_nominal_diameter_m':round(2*r*.85,2),'keep_ring_radius_m':round(ring*.85,2),'equal_nearest_spawn_center_distance_m':round(separation[0],3),'home_stock_per_seat':{'food':660,'wood':840,'iron':240},'home_stock_nodes_per_seat':10,'outer_pocket_count_expected_per_seat':5,'source_only':True})
assert len(rows)==3
print(json.dumps(rows,indent=2))
