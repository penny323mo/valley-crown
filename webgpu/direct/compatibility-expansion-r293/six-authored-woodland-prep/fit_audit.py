import json,struct,math
from pathlib import Path
root=Path('vc-r287-integrated-private-source/project');out=Path('vc-r293-six-authored-woodland-prep')
p=root/'art/native-r96-forest/tevy-european-beech-lod2-standard.glb'
bb=p.read_bytes();n,_=struct.unpack_from('<II',bb,12);d=json.loads(bb[20:20+n]);raw=bb[28+n:];pts=[];mins=[1e9]*3;maxs=[-1e9]*3
for node in d['nodes']:
 for prim in d['meshes'][node['mesh']]['primitives']:
  a=d['accessors'][prim['attributes']['POSITION']];v=d['bufferViews'][a['bufferView']];off=v.get('byteOffset',0)+a.get('byteOffset',0);step=v.get('byteStride',12)
  for i in range(a['count']):
   q=struct.unpack_from('<3f',raw,off+i*step);p=[q[j]*node['scale'][j]+node['translation'][j] for j in range(3)];pts.append((p[0],p[2]))
   for j in range(3):mins[j]=min(mins[j],p[j]);maxs[j]=max(maxs[j],p[j])
def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def hull(pts):
 ps=sorted(set(pts));l=[];u=[]
 for p in ps:
  while len(l)>1 and cross(l[-2],l[-1],p)<=0:l.pop()
  l.append(p)
 for p in ps[::-1]:
  while len(u)>1 and cross(u[-2],u[-1],p)<=0:u.pop()
  u.append(p)
 return l[:-1]+u[:-1]
hullpts=hull(pts)
def overlaps(a,b):
 for p in (a,b):
  for i in range(len(p)):
   u=p[i];v=p[(i+1)%len(p)];ax=(v[1]-u[1],u[0]-v[0]);l=math.hypot(*ax)
   ax=(ax[0]/l,ax[1]/l)
   aa=[x*ax[0]+y*ax[1] for x,y in a];bb=[x*ax[0]+y*ax[1] for x,y in b]
   if max(aa)<min(bb)-1e-5 or max(bb)<min(aa)-1e-5:return False
 return True
z=.85/math.sqrt(3);h=.85*.5
tile=[(0,-z),(h,-z*.5),(h,z*.5),(0,z),(-h,z*.5),(-h,-z*.5)]
def fit(poly):
 for q in range(-5,6):
  for r in range(-5,6):
   if max(abs(q),abs(r),abs(q+r))<=2:continue
   x=(q+.5*r)*.85;y=r*math.sqrt(3)*.5*.85
   if overlaps(poly,[(x+a,y+b) for a,b in tile]):return False
 return True
centre=[(mins[i]+maxs[i])/2 for i in (0,2)]
rows=[]
for height in [2.4,2.7,3,3.35]:
 for key in range(4):
  ok=True
  for k,(x,y) in enumerate([(-.42,-.27),(.43,-.24),(.02,.49)]):
   a=key*.61;pos=(x*math.cos(a)-y*math.sin(a),x*math.sin(a)+y*math.cos(a))
   a=key*1.17+k*2.39996;f=height*[.99,.82,.72][k]/(maxs[1]-mins[1]);corners=[]
   for x0,y0 in hullpts:
    x1=(x0-centre[0])*f;y1=(y0-centre[1])*f
    corners.append((pos[0]+math.cos(a)*x1+math.sin(a)*y1,pos[1]-math.sin(a)*x1+math.cos(a)*y1))
   ok=ok and fit(corners)
  rows.append({"height_cap":height,"rotation_key":key,"all_three_actual_GLTF_source_hulls_clear_every_outer_hex":ok})
assert all(r['all_three_actual_GLTF_source_hulls_clear_every_outer_hex'] for r in rows)
rec={"actual_local_GLTF_hull_vertex_count":len(hullpts),"actual_source_bounds":[mins,maxs],"static_offline_cases":rows,"actual_runtime_import_transform_unverified":True}
(out/'static-fit-proof.json').write_text(json.dumps(rec,indent=2))
p=out/'receipt.json';d=json.loads(p.read_text());d['static_fit_proof']=rec;p.write_text(json.dumps(d,indent=2))
print(len(rows),'all source hull variants pass; not imported-runtime proof')
