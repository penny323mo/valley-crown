# Independent actual native detached complete storehouse GLB/source acquisition audit.
# Geometry/texture source proof only; no GPU render equivalence.
from pathlib import Path
import sys,json,base64,hashlib,struct,io,math,collections
from PIL import Image
D=Path(sys.argv[1]);R=lambda p:json.loads(p.read_bytes());H=lambda b:hashlib.sha256(b).hexdigest()
receipt=R(D/'receipt.json');assert receipt['schema']=='vc-actual-native-current-completed-storehouse-source-acquisition/1' and not receipt['failures'] and receipt['actual_storage_unchanged'] and receipt['actual_original_model_unmodified'] and receipt['native_only'] and not receipt['public']
expected={'Stone_Trim':1296,'Timber':596,'Boards':358,'Door_Wood':28,'Tile_Red':62,'Iron':88}
out=[]
def gltf(raw):
 assert raw[:4]==b'glTF' and struct.unpack_from('<II',raw,4)==(2,len(raw))
 n,t=struct.unpack_from('<II',raw,12);assert t==0x4e4f534a
 j=json.loads(raw[20:20+n]);m,bt=struct.unpack_from('<II',raw,20+n);assert bt==0x004e4942 and 28+n+m==len(raw)
 return j,raw[28+n:]
def accessor(j,b,i):
 a=j['accessors'][i];assert 'sparse' not in a and not a.get('normalized',False)
 v=j['bufferViews'][a['bufferView']];assert v['buffer']==0
 fmt,n={5126:('f',4),5125:('I',4),5123:('H',2),5121:('B',1)}[a['componentType']]
 width={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
 stride=v.get('byteStride',n*width);start=v.get('byteOffset',0)+a.get('byteOffset',0);assert stride>=n*width
 return [struct.unpack_from('<'+fmt*width,b,start+k*stride) for k in range(a['count'])]
def native_arrays(m):
 out={}
 for r in m['native_arrays']:
  data=base64.b64decode(r['variant_b64']);assert len(data)==r['bytes'] and H(data)==r['sha256']
  slot=r['slot'];tag,count=struct.unpack_from('<II',data);assert tag=={0:36,1:36,2:32,4:35,5:35,12:30}[slot]
  width={0:3,1:3,2:1,4:2,5:2,12:1}[slot];assert len(data)==8+count*width*4
  out[slot]=[struct.unpack_from('<'+('i' if slot==12 else 'f')*width,data,8+k*width*4) for k in range(count)]
 return out
def tris(pos,index):
 ix=[x[0]for x in index] if index else list(range(len(pos)));assert len(ix)%3==0 and min(ix)>=0 and max(ix)<len(pos)
 def point(k):return tuple(round(float(v),5) for v in pos[k])
 return collections.Counter(tuple(sorted(point(k)for k in ix[i:i+3]))for i in range(0,len(ix),3))
def tri_attributes(pos,index,attrs,flip_uv=False):
 ix=[x[0]for x in index] if index else list(range(len(pos)))
 def corner(k):
  v=tuple(round(float(x),5) for x in pos[k])
  for i,a in enumerate(attrs):
   z=a[k]
   if flip_uv and i==0:z=(z[0],1-z[1])
   v+=tuple(round(float(x),5) for x in z)
  return v
 return collections.Counter(tuple(sorted(corner(k)for k in ix[i:i+3]))for i in range(0,len(ix),3))
def tex(j,b,ref):
 x=j['images'][j['textures'][ref['index']]['source']];v=j['bufferViews'][x['bufferView']];start=v.get('byteOffset',0);raw=b[start:start+v['byteLength']];im=Image.open(io.BytesIO(raw))
 return im,{'actual_export_image_sha256':H(raw),'actual_rgba8_sha256':H(im.convert('RGBA').tobytes())}
def close(a,b,e=2e-5):return len(a)==len(b) and all(abs(x-y)<=e for x,y in zip(a,b))
for row in receipt['actual_completed_storehouse_exports']:
 f=D/row['file'];s=R(f);assert H(f.read_bytes())==row['sha256'] and s['actual_site_row']['id']==row['id'] and s['role']==row['role'] and s['actual_site_row']['team']==row['team'] and s['actual_source_geometry_triangles']==2428 and s['actual_full_occupied_current_cells']==25 and not s['actual_native_model_geometry_mutated'] and not s['public']
 assert s['actual_original_source_sha256']=='8b1b608c2245e12d8ee603f50abef1712e3356717443a3ae75cf149b24da116f' and s['actual_native_factory_git_blob']=='bccb24e83c8ac74b9c88d2b35b96c2aef9935d96'
 pf=D/s['actual_native_packet_file'];assert H(pf.read_bytes())==s['actual_native_packet_sha256']==row['packet_sha256'];p=R(pf);a=s['actual_site_row'];assert p['tick']==s['actual_tick'] and a==next(q for q in p['sites'] if q['id']==a['id']) and a['done'] and a['kind']=='storehouse'
 t=p['terrain'];cur,exp,known=[base64.b64decode(t[k]) for k in ['current_b64','explored_b64','known_terrain_b64']];assert len(cur)==len(exp)==len(known)==t['width']**2 and len(a['footprint'])==25 and len(set(map(tuple,a['footprint'])))==25
 for x,z in a['footprint']:
  i=(z+t['radius'])*t['width']+x+t['radius'];assert cur[i]>0 and exp[i]>0 and known[i] in [1,2,3]
 raw=(D/s['actual_glb_file']).read_bytes();assert H(raw)==s['actual_glb_sha256']==row['glb_sha256'] and len(raw)==s['actual_glb_bytes']
 j,b=gltf(raw);nodes=[x for x in j['nodes'] if x.get('name')=='GranaryBody'];assert len(nodes)==1 and 'mesh' in nodes[0]
 n=nodes[0];assert close(n.get('scale',[1,1,1]),[.55,.55,.55]) and close(n.get('translation',[0,0,0]),s['actual_source_local_transform']['origin']) and close(n.get('rotation',[0,0,0,1]),[0,0,0,1])
 source=s['actual_source_local_transform']['basis'];assert all(close(x,y)for x,y in zip(source,[[.55,0,0],[0,.55,0],[0,0,.55]]))
 ps=j['meshes'][n['mesh']]['primitives'];assert len(ps)==6 and len(s['actual_source_materials'])==6
 mats=[];cx,cz=a['cell'];assert set(map(tuple,a['footprint']))=={(cx+x,cz+z) for x in range(-2,3) for z in range(-2,3)} and abs(t['cell_m']-.85)<1e-6
 root=s['actual_native_root_pose'];local=s['actual_source_local_transform'];lo=[(cx-2.5)*t['cell_m'],(cz-2.5)*t['cell_m']];hi=[(cx+2.5)*t['cell_m'],(cz+2.5)*t['cell_m']];min_clearance=1e9
 def xform(pose,v):return [pose['origin'][i]+sum(pose['basis'][k][i]*v[k] for k in range(3))for i in range(3)]
 for p0,m0 in zip(ps,s['actual_source_materials']):
  assert m0['name'] in expected and m0['triangles']==expected[m0['name']] and p0.get('mode',4)==4 and 'POSITION'in p0['attributes'] and 'NORMAL'in p0['attributes'];gm=j['materials'][p0['material']]
  ar=native_arrays(m0);pos=accessor(j,b,p0['attributes']['POSITION']);ix=accessor(j,b,p0['indices']) if 'indices'in p0 else []
  t0=tris(ar[0],ar.get(12,[]));t1=tris(pos,ix);assert t0==t1 and sum(t1.values())==m0['triangles']
  for v in pos:
   q=xform(root,xform(local,v));min_clearance=min(min_clearance,q[0]-lo[0],hi[0]-q[0],q[2]-lo[1],hi[1]-q[2]);assert min_clearance>1e-5
  uv_mode='absent';normal=accessor(j,b,p0['attributes']['NORMAL']);assert 1 in ar and tri_attributes(ar[0],ar.get(12,[]),[ar[1]])==tri_attributes(pos,ix,[normal])
  if 4 in ar:
   uv=accessor(j,b,p0['attributes']['TEXCOORD_0']);want=tri_attributes(ar[0],ar.get(12,[]),[ar[4]]);direct=tri_attributes(pos,ix,[uv]);flipped=tri_attributes(pos,ix,[uv],True);assert want in (direct,flipped);uv_mode='direct' if want==direct else 'actual_export_v_flip'
  pbr=gm.get('pbrMetallicRoughness',{});assert abs(pbr.get('roughnessFactor',1)-m0['roughness'])<2e-5 and abs(pbr.get('metallicFactor',1)-m0['metallic'])<2e-5
  color=pbr.get('baseColorFactor',[1,1,1,1]);assert close(color,m0['native_color_linear']) or close(color,m0['native_color'])
  if m0['name']=='Tile_Red':assert close(m0['native_color'],[.82,.88,.96,1] if a['team']==0 else [1,.92,.83,1])
  ts={}
  for k,v in m0['textures'].items():
   png=(D/v['png']).read_bytes();assert H(png)==v['png_sha256'];native=Image.open(io.BytesIO(png)).convert('RGBA');assert native.size==(v['width'],v['height']) and H(native.tobytes())==v['actual_rgba8_sha256']
   ref={'albedo_texture':pbr.get('baseColorTexture'),'normal_texture':gm.get('normalTexture'),'roughness_texture':pbr.get('metallicRoughnessTexture'),'metallic_texture':pbr.get('metallicRoughnessTexture'),'ao_texture':gm.get('occlusionTexture')}[k]
   if k=='normal_texture' and not m0['normal_enabled'] or k=='ao_texture' and not m0['ao_enabled']:continue
   assert ref is not None and 'TEXCOORD_0'in p0['attributes']
   im,t0=tex(j,b,ref);assert im.size==native.size;t0['actual_source_native_rgba8_sha256']=v['actual_rgba8_sha256'];t0['actual_rgb_pixels_exact']=im.convert('RGB').tobytes()==native.convert('RGB').tobytes()
   if k=='albedo_texture':assert t0['actual_rgb_pixels_exact']
   ts[k]=t0
  mats.append({'name':m0['name'],'triangles':m0['triangles'],'native_color':m0['native_color'],'export_color':color,'roughness':m0['roughness'],'metallic':m0['metallic'],'textures':ts,'actual_native_local_triangle_positions_exact_quantized_1e5':True,'actual_native_normals_quantized_1e5':True,'actual_uv_correspondence':uv_mode,'native_array_pins':{str(x['slot']):x['sha256'] for x in m0['native_arrays']}})
 assert {m['name']:m['triangles'] for m in mats}==expected
 out.append({'id':a['id'],'owner':a['owner'],'team':a['team'],'role':s['role'],'source_receipt_sha256':row['sha256'],'glb_file':s['actual_glb_file'],'glb_sha256':s['actual_glb_sha256'],'glb_bytes':s['actual_glb_bytes'],'packet_sha256':s['actual_native_packet_sha256'],'actual_triangles':2428,'actual_native_full_current_cells':25,'actual_materials':mats,'actual_source_transform':s['actual_source_local_transform'],'actual_original_source_sha256':s['actual_original_source_sha256'],'actual_native_local_geometry_verified':True,'actual_full_native_square_mask_triangle_support':True,'actual_min_mask_boundary_clearance':min_clearance,'actual_browser_gpu':False,'actual_native_render_equivalence':False})
assert len(out)==3 and {(x['role'],x['team']) for x in out}=={('own',0),('ally',0),('enemy',1)}
ref=out[0]
for x in out[1:]:
 assert all(y['native_array_pins']==z['native_array_pins'] and y['name']==z['name'] and y['triangles']==z['triangles'] and y['roughness']==z['roughness'] and y['metallic']==z['metallic'] and (y['name']=='Tile_Red' or y['native_color']==z['native_color']) for y,z in zip(ref['actual_materials'],x['actual_materials']))
result={'schema':'vc-current-native-completed-storehouse-independent-source/1','actual_rows':out,'actual_source_qualified':True,'actual_footprint_sat_browser_pending':True,'actual_native_geometry_array_dedup_exact':True,'actual_browser_gpu':False,'public':False}
(D/'independent-storehouse-source.json').write_bytes((json.dumps(result,sort_keys=True,indent=2)+'\n').encode())
print(json.dumps({'actual_roles':[x['role'] for x in out],'actual_triangles':2428,'actual_source_qualified':True,'actual_gpu':False}))
