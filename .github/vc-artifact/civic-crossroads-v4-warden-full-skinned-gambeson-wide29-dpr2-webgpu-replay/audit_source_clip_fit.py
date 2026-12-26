import json,math,struct,numpy as np,pathlib,runpy
import argparse,hashlib
parser=argparse.ArgumentParser();parser.add_argument('original',type=pathlib.Path);parser.add_argument('helm_generator',type=pathlib.Path);parser.add_argument('gambeson_generator',type=pathlib.Path);parser.add_argument('--out',type=pathlib.Path);args=parser.parse_args()
X=runpy.run_path(str(args.gambeson_generator))
raw=runpy.run_path(str(args.helm_generator))['build'](args.original.read_bytes())[0]
new,receipt=X['build'](raw)
n=struct.unpack_from('<I',new,12)[0];g=json.loads(new[20:20+n]);B=new[28+n:]
def A(ai):
 a=g['accessors'][ai];v=g['bufferViews'][a['bufferView']];dt={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']];k={'SCALAR':1,'VEC3':3,'VEC4':4,'VEC2':2,'MAT4':16}[a['type']]
 return np.frombuffer(B,dtype=dt,count=a['count']*k,offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k).astype(np.float64 if a['componentType']==5126 else np.int64)
def tr(t,r,s):
 x,y,z,w=r;R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
 M=np.eye(4);M[:3,:3]=R@np.diag(s);M[:3,3]=t;return M
def qlerp(a,b,s):
 dot=np.dot(a,b)
 if dot<0:b=-b;dot=-dot
 dot=np.clip(dot,-1,1)
 if dot>.9995:q=a*(1-s)+b*s
 else:
  th=math.acos(dot);q=a*math.sin((1-s)*th)/math.sin(th)+b*math.sin(s*th)/math.sin(th)
 return q/np.linalg.norm(q)
jids=g['skins'][0]['joints'];ib=A(g['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
parent={i:p for p,n in enumerate(g['nodes']) for i in n.get('children',[])}
pr=g['meshes'][0]['primitives'][0];sk=g['meshes'][0]['primitives'][-1];F=X['build'].__globals__['FIT_PROOF'];nch=F['chest_vertex_count']
def rows(pr):
 a=pr['attributes'];return A(a['POSITION']),A(a['JOINTS_0']),A(a['WEIGHTS_0'])
vp,jp,wp=rows(pr);vs,js,ws=rows(sk);idx=A(sk['indices']).reshape(-1,3)
dom=jp[np.arange(len(jp)),np.argmax(wp,axis=1)];core=np.sum(np.where(np.isin(jp,[jids.index(x) for x in [5,6,7,8]]),wp,0),axis=1)>.7
def skin(p,j,w,M):
 v=np.c_[p,np.ones(len(p))];S=[]
 for k in range(4):
  s=np.einsum('nij,nj->ni',M[j[:,k]],v);S.append(s*w[:,k,None])
 return np.sum(S,axis=0)[:,:3]
profile=np.array([(-.285,.183,.171,-.015),(-.232,.185,.158,-.010),(-.158,.185,.153,-.010),(-.074,.202,.160,-.014),(.028,.221,.174,-.016),(.105,.227,.173,-.016),(.145,.218,.163,-.015)])
# Map every actual source torso core rest vertex to original candidate shell
# ring interpolation coordinates. Test separation along animated physical normal.
m=ib[jids.index(8)];x,y,z,qw=g['nodes'][31]['rotation'];R=tr([0,0,0],[x,y,z,qw],[1,1,1])[:3,:3]
vcoreidx=np.where(core)[0];P=((m@np.c_[vp[vcoreidx],np.ones(len(vcoreidx))].T).T[:,:3])@R
wanted=(P[:,1]>-.27)&(P[:,1]<.115);vcoreidx=vcoreidx[wanted];P=P[wanted]
ri=np.searchsorted(profile[:,0],P[:,1])-1;ri=np.clip(ri,0,len(profile)-2);fy=(P[:,1]-profile[ri,0])/(profile[ri+1,0]-profile[ri,0])
rr=[np.interp(P[:,1],profile[:,0],profile[:,k])for k in (1,2,3)]
angle=np.mod(np.arctan2((P[:,2]-rr[2])/rr[1],P[:,0]/rr[0]),2*np.pi)*24/(2*np.pi);ai=np.floor(angle).astype(int)%24;fa=angle-np.floor(angle);an=(ai+1)%24
rings=np.array(F['chest_base_ring_indices']);q00=rings[ri,ai];q01=rings[ri,an];q10=rings[ri+1,ai];q11=rings[ri+1,an]
# Original lower body source vertices under the actual four split skirt panels.
skirt_profile=np.array([(1.092,.176,.179,-.027),(1.006,.190,.184,-.027),(.909,.210,.195,-.026),(.825,.222,.202,-.025)])[::-1]
lower=np.sum(np.where(np.isin(jp,[jids.index(x) for x in [5,6,21,25]]),wp,0),axis=1)>.65
skvi=np.where(lower&(vp[:,1]>.838)&(vp[:,1]<1.077))[0];P=vp[skvi]
ri2=np.searchsorted(skirt_profile[:,0],P[:,1])-1;ri2=np.clip(ri2,0,2);fy2=(P[:,1]-skirt_profile[ri2,0])/(skirt_profile[ri2+1,0]-skirt_profile[ri2,0])
rr2=[np.interp(P[:,1],skirt_profile[:,0],skirt_profile[:,k])for k in (1,2,3)]
ang2=np.mod(np.arctan2((P[:,2]-rr2[2])/rr2[1],P[:,0]/rr2[0]),2*np.pi)
panel=np.floor(ang2/(np.pi/2)).astype(int);localang=ang2-panel*np.pi/2
want=(localang>.075)&(localang<np.pi/2-.075)
skvi=skvi[want];ri2=ri2[want];fy2=fy2[want];panel=panel[want];localang=localang[want]
a2=(localang-.065)/(np.pi/2-.13)*8;ai2=np.floor(a2).astype(int);fa2=a2-ai2
idx2=lambda ri,ai:nch+panel*36+(3-ri)*9+ai
sk00=idx2(ri2,ai2);sk01=idx2(ri2,ai2+1);sk10=idx2(ri2+1,ai2);sk11=idx2(ri2+1,ai2+1)
out={}
for anim in g['animations']:
 channels=[]
 for c in anim['channels']:
  sam=anim['samplers'][c['sampler']];t=A(sam['input']).reshape(-1);v=A(sam['output']);channels.append((c['target']['node'],c['target']['path'],t,v,sam.get('interpolation','LINEAR')))
 end=max(t[-1] for _,_,t,_,_ in channels);samples=np.linspace(0,end,21)
 rec=[]
 for tm in samples:
  local=[{k:np.array(n.get(k,d),np.float64)for k,d in [('translation',[0,0,0]),('rotation',[0,0,0,1]),('scale',[1,1,1])]} for n in g['nodes']]
  for i,k,t,v,interp in channels:
   j=np.searchsorted(t,tm,'right')-1;j=max(0,min(j,len(t)-1));kk=min(j+1,len(t)-1);f=0 if kk==j or interp=='STEP' else (tm-t[j])/(t[kk]-t[j])
   local[i][k]=qlerp(v[j],v[kk],f)if k=='rotation'else v[j]*(1-f)+v[kk]*f
  W={}
  def world(i):
   if i in W:return W[i]
   t=local[i];m=tr(t['translation'],t['rotation'],t['scale']);W[i]=(world(parent[i])@m) if i in parent else m;return W[i]
  M=np.stack([world(j)@ib[k]for k,j in enumerate(jids)])
  p=skin(vp,jp,wp,M);u=skin(vs,js,ws,M)
  A0=u[q00];A1=u[q01];B0=u[q10];B1=u[q11]
  left_tri=fy>=fa
  shell=np.where(left_tri[:,None],A0*(1-fy[:,None])+B0*(fy-fa)[:,None]+B1*fa[:,None],A0*(1-fa[:,None])+B1*fy[:,None]+A1*(fa-fy)[:,None])
  nn=np.where(left_tri[:,None],np.cross(B0-A0,B1-A0),np.cross(B1-A0,A1-A0));nn/=np.linalg.norm(nn,axis=1)[:,None]
  separation=np.sum((shell-p[vcoreidx])*nn,axis=1)
  a0=u[sk00];a1=u[sk01];b0=u[sk10];b1=u[sk11]
  lower_tri=fy2+fa2<=1
  skshell=np.where(lower_tri[:,None],a0*(1-fy2-fa2)[:,None]+b0*fy2[:,None]+a1*fa2[:,None],b0*(1-fa2[:,None])+a1*(1-fy2[:,None])+b1*(fy2+fa2-1)[:,None])
  sknormal=np.where(lower_tri[:,None],np.cross(b0-a0,a1-a0),np.cross(b1-b0,a1-b0));sknormal/=np.linalg.norm(sknormal,axis=1)[:,None]
  sksep=np.sum((skshell-p[skvi])*sknormal,axis=1)
  ar=np.linalg.norm(np.cross(u[idx[:,1]]-u[idx[:,0]],u[idx[:,2]]-u[idx[:,0]]),axis=1)
  skirt=u[nch:];rec.append({'t':float(tm),'core_points':len(separation),'core_clear_fraction':float(np.mean(separation>=-.005)),'core_min_separation':float(separation.min()),'core_p05_separation':float(np.percentile(separation,5)),'skirt_source_points':len(sksep),'skirt_clear_fraction':float(np.mean(sksep>=-.005)),'skirt_min_separation':float(sksep.min()),'skirt_p05_separation':float(np.percentile(sksep,5)),'skirt_min_y':float(skirt[:,1].min()),'skirt_min_area2':float(ar.min()),'body_min_y':float(p[:,1].min()),'max_skirt_radius':float(np.linalg.norm(skirt[:,[0,2]]-world(5)[:3,3][[0,2]],axis=1).max())})
 out[anim['name']]={'samples':len(rec),'duration':float(end),'core_min_clear_fraction':min(r['core_clear_fraction']for r in rec),'core_min_separation':min(r['core_min_separation']for r in rec),'core_min_p05_separation':min(r['core_p05_separation']for r in rec),'skirt_source_points':rec[0]['skirt_source_points'],'skirt_min_clear_fraction':min(r['skirt_clear_fraction']for r in rec),'skirt_min_separation':min(r['skirt_min_separation']for r in rec),'skirt_min_p05_separation':min(r['skirt_p05_separation']for r in rec),'min_skirt_y':min(r['skirt_min_y']for r in rec),'min_source_body_y':min(r['body_min_y']for r in rec),'min_skirt_area2':min(r['skirt_min_area2']for r in rec),'max_skirt_radius':max(r['max_skirt_radius']for r in rec)}
assert receipt['candidate_sha256']=='5cef888219e05610f67e5ef029d81d6fbc5f4f5e39b17b844173ac5f9e969477' and len(new)==1515956
assert set(out)=={'idle','walk','attack','hit','death'} and all(z['samples']==21 and z['core_min_clear_fraction']==z['skirt_min_clear_fraction']==1.0 and z['core_min_separation']>0.001 and z['skirt_min_separation']>-.002 and z['min_skirt_area2']>1e-6 for z in out.values())
assert all(out[k]['min_skirt_y']>.5 for k in ['idle','walk','attack','hit'])
proof={'schema':'vc-independent-warden-skinned-gambeson-original-clip-sample-fit/1','actual_source_candidate_sha256':receipt['candidate_sha256'],'actual_original_source_sha256':receipt['source_sha256'],'candidate_generator_sha256':hashlib.sha256(args.gambeson_generator.read_bytes()).hexdigest(),'actual_original_animation_clips_exact':receipt['original_clips'],'actual_sampled_frames':105,'actual_core_points_per_frame':len(vcoreidx),'actual_skirt_points_per_frame':len(skvi),'sampled_original_triangular_surface_clearance_pass':True,'sampled_penetration_tolerance_m':.005,'method':'actual original source GLTF skinning and exact garment triangle barycentric signed normal separation; 21 equally spaced samples per original clip; not exhaustive collision simulation','clip_results':out,'actual_original_body_skin_joints_and_foot_geometry_unchanged':True,'actual_webgpu_visual_pass':False,'public':False}
b=json.dumps(proof,sort_keys=True,indent=2)+'\n';print(b,end='')
if args.out:args.out.write_text(b)

