from pathlib import Path
import hashlib,json,math,struct,re,zstandard,sys,difflib,subprocess,tempfile,shutil
import numpy as np
B=Path('vc-r314-integrated-private-source');P=B/'project';O=Path('vc-r317-six-caps-active-scene-correction-prep');C=O/'project'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
digest=lambda b:hashlib.sha256(b).hexdigest()
dump=lambda p,x:p.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
S=json.loads((B/'actual-source-files.json').read_text());F=json.loads((B/'actual-full-files.json').read_text());I=json.loads((B/'actual-import-files.json').read_text())
assert sha(B/'actual-import-receipt.json')=='4e9227d2303defff5f70097aa52344d190bdbcd032ab01a55436449eb271d8a2'
# Exact original PCK from real R315 witness, not a constructed fixture.
sys.path.insert(0,'vc-r114-main-source-repo/webgpu/direct/compatibility-expansion-r55/native-four-integration')
from inspect_spacing_pck import Pack
pack=Pack(Path('/tmp/vc-r314-native-export-artifacts/output/frontier-r314-native-playable-private.pck'))
r315=Path('vc-r315-six-title-paid-native-dispatch-browser-proof/receipt.json');r=json.loads(r315.read_text())
assert sha(pack.path)==r['pack_sha256']=='dc57bd7368532c75c3e12e18615854cac8f7215b426753d8c2287e4c5820cf1c'
assert r['actual_cap_scope']['post']['error']=='exact original trim surface dimensions or index counts held'
name='frontier_r306_six_fort_caps.gd';c=C/name;s=c.read_text();pins={}
for path,pin in re.findall(r'"path":"res://([^"]+)","sha":"([a-f0-9]{64})"',s):
 assert path in pack.entries and digest(pack.read(path))==pin
 if path.startswith('.godot/imported/'):assert sha(P/path)==I[path]==pin
 pins[path]=pin
assert len(pins)==4
binpath='art/fort/modular_fort_01.bin';assert sha(P/binpath)==S[binpath]=='de86e71af4cd5b37006914a8e7ae7de59b245b73364317f1886285a6aa797f57'
src={'gate':'art/fort/fort.gltf','cap':'art/fort/fort_curtain.gltf'}
g={k:json.loads((P/v).read_text()) for k,v in src.items()}
assert g['gate']['scenes'][g['gate']['scene']]['nodes']==[1,2,6,12,17]
assert g['cap']['scenes'][g['cap']['scene']]['nodes']==[10,14]
assert g['gate']['meshes'][10]==g['cap']['meshes'][10] and g['gate']['buffers']==g['cap']['buffers']
capnode='modular_fort_01_wall_thin_straight_04';gatenode='wall_thin_gate_01'
assert g['gate']['nodes'][10]['name']==g['cap']['nodes'][10]['name']==capnode and g['gate']['nodes'][12]['name']==gatenode
def unzip(b):
 assert b[:4]==b'RSCC'
 mode,bs,total=struct.unpack_from('<III',b,4);assert mode==2
 count=math.ceil(total/bs);sizes=struct.unpack_from('<'+'I'*count,b,16);off=16+count*4;chunks=[]
 for size in sizes:chunks.append(zstandard.ZstdDecompressor().decompress(b[off:off+size],max_output_size=bs));off+=size
 d=b''.join(chunks);assert len(d)==total and b[off:]==b'RSCC'
 return d
packed={k:next(path for path in pins if '/fort'+('_curtain' if k=='cap' else '')+'.gltf-' in path) for k in src}
data={k:unzip(pack.read(p)) for k,p in packed.items()}
assert capnode.encode()+b'\0' not in data['gate'] and b'fort_Plane_017\0' not in data['gate']
assert capnode.encode()+b'\0' in data['cap'] and b'fort_curtain_Plane_017\0' in data['cap'] and gatenode.encode()+b'\0' in data['gate']
def value(d,start,end,name,typ,fmt):
 i=d.index(name.encode()+b'\0',start,end)+len(name)+1;assert struct.unpack_from('<I',d,i)[0]==typ
 return struct.unpack_from(fmt,d,i+4)
def payload(d,start,end,name):
 i=d.index(name.encode()+b'\0',start,end)+len(name)+1;typ,n=struct.unpack_from('<II',d,i);assert typ==31
 return d[i+8:i+8+n]
def surface(d,mesh,nverts,nindex):
 start=d.index(mesh.encode()+b'\0')
 wall=d.index(b'modular_fort_01_wall_1\0',start)
 end=d.index(b'modular_fort_01_trim_1\0',wall)
 fmt=value(d,wall,end,'format',40,'<Q')[0];vc=value(d,wall,end,'vertex_count',3,'<I')[0];ic=value(d,wall,end,'index_count',3,'<I')[0]
 assert fmt==0x800001037 and vc==nverts and ic==nindex
 v=payload(d,wall,end,'vertex_data');at=payload(d,wall,end,'attribute_data');ix=payload(d,wall,end,'index_data')
 box=np.array(value(d,wall,end,'aabb',15,'<6f'));uvscale=value(d,wall,end,'uv_scale',50,'<4f')
 assert len(v)==vc*20 and len(at)==vc*16 and len(ix)==ic*2 and uvscale==(0.,0.,0.,0.)
 # Exact uncompressed standard float positions preceding packed normal/
 # tangent bytes, and UV0/UV2 float attributes. Read only the actual arrays.
 pos=np.frombuffer(v[:vc*12],dtype='<f4').reshape(vc,3).astype(float)
 idx=np.frombuffer(ix,dtype='<u2').reshape(-1,3)
 assert idx.max()<vc and np.allclose(np.min(pos,axis=0),box[:3],atol=1e-6) and np.allclose(np.ptp(pos,axis=0),box[3:],atol=1e-6)
 return pos,idx,{'mesh_name':mesh,'material':'modular_fort_01_trim_1','actual_imported_array_format':hex(fmt),'actual_source_vertices':vc,'actual_source_indices':ic,'actual_source_triangles':ic//3,'actual_packed_positions_bounds':box.tolist(),'vertex_payload_sha256':digest(v),'attribute_payload_sha256':digest(at),'index_payload_sha256':digest(ix)}
cap=surface(data['cap'],'fort_curtain_Plane_017',529,1722);gate=surface(data['gate'],'fort_Plane_019',910,2952)
def fit(pos,size,centre,yaw):
 lo=np.min(pos,axis=0);hi=np.max(pos,axis=0);base=(lo+hi)/2;base[1]=lo[1]
 q=(pos-base)*(np.array(size)/(hi-lo));x,y,z=q.T
 return np.column_stack((x*math.cos(yaw)+z*math.sin(yaw),y,-x*math.sin(yaw)+z*math.cos(yaw)))+centre
def overlap(a,b):
 for p in [a,b]:
  for i in range(len(p)):
   u=p[i];v=p[(i+1)%len(p)];axis=np.array([v[1]-u[1],u[0]-v[0]]);l=np.linalg.norm(axis)
   if l<1e-8:continue
   axis/=l;aa=a@axis;bb=b@axis
   if max(aa)<min(bb)-1e-5 or max(bb)<min(aa)-1e-5:return False
 return True
cases=[]
for side in [-1,1]:
 q=fit(cap[0],[1.65,1.68,7.90],[side*12.10,11.021,-1.55],math.pi/2)
 lo,hi=np.min(q,axis=0),np.max(q,axis=0)
 assert lo[2]>=-2.40 and hi[2]<=-.70 and lo[1]>11.02 and hi[1]<13.2 and min(abs(lo[0]),abs(hi[0]))>=8.01 and max(abs(lo[0]),abs(hi[0]))<=16.19
 cases.append({'part':f'cap {side}','actual_imported_fit_bounds':[lo.tolist(),hi.tolist()],'within_original_deck':True})
q=fit(gate[0],[2.55,8.60,7.80],[0.,.02,11.020],-math.pi/2)
lo,hi=np.min(q,axis=0),np.max(q,axis=0)
rect=np.array([[-1.50,.35],[1.50,.35],[1.50,4.25],[-1.50,4.25]])
hits=sum(overlap(q[i,:2],rect) for i in gate[1]);assert hits==0 and lo[0]>=-16.21 and hi[0]<=16.21 and lo[1]>=-.052 and hi[1]<=27.81 and lo[2]>=-12.11 and hi[2]<=12.31
cases.append({'part':'gate','actual_imported_fit_bounds':[lo.tolist(),hi.tolist()],'actual_projected_aperture_overlapping_triangles':hits})
# Verify all original fit, native AABB, cell, ray and occlusion guard bodies unchanged.
old=(P/name).read_text()
for start,end in [('func _source_support','func _extract'),('func _part','func tick')]:
 a=old.split(start,1)[1].split(end,1)[0]
 b=s.split(start,1)[1].split(end,1)[0]
 if start=='func _source_support':b=b.split('func _r317_auth_sources',1)[0]
 assert a==b
assert old.split('var prior:=caps.surface_get_material(0)',1)[1].split('func receipt',1)[0]==s.split('var prior:=caps.surface_get_material(0)',1)[1].split('func receipt',1)[0]
before=sha(P/name);after=sha(c);assert before==S[name]==F[name]
patch=''.join(difflib.unified_diff(old.splitlines(keepends=True),s.splitlines(keepends=True),fromfile='a/'+name,tofile='b/'+name));(O/'r317.patch').write_text(patch)
S[name]=F[name]=after;dump(O/'candidate-source-files.json',S);dump(O/'candidate-full-files.json',F);dump(O/'manifest.json',{name:{'base_sha256':before,'candidate_sha256':after}})
with tempfile.TemporaryDirectory(prefix='r317-patch-') as t:
 t=Path(t);shutil.copyfile(P/name,t/name)
 for flags,h in [([],after),(['-R'],before)]:
  a=subprocess.run(['patch','--batch','-p1',*flags],cwd=t,input=(O/'r317.patch').read_bytes(),capture_output=True);assert a.returncode==0,a.stdout
  assert sha(t/name)==h
assert all(F[k]==v for k,v in I.items())
receipt={'schema':'vc-r317-six-caps-active-scene-correction-source-only/1','status':'source_only_no_runtime','base_import_sha256':sha(B/'actual-import-receipt.json'),'actual_failed_r315_receipt_sha256':sha(r315),'actual_failed_r315_pack_sha256':r['pack_sha256'],'root_cause':'complete fort glTF active scene excludes node10 although mesh definition 10 exists; actual packed imported scene lacks cap node; exact existing curtain source active scene includes same mesh','actual_source_glTF_active_nodes':{k:g[k]['scenes'][g[k]['scene']]['nodes'] for k in src},'actual_raw_source_sha256':{v:sha(P/v) for v in src.values()}|{binpath:sha(P/binpath)},'actual_previous_pack_pins':pins,'actual_imported_trim_arrays':{'cap':cap[2],'gate':gate[2]},'actual_imported_fit_offline_cases':cases,'candidate_source_patch_sha256':sha(O/'r317.patch'),'source_file':name,'before_sha256':before,'after_sha256':after,'candidate_source_ledger_sha256':sha(O/'candidate-source-files.json'),'candidate_full_ledger_sha256':sha(O/'candidate-full-files.json'),'source_count':len(S),'total_count':len(F),'imports_unchanged':len(I),'forward_reverse_patch_exact':True,'actual_original_native_deck_aperture_query_fog_and_actor_ray_guard_source_preserved':True,'actual_native_runtime_render_verified':False,'actual_mobile_verified':False}
dump(O/'receipt.json',receipt);print(json.dumps(receipt,indent=2))
