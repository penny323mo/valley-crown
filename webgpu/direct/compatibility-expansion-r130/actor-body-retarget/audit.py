import json,struct,numpy as np,hashlib
from pathlib import Path
P=Path('vc-r125-four-ground-ore-meta-private-source/project/art')
def load(f):
 b=f.read_bytes();n=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+n]);return j,b[n+28:],hashlib.sha256(b).hexdigest()
def acc(j,b,i):
 a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];dt=np.dtype({5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']]);c={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
 return np.ndarray((a['count'],c),dt,b,offset=v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',dt.itemsize*c),dt.itemsize)).copy()
def components(P,ix):
 _,ids=np.unique(np.round(P,5),axis=0,return_inverse=True)
 parent=np.arange(ids.max()+1)
 def root(x):
  while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
  return x
 for a,b,c in ids[ix]:
  a,b,c=root(a),root(b),root(c);parent[b]=a;parent[c]=a
 rows=np.array([root(ids[x]) for x in ix[:,0]])
 return [np.flatnonzero(rows==k) for k in np.unique(rows)]
def audit(path):
 j,b,h=load(P/path);names=[j['nodes'][i]['name'] for i in j['skins'][0]['joints']]
 for i,pr in enumerate(j['meshes'][0]['primitives']):
  d={k:acc(j,b,v) for k,v in pr['attributes'].items()};ix=acc(j,b,pr['indices']).reshape(-1,3);cp=components(d['POSITION'],ix)
  print(path,h,'slot',i,'tri',len(ix),'components',len(cp))
  for rows in sorted(cp,key=lambda a:-len(a))[:80]:
   idx=np.unique(ix[rows]);m=d['POSITION'][idx];joints=d['JOINTS_0'][idx];weights=d['WEIGHTS_0'][idx];total={n:round(float(weights[joints==k].sum()),1) for k,n in enumerate(names) if weights[joints==k].sum()>.001}
   uv=d['TEXCOORD_0'][idx];print('tri',len(rows),'first',rows[0],'bounds',m.min(0).round(3).tolist(),m.max(0).round(3).tolist(),'weights',total,'uv unique',len(np.unique(uv,axis=0)))
if __name__=='__main__':
 for f in ['frontier_donor/man-at-arms.glb','frontier_units/spearman-role-art.glb']:audit(f)
