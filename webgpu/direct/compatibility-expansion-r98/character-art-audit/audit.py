import json,struct,hashlib,io
import numpy as np
from PIL import Image
from pathlib import Path
root=Path(__file__).resolve().parent
base=root.parent/'vc-r96-four-visual-product-source/project'
def info(p):
 d=p.read_bytes(); n=struct.unpack_from('<I',d,12)[0];j=json.loads(d[20:20+n]);b=d[28+n:]; acc=j['accessors']; bv=j['bufferViews']
 def data(i):
  a=acc[i];v=bv[a['bufferView']];ct={5126:'f4',5125:'u4',5123:'u2',5121:'u1',5122:'i2'}[a['componentType']];m={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']];dtype=np.dtype('<'+ct);offset=v.get('byteOffset',0)+a.get('byteOffset',0);return np.ndarray((a['count'],m),dtype,buffer=b,offset=offset,strides=(v.get('byteStride',m*dtype.itemsize),dtype.itemsize))
 dims=[]
 for im in j.get('images',[]):
  v=bv[im['bufferView']];raw=b[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']];img=Image.open(io.BytesIO(raw));dims.append(dict(name=im.get('name',''),size=img.size,sha256=hashlib.sha256(raw).hexdigest()))
 rows=[]
 for mesh in j['meshes']:
  for prim in mesh['primitives']:
   m=j['materials'][prim['material']]; at=prim['attributes']; uv=data(at['TEXCOORD_0']) if 'TEXCOORD_0' in at else None;pos=data(at['POSITION']);idx=data(prim['indices']).reshape(-1,3);tex=m.get('pbrMetallicRoughness',{}).get('baseColorTexture');dim=dims[j['textures'][tex['index']]['source']]['size'] if tex else None
   rows.append(dict(role=m.get('name'),triangles=int(idx.size/3),bounds=[pos.min(0).tolist(),pos.max(0).tolist()],uv_range=[uv.min(0).tolist(),uv.max(0).tolist()] if uv is not None else None,base_texture=dim,uv_texel_bbox_extent=((uv.max(0)-uv.min(0))*dim).tolist() if dim and uv is not None else None))
 return dict(file=p.name,sha256=hashlib.sha256(d).hexdigest(),bytes=len(d),roles=rows,images=dims,skin_joint_names=[[j['nodes'][k].get('name') for k in s['joints']] for s in j['skins']],clips=[a.get('name') for a in j.get('animations',[])])
r={'worker':info(base/'art/native-r83-workers/vinish-farmer-detail-body.glb'),'current_archer':info(base/'art/frontier_units/archer-role-art.glb'),'candidate_archer':info(root/'source-viking-archer.glb'),'scope':'Only source geometry/UV/image introspection; no native material or actual raster proof. UV bbox extent is NOT unique texel coverage.'}
(root/'source-audit.json').write_text(json.dumps(r,indent=2)+'\n')
for k,v in r.items():
 if not isinstance(v,dict):continue
 print(k, len(v['roles']),sum(row['triangles'] for row in v['roles']),v['skin_joint_names'], v['clips']);print([(row['role'],row['base_texture'],row['uv_range']) for row in v['roles']])
