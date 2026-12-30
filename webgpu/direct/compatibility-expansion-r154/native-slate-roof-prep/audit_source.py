import pathlib,struct,json,numpy as np,hashlib
from PIL import Image
P=pathlib.Path('/workspace/scratch/539b1a9434de/vc-r143-four-chainmail-ridge-private-source')
O=pathlib.Path(__file__).parent
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(P/'source-receipt.json')=='728b43489cfaf742f35ed6f027a6544f88157845c8de1c807da7434d1fc5e441'
assert sha(P/'actual-import-receipt.json')=='9561a34294aba33c3a9e3eea6f90ab9123c0fb375fcc93d662a72e9c2afd0ce4'
F=P/'project/frontier_r95_native_lead_roof.gd'
assert sha(F)=='2d2e43c7abc9e23b79e9af4e83ecc034923403619c45ea732ffe80f100ea58ac'
p=P/'project/art/native-r76-title/tevy-castle-keep-lod1-standard.glb';assert sha(p)=='111aa8bbca34c97157c9ced3a20016c4b58b5660a9f19c00556c99958df6ad42'
b=p.read_bytes();n=struct.unpack_from('<I',b,12)[0];d=json.loads(b[20:20+n]);base=20+n+8
def read(i):
 a=d['accessors'][i];v=d['bufferViews'][a['bufferView']];dt={5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']];k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
 return np.frombuffer(b,dt,count=a['count']*k,offset=base+v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k)
node=next(x for x in d['nodes'] if x.get('name')=='body_lead');q=d['meshes'][node['mesh']]['primitives'][0]
pos=read(q['attributes']['POSITION'])*node['scale'];norm=read(q['attributes']['NORMAL']);uv=read(q['attributes']['TEXCOORD_0']);i=read(q['indices']).reshape(-1,3)
xyz=pos[i];u=uv[i];e1=xyz[:,1]-xyz[:,0];e2=xyz[:,2]-xyz[:,0];cross=np.cross(e1,e2);a=np.linalg.norm(cross,axis=1)/2;nrm=cross/np.maximum(2*a,1e-9)[:,None]
avg=norm[i].sum(axis=1);nrm[(nrm*avg).sum(1)<0]*=-1
pitch=np.degrees(np.arccos(np.clip(abs(nrm[:,1]),0,1)))
t1=u[:,1]-u[:,0];t2=u[:,2]-u[:,0];det=t1[:,0]*t2[:,1]-t2[:,0]*t1[:,1];ok=np.abs(det)>1e-6;du=(e1*t2[:,1,None]-e2*t1[:,1,None])/np.where(ok,det,1)[:,None];dv=(e2*t1[:,0,None]-e1*t2[:,0,None])/np.where(ok,det,1)[:,None];u_y=np.abs(du[:,1])/np.maximum(np.linalg.norm(du,axis=1),1e-9);v_y=np.abs(dv[:,1])/np.maximum(np.linalg.norm(dv,axis=1),1e-9)
A=P/'project/art/native-r80-paid-halls'
maps={}
for r,f in [('diff','roof_slates_02_diff_2k.jpg.bin'),('normal','roof_slates_02_nor_gl_r66_1k.jpg.bin'),('arm','roof_slates_02_arm_r66_1k.jpg.bin')]:
 m=A/f;im=Image.open(m);maps[r]={'path':str(m.relative_to(P/'project')),'sha256':sha(m),'dimensions':list(im.size)}
assert maps['diff']['sha256']=='5be7e739997e9f5560b07ee42f335d7ad70213359d48cbffc9c04ad129e9a2c4'
assert maps['normal']['sha256']=='aa776f439d73918958eb7e33700fb8423232d56272edfe14508b97ceb3a23b5b'
assert maps['arm']['sha256']=='057f0be2136690ea9cc141829a56f144021f004337662bd877a636e1434d0568'
evidence={'schema':'vc-r154-authored-roof-source-geometry-evidence/1','scope':'offline original GLB exact source vertices only; no Godot or actual new raster','source_glb_sha256':sha(p),'exact_source_role':'lead_l1','source_vertices':len(pos),'source_triangles':len(i),'source_degenerate_triangles':int(sum(a<1e-8)),'source_downward_area_fraction':float(a[nrm[:,1]<-.001].sum()/a.sum()),'source_pitch_area_fractions':{f'{x}-{y}':float(a[(pitch>=x)&(pitch<y)].sum()/a.sum()) for x,y in [(0,10),(10,20),(20,30),(30,40),(40,50),(50,91)]},'old_uv_v_more_vertical_area_fraction':float(a[v_y>u_y].sum()/a.sum()),'old_uv_repeats_per_native_metre_at_actual_r139_fit':float(np.sqrt(np.abs(det).sum()/2/a.sum())/.112970984769351),'matched_existing_source_maps':maps,'material_interpretation':'slate cladding chosen for actual mainly20-40deg pitches; original role name retained as source identity, not continued lead photo or same lead metal PBR','source_map_credit_sha256':sha(A/'SOURCE-CREDITS.md'),'source_map_provenance_sha256':sha(A/'SOURCE-MAPS.json')}
(O/'source-geometry-material-evidence.json').write_text(json.dumps(evidence,indent=2,sort_keys=True)+'\n')
receipt={'schema':'vc-r154-native-pitched-slate-roof-source-overlay/1','status':'source-only, exact offline source geometry and maps; candidate not run or rendered','base_source_receipt_sha256':sha(P/'source-receipt.json'),'base_actual_import_receipt_sha256':sha(P/'actual-import-receipt.json'),'replace':{'path':F.name,'base_sha256':sha(F),'candidate_sha256':sha(O/F.name)},'guard_pins':{f:sha(P/'project'/f) for f in ['frontier_r82_native_architecture.gd','frontier_r78_native_detailed_keep.gd','frontier_r51_spacing_scope.gd','frontier_r51_spacing_view.gd']},'source_evidence_sha256':sha(O/'source-geometry-material-evidence.json'),'actual_previous_r139_crop_sha256':sha(P.parent/'vc-r139-native-opening-paid-barracks-browser-proof/02-after-r139-actual-light-castle.png'),'candidate_scope':'current actual native own keep roof only; 94 triangles exact original positions, normals, colors, bounds, one surface, original renderer material/mesh retained for restoration, same 8570 triangle native query and complete footprint as original donor. At most 282 seam vertices. New slope-aligned UV and tangents only, one shared original existing map cache, no new packed bytes, no new draw call, no new geometry/physics/fog/lighting. Prior lead photo not claimed active. Existing readback key remains native_lead_roof but schema is vc-r154-native-pitched-slate-roof-private/1 and actual dims 2048/1024/1024, actual_surface_finish cc0_roof_slates_02, same_original_metal_roughness false. Future exact native+actual screenshot required.'}
(O/'source-overlay-receipt.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
print(sha(O/F.name),sha(O/'source-overlay-receipt.json'),sha(O/'source-geometry-material-evidence.json'))
