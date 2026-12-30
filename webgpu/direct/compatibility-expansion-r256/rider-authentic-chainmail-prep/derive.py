from pathlib import Path
import hashlib,json,struct,io,copy
import numpy as np
from PIL import Image
D=Path(__file__).resolve().parent; W=D.parent;P=W/'vc-r253-integrated-private-source/project'
R=W/'vc-r238-authored-native-rider-audit-prep/art/native-r238-rider'
sha=lambda b:hashlib.sha256(b).hexdigest()
def gl(f):
 raw=f.read_bytes(); n=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+n]);return raw,g,raw[28+n:]
def acc(g,d,i):
 a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
 return np.frombuffer(d,dtype={5126:'<f4',5123:'<u2',5121:'u1'}[a['componentType']],offset=v.get('byteOffset',0)+a.get('byteOffset',0),count=a['count']*k).reshape(-1,k)
def image(g,d,i):
 x=g['bufferViews'][g['images'][i]['bufferView']];return np.asarray(Image.open(io.BytesIO(d[x.get('byteOffset',0):x.get('byteOffset',0)+x['byteLength']])).convert('RGB'))
sr,g,b=gl(R/'warden-rider-body-only.glb');orig,og,ob=gl(P/'art/frontier_donor/man-at-arms.glb')
assert sha(sr)=='ccc9a788d52d7df647839b5eade88b84899f850ad123cb2727b16779ae84bf96'
assert sha(orig)=='bfb7b378f58570a6fc6cbc8c41f45e7937f88dff9e734e25a84f53def3a97468'
for i in range(5): assert acc(g,b,i).tobytes()==acc(og,ob,i).tobytes()
uv=acc(g,b,2); pos=acc(g,b,0); idx=acc(g,b,5).reshape(-1,3); ori=acc(og,ob,5).reshape(-1,3)
assert np.array_equal(idx, np.delete(ori,np.r_[3265:3423,6151:6199],axis=0))
q=uv*512.;v=((q[:,0]>=386)&(q[:,0]<=510)&(q[:,1]>=130)&(q[:,1]<=254))
m=v[idx].all(axis=1);om=v[ori].all(axis=1);mail=idx[m];keep=idx[~m]
assert len(mail)==672 and len(keep)==5321 and np.array_equal(mail,ori[om])
t=uv[mail];det=(t[:,1,0]-t[:,0,0])*(t[:,2,1]-t[:,0,1])-(t[:,1,1]-t[:,0,1])*(t[:,2,0]-t[:,0,0]);assert abs(det).min()>1e-10
# Exact source role collar atlas including filtering guard is unchanged in
# Warden recolor. No assumption of globally same dye.
base=image(og,ob,1);warden=image(g,b,3)
roi=np.s_[130:255,386:511]
assert np.array_equal(base[roi],warden[roi])
assert not np.array_equal(base,warden)
for role,x0,x1,y0,y1 in [('leather',386,510,2,126),('woven',130,254,258,382)]:
 a=(q[:,0]>=x0)&(q[:,0]<=x1)&(q[:,1]>=y0)&(q[:,1]<=y1);print(role,int(a[idx].all(axis=1).sum()))
# Native R140 calibrated tile .08700494 metres; actual original raw rider
# rest geometry net .589 in actor units, not the deformed R130 body.
# Same edge-median metric on exact resident role triangles, no claims of
# official physical source dimensions or animated world UV density.
p=pos[mail]*.589
dpos=np.linalg.norm(np.roll(p,1,axis=1)-p,axis=2);duv=np.linalg.norm(np.roll(t*4.,1,axis=1)-t*4.,axis=2)
valid=(dpos>1e-7)&(duv>1e-9)
ratio=np.median(duv[valid]/dpos[valid]);scale=(1/.08700494)/ratio
uv2=((uv*4.)-np.array([3.,1.],dtype=np.float32))[:,[1,0]];uv2[:,0]*=-1;uv2=(uv2*scale).astype('<f4')
assert np.isfinite(uv2).all()
old=copy.deepcopy(g);payload=bytearray(b)
def append(data,target,kind,ctype,count,minmax=None):
 payload.extend(b'\0'*((-len(payload))%4));offset=len(payload);payload.extend(data)
 view=len(g['bufferViews']);g['bufferViews'].append({'buffer':0,'byteOffset':offset,'byteLength':len(data),'target':target})
 a={'bufferView':view,'componentType':ctype,'count':count,'type':kind}
 if minmax:a['min'],a['max']=minmax
 g['accessors'].append(a);return len(g['accessors'])-1
def ix(x):
 a=x.astype('<u2');return append(a.tobytes(),34963,'SCALAR',5123,a.size,([int(a.min())],[int(a.max())]))
a0=ix(keep);a1=ix(mail);u2=append(uv2.tobytes(),34962,'VEC2',5126,len(uv2))
mat=copy.deepcopy(g['materials'][0]);mat['name']='R256 exact original chainmail role 672';g['materials'].append(mat)
prim=old['meshes'][0]['primitives'][0];oldrole=copy.deepcopy(prim);newrole=copy.deepcopy(prim)
oldrole['indices']=a0;newrole['indices']=a1;newrole['material']=1;newrole['attributes']['TEXCOORD_1']=u2
g['meshes'][0]['primitives']=[oldrole,newrole]
payload.extend(b'\0'*((-len(payload))%4));g['buffers'][0]['byteLength']=len(payload)
assert payload[:len(b)]==b
assert all(g[k]==old[k] for k in ['nodes','skins','animations','images','textures','samplers','scenes'])
assert g['accessors'][:len(old['accessors'])]==old['accessors']
assert g['bufferViews'][:len(old['bufferViews'])]==old['bufferViews']
j=json.dumps(g,separators=(',',':')).encode();j+=b' '*((-len(j))%4)
out=struct.pack('<III',0x46546c67,2,28+len(j)+len(payload))+struct.pack('<II',len(j),0x4e4f534a)+j+struct.pack('<II',len(payload),0x004e4942)+payload
f=D/'warden-rider-chainmail-role-source.glb';f.write_bytes(out)
donor_paths=[P/'art/native-r140-chainmail'/x for x in ['Chainmail004_2K-JPG_Color.jpg.bin','Chainmail004_2K-JPG_NormalGL.jpg.bin','Chainmail004_2K_Roughness-Metalness-Opacity.png.bin']]
maps=[]
for x in donor_paths:
 im=Image.open(x);assert im.size==(2048,2048);maps.append({'path':str(x.relative_to(P)),'sha256':sha(x.read_bytes()),'bytes':x.stat().st_size,'pixels':list(im.size)})
report={'schema':'vc-r256-exact-authored-rider-chainmail-role-source/1','r253_actual_import_receipt_sha256':sha((P.parent/'actual-import-receipt.json').read_bytes()),'original_r130_donor_sha256':sha(orig),'original_hidden_r238_body_sha256':sha(sr),'original_attributes_byte_equal_sha256':{str(i):sha(acc(g,b,i).tobytes()) for i in range(5)},'whole_original_geometry_indices_exact_after_disconnected_weapon_removal':True,'chainmail_index_stream_sha256':sha(mail.astype('<u2').tobytes()),'retained_wardens_other_role_index_stream_sha256':sha(keep.astype('<u2').tobytes()),'same_exact_672_source_faces_as_R140_atlas_semantic_guard':True,'chainmail_672_nondegenerate_min_uv_det':float(abs(det).min()),'same_decoded_Warden_original_vs_R130_guarded_atlas_region_386_510_130_254':True,'source_warden_changed_outside_region':True,'total_body_triangles':5993,'body_other_triangles':5321,'mail_triangles':672,'source_original_skin_joint_count':17,'source_old_skin_and_clip_data_byte_identical':True,'source_original_UV0_preserved':True,'source_original_normals_weights_preserved':True,'source_generated_UV2_role_only_sha256':sha(uv2.tobytes()),'candidate_original_role_UV2_scale':float(scale),'candidate_raw_rider_rest_net_actor_scale':.589,'candidate_original_rest_median_tile_uv_per_actor_m':float(ratio),'calibrated_tile_m_design_only':.08700494,'actual_world_or_animated_scale_verified':False,'same_r140_shader_sha256':sha((P/'frontier_r140_armored_chainmail_detail.gdshader').read_bytes()),'existing_true_2k_original_PBR_donors':maps,'output_candidate_glb_sha256':sha(out),'output_candidate_glb_bytes':len(out),'no_new_texture_bytes_embedded':True,'material_binding_not_in_GLB':True,'original_512_atlas_remaining_role_not_hd':True,'actual_runtime':False,'actual_import':False,'actual_material_bound':False,'actual_seated_pose':False,'public':False}
(D/'source-receipt.json').write_text(json.dumps(report,indent=2)+'\n')
print('role',len(mail),len(keep),'scale',scale,'ratio',ratio,'source',sha(out),'receipt',sha((D/'source-receipt.json').read_bytes()))
