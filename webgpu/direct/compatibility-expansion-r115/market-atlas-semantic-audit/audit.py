import struct,json,hashlib
from pathlib import Path
import numpy as np
ROOT=Path(__file__).parent
ASSET=ROOT.parent.parent/'vc-r114-prep/authored-market/assets'
# Explicit atlas rectangles from decoded original source PNGs, pixel coordinates
# in glTF top-origin UV. Leave at least 2px away from adjoining role borders;
# actual compressed source UVs must be fully inside one safe rectangle.
RECTS={
 'bakers':{'wood_strip_a':[0,252,376,368],'wood_strip_b':[0,368,688,510],'basket':[0,510,572,682],'bread':[572,520,834,682],'striped_awning':[0,682,584,1024],'sack':[584,772,1016,1024]},
 'cloth':{'wood_strip_a':[0,570,688,712],'cloth':[0,712,372,1024],'wood_strip_b':[372,908,748,1024]}}
def read(p):
 b=p.read_bytes();n=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+n]);off=20+n+8
 def acc(i):
  a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];t={5121:'u1',5123:'<u2',5126:'<f4'}[a['componentType']];cols={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']];dtype=np.dtype(t)
  data=np.ndarray((a['count'],cols),dtype=dtype,buffer=b,offset=off+v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',cols*dtype.itemsize),dtype.itemsize))
  if a.get('normalized'):data=data.astype(np.float64)/np.iinfo(dtype).max
  return data.copy()
 pr=j['meshes'][0]['primitives'][0];node=j['nodes'][0]
 pos=acc(pr['attributes']['POSITION'])*np.array(node['scale'])+np.array(node['translation'])
 uv=acc(pr['attributes']['TEXCOORD_0'])*1024
 col=acc(pr['attributes']['COLOR_0'])
 faces=acc(pr['indices']).reshape(-1,3)
 return b,j,pos,uv,col,faces
def comp_rows(pos,uv,col,faces,labels):
 # Weld only exact quantized source vertex positions, per role. Triangles
 # connected via shared geometric edges (not a single coincident point)
 # are candidate physically contiguous object surface groups.
 _,weld=np.unique(np.round(pos,6),axis=0,return_inverse=True)
 groups={}
 for role in sorted(set(labels)):
  ids=np.where(np.array(labels)==role)[0]
  parent={int(i):int(i) for i in ids}
  def find(i):
   while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
   return i
  def union(a,b):
   a,b=find(a),find(b)
   if a!=b:parent[b]=a
  edges={}
  for i in ids:
   f=weld[faces[i]]
   for e in sorted([tuple(sorted([int(f[a]),int(f[b])])) for a,b in [(0,1),(1,2),(2,0)]]):
    if e[0]==e[1]:continue
    if e in edges:union(int(i),edges[e])
    else:edges[e]=int(i)
  sets={}
  for i in ids:sets.setdefault(find(int(i)),[]).append(int(i))
  rr=[]
  for fs in sets.values():
   vi=np.unique(faces[fs]);p=pos[vi];u=uv[vi];c=col[vi]
   rr.append({'triangles':len(fs),'source_face_indices':fs,'bounds_m':[p.min(axis=0).round(5).tolist(),p.max(axis=0).round(5).tolist()],'uv_pixel_bounds':[u.min(axis=0).round(3).tolist(),u.max(axis=0).round(3).tolist()],'vertex_colour_min':c.min(axis=0).round(3).tolist(),'vertex_colour_max':c.max(axis=0).round(3).tolist()})
  groups[role]=sorted(rr,key=lambda a:-a['triangles'])
 return groups
rows={}
for p in ASSET.glob('*.glb'):
 b,j,pos,uv,col,faces=read(p);kind='bakers' if 'bakers' in p.name else 'cloth';rects=RECTS[kind]
 uvf=uv[faces];mn=np.min(uvf,axis=1);mx=np.max(uvf,axis=1)
 labels=[];margin=2
 for lo,hi in zip(mn,mx):
  roles=[k for k,(x0,y0,x1,y1) in rects.items() if lo[0]>=x0+margin and lo[1]>=y0+margin and hi[0]<=x1-margin and hi[1]<=y1-margin]
  labels.append(roles[0] if len(roles)==1 else 'unclassified_preserve')
 groups=comp_rows(pos,uv,col,faces,labels)
 counts={k:sum(x['triangles'] for x in a) for k,a in groups.items()}
 all_area=np.linalg.norm(np.cross(pos[faces[:,1]]-pos[faces[:,0]],pos[faces[:,2]]-pos[faces[:,0]]),axis=1)*.5
 area={k:float(all_area[np.array(labels)==k].sum()) for k in groups}
 rows[kind]={'source_file':p.name,'sha256':hashlib.sha256(b).hexdigest(),'source_triangle_count':len(faces),'atlas_rects_xyxy':rects,'required_pixel_margin':margin,'uv_triangle_counts':counts,'source_surface_area_m2':area,'physical_edge_connected_components':groups}
 print(kind,counts,'area',area)
 for k,a in groups.items():
  print(k,'components',len(a),'largest',[(x['triangles'],x['bounds_m']) for x in a[:10]])
(ROOT/'uv-audit.json').write_text(json.dumps(rows,indent=2)+'\n')
