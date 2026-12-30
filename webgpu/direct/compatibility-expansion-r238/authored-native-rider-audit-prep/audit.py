from pathlib import Path
import json,struct,hashlib,io
import numpy as np
from scipy.spatial.transform import Rotation as R
from PIL import Image
D=Path(__file__).resolve().parent;W=D.parent;S=W/'vc-r69-startup-private-stage/assets/mounted-current';P=W/'vc-r229-integrated-private-source/project'
sha=lambda x:hashlib.sha256(x).hexdigest()
def load(p):
 b=p.read_bytes();n=struct.unpack_from('<I',b,12)[0];return json.loads(b[20:20+n]),b[28+n:]
g,b=load(S/'rider0.glb');assert sha((S/'rider0.glb').read_bytes())=='2af196b0bd7775c2480ba8a768876b9707c07766a9638fa2649224ae64078c7a'
def acc(i):
 a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']];dt={5126:'<f4',5121:'u1',5123:'<u2'}[a['componentType']]
 x=np.frombuffer(b,np.dtype(dt),offset=v.get('byteOffset',0)+a.get('byteOffset',0),count=a['count']*k)
 return x.reshape(-1,k).copy()
pos,norm,uv,joints,weights,idx,ib=[acc(i) for i in range(7)];idx=idx.reshape(-1,3)
assert len(idx)==6199 and len(pos)==12346
weapon=np.r_[3265:3423,6151:6199];keep=np.setdiff1d(np.arange(len(idx)),weapon);wv=np.unique(idx[weapon]);kv=np.unique(idx[keep])
assert len(keep)==5993 and np.all(joints[wv,0]==10) and np.allclose(weights[wv,0],1,atol=1e-5)
assert not set(wv)&set(kv),'weapon/body connected vertex'
nodes=g['nodes'];names={n['name']:i for i,n in enumerate(nodes)};js=g['skins'][0]['joints'];parents={c:i for i,n in enumerate(nodes) for c in n.get('children',[])}
def local(n):
 m=np.eye(4);m[:3,:3]=R.from_quat(n.get('rotation',[0,0,0,1])).as_matrix()@np.diag(n.get('scale',[1,1,1]));m[:3,3]=n.get('translation',[0,0,0]);return m
loc=[local(n) for n in nodes];loc[19]=np.eye(4)
def worlds(loc):
 out={}
 def go(i):
  if i not in out:out[i]=(go(parents[i])@loc[i]) if i in parents else loc[i]
  return out[i]
 for i in range(len(loc)):go(i)
 return out
rest=worlds(loc);invs=ib.reshape(-1,4,4).transpose(0,2,1)
P4=np.c_[pos,np.ones(len(pos))]
# Skin original source bind: actual inverse bind matrices after removing only parent .78 presentation scale.
bind_mats=np.stack([rest[j]@inv for j,inv in zip(js,invs)])
bind=np.sum(np.einsum('nkij,nj->nki',bind_mats[joints],P4)*weights[...,None],axis=1)
bind_err=float(np.max(np.linalg.norm(bind[:,:3]-pos,axis=1)))
assert bind_err<.001,bind_err
# Derive model source image and active material path evidence.
maps=[]
for i,im in enumerate(g['images']):
 v=g['bufferViews'][im['bufferView']];raw=b[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']]
 x=Image.open(io.BytesIO(raw));maps.append({'name':im['name'],'size':list(x.size),'raw_sha256':sha(raw),'active_material_reference':i in [0,2,3]})
# Calculate native rider local target envelope from exact code, not a fabricated gameplay observation.
# Source forward +Z -> native -Z, source anatomical R becomes +X.
YPI=R.from_euler('y',np.pi).as_matrix()
def world_native(m,scale,pelvis):
 out=np.eye(4);out[:3,:3]=YPI@m[:3,:3]*scale;out[:3,3]=YPI@(m[:3,3]-rest[names['Hips']][:3,3])*scale+pelvis;return out
def native_pos(n,scale,pelvis,locals_):
 return world_native(worlds(locals_)[names[n]],scale,pelvis)[:3,3]
def set_world_rot(locals_,n,rot_native,scale,pelvis):
 i=names[n];ws=worlds(locals_);parent=world_native(ws[parents[i]],scale,pelvis)[:3,:3]/scale
 locals_[i][:3,:3]=np.linalg.inv(parent)@rot_native
def point_bone(locals_,n,nextn,target,scale,pelvis):
 a=native_pos(n,scale,pelvis,locals_);b=native_pos(nextn,scale,pelvis,locals_)
 old=(b-a)/np.linalg.norm(b-a);new=(target-a)/np.linalg.norm(target-a)
 cross=np.cross(old,new);dot=np.clip(old@new,-1,1)
 if np.linalg.norm(cross)<1e-9:
  delta=np.eye(3) if dot>0 else R.from_rotvec(np.pi*np.cross(old,[1,0,0])/np.linalg.norm(np.cross(old,[1,0,0]))).as_matrix()
 else:delta=R.from_rotvec(cross/np.linalg.norm(cross)*np.arccos(dot)).as_matrix()
 current=world_native(worlds(locals_)[names[n]],scale,pelvis)[:3,:3]/scale
 set_world_rot(locals_,n,delta@current,scale,pelvis)
def solve(locals_,n,m,e,target,bend,scale,pelvis):
 a=native_pos(n,scale,pelvis,locals_);mid=native_pos(m,scale,pelvis,locals_);end=native_pos(e,scale,pelvis,locals_)
 l1=np.linalg.norm(mid-a);l2=np.linalg.norm(end-mid);d0=target-a;d=np.linalg.norm(d0)
 if not abs(l1-l2)+.001<d<l1+l2-.001:return None
 ax=d0/d;h=(l1*l1-l2*l2+d*d)/(2*d);v=bend-ax*(bend@ax)
 if np.linalg.norm(v)<1e-6:return None
 knee=a+ax*h+v/np.linalg.norm(v)*np.sqrt(max(0,l1*l1-h*h))
 point_bone(locals_,n,m,knee,scale,pelvis);point_bone(locals_,m,e,target,scale,pelvis)
 err=np.linalg.norm(native_pos(e,scale,pelvis,locals_)-target)
 return float(err)
def skinned(locals_,scale,pelvis):
 ws=worlds(locals_)
 mats=np.stack([ws[j]@inv for j,inv in zip(js,invs)])
 out=np.sum(np.einsum('nkij,nj->nki',mats[joints],P4)*weights[...,None],axis=1)[:,:3]
 return (YPI@(out-rest[names['Hips']][:3,3]).T).T*scale+pelvis
def trial(scale,pelvis,thrust):
 target_r=np.array([.160+.015*thrust,.159-.020*thrust,-.286-.159*thrust]);target_l=np.array([-.132,.160,-.282])
 for ang in np.arange(0,66,1):
  q=[x.copy() for x in loc]
  # Lean only source spine, not old native grip or rider-root transforms.
  q[names['Spine']][:3,:3]=R.from_euler('x',np.deg2rad(ang)).as_matrix()@q[names['Spine']][:3,:3]
  arms={}
  # Actual model source R anatomical side -> native positive X after YPI.
  for side,t,sign in [('R',target_r,1),('L',target_l,-1)]:
   r=solve(q,'UpperArm_'+side,'LowerArm_'+side,'Hand_'+side,t,np.array([sign,-.5,0]),scale,pelvis)
   if r is not None:arms[side]=r
  if len(arms)!=2:continue
  feet={}
  for side,sign in [('R',1),('L',-1)]:
   # Prior exact authored stirrup ring sole center in mounted socket:
   # native .62 scaling + original horse YPI. Keep actual published source
   # center target; model source bone joint is offset from physical foot sole.
   source=skinned(q,scale,pelvis);ids=np.where(np.sum(np.where(joints==js.index(names['Foot_'+side]),weights,0),axis=1)>=.4)[0]
   oldfoot=native_pos('Foot_'+side,scale,pelvis,q)
   sole_offset=oldfoot[1]-np.min(source[ids,1])
   foot=np.array([sign*.29919237*.62,(.89163536-1.57760138)*.62+sole_offset+.004,-.0025*.62])
   foot_world_rotation=world_native(worlds(q)[names['Foot_'+side]],scale,pelvis)[:3,:3]/scale
   f=solve(q,'UpperLeg_'+side,'LowerLeg_'+side,'Foot_'+side,foot,np.array([sign,0,-.13]),scale,pelvis)
   if f is None:break
   set_world_rot(q,'Foot_'+side,foot_world_rotation,scale,pelvis)
   out=skinned(q,scale,pelvis);sole=np.min(out[ids,1]);feet[side]={'joint_error':f,'sole_height_error':float(abs(sole-((.89163536-1.57760138)*.62+.004)))}
  if len(feet)!=2:continue
  out=skinned(q,scale,pelvis)[kv]
  return {'source_lean_deg':int(ang),'right_hand_joint_error':arms['R'],'left_hand_joint_error':arms['L'],'foot_contact':feet,'bounds_min':out.min(0).tolist(),'bounds_max':out.max(0).tolist()}
 return None
trials=[]
for scale in [.50,.52,.54,.56,.589]:
 for py in [.025,.04,.055]:
  pelvis=np.array([0.,py,-.012])
  rows=[trial(scale,pelvis,float(t)) for t in np.linspace(0,1,11)]
  trials.append({'net_source_scale':scale,'native_pelvis_target':pelvis.tolist(),'qualified_count':sum(r is not None for r in rows),'max_source_lean_deg':max([r['source_lean_deg'] for r in rows if r] or [-1]),'samples':rows})
report={'schema':'vc-r238-authored-rider-offline-source-fit-audit/1','source_sha':sha((S/'rider0.glb').read_bytes()),'source_licence':'Vinish.dev CC BY4.0 exact previous native role derivative; no protected source','source_triangles':6199,'remaining_body_triangles':len(keep),'disconnected_weapon_triangles':len(weapon),'weapon_all_vertices_exclusively_rigid_right_hand':True,'weapon_and_body_vertex_sets_disjoint':True,'source_joint_count':len(js),'source_clips':[x['name'] for x in g['animations']],'no_authored_seated_clip':True,'exact_source_skin_bind_max_error':bind_err,'source_textures':maps,'source_model_role_transform_scale':.78,'source_prior_web_pose_retarg_sha256':sha((W/'vc-r69-startup-private-stage/runtime/current-public-safe-mounted-role.mjs').read_bytes()),'source_native_procedural_mount_sha256':sha((P/'frontier_mount.gd').read_bytes()),'source_current_native_horse_sha256':sha((P/'frontier_r219_native_horse_detail.gd').read_bytes()),'native_exact_source_grip_envelope_only':True,'trials':trials,'actual_runtime':False}
(D/'source-fit-audit.json').write_text(json.dumps(report,indent=2)+'\n')
print('bind',bind_err,'weapon',len(weapon),'maps',maps)
for r in trials:print(r['net_source_scale'],r['native_pelvis_target'][1],r['qualified_count'],r['max_source_lean_deg'])
