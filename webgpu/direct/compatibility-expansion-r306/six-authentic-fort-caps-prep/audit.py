from pathlib import Path
import json,struct,math,hashlib,subprocess,tempfile,shutil
from PIL import Image
B=Path('vc-r302-integrated-private-source');P=B/'project';O=Path('vc-r306-six-authentic-fort-caps-prep')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):
 if p.suffix=='.glb':
  b=p.read_bytes();n,_=struct.unpack_from('<II',b,12);return json.loads(b[20:20+n]),b[28+n:]
 d=json.loads(p.read_text());return d,(p.parent/d['buffers'][0]['uri']).read_bytes()
def arr(d,raw,i):
 a=d['accessors'][i];v=d['bufferViews'][a['bufferView']];fmt={5126:'f',5125:'I',5123:'H'}[a['componentType']];n={'VEC3':3,'SCALAR':1}[a['type']];size=struct.calcsize('<'+fmt*n);offset=v.get('byteOffset',0)+a.get('byteOffset',0);stride=v.get('byteStride',size);return [struct.unpack_from('<'+fmt*n,raw,offset+j*stride) for j in range(a['count'])]
def bounds(ps):return [[min(p[i] for p in ps) for i in range(3)],[max(p[i] for p in ps) for i in range(3)]]
tevy=P/'art/native-r76-title/tevy-castle-keep-lod1-standard.glb';assert sha(tevy)=='111aa8bbca34c97157c9ced3a20016c4b58b5660a9f19c00556c99958df6ad42'
d,raw=read(tevy);node=d['nodes'][1];pr=d['meshes'][node['mesh']]['primitives'][0]
ps=[tuple(q[i]*node['scale'][i]+node['translation'][i] for i in range(3)) for q in arr(d,raw,pr['attributes']['POSITION'])];ii=[q[0] for q in arr(d,raw,pr['indices'])]
support=[]
for side in [-1,1]:
 area=0.;count=0
 for j in range(0,len(ii),3):
  t=[ps[ii[j+k]] for k in range(3)]
  if any(abs(q[1]-11.02)>.025 or q[0]*side<7.98 or q[0]*side>16.22 or q[2]<-2.43 or q[2]>-.67 for q in t):continue
  a,b,c=t;area+=abs((b[0]-a[0])*(c[2]-a[2])-(b[2]-a[2])*(c[0]-a[0]))*.5;count+=1
 assert count==8 and 13.5<area<14.3
 support.append({"side":side,"actual_dressed_top_deck_triangles":count,"actual_dressed_top_deck_area":area})
node=d['nodes'][7];pr=d['meshes'][node['mesh']]['primitives'][0]
port=[tuple(q[i]*node['scale'][i]+node['translation'][i]+d['nodes'][8]['translation'][i] for i in range(3)) for q in arr(d,raw,pr['attributes']['POSITION'])]
pb=bounds(port);assert pb[0][0]>=-2 and pb[1][0]<=2 and pb[1][0]-pb[0][0]>=3.2 and pb[0][2]>=9.9 and pb[1][2]<=10.5 and pb[0][1]>=-.1 and pb[1][1]>=4.7
f=P/'art/fort/fort.gltf';assert sha(f)=='5ceb58cd2ca03b48a00645dd38bcfdf5d8db8050e7b4d86324a6379d956f098e';g,raw=read(f)
def fit(ps,size,centre,yaw):
 lo,hi=bounds(ps);base=((lo[0]+hi[0])/2,lo[1],(lo[2]+hi[2])/2);scale=[size[i]/(hi[i]-lo[i]) for i in range(3)]
 out=[]
 for p in ps:
  x,y,z=[(p[i]-base[i])*scale[i] for i in range(3)]
  out.append((centre[0]+math.cos(yaw)*x+math.sin(yaw)*z,centre[1]+y,centre[2]-math.sin(yaw)*x+math.cos(yaw)*z))
 return out
def overlap(a,b):
 for p in [a,b]:
  for i in range(len(p)):
   u=p[i];v=p[(i+1)%len(p)];ax=(v[1]-u[1],u[0]-v[0]);l=math.hypot(*ax)
   if l<1e-8:continue
   ax=(ax[0]/l,ax[1]/l);aa=[x*ax[0]+y*ax[1] for x,y in a];bb=[x*ax[0]+y*ax[1] for x,y in b]
   if max(aa)<min(bb)-1e-5 or max(bb)<min(aa)-1e-5:return False
 return True
cases=[]; aperture=[(-1.5,.35),(1.5,.35),(1.5,4.25),(-1.5,4.25)]
for sign in [1,-1]:
 for name,idx,expected,size,centre,yaw in [
  ("left_coping",10,574,(1.65,1.68,7.9),(-12.1,11.021,-1.55),math.pi/2),
  ("right_coping",10,574,(1.65,1.68,7.9),(12.1,11.021,-1.55),math.pi/2),
  ("gate_arch",12,984,(2.55,8.6,7.8),(0.,.02,11.02),-math.pi/2)]:
  pr=g['meshes'][idx]['primitives'][1];assert g['materials'][pr['material']]['name']=='modular_fort_01_trim_1'
  ps=[(x,y,z*sign) for x,y,z in arr(g,raw,pr['attributes']['POSITION'])];ii=[q[0] for q in arr(g,raw,pr['indices'])];assert len(ii)//3==expected
  actual=fit(ps,size,centre,yaw);lo,hi=bounds(actual)
  assert lo[0]>=-16.21 and hi[0]<=16.21 and lo[1]>=-.052 and hi[1]<=27.81 and lo[2]>=-12.11 and hi[2]<=12.31
  if name.endswith('coping'):
   assert lo[2]>=-2.40 and hi[2]<=-.70 and lo[1]>11.02 and hi[1]<13.2 and min(abs(lo[0]),abs(hi[0]))>=8.01 and max(abs(lo[0]),abs(hi[0]))<=16.19
   hits=0
  else:
   hits=0
   for j in range(0,len(ii),3):
    tri=[(actual[ii[j+k]][0],actual[ii[j+k]][1]) for k in range(3)]
    if overlap(tri,aperture):hits+=1
   assert hits==0,(sign,hits)
  cases.append({"source_gltf_z_sign":sign,"part":name,"source_triangles":expected,"source_bounds":bounds(ps),"candidate_bounds":[lo,hi],"gate_aperture_intersections":hits,"inside_original_source_envelope":True})
assets=[]
for fn,expected in [('medieval_blocks_03_diff_2k.jpg.bin','63cc2220ed9e72c8dda620474c10fc26657552c5309c77c114b5ac725edfb902'),('medieval_blocks_03_nor_gl_2k.jpg.bin','16c8a4e4828752992725a57b2b69d32021f15dbc3548bced3f786a03e40cf5fe'),('medieval_blocks_03_arm_2k.jpg.bin','50b7486187a39cf92bdd27f2723b45d048458dae8eca20723f447bbfe7057b8c')]:
 path=P/'art/native-r82-architecture'/fn;assert sha(path)==expected;im=Image.open(path);im.load();assert im.size==(2048,2048)
 assets.append({"path":str(path.relative_to(P)),"sha256":expected,"decoded_size":im.size,"license":"CC0 original"})
manifest=json.loads((O/'manifest.json').read_text());ledger=json.loads((B/'actual-source-files.json').read_text());full=json.loads((B/'actual-full-files.json').read_text());before=len(ledger)
with tempfile.TemporaryDirectory(prefix='r306-forward-inverse-') as temp:
 t=Path(temp)
 for name,pin in manifest.items():
  if pin['base_sha256'] is not None:
   assert sha(P/name)==pin['base_sha256']==ledger[name]==full[name];shutil.copyfile(P/name,t/name)
  else:assert not (P/name).exists()
  ledger[name]=full[name]=pin['candidate_sha256']
 for flags,key in [([], 'candidate_sha256'),(['-R'],'base_sha256')]:
  r=subprocess.run(['patch','-p1','--batch',*flags],input=(O/'r306.patch').read_bytes(),cwd=t,capture_output=True);assert r.returncode==0,r.stdout
  for name,pin in manifest.items():
   if pin[key] is None:assert not (t/name).exists()
   else:assert sha(t/name)==pin[key]
 for name,pin in manifest.items():
  if pin['base_sha256'] is not None:assert sha(P/name)==pin['base_sha256']
(O/'candidate-source-files.json').write_text(json.dumps(ledger,indent=2,sort_keys=True)+'\n');(O/'candidate-full-files.json').write_text(json.dumps(full,indent=2,sort_keys=True)+'\n')
rec={"schema":"vc-r306-six-authentic-fort-coping-gate-source-only/1","base_actual_r302_import_receipt_sha256":sha(B/'actual-import-receipt.json'),"exact_source_donor":{"path":str(tevy.relative_to(P)),"sha256":sha(tevy),"actual_deck_support":support,"actual_portcullis_bounds":pb},"exact_source_fort":{"path":str(f.relative_to(P)),"sha256":sha(f),"external_bin_sha256":sha(f.parent/g['buffers'][0]['uri']),"license":"Rico Cilliers Poly Haven Modular Fort 01 CC0"},"source_original_2k_ashlar":assets,"static_fit_proof_cases":cases,"candidate_total_real_source_triangles":2132,"candidate_no_new_query_or_gameplay":True,"actual_imported_query_envelope_and_sight_guard_required":True,"source_files":manifest,"source_before":before,"source_candidate":len(ledger),"unchanged_import_entries":len(json.loads((B/'actual-import-files.json').read_text())),"candidate_source_ledger_sha256":sha(O/'candidate-source-files.json'),"candidate_full_ledger_sha256":sha(O/'candidate-full-files.json'),"source_patch_sha256":sha(O/'r306.patch'),"exact_forward_inverse":True,"actual_import":False,"actual_runtime":False,"actual_raster":False,"actual_web_export":False,"actual_push":False}
(O/'receipt.json').write_text(json.dumps(rec,indent=2));print(json.dumps({k:v for k,v in rec.items() if k not in ('source_original_2k_ashlar','static_fit_proof_cases')},indent=2))
