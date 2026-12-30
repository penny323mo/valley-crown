from pathlib import Path
import json,hashlib,struct,copy
import numpy as np
from PIL import Image
D=Path(__file__).resolve().parent;P=D.parent/'vc-r253-integrated-private-source/project';F=P/'art/native-r219-mounted/original-author-horse-lod1.glb'
sha=lambda b:hashlib.sha256(b).hexdigest()
raw=F.read_bytes();assert sha(raw)=='50289db2b257cb0f9f433f69e39444f48c62969bc09332fafd7049468d65ae70'
n=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+n]);old=copy.deepcopy(g);b=raw[28+n:];payload=bytearray(b)
def acc(i):
 a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
 return np.frombuffer(b,dtype={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']],offset=v.get('byteOffset',0)+a.get('byteOffset',0),count=a['count']*k).reshape(-1,k)
def add(data,typ,target,ctype,bounds=False):
 payload.extend(b'\0'*((-len(payload))%4));off=len(payload);x=data.tobytes();payload.extend(x)
 view=len(g['bufferViews']);g['bufferViews'].append({'buffer':0,'byteOffset':off,'byteLength':len(x),'target':target})
 a={'bufferView':view,'componentType':ctype,'count':len(data),'type':typ}
 if bounds:a['min']=data.min(axis=0).tolist();a['max']=data.max(axis=0).tolist()
 g['accessors'].append(a);return len(g['accessors'])-1
rows=[]
for slot,tile in [(1,.16),(2,.40)]:
 prim=g['meshes'][0]['primitives'][slot]; source=copy.deepcopy(prim);a=prim['attributes'];p=acc(a['POSITION']);norm=acc(a['NORMAL']);uv=acc(a['TEXCOORD_0']);j=acc(a['JOINTS_0']);w=acc(a['WEIGHTS_0']);ix=acc(prim['indices']).reshape(-1,3)
 assert np.all(uv==[0,1]);assert len(ix)==(240 if slot==1 else 868)
 assert np.max(abs(np.linalg.norm(norm,axis=1)-1.))<1e-5
 # Choose signed dominant geometric face axis, orthogonal plane projection.
 # Share exact source vertex only within the same signed-axis chart;
 # duplicate at chart boundaries preserving all authored position/normal/
 # skin corner values. No new silhouette, face, skin influence or clip.
 pp=p[ix];face=np.cross(pp[:,1]-pp[:,0],pp[:,2]-pp[:,0]);flen=np.linalg.norm(face,axis=1);assert flen.min()>1e-9
 ax=np.argmax(abs(face),axis=1);sg=np.sign(face[np.arange(len(face)),ax]).astype(int)
 used={};src=[];newuv=[];tans=[];newix=[];axes=np.eye(3)
 for k,tri in enumerate(ix):
  aidx=int(ax[k]);s=int(sg[k]);U=axes[(aidx+1)%3];V=axes[(aidx+2)%3]*s
  row=[]
  for i in tri:
   key=(int(i),aidx,s)
   if key not in used:
    used[key]=len(src);src.append(int(i));newuv.append([p[i]@U*.62/tile,p[i]@V*.62/tile])
    nn=norm[i].astype(np.float64);nn/=np.linalg.norm(nn);t=U-(U@nn)*nn;ln=np.linalg.norm(t)
    # If smoothed corner normal exactly parallel to projected U, derive
    # orthogonal tangent from V. Sign chosen from V/source normal.
    if ln<1e-5:t=np.cross(V,nn);ln=np.linalg.norm(t)
    assert ln>.00001;t/=ln
    handed=1. if np.cross(nn,t)@V>=0. else -1.;tans.append([*t,handed])
   row.append(used[key])
  newix.append(row)
 src=np.array(src);newix=np.array(newix,dtype='<u2');newuv=np.array(newuv,dtype='<f4');tans=np.array(tans,dtype='<f4')
 assert np.array_equal(src[newix],ix)
 assert np.array_equal(p[src][newix],p[ix]) and np.array_equal(norm[src][newix],norm[ix]) and np.array_equal(j[src][newix],j[ix]) and np.array_equal(w[src][newix],w[ix])
 t=newuv[newix];du=t[:,1]-t[:,0];dv=t[:,2]-t[:,0];det=du[:,0]*dv[:,1]-du[:,1]*dv[:,0]
 assert abs(det).min()>1e-9
 assert np.max(abs((norm[src]*tans[:,:3]).sum(1)))<1e-5
 newa={}
 for key,array,typ,ctype,bounds in [('POSITION',p[src],'VEC3',5126,True),('NORMAL',norm[src],'VEC3',5126,False),('TEXCOORD_0',newuv,'VEC2',5126,False),('JOINTS_0',j[src],'VEC4',g['accessors'][a['JOINTS_0']]['componentType'],False),('WEIGHTS_0',w[src],'VEC4',5126,False),('TANGENT',tans,'VEC4',5126,False)]:
  newa[key]=add(array,typ,34962,ctype,bounds)
 prim['attributes']=newa;prim['indices']=add(newix.reshape(-1,1),'SCALAR',34963,5123,True)
 rows.append({'role':g['materials'][slot]['name'],'slot':slot,'tris':len(ix),'original_vertices':len(p),'chart_vertices':len(src),'exact_per_triangle_position_normal_skin_weight_identity':True,'source_UV0_constant_0_1_all_faces':True,'new_nondegenerate_UV_min_abs_det':float(abs(det).min()),'new_UV_sha256':sha(newuv.tobytes()),'new_tangent_sha256':sha(tans.tobytes()),'source_chart_axis_face_counts':np.bincount(ax,minlength=3).tolist(),'design_tile_actor_units':tile,'original_native_mount_scale':.62,'actual_world_scale_verified':False})
for slot in [0,3,4]:assert g['meshes'][0]['primitives'][slot]==old['meshes'][0]['primitives'][slot]
assert all(g[k]==old[k] for k in ['nodes','materials','skins','animations','images','textures','samplers','scenes'])
assert payload[:len(b)]==b
payload.extend(b'\0'*((-len(payload))%4));g['buffers'][0]['byteLength']=len(payload)
j=json.dumps(g,separators=(',',':')).encode();j+=b' '*((-len(j))%4)
out=struct.pack('<III',0x46546c67,2,28+len(j)+len(payload))+struct.pack('<II',len(j),0x4e4f534a)+j+struct.pack('<II',len(payload),0x004e4942)+payload
G=D/'original-author-horse-tack-material-charts.glb';G.write_bytes(out)
maps={}
for role,files in {'cloth':[P/'art/native-r145-woven'/x for x in ['Fabric019_2K-JPG_Color.jpg.bin','Fabric019_2K-JPG_NormalGL.jpg.bin','Fabric019_2K-JPG_Roughness.jpg.bin']], 'leather':[P/'art/native-r115-worker-clothing/brown_leather_albedo_2k.jpg.bin',P/'art/native-r133-actor-leather/brown_leather_nor_gl_2k.jpg.bin',P/'art/native-r133-actor-leather/brown_leather_rough_2k.jpg.bin']}.items():
 maps[role]={}
 for key,f in zip(['color','normal','rough'],files):
  im=Image.open(f);assert im.size==(2048,2048)
  x={'path':str(f.relative_to(P)),'sha256':sha(f.read_bytes()),'bytes':f.stat().st_size,'actual_source_pixels':[2048,2048]}
  if key=='color':
   srgb=np.asarray(im.convert('RGB'),dtype=np.float32)/255.;rgb=np.where(srgb<=.04045,srgb/12.92,((srgb+.055)/1.055)**2.4)
   y=rgb@np.array([.2126,.7152,.0722],dtype=np.float32);x['median_linear_luminance']=float(np.median(y))
  maps[role][key]=x
report={'schema':'vc-r259-native-horse-tack-original-material-chart-source/1','actual_r253_import_receipt_sha256':sha((P.parent/'actual-import-receipt.json').read_bytes()),'exact_original_horse_sha256':sha(raw),'exact_original_horse_helper_sha256':sha((P/'frontier_r219_native_horse_detail.gd').read_bytes()),'horse_coat_8808_tris_and_3_original_2k_maps_unchanged':True,'horse_wood_steel_original_constant_material_roles_unchanged':True,'original_model_56_bone_skin_socket_clips_and_scene_unchanged':True,'actual_original_tack_roles':rows,'existing_original_map_donors':maps,'candidate_glb_sha256':sha(out),'candidate_glb_bytes':len(out),'increment_bytes_over_original':len(out)-len(raw),'original_source_payload_all_bytes_retained':True,'new_texture_bytes_embedded':False,'actual_import':False,'actual_pose':False,'actual_render':False,'actual_material_bound':False,'public':False}
(D/'source-receipt.json').write_text(json.dumps(report,indent=2)+'\n')
print('candidate',sha(out),len(out),'roles',rows,'median',{k:v['color']['median_linear_luminance'] for k,v in maps.items()})
