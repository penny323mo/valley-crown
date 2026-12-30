from pathlib import Path
import hashlib,json,struct,math,numpy as np
R=Path('/workspace/scratch/539b1a9434de');D=Path(__file__).parent;P=R/'vc-r113-four-hd-staged-forest-private-source/project/art/native-r96-forest';REC=R/'vc-r113-native-only-browser-proof/receipt.json'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(REC)=='ada542f267f20c49fb3f8294cdea40704a90416cdcc280d6e14fd10797886dbb'
r=json.loads(REC.read_text());assert r['pass'] and r['actual_native_capture'] and r['screenshot']['qualified'];q=r['screenshot_pre_q'];view=q['readback']['native']['view'];assert view['orthographic_size']==19.5 and view['logical_rect']==[0,0,960,540] and q['nativeCanvas']['width']==960 and q['nativeCanvas']['height']==540
cam=np.array(view['basis'][:2],dtype=float);cam[1]*=-1;scale=540/view['orthographic_size'];basis=cam*scale
source={}
for role,fn,h in [('spruce','tevy-norway-spruce-lod1-standard.glb','2db9348a0eedf550fe8ed60bda8eeb54f40a048a13cff61ae682fed63fb2fbcd'),('beech','tevy-european-beech-lod2-standard.glb','3d28a208bbca7ef96b5033f4e8737f5320d9e8dd769560064033b44ed619605f')]:
 file=P/fn;assert sha(file)==h;data=file.read_bytes();assert data[:4]==b'glTF';n=struct.unpack_from('<I',data,12)[0];g=json.loads(data[20:20+n]);start=20+n+8
 def acc(i):
  a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];dt={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']];d=np.dtype(dt);k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];offs=start+v.get('byteOffset',0)+a.get('byteOffset',0);stride=v.get('byteStride',d.itemsize*k);x=np.ndarray((a['count'],k),dtype=d,buffer=data,offset=offs,strides=(stride,d.itemsize)).copy();return x.astype(float)/np.iinfo(d).max if a.get('normalized',False) and d.kind in 'ui' else x
 pts=[];leaf=None;tri_total=0
 for node in g['nodes']:
  assert not node.get('children') and not node.get('rotation') and not node.get('matrix');assert 'mesh' in node
  for pr in g['meshes'][node['mesh']]['primitives']:
   pos=acc(pr['attributes']['POSITION']).astype(float)*np.array(node.get('scale',[1,1,1]))+np.array(node.get('translation',[0,0,0]));pts.append(pos);ix=acc(pr['indices']).reshape(-1,3);tri_total+=len(ix)
   if g['materials'][pr['material']].get('alphaMode')=='MASK':
    assert leaf is None;uv=acc(pr['attributes']['TEXCOORD_0']);leaf=(pos[ix],uv[ix])
 assert leaf is not None;points=np.concatenate(pts);b=points.max(0)-points.min(0);source[role]=(leaf,b,h,tri_total)

def weighted_quant(x,w,q):
 idx=np.argsort(x);return float(np.interp(q,np.cumsum(w[idx])/w.sum(),x[idx]))
def stats(height):
 out={}
 for role in source:
  rows=[]
  for key in range(4):
   for k,kind in enumerate(['beech','beech','beech','beech','spruce']):
    if kind!=role:continue
    hfactor=[.92,.80,.86,.73,1.0][k];wfactor=[1.06,1.13,1.06,1.15,.99][k];(pos,uv),b,h,_=source[role]
    a=key*1.17+k*2.39996;c=math.cos(a);s=math.sin(a);rot=np.array([[c,0,s],[0,1,0],[-s,0,c]])@np.diag([wfactor,1,wfactor])*(height*hfactor/b[1]);xy=pos@rot.T@basis.T
    # For each actual authored triangle, local screen Jacobian to UV.
    screen=np.stack([xy[:,1]-xy[:,0],xy[:,2]-xy[:,0]],axis=2);tex=np.stack([uv[:,1]-uv[:,0],uv[:,2]-uv[:,0]],axis=2);area=np.abs(np.linalg.det(screen))*.5;good=area>1e-8
    jac=tex[good]@np.linalg.inv(screen[good]);sing=np.linalg.svd(jac,compute_uv=False);rho=np.maximum(np.linalg.norm(jac[:,:,0],axis=1),np.linalg.norm(jac[:,:,1],axis=1));iso=1/np.maximum(rho,1e-9);aniso4=1/np.maximum(np.maximum(sing[:,1],sing[:,0]/4),1e-9)
    w=area[good];sw=w.sum();rows.append((iso,aniso4,w,sw,len(ix) if False else int(good.sum())))
  report={}
  for name,i in [('isotropic_estimate',0),('idealized_4x_anisotropy_upper_detail_bound',1)]:
   x=np.concatenate([z[i] for z in rows]);w=np.concatenate([z[2] for z in rows]);report[name]={'projected_triangle_area_sum_not_unique_pixels':round(float(w.sum()),2),'area_weighted_mip_width_p10_median_p90':[round(weighted_quant(x,w,q),2) for q in [.1,.5,.9]],'area_weighted_share_width_le_4_8_16_32':{str(k):round(float(w[x<=k].sum()/w.sum()),5) for k in [4,8,16,32]},'area_weighted_share_width_lt_16':round(float(w[x<16].sum()/w.sum()),5)}
  report['source_mesh_full_height']=float(source[role][1][1]);report['source_triangle_count']=source[role][3];report['leaf_triangle_count']=len(source[role][0][0]);out[role]=report
 return out
q={'schema':'vc-r114-forest-projected-texture-footprint-source-estimate/1','actual_r113_browser_receipt_sha256':sha(REC),'actual_scene_camera':view,'actual_current_grove_rows':q['title']['native_environment']['actual_current_groves'],'native_height_range_sensitivity':['1.5 minimum code', '2.4 representative', '3.3 maximum rounded from 3.35 cap'],'camera_pixels_per_world_unit':scale,'source_geometry_sha256':{k:v[2] for k,v in source.items()},'height_estimates':{str(h):stats(h) for h in [1.5,2.4,3.3]},'scope':'exact converted glTF leaf triangles and UVs, native recipe rotations all four possible keys, actual R113 camera basis/witness; assumed grove height sensitivity (actual specific heights not in readback). Area weighted summed projected triangles includes overlap/occlusion/outside clip; not measured GPU LOD, derivatives/mip bias, anisotropy cap or unique raster/alpha visibility. No runtime or public.'}
f=D/'projected-footprint-audit.json';f.write_text(json.dumps(q,sort_keys=True,indent=2)+'\n');print(sha(f));print(json.dumps(q['height_estimates'],indent=2))
