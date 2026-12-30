from pathlib import Path
import hashlib,json,struct,numpy as np
D=Path(__file__).resolve().parent
DONOR=Path('/workspace/scratch/539b1a9434de/vc-r84-native-worker-detail-source/project/art/frontier_donor/man-at-arms.glb')
SPEAR=Path('/workspace/scratch/539b1a9434de/vc-r69-startup-private-stage/assets/roles/spear-team0.glb')
def read(p):
 b=p.read_bytes();n=struct.unpack_from('<I',b,12)[0];return json.loads(b[20:20+n]),b[28+n:],hashlib.sha256(b).hexdigest()
def acc(j,b,i):
 a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];dt=np.dtype({5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']]);c={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
 return np.ndarray((a['count'],c),dt,b,offset=v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',dt.itemsize*c),dt.itemsize)).copy()
j,b,h=read(DONOR);assert h=='bfb7b378f58570a6fc6cbc8c41f45e7937f88dff9e734e25a84f53def3a97468'
s,sb,sh=read(SPEAR);assert sh=='10dcae42c6db954836e04a70c06eaee579ff099d918fb42ed0cfa629f2eeb293'
p=j['meshes'][0]['primitives'][0];data={k:acc(j,b,v) for k,v in p['attributes'].items()};ix=acc(j,b,p['indices']).ravel().reshape(-1,3)
head_weight=((data['JOINTS_0']==4)*data['WEIGHTS_0']).sum(1);uv=data['TEXCOORD_0'];mask=(head_weight>.999)&(np.abs(uv[:,0]-.5078125)<1e-7)&(np.abs(uv[:,1]-.2578125)<1e-7)
selected=ix[mask[ix].all(1)];assert len(selected)==1840
# Exact author geometry, retain source normal vectors / constant steel atlas UVs.
ids=np.unique(selected.ravel());remap=np.full(len(uv),-1,dtype=np.int32);remap[ids]=np.arange(len(ids));local=remap[selected]
pos=data['POSITION'][ids];normal=data['NORMAL'][ids];tex=uv[ids]
assert np.max(np.abs(pos.min(0)-[-.20851429,1.6576071,-.21288812]))<1e-5
assert np.max(np.abs(pos.max(0)-[.20851429,1.8257715,.22916228]))<1e-5
# Native head exact source bind rest from existing current exported rig.
ss=s['skins'][0];names=[s['nodes'][i]['name'] for i in ss['joints']];assert len(names)==25 and names[6]=='Head'
rest=np.linalg.inv(acc(s,sb,ss['inverseBindMatrices'])[6].reshape((4,4),order='F'))
origin=rest[:3,3];fit=pos*.92+np.array([0,1.744-1.662*.92,-.005]);offset=fit-origin
# Source GLTF CCW winding -> Godot ArrayMesh CW convention, original topology unaffected.
cw=local[:,[0,2,1]]
# Reproduce upper rigid scalp upward-ray coverage against fitted authentic triangles.
sp=s['meshes'][0]['primitives'][0];P=acc(s,sb,sp['attributes']['POSITION']);weights=acc(s,sb,sp['attributes']['WEIGHTS_0']);joints=acc(s,sb,sp['attributes']['JOINTS_0'])
upper=(P[:,1]>=1.74)&(P[:,1]<1.95)&(abs(P[:,0])<.2)
assert upper.sum()==130 and np.all(((joints==6)*weights).sum(1)[upper]>.999)
A=fit[local];mins=[]
for x,y,z in P[upper]:
 a,b,c=A.transpose(1,0,2);det=(b[:,2]-c[:,2])*(a[:,0]-c[:,0])+(c[:,0]-b[:,0])*(a[:,2]-c[:,2]);valid=abs(det)>1e-10
 u=np.divide((b[:,2]-c[:,2])*(x-c[:,0])+(c[:,0]-b[:,0])*(z-c[:,2]),det,out=np.zeros_like(det),where=valid)
 w=np.divide((c[:,2]-a[:,2])*(x-c[:,0])+(a[:,0]-c[:,0])*(z-c[:,2]),det,out=np.zeros_like(det),where=valid);k=1-u-w
 keep=valid&(u>=-1e-5)&(w>=-1e-5)&(k>=-1e-5);assert keep.any()
 top=(u*a[:,1]+w*b[:,1]+k*c[:,1])[keep].max();assert top-y>.003;mins.append(float(top-y))
out=D/'art/native-r85-helm/stone-kettle-helm.bin'
out.write_bytes(b'VCHELM01'+struct.pack('<II',len(ids),cw.size)+offset.astype('<f4').tobytes()+normal.astype('<f4').tobytes()+tex.astype('<f4').tobytes()+cw.astype('<u4').tobytes())
r={'schema':'vc-r85-original-native-stone-helm-source/1','donor_sha256':h,'native_spear_sha256':sh,'source_original_head_triangles':1840,'old_helmet_triangles':316,'new_actor_delta':1524,'vertex_count':len(ids),'head_origin':origin.tolist(),'head_basis':rest[:3,:3].tolist(),'source_bounds':[pos.min(0).tolist(),pos.max(0).tolist()],'fitted_head_local_bounds':[offset.min(0).tolist(),offset.max(0).tolist()],'upper_native_scalp_vertices':130,'min_upper_scalp_ray_clearance':min(mins),'geometry':{'file':out.name,'bytes':out.stat().st_size,'sha256':hashlib.sha256(out.read_bytes()).hexdigest()},'original_material':'Mobile single PBR atlas','source_constant_uv':[.5078125,.2578125],'rights':'Vinish.Dev Man-at-Arms CC BY4.0 existing source / old native Quaternius KayKit CC0 source','actual_runtime':False}
(D/'source-proof.json').write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps(r,indent=2))
