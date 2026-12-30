import json,struct,io,hashlib
import numpy as np
from pathlib import Path
from PIL import Image
D=Path(__file__).resolve().parent;P=D.parent/'vc-r105-four-civic-gameplay-private-source/project'
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def inspect(rel,scale):
 p=P/rel;d=p.read_bytes();n=struct.unpack_from('<I',d,12)[0];j=json.loads(d[20:20+n]);b=d[28+n:]
 dims=[]
 for im in j.get('images',[]):
  v=j['bufferViews'][im['bufferView']];x=b[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']];dims.append({'pixels':list(Image.open(io.BytesIO(x)).size),'sha256':hashlib.sha256(x).hexdigest()})
 def read(i):
  a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];t=np.dtype({5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']]);m={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];return np.ndarray((a['count'],m),t,buffer=b,offset=v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',m*t.itemsize),t.itemsize))
 rows=[]
 for mesh in j['meshes']:
  for q in mesh['primitives']:
   m=j['materials'][q['material']];a=q['attributes'];pos=read(a['POSITION']);ix=read(q['indices']).reshape(-1,3);uv=read(a['TEXCOORD_0']) if 'TEXCOORD_0' in a else None
   tex=m.get('pbrMetallicRoughness',{}).get('baseColorTexture');nor=m.get('normalTexture')
   row={'role':m['name'],'triangles':len(ix),'diffuse':dims[j['textures'][tex['index']]['source']] if tex else None,'normal':dims[j['textures'][nor['index']]['source']] if nor else None}
   if uv is not None:
    pp=pos[ix];uu=uv[ix];area=np.linalg.norm(np.cross(pp[:,1]-pp[:,0],pp[:,2]-pp[:,0]),axis=1)*.5*scale*scale
    ua=abs(np.cross(uu[:,1]-uu[:,0],uu[:,2]-uu[:,0]))*.5
    row.update({'uv_span':(uv.max(0)-uv.min(0)).tolist(),'source_bounds':[(pos.min(0)*scale).tolist(),(pos.max(0)*scale).tolist()],'approx_rms_uv_tiles_per_world_m':float(np.sqrt(ua.sum()/area.sum())) if area.sum()>0 else None})
    if m['name']=='Tile_Red':
     # Fit U/V orientation separately per roof slope; actual source local
     # X ridge and signed Z with Y roof slope. Use triangles with nonzero
     # area and normal predominantly upward; printed directional gradient.
     v=pp[:,1]-pp[:,0];w=pp[:,2]-pp[:,0];N=np.cross(v,w)
     keep=abs(N[:,1])>np.linalg.norm(N,axis=1)*.45
     for sign in [-1,1]:
      choose=keep & (np.sign(pp.mean(1)[:,2])==sign);P0=pp[choose].reshape(-1,3)*scale;U0=uu[choose].reshape(-1,2)
      if len(P0)>3:
       mat=np.column_stack([P0[:,0],P0[:,2],np.ones(len(P0))]);coef=np.linalg.lstsq(mat,U0,rcond=None)[0];row[f'roof_gradient_uv_per_world_xz_side_{sign}']=coef[:2].tolist()
   rows.append(row)
 return {'source':rel,'sha256':h(p),'native_scale_reference':scale,'roles':rows}
srcs={'barracks':('art/settlement/barracks.glb',.145*1.1),'stable':('art/settlement/stable.glb',.30),'storehouse':('art/settlement/storehouse.glb',.55),'house':('art/settlement/guarded-half-timbered-house-mobile.glb',.30),'farm':('art/settlement/realm-drilled-wheat.glb',1.),'worker':('art/native-r83-workers/vinish-farmer-detail-body.glb',1.)}
r={k:inspect(*v) for k,v in srcs.items()}
(D/'source-material-inventory.json').write_text(json.dumps(r,indent=2)+'\n')
for k,v in r.items():
 print(k,[(x['role'],x['triangles'],x.get('approx_rms_uv_tiles_per_world_m'),x['diffuse']['pixels'] if x['diffuse'] else None) for x in v['roles']])
 print([x for x in v['roles'] if x['role']=='Tile_Red'])
