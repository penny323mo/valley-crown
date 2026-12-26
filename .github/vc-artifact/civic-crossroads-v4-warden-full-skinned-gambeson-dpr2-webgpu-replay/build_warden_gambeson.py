#!/usr/bin/env python3
"""Private original Warden fitted torso shell and skinned split surcoat. Authoritative existing original infantry rig/skin/face/weapon/stance remain unchanged; no game logic."""
from pathlib import Path
import argparse,json,struct,math,hashlib,runpy
import numpy as np
H=lambda x:hashlib.sha256(x).hexdigest()
SOURCE='6bf2b4d3dc0a4346f74b9b9a13031dd8cf4ab2cc8124e7a150b804a4938871bb'
def build(raw):
 assert H(raw)==SOURCE
 n=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+n]);orig=json.loads(raw[20:20+n]);B=bytearray(raw[28+n:]);prior=bytes(B)
 assert g['nodes'][31]['mesh']==2 and g['nodes'][8]['name']=='spine_03' and 31 in g['nodes'][8]['children'] and g['nodes'][29]['mesh']==0 and g['nodes'][29]['skin']==0
 assert len(g['skins'][0]['joints'])==25 and g['materials'][3]['name']=='VC_ACTUAL_GEAR_FAMILY_NORMALIZED'
 jids=g['skins'][0]['joints'];pelvis=jids.index(5);spine=jids.index(6);left=jids.index(21);right=jids.index(25)
 def A(ai):
  a=g['accessors'][ai];v=g['bufferViews'][a['bufferView']];dt={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']];k={'SCALAR':1,'VEC3':3,'VEC4':4,'VEC2':2,'MAT4':16}[a['type']]
  return np.frombuffer(prior,dtype=dt,count=a['count']*k,offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k)
 def add(arr,kind,ct,target,position=False):
  while len(B)%4:B.append(0)
  off=len(B);bb=arr.tobytes();B.extend(bb);vi=len(g['bufferViews']);g['bufferViews'].append({'buffer':0,'byteOffset':off,'byteLength':len(bb),'target':target});a={'bufferView':vi,'componentType':ct,'count':len(arr),'type':kind}
  if position:a.update(min=arr.min(0).tolist(),max=arr.max(0).tolist())
  idx=len(g['accessors']);g['accessors'].append(a);return idx
 class Mesh:
  def __init__(self):self.P=[];self.C=[];self.I=[];self.J=[];self.W=[]
  def v(self,p,c,j=None,w=None):
   i=len(self.P);self.P.append(p);self.C.append(c)
   if j is not None:self.J.append(j);self.W.append(w)
   return i
  def quad(self,a,b,c,d,flip=False):
   self.I.extend([a,c,b,a,d,c] if flip else [a,b,c,a,c,d])
  def finish(self,skin=False):
   p=np.array(self.P,dtype='<f4');c=np.array(self.C,dtype='<f4');ix=np.array(self.I,dtype='<u2');norm=np.zeros_like(p)
   for j in ix.reshape(-1,3):
    v=np.cross(p[j[1]]-p[j[0]],p[j[2]]-p[j[0]]);assert np.linalg.norm(v)>1e-9
    norm[j]+=v
   lens=np.linalg.norm(norm,axis=1);assert (lens>0).all();norm=(norm/lens[:,None]).astype('<f4')
   attr={'POSITION':add(p,'VEC3',5126,34962,True),'NORMAL':add(norm,'VEC3',5126,34962),'COLOR_0':add(c,'VEC4',5126,34962)}
   if skin:
    J=np.array(self.J,dtype='<u2');W=np.array(self.W,dtype='<f4');assert J.shape==W.shape==(len(p),4) and np.all(J<25) and np.max(np.abs(W.sum(1)-1))<1e-6
    attr.update(JOINTS_0=add(J,'VEC4',5123,34962),WEIGHTS_0=add(W,'VEC4',5126,34962))
   return {'attributes':attr,'indices':add(ix,'SCALAR',5123,34963),'material':3,'mode':4},p,ix
 cloth=(.075,.125,.175,.14);cloth2=(.11,.17,.22,.149);leather=(.17,.100,.052,.55);metal=(.34,.37,.39,.93);edge=(.43,.46,.46,.93);dark=(.09,.085,.075,.55)
 # Rigid torso shell stays on original chest socket, not shoulders/hands.
 C=Mesh();N=24
 profile=[(-.285,.183,.171,-.015),(-.232,.185,.158,-.010),(-.158,.185,.153,-.010),(-.074,.202,.160,-.014),(.028,.221,.174,-.016),(.105,.227,.173,-.016),(.145,.218,.163,-.015)]
 rings=[]
 for k,(y,rx,rz,cz) in enumerate(profile):
  rings.append([C.v([rx*math.cos(2*math.pi*i/N),y,cz+rz*math.sin(2*math.pi*i/N)],cloth2 if (i//3)%2==0 else cloth)for i in range(N)])
 for a,b in zip(rings,rings[1:]):
  for i in range(N):j=(i+1)%N;C.quad(a[i],b[i],b[j],a[j])
 # Three physically overlapping broad upper chest panels, only front torso,
 # broad matte color breaks instead of toy solid silver. Protective layers
 # remain decorative presentation, no weapon or combat changes.
 for y0,y1,rx0,rx1,rz0,rz1 in [(-.115,-.025,.202,.214,.175,.182),(-.038,.052,.214,.232,.179,.191),(.041,.134,.232,.234,.188,.187)]:
  a=[];b=[]
  for j in range(13):
   ang=math.pi*.14+math.pi*.72*j/12
   a.append(C.v([rx0*math.cos(ang),y0,-.012+rz0*math.sin(ang)],edge))
   b.append(C.v([rx1*math.cos(ang),y1,-.012+rz1*math.sin(ang)],metal))
  for i in range(12):C.quad(a[i],b[i],b[i+1],a[i+1])
 # Full waist belt contrast and physical narrow lower rim, same one draw.
 for y0,y1,rx,rz,cz,col in [(-.252,-.206,.193,.170,-.012,leather),(-.267,-.252,.190,.169,-.012,dark),(.132,.153,.22,.166,-.015,leather)]:
  a=[C.v([rx*math.cos(2*math.pi*i/N),y0,cz+rz*math.sin(2*math.pi*i/N)],col)for i in range(N)]
  b=[C.v([rx*math.cos(2*math.pi*i/N),y1,cz+rz*math.sin(2*math.pi*i/N)],col)for i in range(N)]
  for i in range(N):j=(i+1)%N;C.quad(a[i],b[i],b[j],a[j])
 # Restrained original belt clasp, not insignia; front +Z.
 for a,b,c,d in [[[-.046,-.245,.166],[.046,-.245,.166],[.046,-.211,.166],[-.046,-.211,.166]],[[-.046,-.245,.166],[-.046,-.211,.166],[-.046,-.211,.179],[-.046,-.245,.179]]]:
  ids=[C.v(q,edge)for q in [a,b,c,d]];C.quad(*ids)
 # Move authored chest garment into the original skin rest space. Exact original
 # source vertex weights are interpolated in bind space; no new skeleton or clips.
 base=orig['meshes'][0]['primitives'][0]['attributes'];v=A(base['POSITION']);j=A(base['JOINTS_0']);w=A(base['WEIGHTS_0']);ib=A(g['skins'][0]['inverseBindMatrices']);m=ib[jids.index(8)].reshape(4,4).T
 x,y,z,qw=g['nodes'][31]['rotation'];rot=np.array([[1-2*(y*y+z*z),2*(x*y-z*qw),2*(x*z+y*qw)],[2*(x*y+z*qw),1-2*(x*x+z*z),2*(y*z-x*qw)],[2*(x*z-y*qw),2*(y*z+x*qw),1-2*(x*x+y*y)]])
 chest_local=np.array(C.P);mesh_rest=(np.linalg.inv(m)@np.c_[chest_local@rot.T,np.ones(len(chest_local))].T).T[:,:3]
 torso_j=[jids.index(x) for x in [5,6,7,8,11,16]]
 allowed=np.where(np.sum(np.where(np.isin(j,torso_j),w,0),axis=1)>.68)[0]
 assert len(allowed)>500
 anchors=[];C.P=mesh_rest.tolist()
 for p in mesh_rest:
  d=np.linalg.norm(v[allowed]-p,axis=1);pick=allowed[np.argsort(d)[:6]];coef=1/np.maximum(np.linalg.norm(v[pick]-p,axis=1),.012)**2;coef/=coef.sum()
  weights=np.zeros(25)
  for vi,cf in zip(pick,coef):
   for joint,weight in zip(j[vi],w[vi]):weights[int(joint)]+=float(cf*weight)
  top=np.argsort(-weights)[:4];ww=weights[top]/weights[top].sum()
  C.J.append(top.tolist());C.W.append(ww.tolist());anchors.append({'vertices':pick.tolist(),'weights':coef.tolist()})
 nch=len(C.P);ntri_chest=len(C.I)//3
 # Separate skinned split skirt four panels with native pelvis and thigh
 # weight blend; actual original skin joints/animation remain untouched.
 S=Mesh()
 for panel in range(4):
  start=panel*math.pi/2+.065;end=(panel+1)*math.pi/2-.065
  layers=[]
  for k,(y,rx,rz,cz,weight) in enumerate([(1.092,.176,.179,-.027,0),(1.006,.190,.184,-.027,.16),(.909,.210,.195,-.026,.36),(.825,.222,.202,-.025,.48)]):
   row=[]
   for i in range(9):
    a=start+(end-start)*i/8;x=rx*math.cos(a);z=cz+rz*math.sin(a);fold=1+.025*math.cos(i*math.pi)
    thigh=left if x>=0 else right
    w=[1-weight-.1*(1-k/3),.1*(1-k/3),weight,0.]
    col=cloth2 if i in (0,8) else (cloth if i%2 else (.095,.145,.19,.14))
    if k==3:col=leather if i in (0,8) else (.16,.20,.225,.149)
    row.append(S.v([x*fold,y,z*fold],col,[pelvis,spine,thigh,0],w))
   layers.append(row)
  for a,b in zip(layers,layers[1:]):
   for i in range(8):S.quad(a[i],b[i],b[i+1],a[i+1],True)
 # Combine into one source gear-family skinned primitive, retiring only old rigid
 # gear node's mesh binding. Original node, transforms, source mesh and source
 # animation channels remain intact; gameplay/native authority unchanged.
 off=len(C.P);C.P+=S.P;C.C+=S.C;C.J+=S.J;C.W+=S.W;C.I.extend(i+off for i in S.I)
 garment,allp,alli=C.finish(True)
 assert g['meshes'][2]['primitives'][0]['material']==3 and g['accessors'][g['meshes'][2]['primitives'][0]['indices']]['count']==864
 assert all(ch['target']['node']!=31 for a in g['animations']for ch in a['channels'])
 del g['nodes'][31]['mesh']
 g['meshes'][0]['primitives'].append(garment)
 # Existing shield rim only: steel darker than edge highlight and honest
 # physically matte material. Existing shape, face pixels, crest, UV unchanged.
 plate=g['materials'][4];assert plate['name']=='Plate'
 plate['pbrMetallicRoughness']['baseColorFactor']=[.285,.315,.33,1.]
 plate['pbrMetallicRoughness']['metallicFactor']=.32;plate['pbrMetallicRoughness']['roughnessFactor']=.76
 assert all(g[k]==orig[k] for k in ['skins','animations','scenes','textures','samplers','images']) and all(n==orig['nodes'][i] for i,n in enumerate(g['nodes']) if i!=31) and {**g['nodes'][31],'mesh':2}==orig['nodes'][31]
 assert g['meshes'][0]['primitives'][:2]==orig['meshes'][0]['primitives']
 assert all(g['meshes'][i]==orig['meshes'][i] for i in range(len(g['meshes']))if i!=0)
 assert all(g['materials'][i]==orig['materials'][i] for i in range(len(g['materials']))if i!=4) and bytes(B[:len(prior)])==prior
 # Verify actual torso bind-pose core envelope excluding shoulder extremes.
 base=orig['meshes'][0]['primitives'][0]['attributes'];v=A(base['POSITION']);j=A(base['JOINTS_0']);w=A(base['WEIGHTS_0']);ib=A(g['skins'][0]['inverseBindMatrices']);m=ib[jids.index(8)].reshape(4,4).T
 sel=np.sum(np.where(np.isin(j,[jids.index(x) for x in [5,6,7,8]]),w,0),axis=1)>.7
 P=(m@np.c_[v[sel],np.ones(sel.sum())].T).T[:,:3]
 x,y,z,qw=g['nodes'][31]['rotation'];rot=np.array([[1-2*(y*y+z*z),2*(x*y-z*qw),2*(x*z+y*qw)],[2*(x*y+z*qw),1-2*(x*x+z*z),2*(y*z-x*qw)],[2*(x*z-y*qw),2*(y*z+x*qw),1-2*(x*x+y*y)]])
 P=P@rot;core=P[(P[:,1]>-.27)&(P[:,1]<.115)];pr=np.array(profile);r=[np.interp(core[:,1],pr[:,0],pr[:,k])for k in (1,2,3)];ellipse=(core[:,0]/r[0])**2+((core[:,2]-r[2])/r[1])**2
 # Conservative fit: core surface points within curved shell, with small tolerated
 # source geometric overlap at original seams. Actual animation and visual QA still required.
 assert ellipse.max()<1.20,(ellipse.max(),(ellipse>1).sum())
 while len(B)%4:B.append(0)
 g['buffers'][0]['byteLength']=len(B);j=json.dumps(g,separators=(',',':'),ensure_ascii=False).encode();j+=b' '*(-len(j)%4)
 final=struct.pack('<4sII',b'glTF',2,28+len(j)+len(B))+struct.pack('<II',len(j),0x4e4f534a)+j+struct.pack('<II',len(B),0x004e4942)+B
 global FIT_PROOF
 FIT_PROOF={'chest_local':chest_local,'chest_anchors':anchors,'chest_vertex_count':nch,'chest_base_ring_indices':rings,'chest_source_profile':profile}
 return final,{'schema':'vc-private-original-warden-articulated-gambeson-source/1','source_sha256':SOURCE,'candidate_sha256':H(final),'candidate_bytes':len(final),'old_chest_triangles':288,'new_chest_triangles':ntri_chest,'new_skinned_skirt_triangles':len(S.I)//3,'new_skin_weighted_garment_triangles':len(alli)//3,'old_rigid_gear_binding_retired':True,'extra_draws':0,'original_skin_joints':25,'original_clips':[x['name']for x in g['animations']],'chest_local_bounds':[chest_local.min(0).tolist(),chest_local.max(0).tolist()],'skirt_bind_bounds':[allp[nch:].min(0).tolist(),allp[nch:].max(0).tolist()],'chest_weight_anchor_source_vertices':len(allowed),'chest_vertices':nch,'actual_original_torso_core_source_vertices':len(core),'actual_torso_shell_ellipse_max':float(ellipse.max()),'actual_torso_shell_core_vertices_inside':int((ellipse<=1).sum()),'original_face_weapon_shield_geometry_and_body_skin_exact':True,'original_helmet_candidate_exact':True,'original_binary_prefix_exact':True,'actual_animation_fit_pass':False,'actual_webgpu_visual_pass':False,'public':False}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('original',type=Path);p.add_argument('helm_generator',type=Path);p.add_argument('--output',type=Path);a=p.parse_args();raw=runpy.run_path(str(a.helm_generator))['build'](a.original.read_bytes())[0];b,r=build(raw);print(json.dumps(r,sort_keys=True,indent=2))
 if a.output:a.output.write_bytes(b)
