import io,struct,json,hashlib
from pathlib import Path
import numpy as np
from PIL import Image
from apply import PIN, ASSETS, asset_contract
base=Path('/tmp/vc-r47-parallel-private');native=Path('/tmp/vc-r39-work/native/project')
file=base/'assets/strongholds/stone-keep-compound.glb';data=file.read_bytes();assert hashlib.sha256(data).hexdigest()==PIN['assets/strongholds/stone-keep-compound.glb']
size=struct.unpack_from('<I',data,12)[0];doc=json.loads(data[20:20+size]);bin=data[28+size:]
def acc(i):
 a=doc['accessors'][i];v=doc['bufferViews'][a['bufferView']];dt=np.dtype({5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']]);width={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']];return np.ndarray((a['count'],width),dtype=dt,buffer=bin,offset=v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',dt.itemsize*width),dt.itemsize))
rows=[]
for mesh in doc['meshes']:
 for p in mesh['primitives']:
  m=doc['materials'][p['material']];name=m['name'];s={'Stone':.38,'Stone_Trim':.24}.get(name)
  if not s:continue
  pos=acc(p['attributes']['POSITION']);uv=acc(p['attributes']['TEXCOORD_0']);ind=acc(p['indices']).reshape(-1,3)
  q=pos[ind].astype('f8')*1.6;u=uv[ind].astype('f8');pa=np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1)/2;v1=u[:,1]-u[:,0];v2=u[:,2]-u[:,0];ua=np.abs(v1[:,0]*v2[:,1]-v1[:,1]*v2[:,0])/2;valid=pa>1e-12;d=ua[valid]/pa[valid]
  assert np.all(d>0)
  row={'material':name,'triangles':len(ind),'vertices':len(pos),'uv_area_per_scaled_world_m2_median':float(np.median(d)),'new_uv_area_m2_median':float(np.median(d)*s*s),'new_repeat_per_metre_approx':float(np.sqrt(np.median(d))*s),'noncollapsed_triangles':int(valid.sum()),'uv_scale':s,'source_has_normal':bool(m.get('normalTexture')),'source_has_ARM':bool(m['pbrMetallicRoughness'].get('metallicRoughnessTexture'))}
  rows.append(row)
assert len(rows)==2 and sum(r['triangles'] for r in rows)==5625
assets=[]
for row in asset_contract(native):
 p=native/'art/fort/textures'/Path(row['path']).name;b=p.read_bytes()
 assert hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()==row['git_blob_sha1'];im=Image.open(io.BytesIO(b));assert im.size==(512,512);ar=np.asarray(im.convert('RGB'))
 assets.append(dict(row,dimensions=list(im.size),rgb_mean=ar.mean(axis=(0,1)).tolist(),rgb_std=ar.std(axis=(0,1)).tolist()))
out={'scope':'Exact asset source GLB and original existing tracked textures, CPU evidence only','source':PIN['assets/strongholds/stone-keep-compound.glb'],'material_rows':rows,'assets':assets,'source_coverage':5625/8570}
Path('source-audit-result.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(rows,indent=2))
