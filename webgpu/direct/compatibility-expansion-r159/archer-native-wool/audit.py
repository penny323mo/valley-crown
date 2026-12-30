from pathlib import Path
import struct,json,hashlib,numpy as np
from PIL import Image,ImageDraw
p=Path('../../vc-r143-four-chainmail-ridge-private-source/project/art/frontier_units/archer-role-art.glb')
b=p.read_bytes(); n=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+n]);bin=b[28+n:]
def get(k):
 a=j['accessors'][k];v=j['bufferViews'][a['bufferView']];dt={5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']]; m={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];offset=v.get('byteOffset',0)+a.get('byteOffset',0); stride=v.get('byteStride',np.dtype(dt).itemsize*m)
 return np.ndarray((a['count'],m),dtype=dt,buffer=bin,offset=offset,strides=(stride,np.dtype(dt).itemsize)).copy()
a=j['meshes'][0]['primitives'][0];P=get(a['attributes']['POSITION']);U=get(a['attributes']['TEXCOORD_0']);I=get(a['indices']).reshape(-1,3); print(j['materials'][0],P.shape,U.min(0),U.max(0)); print('attrs',a['attributes'])
par=np.arange(len(P))
def find(i):
 while par[i]!=i:i=par[i]
 return i
def union(i,k):
 i=find(i);k=find(k);par[max(i,k)]=min(i,k)
seen={}
for i,p in enumerate(P):
 key=tuple(np.round(p*10000).astype(int))
 if key in seen:union(i,seen[key])
 else:seen[key]=i
for x,y,z in I:union(x,y);union(x,z)
groups={}
for i,t in enumerate(I):groups.setdefault(find(t[0]),[]).append(i)
im=Image.open('../../vc-r143-four-chainmail-ridge-private-source/project/art/frontier_units/archer-role-art_archer_atlas.png').convert('RGB')
colors=np.array(im)
for k,ids in groups.items():
 t=I[ids]; ix=np.unique(t); p=P[ix];u=U[ix]; pix=np.minimum((u*1024).astype(int),1023);rgb=colors[pix[:,1],pix[:,0]]
 if len(ids)<30:continue
 print(k,'tris',len(ids),'pts',len(ix),'min',np.round(p.min(0),3),'max',np.round(p.max(0),3),'uvpix',np.round(u.min(0)*1024,1),np.round(u.max(0)*1024,1),'median',np.median(rgb,0))
# Unambiguous authored green hood, torso, trouser components only.
chosen={3817,1356,4171}
assert all(k in groups for k in chosen)
selected=np.concatenate([groups[k] for k in sorted(chosen)])
allowed=set(map(int,selected))
mask=Image.new('L',(1024,1024)); other=Image.new('L',(1024,1024))
d=ImageDraw.Draw(mask);e=ImageDraw.Draw(other)
for i,t in enumerate(I):
 pts=[tuple(x) for x in U[t]*1024]
 (d if i in allowed else e).polygon(pts,fill=255)
from scipy.ndimage import binary_erosion,binary_dilation
m=np.asarray(mask)>0;n=np.asarray(other)>0
# source selected component armor overlay/trouser may use brown trim; green only,
# conservative original green chroma excludes eye/skin/brown/metal/black.
green=(colors[:,:,1].astype(int)>colors[:,:,0].astype(int)+8)&(colors[:,:,1].astype(int)>colors[:,:,2].astype(int)+8)
safe=binary_erosion(m&green,iterations=2)&~binary_dilation(n,iterations=2)
print('mask coverage',m.sum(),(m&n).sum(),safe.sum(),safe.sum()/m.sum())
# LOD vertices have exact authored topology. Reject mixed role triangles; mask 
# excludes actual unselected LOD raster coverage as well.
import re
lodsrc=Path('../../vc-r143-four-chainmail-ridge-private-source/project/frontier_archer_lod_data.gd').read_text()
sets=[np.array([int(x) for x in re.findall(r'\d+',s)]).reshape(-1,3) for s in re.findall(r'PackedInt32Array\(\[([^\]]+)\]\)',lodsrc)]
verts=set(map(int,I[selected].ravel()))
lod_e=Image.new('L',(1024,1024)); ld=ImageDraw.Draw(lod_e)
lod_counts=[]
for A in sets:
 role=[sum(int(i) in verts for i in t) for t in A]
 counts=[role.count(x) for x in range(4)];lod_counts.append(counts)
 for t,r in zip(A,role):
  if r!=3:ld.polygon([tuple(x) for x in U[t]*1024],fill=255)
safe2=safe&~binary_dilation(np.asarray(lod_e)>0,iterations=2)
print('LOD groups 0..3 role vertices',lod_counts,'safe postlod',safe2.sum(),safe2.sum()/m.sum())
# Coverage by component (actual source atlas not rendered screen).
for k in sorted(chosen):
 a1=Image.new('L',(1024,1024));a2=ImageDraw.Draw(a1)
 for i in groups[k]:a2.polygon([tuple(x) for x in U[I[i]]*1024],fill=255)
 z=np.asarray(a1)>0
 print(k,len(groups[k]),z.sum(),(safe2&z).sum(),(safe2&z).sum()/z.sum())
col=get(a['attributes']['COLOR_0'])
print('colors',col.dtype,col.shape, np.unique(col[I[selected].ravel()],axis=0)[:10])
for k in sorted(chosen):
 t=I[groups[k]];edges=np.vstack([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]);dist=np.linalg.norm(P[edges[:,1]]-P[edges[:,0]],axis=1)*.68;delta=np.linalg.norm(U[edges[:,1]]-U[edges[:,0]],axis=1)
 nz=(dist>1.e-6)&(delta>1.e-8);print('median uv per m',k,np.median(delta[nz]/dist[nz]),'degenerate',int(np.sum(~nz)))
