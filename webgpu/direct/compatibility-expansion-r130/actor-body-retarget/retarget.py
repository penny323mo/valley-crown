"""Source-only anatomical retarget pilot. No Godot or browser execution."""
from audit import *
from scipy.spatial.transform import Rotation as Rot
import sys
D=Path(__file__).resolve().parent
S= P/'frontier_units/spearman-role-art.glb'; DNR=P/'frontier_donor/man-at-arms.glb'
j,b,dh=load(DNR);t,tb,th=load(S)
assert dh=='bfb7b378f58570a6fc6cbc8c41f45e7937f88dff9e734e25a84f53def3a97468'
assert th=='3fcaa584746aab8b6819324c23cd0cf63d6e4f85dd03a3d32f3d3b6492ae59ef'
def skeleton(j,b):
 s=j['skins'][0];names=[j['nodes'][k]['name'] for k in s['joints']];inv=acc(j,b,s['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1);return names,np.linalg.inv(inv),inv
names,src,s_inv=skeleton(j,b);tn,tar,t_inv=skeleton(t,tb)
mapping=[1,2,4,5,6,8,9,10,13,14,15,17,18,19,21,22,23]
assert len(names)==17 and len(tn)==25
assert [tn[i] for i in mapping]==['pelvis','spine_01','spine_03','neck_01','Head','upperarm_l','lowerarm_l','hand_l','upperarm_r','lowerarm_r','hand_r','thigh_l','calf_l','foot_l','thigh_r','calf_r','foot_r']
# Source rest A-pose to native T-pose alignment from actual corresponding
# segment endpoints, with only longitudinal scaling to match bone length.
# Head/torso/hips use translation and limited direction alignment; hands
# use inherited forearm rotation because original donor fingers excluded.
children={0:1,1:2,2:3,3:4,5:6,6:7,8:9,9:10,11:12,12:13,14:15,15:16}
parent_axis={7:6,10:9}
M=[]
for i,k in enumerate(mapping):
 a=src[i,:3,3];target=tar[k,:3,3]
 mat=np.eye(3)
 if i in children:
  q=children[i];u=src[q,:3,3]-a;v=tar[mapping[q],:3,3]-target
  ua=u/np.linalg.norm(u);va=v/np.linalg.norm(v)
  axis=np.cross(ua,va);dot=np.clip(ua@va,-1,1)
  R=Rot.from_rotvec(axis/np.linalg.norm(axis)*np.arccos(dot)).as_matrix() if np.linalg.norm(axis)>1e-8 else np.eye(3)
  stretch=np.linalg.norm(v)/np.linalg.norm(u)
  # Shoulder and arm use actual wrist alignment; torso is modest relative
  # repositioning, no broad squashing. Direction transforms keep unit scale
  # for cross-section; source torso segment weights distribute smoothly.
  if i in [5,6,8,9,11,12,14,15]:mat=R@(np.eye(3)+(stretch-1)*np.outer(ua,ua))
  else:mat=R 
 elif i in parent_axis:mat=M[parent_axis[i]][:3,:3].copy()
 out=np.eye(4);out[:3,:3]=mat;out[:3,3]=target-mat@a;M.append(out)
M=np.asarray(M)
pr=j['meshes'][0]['primitives'][0];d={k:acc(j,b,v) for k,v in pr['attributes'].items()};ix=acc(j,b,pr['indices']).reshape(-1,3)
comps=components(d['POSITION'],ix)
# Fixed original disconnected component IDs, full component identity and
# exact source ownership. Exclude donor sword, scabbard and hands/fingers.
exclude={3547,3265,509,3423,3479,3375,6151,1094,3367,3535,829,719,881,771}
assert exclude.issubset({int(c.min()) for c in comps})
excluded=[c for c in comps if int(c.min()) in exclude]
included=[c for c in comps if int(c.min()) not in exclude]
x=np.sort(np.concatenate(included));excluded_x=np.sort(np.concatenate(excluded));assert len(x)+len(excluded_x)==len(ix)
iold=np.unique(ix[x].ravel());remap=np.full(len(d['POSITION']),-1,dtype=np.int32);remap[iold]=np.arange(len(iold));faces=remap[ix[x]]
P0=d['POSITION'][iold].astype(np.float64);N0=d['NORMAL'][iold];U=d['TEXCOORD_0'][iold];B0=d['JOINTS_0'][iold];W=d['WEIGHTS_0'][iold].astype(np.float64)
assert np.max(np.abs(W.sum(1)-1))<.001
weights=W/W.sum(1)[:,None]
mat=M[B0]
trans=(np.einsum('nkij,nj->nki',mat[:,:,:3,:3],P0)+mat[:,:,:3,3])
P1=np.einsum('nk,nki->ni',weights,trans)
normal_mats=np.linalg.inv(mat[:,:,:3,:3]).transpose(0,1,3,2)
N=np.einsum('nk,nki->ni',weights,np.einsum('nkij,nj->nki',normal_mats,N0));N/=np.linalg.norm(N,axis=1)[:,None]
B=np.asarray(mapping)[B0].astype(np.int32)
assert np.min(B)>=0 and np.max(B)<25 and np.isfinite(P1).all() and np.isfinite(N).all()
# Compute triangle edge-length/rest area deformation from exact original.
def edges(P,F):
 V=P[F];return np.linalg.norm(V[:,[1,2,0]]-V[:,[0,1,2]],axis=2)
def summary(x):
 return [float(z) for z in np.percentile(x,[0,1,5,50,95,99,100])]
E0=edges(P0,faces);E1=edges(P1,faces);good=E0>1e-5
ratio=E1[good]/E0[good]
print('new donor',len(faces),'tris',len(P1),'verts','bounds',P1.min(0),P1.max(0),'edge ratios',summary(ratio))
assert P1[:,1].min()>-.035 and P1[:,1].max()<1.95
# Native current hand/weapon candidates identified from actual original
# source components. Runtime filters actual old mesh using source-specific
# geometric predicates and exact Skin, then compares offline counts.
def retained(j,b):
 rows=[]
 for slot,pr in enumerate(j['meshes'][0]['primitives']):
  d={k:acc(j,b,v) for k,v in pr['attributes'].items()};ix=acc(j,b,pr['indices']).reshape(-1,3)
  dominant=d['JOINTS_0'][np.arange(len(d['POSITION'])),np.argmax(d['WEIGHTS_0'],axis=1)]
  p=d['POSITION'];prop=np.isin(dominant,[11,16])
  # Native authentic board removed in FrontGuard before binding. Keep only
  # native spear/shield prop triangles that still exist then; original
  # hand skin consists exact x>=.66 within palm region y/z; include hands
  # with lowerarm blend if their geometric component remains at wrist.
  palm=(np.abs(p[:,0])>=.659)&(p[:,1]>=1.34)&(p[:,1]<=1.51)&(np.abs(p[:,2])<.16)&np.isin(dominant,[9,10,14,15])
  board=dominant==11;isboard=board[ix].all(1)
  chosen=(prop|palm)[ix].all(1)&~isboard
  # Report exact prior mesh removal but don't regenerate previous board.
  origkeep=(prop|palm)[ix].all(1)
  rows.append({'slot':slot,'keep_after_frontguard':int(chosen.sum()),'keep_before_frontguard':int(origkeep.sum()),'board_removed':int(isboard.sum()),'native_triangles':len(ix),'retained_old_spear_triangles':int((dominant[ix]==16).all(1).sum()),'retained_hand_triangles':int(palm[ix].all(1).sum())})
 return rows
natives={}
for name in ['spearman-role-art.glb','spearman.glb']:
 q,qb,qh=load(P/'frontier_units'/name);n,rest,inv=skeleton(q,qb)
 assert n==tn and np.max(np.abs(inv-t_inv))<1e-7
 natives[name]={'source_sha':qh,'retained_rows':retained(q,qb)}
print(natives)
# Evaluate sampled exact native animation pose through its original skin
# matrices. No synthetic animation, exact source STEP tracks.
node_parent={}
for a,node in enumerate(t['nodes']):
 for c in node.get('children',[]):node_parent[c]=a
joint_nodes=t['skins'][0]['joints'];node_set=set(joint_nodes)
def mat_trs(n):
 mat=np.eye(4);mat[:3,:3]=Rot.from_quat(n.get('rotation',[0.,0.,0.,1.])).as_matrix()@np.diag(n.get('scale',[1.,1.,1.]));mat[:3,3]=n.get('translation',[0.,0.,0.]);return mat
def posed(glob):
 return np.einsum('nij,njk->nik',glob,t_inv)
def get_global(local):
 out={}
 def g(n):
  if n not in out:
   parent=node_parent.get(n)
   out[n]=g(parent)@local[n] if parent in node_set else local[n]
  return out[n]
 return np.stack([g(n) for n in joint_nodes])
actual_rest=get_global({n:mat_trs(t['nodes'][n]) for n in joint_nodes})
assert np.max(np.abs(actual_rest-tar))<.001
def skin(pos,B,W,Q):
 q=Q[B];return np.einsum('nk,nki->ni',W,np.einsum('nkij,nj->nki',q[:,:,:3,:3],pos)+q[:,:,:3,3])
clip_receipts=[]
for a in t['animations']:
 tracks=[]
 for c in a['channels']:
  sampler=a['samplers'][c['sampler']];targets=c['target'];ts=acc(t,tb,sampler['input']).ravel();vals=acc(t,tb,sampler['output']);interp=sampler.get('interpolation','LINEAR');assert interp in ['STEP','LINEAR']
  tracks.append((targets['node'],targets['path'],ts,vals,interp))
 end=max(x[2][-1] for x in tracks);samples=np.unique(np.concatenate([x[2] for x in tracks])); samples=np.sort(np.r_[samples,(samples[1:]+samples[:-1])*.5])
 allrat=[];ext=[];max_gap=0
 for now in samples:
  nodes={n:{k:t['nodes'][n][k] for k in ['translation','rotation','scale'] if k in t['nodes'][n]} for n in joint_nodes}
  for n,path,ts,vals,interp in tracks:
   i=max(0,np.searchsorted(ts,now,side='right')-1)
   if interp=='STEP' or i>=len(ts)-1 or now<=ts[i]:value=vals[i]
   else:
    k=float((now-ts[i])/(ts[i+1]-ts[i]))
    if path=='rotation':
     from scipy.spatial.transform import Slerp
     value=Slerp([0.,1.],Rot.from_quat(vals[i:i+2]))([k]).as_quat()[0]
    else:value=(1-k)*vals[i]+k*vals[i+1]
   nodes[n][path]=value
  Q=posed(get_global({n:mat_trs(x) for n,x in nodes.items()}))
  p=skin(P1,B,weights,Q)
  assert np.isfinite(p).all()
  E=edges(p,faces);good1=E1>1e-5;rat=E[good1]/E1[good1];allrat.append(summary(rat))
  ext.append([p.min(0).tolist(),p.max(0).tolist()])
 allrat=np.asarray(allrat);ext=np.asarray(ext)
 clip_receipts.append({'clip':a['name'],'source_step_frames':len(samples),'seconds':float(end),'min_edge_ratio_percentiles':allrat.min(0).tolist(),'max_edge_ratio_percentiles':allrat.max(0).tolist(),'actual_source_pose_bounds':[ext[:,0].min(0).tolist(),ext[:,1].max(0).tolist()]})
print(json.dumps(clip_receipts,indent=2))
# Native source glTF CCW to Godot CW. Retain original UV0/weights source and
# normal direction transformed; no fabricated UV or image.
raw=D/'overlay/art/native-r130-actor-body/man-at-arms-skinned-body.bin'
raw.parent.mkdir(parents=True,exist_ok=True)
# Original atlas contains many exact constant-color UV triangles. Split
# those from genuine nondegenerate textured triangles; no fake tangent
# normal detail on steel swatches. UV0 and donor topology unchanged.
A=P1[faces];UV=U[faces];e1=A[:,1]-A[:,0];e2=A[:,2]-A[:,0];du1=UV[:,1]-UV[:,0];du2=UV[:,2]-UV[:,0]
det=du1[:,0]*du2[:,1]-du1[:,1]*du2[:,0];uvvalid=np.abs(det)>1e-10
S=np.zeros_like(P1);T=np.zeros_like(P1)
sdir=(e1[uvvalid]*du2[uvvalid,1,None]-e2[uvvalid]*du1[uvvalid,1,None])/det[uvvalid,None]
tdir=(e2[uvvalid]*du1[uvvalid,0,None]-e1[uvvalid]*du2[uvvalid,0,None])/det[uvvalid,None]
for side in range(3):
 np.add.at(S,faces[uvvalid,side],sdir);np.add.at(T,faces[uvvalid,side],tdir)
S-=N*np.sum(S*N,axis=1)[:,None];nS=np.linalg.norm(S,axis=1)
# Unused vertices in constant-only draw do not sample normal. Provide
# orthogonal placeholder tangent so complete array has no zero vectors.
bad=nS<1e-9
axis=np.zeros_like(N[bad]);axis[:,0]=1.;switch=np.abs(N[bad,0])>.8;axis[switch,0]=0.;axis[switch,1]=1.
S[bad]=np.cross(N[bad],axis);nS=np.linalg.norm(S,axis=1)
S/=nS[:,None];hand=np.where(np.sum(np.cross(N,S)*T,axis=1)<0.,-1.,1.)
tang=np.column_stack([S,hand])
CW_tex=faces[uvvalid][:,[0,2,1]].astype('<u4');CW_constant=faces[~uvvalid][:,[0,2,1]].astype('<u4')
raw.write_bytes(b'VCRIG130'+struct.pack('<III',len(P1),CW_tex.size,CW_constant.size)+P1.astype('<f4').tobytes()+N.astype('<f4').tobytes()+U.astype('<f4').tobytes()+tang.astype('<f4').tobytes()+B.astype('<i4').tobytes()+weights.astype('<f4').tobytes()+CW_tex.tobytes()+CW_constant.tobytes())
r={'schema':'vc-r130-source-authored-body-retarget/1','donor_source_sha256':dh,'source_license':'Vinish.Dev Man-at-Arms CC BY4.0 existing game LOD, original 512 PBR atlas; no source HD claim','target_sources':natives,'target_joint_names':tn,'target_joint_rest_origins':tar[:,:3,3].tolist(),'donor_joint_names':names,'target_bind_indices':mapping,'source_components_included':[{'first':int(c.min()),'triangles':len(c)} for c in included],'source_components_excluded':[{'first':int(c.min()),'triangles':len(c)} for c in excluded],'triangles':len(faces),'textured_triangles_with_original_uv_normal':len(CW_tex),'constant_or_degenerate_uv_triangles_no_normal':len(CW_constant),'vertices':len(P1),'rest_aabb':[P1.min(0).tolist(),P1.max(0).tolist()],'rest_edge_ratio_percentiles':summary(ratio),'source_actual_animation_skin_samples':clip_receipts,'source_asset':{'file':raw.name,'sha256':hashlib.sha256(raw.read_bytes()).hexdigest(),'bytes':raw.stat().st_size},'actual_runtime':False,'actual_raster':False}
(D/'source-proof.json').write_text(json.dumps(r,indent=2)+'\n')
