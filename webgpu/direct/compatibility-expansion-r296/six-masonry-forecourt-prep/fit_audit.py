import json,struct,math
from pathlib import Path
P=Path('vc-r287-integrated-private-source/project'); O=Path('vc-r296-six-masonry-forecourt-prep')
f=P/'art/fort/fort_curtain_bastion.gltf'
d=json.loads(f.read_text());raw=(f.parent/d['buffers'][0]['uri']).read_bytes()
objects={n['name']:d['meshes'][n['mesh']] for n in d['nodes'] if 'mesh' in n}
def array(at):
 a=d['accessors'][at];v=d['bufferViews'][a['bufferView']]
 fmt={5123:'H',5125:'I',5126:'f'}[a['componentType']];num={'SCALAR':1,'VEC3':3}[a['type']]
 st=struct.calcsize('<'+fmt*num);off=v.get('byteOffset',0)+a.get('byteOffset',0);stride=v.get('byteStride',st)
 return [struct.unpack_from('<'+fmt*num,raw,off+i*stride) for i in range(a['count'])]
parts=[
("modular_fort_01_wall_thin_straight_04",(.72,1.14,2.52),(-1.86,.035,-.20),0.),
("modular_fort_01_wall_thin_straight_04",(.72,1.14,2.52),(1.86,.035,-.20),math.pi),
("modular_fort_01_wall_thin_straight_03",(.58,.96,3.55),(0.,.035,-1.52),math.pi*.5),
("modular_fort_01_wall_thick_end_01",(1.,1.27,.92),(-1.70,.035,.70),math.pi),
("modular_fort_01_wall_thick_end_01",(1.,1.27,.92),(1.70,.035,.70),0.)]
def yrot(x,z,yaw):return(math.cos(yaw)*x+math.sin(yaw)*z,-math.sin(yaw)*x+math.cos(yaw)*z)
def overlaps(a,b):
 for p in (a,b):
  for i in range(len(p)):
   u=p[i];v=p[(i+1)%len(p)];ax=(v[1]-u[1],u[0]-v[0]);l=math.hypot(*ax)
   if l<=1e-8:continue
   ax=(ax[0]/l,ax[1]/l)
   aa=[x*ax[0]+y*ax[1] for x,y in a];bb=[x*ax[0]+y*ax[1] for x,y in b]
   if max(aa)<min(bb)-1e-5 or max(bb)<min(aa)-1e-5:return False
 return True
def rect(pts):return (min(p[0] for p in pts),min(p[1] for p in pts),max(p[0] for p in pts),max(p[1] for p in pts))
def rect_hit(a,b):return not (a[2]<b[0]-1e-4 or b[2]<a[0]-1e-4 or a[3]<b[1]-1e-4 or b[3]<a[1]-1e-4)
z=.85/math.sqrt(3);h=.85*.5
tile=[(0,-z),(h,-z*.5),(h,z*.5),(0,z),(-h,z*.5),(-h,-z*.5)]
m=json.load(open(P/'candidate-layout-balanced-r218.json'));base_mask=set(map(tuple,m['keep_local_cells']))
cases=[]
for sign_z in [1,-1]:
 all_tris=[];roles={}
 for name,size,centre,yaw in parts:
  mesh=objects[name];ps=[];rows=[]
  for prim in mesh['primitives']:
   verts=[(x,y,z*sign_z) for x,y,z in array(prim['attributes']['POSITION'])];indices=[row[0] for row in array(prim['indices'])]
   ps.extend(verts);rows.append((verts,indices))
   role=d['materials'][prim['material']]['name'];roles[role]=roles.get(role,0)+len(indices)//3
  lo=[min(p[i] for p in ps) for i in range(3)];hi=[max(p[i] for p in ps) for i in range(3)];cx=(lo[0]+hi[0])*.5;cz=(lo[2]+hi[2])*.5
  for verts,idx in rows:
   transformed=[]
   for x,y,z in verts:
    q=yrot((x-cx)*size[0]/(hi[0]-lo[0]),(z-cz)*size[2]/(hi[2]-lo[2]),yaw)
    transformed.append((centre[0]+q[0],centre[2]+q[1]))
   all_tris.extend([[transformed[idx[i+j]] for j in range(3)] for i in range(0,len(idx),3)])
 assert len(all_tris)==2534
 for seat in [0,3]:
  mask=base_mask if seat<3 else {(-q,q+r) for q,r in base_mask}
  yaw=-math.pi/2 if seat<3 else math.pi/2
  outside=[]
  for q in range(-8,9):
   for r in range(-8,9):
    if (q,r) in mask:continue
    at=((q+r*.5)*.85,r*math.sqrt(3)*.5*.85)
    poly=[(at[0]+x,at[1]+y) for x,y in tile]
    outside.append((poly,rect(poly)))
  hits=0
  for tri in all_tris:
   tri=[yrot(x,z,yaw) for x,z in tri];bb=rect(tri)
   if any(rect_hit(bb,r) and overlaps(tri,poly) for poly,r in outside):hits+=1
  cases.append({"glTF_local_z_sign":sign_z,"seat_heading_class":seat,"actual_source_triangles":len(all_tris),"source_material_role_counts":roles,"outer_hex_intersecting_triangles":hits,"exact_static_footprint_fit":hits==0})
print(cases)
# Existing paving has 61 hex cells incl one opening; continuous radial
# alpha vanishes before any tile perimeter, independent of camera.
min_edge=1e9
for q,r in [(q,r) for q in range(-4,5) for r in range(-4,5) if max(abs(q),abs(r),abs(q+r))<=4]:
 for dq,dr in [(1,0),(0,1),(-1,1),(-1,0),(0,-1),(1,-1)]:
  if max(abs(q+dq),abs(r+dr),abs(q+dq+r+dr))<=4:continue
  center=((q+r*.5 + (dq+dr*.5)*.5)*.85,(r+dr*.5)*math.sqrt(3)*.5*.85)
  min_edge=min(min_edge,math.hypot(*center))
rec={"actual_source_projected_triangle_static_cases":cases,"candidate_paving_min_outer_edge_world_radius":min_edge,"candidate_alpha_zero_by_max_world_circle_radius":(2.67+.07)/.96,"exact_native_imported_runtime_pose_unverified":True}
assert rec['candidate_alpha_zero_by_max_world_circle_radius']<min_edge
(O/'static-fit-proof.json').write_text(json.dumps(rec,indent=2));print(rec)
