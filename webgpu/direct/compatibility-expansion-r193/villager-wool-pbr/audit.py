import json,struct,hashlib
from pathlib import Path
import numpy as np
from PIL import Image
P=Path('../../vc-r189-integrated-portal-forestry-private-source/project')
p=P/'art/native-r83-workers/vinish-farmer-detail-body.glb';raw=p.read_bytes();n=struct.unpack_from('<I',raw,12)[0];d=json.loads(raw[20:20+n]);buf=raw[28+n:]
def get(k):
 a=d['accessors'][k];v=d['bufferViews'][a['bufferView']];dt={5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']];m={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];off=v.get('byteOffset',0)+a.get('byteOffset',0);stride=v.get('byteStride',np.dtype(dt).itemsize*m)
 return np.ndarray((a['count'],m),dtype=dt,buffer=buf,offset=off,strides=(stride,np.dtype(dt).itemsize)).copy()
rows={}
for mesh in d['meshes']:
 for v in mesh['primitives']:
  role=d['materials'][v['material']]['name']
  p=get(v['attributes']['POSITION']);i=get(v['indices']).reshape(-1,3);u=get(v['attributes']['TEXCOORD_0']) if 'TEXCOORD_0' in v['attributes'] else None
  q=p[i]; area=np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1)*.5
  part={'triangles':len(i),'vertices':len(p),'bounds':[p.min(0).tolist(),p.max(0).tolist()],'native_uv0':u is not None,'native_tangent':'TANGENT' in v['attributes']}
  if u is not None:
   x=u[i];a=x[:,1]-x[:,0];b=x[:,2]-x[:,0];ua=np.abs(a[:,0]*b[:,1]-a[:,1]*b[:,0])*.5
   med=(ua.sum()/area.sum())**.5
   part.update({'uv_area':float(ua.sum()),'rest_geometry_area':float(area.sum()),'actual_rest_uv_repeats_meter':float(med),'degenerate_uv_triangles':int(np.sum(ua<=1e-10)),'design_repeat_scale_0p16m':float(6.25/med)})
  rows[role]=part
print(json.dumps(rows,indent=2))
Path('source-geometry-evidence.json').write_text(json.dumps({'source_sha256':hashlib.sha256(raw).hexdigest(),'roles':rows},indent=2)+'\n')
