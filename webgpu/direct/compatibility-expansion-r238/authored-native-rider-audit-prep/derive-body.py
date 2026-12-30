from pathlib import Path as P
import hashlib,json,struct,numpy as np
D=P(__file__).resolve().parent;W=D.parent;S=W/'vc-r69-startup-private-stage/assets/mounted-current';A=D/'art/native-r238-rider';A.mkdir(parents=True,exist_ok=False)
sha=lambda b:hashlib.sha256(b).hexdigest()
raw=(S/'rider0.glb').read_bytes();assert sha(raw)=='2af196b0bd7775c2480ba8a768876b9707c07766a9638fa2649224ae64078c7a'
n=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+n]);old=json.loads(raw[20:20+n]);old_bin=raw[28+n:]
def acc(i):
 a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']];dt={5126:'<f4',5121:'u1',5123:'<u2'}[a['componentType']]
 return np.frombuffer(old_bin,np.dtype(dt),offset=v.get('byteOffset',0)+a.get('byteOffset',0),count=a['count']*k).reshape(-1,k)
idx=acc(5).reshape(-1,3);joints=acc(3);weights=acc(4);pos=acc(0)
assert len(idx)==6199 and len(pos)==12346
ids=np.r_[3265:3423,6151:6199];mask=np.ones(len(idx),bool);mask[ids]=False;keep=idx[mask]
wv=np.unique(idx[ids]);kv=np.unique(keep)
assert len(keep)==5993 and len(ids)==206 and not set(wv)&set(kv) and np.all(joints[wv,0]==10) and np.allclose(weights[wv,0],1,atol=1e-5)
# Retain every original POSITION/NORMAL/UV/JOINTS/WEIGHTS/texture/skin/clip
# byte. Replace only the used index accessor to a new appended buffer view,
# leaving original source index data as unreferenced archive bytes.
new_ix=keep.astype('<u2').tobytes();assert np.array_equal(np.frombuffer(new_ix,'<u2').reshape(-1,3),keep)
payload=old_bin+b'\0'*((-len(old_bin))%4);off=len(payload);payload+=new_ix;payload+=b'\0'*((-len(payload))%4)
g['bufferViews'].append({'buffer':0,'byteOffset':off,'byteLength':len(new_ix),'target':34963})
g['accessors'][5]['bufferView']=len(g['bufferViews'])-1;g['accessors'][5]['count']=len(keep)*3
if 'min' in g['accessors'][5]:g['accessors'][5]['min']=[int(keep.min())]
if 'max' in g['accessors'][5]:g['accessors'][5]['max']=[int(keep.max())]
g['buffers'][0]['byteLength']=len(payload)
assert all(g[k]==old[k] for k in ['nodes','meshes','materials','images','textures','skins','animations','scenes','samplers'])
assert g['accessors'][:5]==old['accessors'][:5] and g['accessors'][6:]==old['accessors'][6:]
assert g['bufferViews'][:-1]==old['bufferViews'] and payload[:len(old_bin)]==old_bin
j=json.dumps(g,separators=(',',':')).encode();j+=b' '*((-len(j))%4)
out=struct.pack('<III',0x46546c67,2,20+len(j)+8+len(payload))+struct.pack('<II',len(j),0x4e4f534a)+j+struct.pack('<II',len(payload),0x004e4942)+payload
p=A/'warden-rider-body-only.glb';p.write_bytes(out)
# Calculate exact former rigid source weapon axis reference to native hand.
q=pos[np.unique(idx[6151:])];d=np.sum((q[:,None,:]-q[None,:,:])**2,axis=2);i,j=np.unravel_index(np.argmax(d),d.shape);x,z=q[i],q[j];axis=(z-x)/np.linalg.norm(z-x)
n=g['nodes'];parents={c:i for i,a in enumerate(n) for c in a.get('children',[])};i=5;origin=np.zeros(3)
while i in parents:origin+=n[i].get('translation',[0,0,0]);i=parents[i]
rad=float(np.linalg.norm(origin-x-axis*np.dot(origin-x,axis)))
report={'schema':'vc-r238-exact-original-rider-body-only-source/1','original_current_role_sha256':sha(raw),'original_source_artist':'Vinish.dev','original_model':'https://vinish-models.pages.dev/knights/man-at-arms.glb','creator_page':'https://vinish.dev/free-3d-models/knights','license':'CC BY4.0','license_url':'https://creativecommons.org/licenses/by/4.0/','original_authorized_role_license_closure_sha256':sha((S/'MOUNTED-SOURCE-LICENSE-CLOSURE.json').read_bytes()),'original_native_rider_credits_sha256':sha((S/'ORIGINAL-NATIVE-RIDER-CREDITS.txt').read_bytes()),'modification':'Remove exactly 206 disconnected rigid right-hand weapon triangles from rendered index stream for use with original native lance. All other source vertices, normals, UV, weights, skin, animation clips, material and original texture arrays unchanged. No new mesh anatomy or authored seated clip. Original unused index bytes retained as archive in glTF bin.','original_triangles':6199,'rendered_body_triangles':5993,'removed_triangle_ranges_inclusive':[[3265,3422],[6151,6198]],'retained_vertex_count':int(len(pos)),'removed_weapon_vertex_count':int(len(wv)),'weapon_body_vertices_disjoint':True,'all_removed_weapon_vertices_rigid_right_hand':True,'skin_joint_count':17,'all_original_nonindex_buffer_bytes_unchanged':True,'source_old_index_bytes_retained':True,'source_original_former_weapon_axis_in_source_hand_rest':axis.tolist(),'source_original_former_weapon_axis_distance_to_joint':rad,'native_scale_589_radial_offset':rad*.589,'native_lance_shaft_radius_from_original_source':.017,'original_former_weapon_axis_align_still_requires_actual_native_hand_visual_contact':True,'output_sha256':sha(out),'output_bytes':len(out),'actual_import':False,'actual_runtime':False,'actual_raster':False,'public':False}
(A/'R238-RIDER-BODY-SOURCE-PROVENANCE.json').write_text(json.dumps(report,indent=2)+'\n')
(A/'ORIGINAL-NATIVE-RIDER-CREDITS.txt').write_bytes((S/'ORIGINAL-NATIVE-RIDER-CREDITS.txt').read_bytes())
(A/'MOUNTED-SOURCE-LICENSE-CLOSURE.json').write_bytes((S/'MOUNTED-SOURCE-LICENSE-CLOSURE.json').read_bytes())
print(sha(out),len(out),rad*.589)
