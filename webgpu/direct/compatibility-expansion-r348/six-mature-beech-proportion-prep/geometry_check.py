#!/usr/bin/env python3
from pathlib import Path
import math,struct,json,hashlib
ROOT=Path(__file__).resolve().parent
BASE=ROOT.parent/'vc-r342-integrated-private-source/project'
SOURCE=BASE/'art/native-r96-forest/tevy-european-beech-lod2-standard.glb'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def glb(p):
 b=p.read_bytes();n,t=struct.unpack_from('<II',b,12);assert t==0x4e4f534a
 return json.loads(b[20:20+n]),b[20+n+8:]
def hull(points):
 p=sorted(set(points));low=[];upper=[]
 def cross(o,a,b):return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
 for v in p:
  while len(low)>=2 and cross(low[-2],low[-1],v)<=0:low.pop()
  low.append(v)
 for v in reversed(p):
  while len(upper)>=2 and cross(upper[-2],upper[-1],v)<=0:upper.pop()
  upper.append(v)
 return low[:-1]+upper[:-1]
def area(p):return abs(sum(x*y2-y*x2 for (x,y),(x2,y2) in zip(p,p[1:]+p[:1])))/2
def rot(p,a,basis=False):
 c=math.cos(a);s=math.sin(a)
 return (c*p[0]+s*p[1],-s*p[0]+c*p[1]) if basis else (c*p[0]-s*p[1],s*p[0]+c*p[1])
def vertices(source):
 j,buf=glb(source)
 verts=[];tree_parts=[]
 for n in j['nodes']:
  for p in j['meshes'][n['mesh']]['primitives']:
   a=j['accessors'][p['attributes']['POSITION']];v=j['bufferViews'][a['bufferView']];at=v.get('byteOffset',0)+a.get('byteOffset',0)
   assert a['componentType']==5126 and not n.get('rotation') and 'matrix' not in n
   group=[tuple(x*n['scale'][k]+n['translation'][k] for k,x in enumerate(struct.unpack_from('<fff',buf,at+i*12))) for i in range(a['count'])]
   verts+=group
   lo=[min(x[k] for x in group) for k in range(3)];hi=[max(x[k] for x in group) for k in range(3)]
   tree_parts.append(dict(node=n['name'],vertices=len(group),triangles=j['accessors'][p['indices']]['count']//3,bounds=[lo,hi]))
 return verts,tree_parts
verts,parts=vertices(SOURCE)
lo=[min(x[k] for x in verts) for k in range(3)]
hi=[max(x[k] for x in verts) for k in range(3)]
center=[(x+y)/2 for x,y in zip(lo,hi)]
poly=hull([(x-center[0],z-center[2]) for x,y,z in verts])
# Match actual Occupancy.vertices and convex_overlap normalized-axis epsilon.
CELL=.85;z=CELL/math.sqrt(3);h=CELL*.5
tile=[(0,-z),(h,-z*.5),(h,z*.5),(0,z),(-h,z*.5),(-h,-z*.5)]
outside=[]
for q in range(-9,10):
 for r in range(-9,10):
  if max(abs(q),abs(r),abs(q+r))<=2:continue
  center2=(CELL*(q+r*.5),CELL*r*math.sqrt(3)/2)
  outside.append([(x+center2[0],y+center2[1]) for x,y in tile])
def dot(p,axis):return p[0]*axis[0]+p[1]*axis[1]
def separation(a,b):
 best=-1e9
 for p in (a,b):
  for v,u in zip(p,p[1:]+p[:1]):
   dx=u[0]-v[0];dy=u[1]-v[1];m=math.hypot(dx,dy);axis=(-dy/m,dx/m)
   aa=[dot(q,axis) for q in a];bb=[dot(q,axis) for q in b]
   best=max(best,min(bb)-max(aa),min(aa)-max(bb))
 return best
def test(heights,roots,key):
 all_hulls=[];margins=[]
 for k,(height,root) in enumerate(zip(heights,roots)):
  yaw=key*1.17+k*2.39996;root=rot(root,key*.61);scale=height/(hi[1]-lo[1])
  points=[tuple(x*scale+y for x,y in zip(rot(p,yaw,True),root)) for p in poly]
  all_hulls+=points
  margins.append(min(separation(points,o) for o in outside))
 return dict(key=key,minimum_separation_m=min(margins),all_tree_hull_separation_m=margins,convex_envelope_area_m2=area(hull(all_hulls)),valid=min(margins)>.00001)
if __name__=='__main__':
 prior_h=[3.35*x for x in [.99,.82,.72]]
 prior_roots=[(-.42,-.27),(.43,-.24),(.02,.49)]
 old=3.75808954238892
 for heights,roots in [
  ([old*x for x in [.985,.84,.75]],[(-.42,-.27),(.43,-.24),(.02,.49)]),
  ([old*x for x in [.985,.84,.75]],[(-.40,-.25),(.42,-.22),(.02,.50)]),
  ([old*x for x in [.985,.84,.75]],[(-.32,-.20),(.38,-.20),(.02,.45)]),
  ([old*x for x in [.985,.86,.79]],[(-.32,-.20),(.38,-.20),(.02,.45)]),
  ([old*x for x in [.985,.89,.82]],[(-.36,-.22),(.38,-.24),(.02,.45)]),
  ([old*x for x in [.985,.89,.82]],[(-.41,-.25),(.43,-.25),(.02,.50)])]:
  a=[test(heights,roots,k) for k in range(4)]
  print(heights,roots,[(x["valid"],round(x["minimum_separation_m"],4),round(x["convex_envelope_area_m2"],2)) for x in a])
 print('base', [test(prior_h,prior_roots,k) for k in range(4)])
