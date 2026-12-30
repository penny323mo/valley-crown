import numpy as np,json,struct
from pathlib import Path
D=Path(__file__).resolve().parent
farmer=D.parent/'vc-r100-four-visual-forward-fix-source/project/art/native-r83-workers/vinish-farmer-detail-body.glb'
blacksmith=D/'source-viking-blacksmith.glb'
def load(p):
 d=p.read_bytes();n=struct.unpack_from('<I',d,12)[0];j=json.loads(d[20:20+n]);b=d[n+28:]; return j,b
def read(j,b,i):
 x=j['accessors'][i];w=j['bufferViews'][x['bufferView']];t=np.dtype({5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[x['componentType']]); m={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[x['type']];return np.ndarray((x['count'],m),t,buffer=b,offset=w.get('byteOffset',0)+x.get('byteOffset',0),strides=(w.get('byteStride',m*t.itemsize),t.itemsize))
fj,fb=load(farmer);bj,bb=load(blacksmith)
ib_f=read(fj,fb,fj['skins'][0]['inverseBindMatrices']);ib_b=read(bj,bb,bj['skins'][0]['inverseBindMatrices']);scale=1.74/1.82
print('linear',np.max(np.abs(ib_f[:,:12]-ib_b[:,:12])),'translation',np.max(np.abs(ib_f[:,12:15]-ib_b[:,12:15]*scale)))
apron=next(p for p in bj['meshes'][0]['primitives'] if bj['materials'][p['material']]['name']=='Leather_Tan')
pos=read(bj,bb,apron['attributes']['POSITION'])*scale
# True source front projected rest geometry. Sample all original vertices
# against true donor front triangle surfaces at same X/Y, not a bounding box.
tri=[]
for p in fj['meshes'][0]['primitives']:
 role=fj['materials'][p['material']]['name']
 if role not in ('Wool_Cream','Wool_Brown','Leather_Brown','Skin_2'):continue
 v=read(fj,fb,p['attributes']['POSITION']);idx=read(fj,fb,p['indices']).reshape(-1,3);tri.append(v[idx])
t=np.concatenate(tri);a=t[:,0];e=t[:,1]-a;f=t[:,2]-a;det=e[:,0]*f[:,1]-e[:,1]*f[:,0];ok=np.abs(det)>1e-9
delta=[]
for p in pos:
 q=p-a;u=np.divide(q[:,0]*f[:,1]-q[:,1]*f[:,0],det,out=np.zeros_like(det),where=ok);v=np.divide(e[:,0]*q[:,1]-e[:,1]*q[:,0],det,out=np.zeros_like(det),where=ok);hit=ok&(u>=-1e-5)&(v>=-1e-5)&(u+v<=1.00001)
 if not np.any(hit):delta.append(float('nan'));continue
 z=np.max(a[hit,2]+u[hit]*e[hit,2]+v[hit]*f[hit,2]);delta.append(z-p[2])
d=np.array(delta)
print('apron bounds',pos.min(0),pos.max(0),'verts',len(pos),'xy hits',np.isfinite(d).sum(),'needed z',np.nanpercentile(d,[0,10,25,50,75,90,99,100]),'penetrations',(d>0).sum())
print('required global +Z for .008 margin',np.nanmax(d)+.008)
# Candidate deformation uses minimum clearance to real front rest surface only.
# Conservative smooth positive displacement (never push inside) across
# original indexed adjacency. Not animation-safe until actual clip proof.
source=pos.copy()
disp=np.maximum(0.,np.nan_to_num(d,nan=0.)+.012)
indices=read(bj,bb,apron['indices']).reshape(-1,3)
# Exact source duplicated UV-seam vertices grouped by coordinate; preserve seam.
_,group=np.unique(np.round(source,6),axis=0,return_inverse=True)
ng=group.max()+1
gdisp=np.zeros(ng);np.maximum.at(gdisp,group,disp)
adj=[set() for _ in range(ng)]
for row in group[indices]:
 for i in row:
  adj[i].update(k for k in row if k!=i)
for _ in range(4):
 out=gdisp.copy()
 for i,nb in enumerate(adj):
  if nb:out[i]=max(gdisp[i],sum(gdisp[k] for k in nb)/len(nb))
 gdisp=out
fit=source.copy();fit[:,2]+=gdisp[group]
def front_clear(p):
 q=p-a;u=np.divide(q[:,0]*f[:,1]-q[:,1]*f[:,0],det,out=np.zeros_like(det),where=ok);v=np.divide(e[:,0]*q[:,1]-e[:,1]*q[:,0],det,out=np.zeros_like(det),where=ok);hit=ok&(u>=-1e-5)&(v>=-1e-5)&(u+v<=1.00001)
 if not np.any(hit):return np.nan
 z=np.max(a[hit,2]+u[hit]*e[hit,2]+v[hit]*f[hit,2]);return p[2]-z
samples=np.concatenate([fit,fit[indices].mean(1),(fit[indices[:,0]]+fit[indices[:,1]])/2,(fit[indices[:,1]]+fit[indices[:,2]])/2,(fit[indices[:,2]]+fit[indices[:,0]])/2])
cl=np.array([front_clear(p) for p in samples]);print('fitted clearance',np.nanpercentile(cl,[0,1,5,25,50,100]),'negative',(cl<0).sum(),'fitted offsets',np.percentile(gdisp[group],[0,25,50,75,100]))
# Recalculate fitted surface normal/tangent from actual retained triangles.
# Seam grouping uses original separate normal identity; no new triangles.
import copy,hashlib
norm_orig=read(bj,bb,apron['attributes']['NORMAL']);tan_orig=read(bj,bb,apron['attributes']['TANGENT'])
uv=read(bj,bb,apron['attributes']['TEXCOORD_0'])
_,ngroup=np.unique(np.round(np.concatenate([source,norm_orig],1),6),axis=0,return_inverse=True)
normal=np.zeros((ngroup.max()+1,3),np.float64);tan=np.zeros_like(fit,dtype=np.float64)
for row in indices:
 q=fit[row];n=np.cross(q[1]-q[0],q[2]-q[0])
 for i in row:normal[ngroup[i]]+=n
 u=uv[row];s1=u[1]-u[0];s2=u[2]-u[0];detu=s1[0]*s2[1]-s1[1]*s2[0]
 if abs(detu)>1e-8:
  tangent=((q[1]-q[0])*s2[1]-(q[2]-q[0])*s1[1])/detu
  for i in row:tan[i]+=tangent
norm=normal[ngroup];length=np.linalg.norm(norm,axis=1)
norm=np.divide(norm,length[:,None],out=norm_orig.astype(np.float64).copy(),where=length[:,None]>1e-10)
# Maintain authored normal sign, preserving exterior orientation.
flip=(np.sum(norm*norm_orig,1)<0);norm[flip]*=-1
tan-=norm*np.sum(norm*tan,1)[:,None];length=np.linalg.norm(tan,axis=1)
tan=np.divide(tan,length[:,None],out=tan_orig[:,:3].astype(np.float64).copy(),where=length[:,None]>1e-10)
tan=np.column_stack((tan,tan_orig[:,3]))
j=copy.deepcopy(bj);blob=bytearray(bb)
def overwrite(accessor,array):
 a=j['accessors'][accessor];v=j['bufferViews'][a['bufferView']];arr=np.asarray(array,dtype='<f4');assert len(arr)==a['count']
 stride=v.get('byteStride',arr.shape[1]*4);off=v.get('byteOffset',0)+a.get('byteOffset',0);assert stride>=arr.shape[1]*4
 for i,row in enumerate(arr):
  raw=row.tobytes();at=off+i*stride;blob[at:at+len(raw)]=raw
 if 'min' in a:a['min']=np.asarray(array).min(0).tolist()
 if 'max' in a:a['max']=np.asarray(array).max(0).tolist()
overwrite(apron['attributes']['POSITION'],fit)
overwrite(apron['attributes']['NORMAL'],norm)
overwrite(apron['attributes']['TANGENT'],tan)
overwrite(j['skins'][0]['inverseBindMatrices'],ib_f)
for i in j['skins'][0]['joints']:
 assert j['nodes'][i]['name']==fj['nodes'][i]['name'];j['nodes'][i]=copy.deepcopy(fj['nodes'][i])
j['meshes'][0]['primitives']=[copy.deepcopy(apron)];j.pop('animations',None)
j['asset']['copyright']='Viking Blacksmith by vinish.dev CC BY 4.0; Valley & Crown rest-fitted apron-only derivative for Viking Farmer by vinish.dev CC BY 4.0.'
j['meshes'][0]['name']='R102 Rest-Fit Leather Apron'
j['buffers'][0]['byteLength']=len(blob)
js=json.dumps(j,separators=(',',':')).encode();js+=b' '*((-len(js))%4);blob+=b'\0'*((-len(blob))%4)
glb=struct.pack('<4sII',b'glTF',2,12+8+len(js)+8+len(blob))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(blob),b'BIN\0')+blob
out=D/'r102-vinish-apron-rest-fit.glb';out.write_bytes(glb)
receipt={'schema':'vc-r102-licensed-worker-apron-rest-fit/1','source_blacksmith_sha256':hashlib.sha256(blacksmith.read_bytes()).hexdigest(),'source_farmer_sha256':hashlib.sha256(farmer.read_bytes()).hexdigest(),'derived_sha256':hashlib.sha256(glb).hexdigest(),'source_license':'CC BY 4.0 Vinish.Dev https://vinish.dev/free-3d-models/vikings','derived_triangles':int(indices.size/3),'vertices':len(fit),'original_uv_skin_weights_indices_unchanged':True,'original_source_material_and_texture_retained':True,'uniform_rig_ratio':scale,'inverse_bind_linear_difference_max':float(np.max(np.abs(ib_f[:,:12]-ib_b[:,:12]))),'inverse_bind_proportional_translation_difference_max':float(np.max(np.abs(ib_f[:,12:15]-ib_b[:,12:15]*scale))),'source_intersecting_projected_vertices':int((d>0).sum()),'fitted_sample_count':len(samples),'fitted_sample_body_projection_hits':int(np.isfinite(cl).sum()),'fitted_negative_clearance_samples':int((cl<0).sum()),'min_projected_front_clearance_m':float(np.nanmin(cl)),'max_forward_rest_fit_displacement_m':float(gdisp.max()),'actual_import':False,'actual_animation_clipping_verified':False,'actual_game_raster':False,'private_candidate_not_admitted':True}
(D/'apron-rest-fit-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
