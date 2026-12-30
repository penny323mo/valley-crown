from pathlib import Path
import json,struct,hashlib,io
import numpy as np
from scipy.spatial.transform import Rotation,Slerp
from PIL import Image
path=Path('../../vc-r69-startup-private-stage/assets/mounted-current/horse.glb')
b=path.read_bytes();n=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+n]);buf=b[28+n:]
def get(k):
 a=j['accessors'][k];v=j['bufferViews'][a['bufferView']];dt={5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']];m={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']];off=v.get('byteOffset',0)+a.get('byteOffset',0);stride=v.get('byteStride',np.dtype(dt).itemsize*m)
 return np.ndarray((a['count'],m),dtype=dt,buffer=buf,offset=off,strides=(stride,np.dtype(dt).itemsize)).copy()
nodes=j['nodes'];parents={c:i for i,x in enumerate(nodes) for c in x.get('children',[])}
def trs(node):
 return {'translation':np.asarray(node.get('translation',[0,0,0]),float),'rotation':np.asarray(node.get('rotation',[0,0,0,1]),float),'scale':np.asarray(node.get('scale',[1,1,1]),float)}
def matrices(rows):
 out={}
 def build(i):
  if i in out:return out[i]
  a=rows[i];m=np.eye(4);m[:3,:3]=Rotation.from_quat(a['rotation']).as_matrix()@np.diag(a['scale']);m[:3,3]=a['translation']
  out[i]=build(parents[i])@m if i in parents else m;return out[i]
 for x in range(len(nodes)):build(x)
 return out
skin=j['skins'][0];ib=get(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1);joint=skin['joints']
q=j['meshes'][0]['primitives'][0];attr=q['attributes']
pos=get(attr['POSITION']);joints=get(attr['JOINTS_0']).astype(int);weights=get(attr['WEIGHTS_0']).astype(float)
if weights.max()>1:weights/=np.iinfo(get(attr['WEIGHTS_0']).dtype).max
weights/=weights.sum(1)[:,None]
p4=np.concatenate([pos,np.ones((len(pos),1))],axis=1)
def skinpose(rows):
 m=matrices(rows);bone=np.stack([m[i] for i in joint])@ib
 warped=np.einsum('vijk,vk->vij',bone[joints],p4)
 verts=np.einsum('vij,vi->vj',warped,weights)[:,:3]
 return verts,m[47][:3,3]
rest=[trs(x) for x in nodes]
verts,seat=skinpose(rest);print('rest seat',seat,'bnd',verts.min(0),verts.max(0))
r={'source_sha256':hashlib.sha256(b).hexdigest(),'rest_socket_world':seat.tolist(),'rest_coat_bounds':[verts.min(0).tolist(),verts.max(0).tolist()],'scale':.62,'rotation_y_deg':180,'clip_samples':{}}
for a in j['animations']:
 if a['name'] not in ('Idle','Walk'):continue
 records=[];duration=max(float(get(s['input']).max()) for s in a['samplers'])
 for ch in a['channels']:
  target=ch['target']; sampler=a['samplers'][ch['sampler']]; t=get(sampler['input']).ravel();v=get(sampler['output'])
  records.append((target['node'],target['path'],t,v))
 seats=[];low=[];bounds=[];align=[]
 for sample in np.linspace(0,duration, max(30,int(duration*60)+1)):
  rows=[trs(x) for x in nodes]
  for ix,k,t,val in records:
   tm=float(np.clip(sample,t[0],t[-1]))
   if k=='rotation':
    rows[ix][k]=val[0] if len(t)==1 else Slerp(t,Rotation.from_quat(val))(tm).as_quat()
   else:rows[ix][k]=np.array([np.interp(tm,t,val[:,j]) for j in range(val.shape[1])])
  xy,st=skinpose(rows);seats.append(st);low.append(float(xy[:,1].min()));bounds.append([xy.min(0),xy.max(0)])
  # Source oriented native -Z, match source socket to existing native old
  # rider center. Root translation compensates x/z, Y tracks native seat.
  align.append(.62*(xy[:,1].min()-st[1])+.99)
 seats=np.array(seats);low=np.array(low);align=np.array(align)
 print(a['name'],'seat',seats.min(0),seats.max(0),'ground',low.min(),low.max(),'ground if align to actual native seat',align.min(),align.max())
 r['clip_samples'][a['name']]={'duration':duration,'samples':len(seats),'socket_bounds':[seats.min(0).tolist(),seats.max(0).tolist()],'ground_y_bounds':[float(low.min()),float(low.max())],'ground_samples_source_m':[float(x) for x in low],'ground_if_align_native_rest_rider_y_0p99':[float(align.min()),float(align.max())],'actual_source_pose_bounds':[np.asarray(bounds)[:,0].min(0).tolist(),np.asarray(bounds)[:,1].max(0).tolist()]}
# Embedded maps actual source shape and CC0 original model source.
imgs=[]
for im in j['images']:
 v=j['bufferViews'][im['bufferView']];raw=buf[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']]
 imgs.append({'name':im['name'],'sha256':hashlib.sha256(raw).hexdigest(),'size':Image.open(io.BytesIO(raw)).size})
r['textures']=imgs;r['mesh_source_triangles']=[j['accessors'][q['indices']]['count']//3 for q in j['meshes'][0]['primitives']];r['skin_binds']=len(joint)
Path('source-motion-audit.json').write_text(json.dumps(r,indent=2)+'\n')
