"""CPU triangle/triangle strict audit from exact Godot external pose data.
No GPU/phone claim; detects noncoplanar crossing plus degeneracies/coplanar
uncertainty. Any positive collision or unresolved potential coplanar contact
holds. Sparse sample proof cannot guarantee all times between sampled phases.
"""
import sys,json,hashlib
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
D=Path(sys.argv[1]); log=Path(sys.argv[2])
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
rows=[line.split('R103_APRON_NATIVE_POSE_SAMPLES ',1)[1] for line in log.read_text().splitlines() if line.startswith('R103_APRON_NATIVE_POSE_SAMPLES ')]
assert len(rows)==1
r=json.loads(rows[0]);assert r['pass'] and len(r['actual_frames'])==40 and r['actual_unique_pose_count']>8
P=D/'pose-vertices.f32le';I=D/'topology.i32le';assert sha(P)==r['actual_pose_data_sha256'] and sha(I)==r['actual_topology_sha256']
assert P.stat().st_size==r['actual_pose_frame_bytes']*40 and I.stat().st_size==r['actual_index_count']*4
pose=np.memmap(P,dtype='<f4',mode='r',shape=(40,r['actual_vertex_count'],3));ix=np.fromfile(I,dtype='<i4');surfaces=r['actual_surface_rows']
assert len(surfaces)==11 and [x['slot'] for x in surfaces]==list(range(11)) and surfaces[9]['role']=='native_tools' and surfaces[10]['role']=='Leather_Tan' and surfaces[10]['index_count']==884*3
def tris(frame,s):
 v=frame[s['vertex_offset']:s['vertex_offset']+s['vertex_count']]
 i=ix[s['index_offset']:s['index_offset']+s['index_count']].reshape(-1,3)
 assert i.min()>=0 and i.max()<len(v)
 return np.asarray(v[i],dtype=np.float64)
def tri_area(t):return np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)*.5
def crossing_segments(a,b):
 # Broadcast candidate corresponding triangles, test open segments against
 # closed opposite triangle. Threshold excludes endpoints touching exactly
 # (recorded separately through coplanar plane uncertainty).
 v0=b[:,0];e1=b[:,1]-v0;e2=b[:,2]-v0
 hit=np.zeros(len(a),dtype=bool)
 for k in range(3):
  origin=a[:,k];direction=a[:,(k+1)%3]-origin
  pvec=np.cross(direction,e2);det=np.sum(e1*pvec,axis=1)
  good=np.abs(det)>1e-10
  inv=np.divide(1.,det,out=np.zeros_like(det),where=good)
  tv=origin-v0;u=np.sum(tv*pvec,axis=1)*inv
  qvec=np.cross(tv,e1);v=np.sum(direction*qvec,axis=1)*inv
  t=np.sum(e2*qvec,axis=1)*inv
  hit|=good&(u>=-1e-7)&(v>=-1e-7)&(u+v<=1+1e-7)&(t>=-1e-7)&(t<=1+1e-7)
 return hit
def coplanar_uncertain(a,b):
 n=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);m=np.cross(b[:,1]-b[:,0],b[:,2]-b[:,0])
 n/=np.linalg.norm(n,axis=1)[:,None];m/=np.linalg.norm(m,axis=1)[:,None]
 parallel=np.abs(np.sum(n*m,axis=1))>.999999
 distance=np.max(np.abs(np.sum((b-a[:,0,None,:])*n[:,None,:],axis=2)),axis=1)
 # AABB overlapping, exact same plane but not necessarily overlapping
 # polygons: conservative hold; no false clean claim.
 return parallel&(distance<1e-6)
def detect(a,b):
 a=a[tri_area(a)>1e-10];b=b[tri_area(b)>1e-10]
 if not len(a) or not len(b):return {'crossings':0,'coplanar_uncertain':0,'broad_candidates':0}
 ac=a.mean(1);bc=b.mean(1);ar=np.max(np.linalg.norm(a-ac[:,None,:],axis=2),axis=1);br=np.max(np.linalg.norm(b-bc[:,None,:],axis=2),axis=1)
 tree=cKDTree(bc);groups=tree.query_ball_point(ac,ar+float(br.max())+1e-8)
 aa=[];bb=[]
 for i,ids in enumerate(groups):
  if not ids:continue
  ids=np.asarray(ids,dtype=int)
  mask=np.all(a[i].max(0)+1e-7>=b[ids].min(1),axis=1)&np.all(a[i].min(0)-1e-7<=b[ids].max(1),axis=1)
  ids=ids[mask]
  if len(ids):aa.extend([i]*len(ids));bb.extend(ids.tolist())
 if not aa:return {'crossings':0,'coplanar_uncertain':0,'broad_candidates':0}
 aa=np.asarray(aa);bb=np.asarray(bb);x=a[aa];y=b[bb]
 hit=crossing_segments(x,y)|crossing_segments(y,x)
 coplanar=coplanar_uncertain(x,y)
 return {'crossings':int(hit.sum()),'coplanar_uncertain':int(coplanar.sum()),'broad_candidates':len(aa)}
evidence=[]
for f,sample in enumerate(r['actual_frames']):
 frame=pose[f];assert np.isfinite(frame).all()
 apron=tris(frame,surfaces[-1]);result=[]
 for s in surfaces[:-1]:
  b=tris(frame,s);d=detect(apron,b)
  if d['crossings'] or d['coplanar_uncertain']:result.append({'slot':s['slot'],'role':s['role'],**d})
 evidence.append({'clip':sample['clip'],'phase':sample['phase'],'actual_pose_sha256':sample['actual_pose_sha256'],'contacts_or_uncertainty':result})
held=[x for x in evidence if x['contacts_or_uncertainty']]
report={'schema':'vc-r103-native-apron-sampled-collision/1','actual_native_log_sha256':sha(log),'actual_pose_data_sha256':sha(P),'actual_topology_sha256':sha(I),'sample_count':len(evidence),'sampled_triangle_crossings_or_coplanar_uncertainty':len(held),'sampled_pose_scope_pass':not held,'actual_motion_between_samples_verified':False,'actual_raster_verified':False,'visual_quality_admitted':False,'frames':evidence,'note':'Any sampled triangle crossing or potential coplanar contact holds; a clean result only covers exact sampled CPU-skinned poses, not continuous simulation, self collision, raster, or real phone.'}
out=D/'collision-receipt.json';out.write_text(json.dumps(report,indent=2)+'\n');print(out,sha(out),'HOLD' if held else 'SAMPLED POSES PASS, VISUAL HOLD')
sys.exit(1 if held else 0)
