from pathlib import Path
import json,struct,hashlib,io
from PIL import Image
import numpy as np
D=Path(__file__).resolve().parent;W=D.parent;P=W/'vc-r92-four-contact-courtyard-aim-source/project'
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def glb(path):
 b=path.read_bytes();n,t=struct.unpack_from('<II',b,12);d=json.loads(b[20:20+n]);bn,bt=struct.unpack_from('<II',b,20+n);binary=b[28+n:28+n+bn]
 def uv(i):
  a=d['accessors'][i];v=d['bufferViews'][a['bufferView']];k={'VEC2':2}[a['type']];dt={5126:'<f4',5123:'<u2',5121:'u1',5122:'<i2',5120:'i1'}[a['componentType']];dtype=np.dtype(dt);stride=v.get('byteStride',k*dtype.itemsize)
  q=np.ndarray((a['count'],k),dtype=dtype,buffer=binary,offset=v.get('byteOffset',0)+a.get('byteOffset',0),strides=(stride,dtype.itemsize)).astype(float)
  if a.get('normalized'):q=q/np.iinfo(dtype).max
  return q
 def tex(info):
  if info is None:return None
  texture=d['textures'][info['index']];im=d['images'][texture['source']];v=d['bufferViews'][im['bufferView']];buf=binary[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']]
  i=Image.open(io.BytesIO(buf))
  return {'name':im.get('name'),'source_pixels':list(i.size),'source_sha256':hashlib.sha256(buf).hexdigest()}
 out=[]
 for mesh in d['meshes']:
  for pr in mesh['primitives']:
   mat=d['materials'][pr['material']];pbr=mat.get('pbrMetallicRoughness',{});t=tex(pbr.get('baseColorTexture'));q=uv(pr['attributes']['TEXCOORD_0']) if 'TEXCOORD_0' in pr['attributes'] else None
   row={'material':mat.get('name'),'triangles':d['accessors'][pr['indices']]['count']//3,'source_base':t,'source_normal':tex(mat.get('normalTexture')),'uv_min':q.min(0).tolist() if q is not None else None,'uv_max':q.max(0).tolist() if q is not None else None}
   if t and q is not None:
    # This is UV extent, not actual unique area or on-screen density.
    row['uv_extent_texels_unclamped']=(np.ptp(q,axis=0)*t['source_pixels']).round(1).tolist()
   out.append(row)
 return {'path':str(path.relative_to(P)),'sha256':h(path),'actual_primitives':out}
models=[glb(P/n) for n in ['art/native-r83-workers/vinish-farmer-detail-body.glb','art/frontier_units/spearman-role-art.glb','art/frontier_units/archer-role-art.glb']]
icons={}
for role in ['villager','spearman','archer']:
 p=P/f'ui/portraits/{role}.png';im=Image.open(p);icons[role]={'source_sha256':h(p),'source_pixels':list(im.size),'actual_alpha_bbox':list(im.getbbox())}
a=P/'ui/folios/command-folio-atlas.png';r={'schema':'vc-r93-native-role-source-dimensions-and-uv-audit/1','models':models,'actual_worker_2k_override_roles':['Wool_Cream','Wool_Green'],'worker_override_diffuse_pixels':[2048,2052],'worker_override_normal_pixels':[1024,1026],'command_portraits':icons,'r66_atlas':{'sha256':h(a),'source_pixels':list(Image.open(a).size),'actual_r66_crops':{'villager':[404,259,88,122],'spearman':[137,259,110,122],'archer':[29,3,70,122]}},'prior_actual_r87_crop_sha256':h(W/'vc-r87-four-combined-product-browser-proof/actual-r87-after-four-camera-worker-crop.png'),'scope':'source dimensions and UV bounding extents only; not effective area/on-screen texture resolution or actual command-panel screenshot'}
(D/'source-dimension-audit.json').write_text(json.dumps(r,sort_keys=True,indent=2)+'\n')
print(h(D/'source-dimension-audit.json'))
