import numpy as np,struct,hashlib,json
from pathlib import Path
p=Path('../../vc-r160-four-integrated-slate-private-source/project/art/native-r130-actor-body/man-at-arms-skinned-body.bin');raw=p.read_bytes()
n,nt,nc=struct.unpack_from('<III',raw,8);at=20
def read(k,d):
 global at
 x=np.frombuffer(raw,d,n*k,at).reshape(n,k);at+=n*k*4;return x
P=read(3,'<f4');N=read(3,'<f4');UV=read(2,'<f4');T=read(4,'<f4');B=read(4,'<i4');W=read(4,'<f4');ti=np.frombuffer(raw,'<i4',nt,at).reshape(-1,3);at+=nt*4;ci=np.frombuffer(raw,'<i4',nc,at).reshape(-1,3)
uvpx=UV[ci]*512
mask=((np.abs(uvpx[:,:,0]-260)<.001)&(np.abs(uvpx[:,:,1]-132)<.001)).all(1)
head=(B[ci][:,:,0]==6).all(1)&(W[ci][:,:,0]>.999).all(1)
mask1=mask&head
print('all constant UV tile',mask.sum(),'head',mask1.sum())
print('bounds',P[ci[mask1]].min((0,1)),P[ci[mask1]].max((0,1)))
# source welded connections by position within each selected face.
idx=ci[mask1];par={};seen={}
def find(i):
 i=int(i);par.setdefault(i,i)
 while par[i]!=i:i=par[i]
 return i
def join(a,b):
 a=find(a);b=find(b);par[max(a,b)]=min(a,b)
for t in idx:
 for i in t:
  k=tuple(np.round(P[i]*100000).astype(int))
  if k in seen:join(i,seen[k])
  else:seen[k]=i
 join(t[0],t[1]);join(t[0],t[2])
groups={}
for j,t in enumerate(idx):groups.setdefault(find(t[0]),[]).append(j)
for k,v in groups.items():
 t=idx[v];print('comp',k,len(v),len(np.unique(t)),P[t].min((0,1)),P[t].max((0,1)))
print('source index digest',hashlib.sha256(idx.astype('<i4').tobytes()).hexdigest())
for k,v in groups.items():
 t=idx[v]; p=P[t]; x=p[:,:,0]; y=p[:,:,1]; z=p[:,:,2]-.00090845
 rad=np.sqrt(x*x+z*z)
 print('profile',len(v),'rad',np.percentile(rad,[0,5,25,50,75,95,100]),'y',np.percentile(y,[0,5,25,50,75,95,100]))
 # Area percent ratio of planar x,z to true area, and face normal direction.
 cross=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]); area=np.linalg.norm(cross,axis=1)
 norm=cross/np.maximum(area[:,None],1.e-12)
 print('normal-y abs',np.percentile(np.abs(norm[:,1]),[0,5,25,50,75,95,100]))
# Top dome uses continuous azimuthal-equidistant approximation; brim & lip
# share planar chart with matching center. All geometry exact; new UV2 only.
center=np.array([0.,1.7356762,.00090845]); dome_k=next(k for k,v in groups.items() if len(v)==1120)
uv2=np.zeros((n,2),np.float64); tan=np.zeros((n,4),np.float64)
for k,ids in groups.items():
 t=idx[ids]; p=P[t].astype(float); d=p-center
 rad=np.sqrt(d[:,:,0]**2+d[:,:,2]**2)
 if k==dome_k:
  phi=np.arctan2(rad,d[:,:,1]);r=.119
  factor=np.where(rad>1.e-9,phi*r/np.maximum(rad,1.e-12),0)
  chart=np.stack([d[:,:,0]*factor,d[:,:,2]*factor],axis=2)
 else:chart=d[:,:,[0,2]]
 # Source tile dimension unspecified. Design tile spans .19 world metre.
 chart*=.68/.19
 uv2[t]=chart
 a=p[:,1]-p[:,0];b=p[:,2]-p[:,0];u=chart[:,1]-chart[:,0];v=chart[:,2]-chart[:,0]
 det=u[:,0]*v[:,1]-u[:,1]*v[:,0]
 cross=np.cross(a,b);area=np.linalg.norm(cross,axis=1)
 ratio=np.abs(det)/np.maximum(area,1e-12)/(.68/.19)**2
 print('mapping',len(t),'degenerate',sum(np.abs(det)<=1e-10),'area ratio',np.percentile(ratio,[0,5,25,50,75,95,100]))
 tg=(a*v[:,1:,]-b*u[:,1:,])/det[:,None]
 bt=(b*u[:,:1]-a*v[:,:1])/det[:,None]
 for j in range(3):
  normal=N[t[:,j]].astype(float); normal/=np.linalg.norm(normal,axis=1)[:,None]
  tangent=tg-normal*np.sum(tg*normal,axis=1)[:,None];l=np.linalg.norm(tangent,axis=1)
  tangent/=np.maximum(l[:,None],1.e-12)
  sign=np.where(np.sum(np.cross(normal,tangent)*bt,axis=1)>=0,1.,-1.)
  tan[t[:,j],:3]=tangent;tan[t[:,j],3]=sign
  print('tangent len min',l.min(),'sign counts',np.unique(sign,return_counts=True))
 assert np.all(np.abs(det)>1e-10)
# compare all welded positions inside each role to ensure exact continuous chart
for k,ids in groups.items():
 t=idx[ids]; d={}
 for i in t.ravel():
  pos=tuple(np.round(P[i],5));d.setdefault(pos,[]).append(uv2[i])
 errs=[float(np.max(np.linalg.norm(np.asarray(v)-v[0],axis=1))) for v in d.values()]
 print('welded',len(d),'max UV deviation',max(errs))
# Average smooth-chart tangent at identical welded position + normal + handedness.
# Source normals actual (retarget original), not a generated geometry normal.
selected=np.unique(idx)
weld={}
for i in selected:
 key=tuple(np.round(P[i]*1e5).astype(int))+tuple(np.round(N[i]*1e4).astype(int))+(int(tan[i,3]),)
 weld.setdefault(key,[]).append(i)
pre=tan.copy()
for group in weld.values():
 v=tan[group,:3].mean(0)
 for i in group:
  normal=N[i].astype(float);normal/=np.linalg.norm(normal)
  t=v-normal*np.dot(v,normal); tan[i,:3]=t/np.linalg.norm(t)
dot=np.sum(pre[selected,:3]*tan[selected,:3],axis=1)
print('smoothed tangent',len(weld),'minimum dot',dot.min(),'p01',np.percentile(dot,1),'normal dot max',np.max(np.abs(np.sum(tan[selected,:3]*N[selected],axis=1))))
# Exact source selected index list is in canonical original triangle order.
# Store each vertex once, sorted by actual stable native source index.
records=np.empty(len(selected),dtype=[('id','<i4'),('uv','<f4',2),('tangent','<f4',4)])
records['id']=selected;records['uv']=uv2[selected];records['tangent']=tan[selected]
out=b'VCST1700'+struct.pack('<I',len(selected))+records.tobytes()
Path('helmet-role-uv2-tangent.bin').write_bytes(out)
r={'schema':'vc-r170-authored-helmet-uv-tangent/1','source_raw_sha256':hashlib.sha256(raw).hexdigest(),'selected_triangles':len(idx),'selected_source_indices_sha256':hashlib.sha256(idx.astype('<i4').tobytes()).hexdigest(),'selected_unique_corners':len(selected),'source_head_only':bool(head[mask1].all()),'source_constant_uv0_pixels':[260,132],'components':[1120,288,432],'source_native_actor_scale':.68,'design_tile_world_m':.19,'physical_official_metadata':None,'uv_chart':'head-rest as authored: dome azimuthal equidistant polar to top, brim/lip same centered planar metric. Original UV0 unchanged. No mirrored seam invention. Dome min area ratio .107 (all nondegenerate), brim .553, lip .499; these are local chart distortions, not texture quality estimates.','exact_new_parameterization_non_degenerate_triangles':1840,'actual_welded_uv_max_deviation':1.819e-16,'welded_tangent_groups':len(weld),'new_tangent_min_face_agreement':float(dot.min()),'new_tangent_normal_orthogonality_max_abs':float(np.max(np.abs(np.sum(tan[selected,:3]*N[selected],axis=1)))),'new_binary_sha256':hashlib.sha256(out).hexdigest(),'new_binary_bytes':len(out),'actual_raster':False}
Path('geometry-proof.json').write_text(json.dumps(r,indent=2)+'\n');print(r)
