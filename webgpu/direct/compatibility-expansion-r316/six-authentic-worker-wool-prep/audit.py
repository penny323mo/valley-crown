from pathlib import Path
import hashlib,json,struct,re,sys,math,subprocess,tempfile,shutil,difflib
from PIL import Image
B=Path('vc-r314-integrated-private-source');P=B/'project';O=Path('vc-r316-six-authentic-worker-wool-prep');C=O/'project'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
digest=lambda b:hashlib.sha256(b).hexdigest()
dump=lambda p,x:p.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
S=json.loads((B/'actual-source-files.json').read_text());F=json.loads((B/'actual-full-files.json').read_text());I=json.loads((B/'actual-import-files.json').read_text())
assert sha(B/'actual-import-receipt.json')=='4e9227d2303defff5f70097aa52344d190bdbcd032ab01a55436449eb271d8a2'
n=len(S);full=len(F)
pins={};patch=''
for name in sorted([p.name for p in C.iterdir()]):
 src=P/name; dst=C/name;old=src.read_text().splitlines(keepends=True) if src.exists() else []
 before=sha(src) if src.exists() else None
 if before is not None:assert before==S[name]==F[name]
 else:assert name not in S and name not in F
 after=sha(dst);pins[name]={'base_sha256':before,'candidate_sha256':after}
 patch+=''.join(difflib.unified_diff(old,dst.read_text().splitlines(keepends=True),fromfile='a/'+name if before else '/dev/null',tofile='b/'+name))
 S[name]=F[name]=after
(O/'r316.patch').write_text(patch);dump(O/'manifest.json',pins);dump(O/'candidate-source-files.json',S);dump(O/'candidate-full-files.json',F)
with tempfile.TemporaryDirectory(prefix='r316-forward-reverse-') as t:
 t=Path(t)
 for name,pin in pins.items():
  if pin['base_sha256']:shutil.copyfile(P/name,t/name)
 for flags,key in [([], 'candidate_sha256'),(['-R'],'base_sha256')]:
  r=subprocess.run(['patch','-p1','--batch',*flags],cwd=t,input=(O/'r316.patch').read_bytes(),capture_output=True);assert r.returncode==0,r.stdout
  for name,pin in pins.items():
   if pin[key] is None:assert not (t/name).exists()
   else:assert sha(t/name)==pin[key]

# Existing authored source glTF, untouched live skin ancestry from prior source receipt.
asset='art/native-r83-workers/vinish-farmer-detail-body.glb';p=P/asset;assert sha(p)==S[asset]=='7f802904aceaa19d2b052096768d0c49f45e786e6503a21e3b017248e0fb05ca'
b=p.read_bytes();njson,typ=struct.unpack_from('<II',b,12);g=json.loads(b[20:20+njson]);raw=b[28+njson:]
def arr(a):
 a=g['accessors'][a];v=g['bufferViews'][a['bufferView']];fmt={5126:'f',5125:'I',5123:'H',5121:'B'}[a['componentType']];dim={'VEC2':2,'VEC3':3,'VEC4':4,'SCALAR':1,'MAT4':16}[a['type']]
 size=struct.calcsize('<'+fmt*dim);o=v.get('byteOffset',0)+a.get('byteOffset',0);stride=v.get('byteStride',size)
 return [struct.unpack_from('<'+fmt*dim,raw,o+j*stride) for j in range(a['count'])]
roles={}
for m in g['meshes']:
 for p in m['primitives']:
  role=g['materials'][p['material']]['name'];ix=[x[0] for x in arr(p['indices'])];pos=arr(p['attributes']['POSITION']);uv=arr(p['attributes']['TEXCOORD_0']) if 'TEXCOORD_0' in p['attributes'] else []
  joint=arr(p['attributes']['JOINTS_0']);weights=arr(p['attributes']['WEIGHTS_0']);assert len(joint)==len(weights)==len(pos) and all(0<=j<17 for row in joint for j in row)
  deg=0;world=0.;tile=0.
  if uv:
   for i,j,k in zip(ix[::3],ix[1::3],ix[2::3]):
    e=[pos[j][z]-pos[i][z] for z in range(3)];f=[pos[k][z]-pos[i][z] for z in range(3)]
    cr=[e[(z+1)%3]*f[(z+2)%3]-e[(z+2)%3]*f[(z+1)%3] for z in range(3)]
    world+=math.sqrt(sum(x*x for x in cr))/2
    q=[uv[j][z]-uv[i][z] for z in range(2)];r=[uv[k][z]-uv[i][z] for z in range(2)]
    a=abs(q[0]*r[1]-q[1]*r[0])/2;tile+=a;deg+=a<=1e-10
  roles[role]={'triangles':len(ix)//3,'vertices':len(pos),'source_uv':bool(uv),'source_tangents':'TANGENT' in p['attributes'],'uv_degenerate':deg,'source_uv_repeat_per_human_metre':math.sqrt(tile/world) if world else None}
assert sum(x['triangles'] for x in roles.values())==16816 and len(roles)==9
assert [(roles[k]['triangles'],roles[k]['uv_degenerate']) for k in ['Wool_Green','Wool_Cream']]==[(1304,0),(4828,228)]
assert abs(roles['Wool_Green']['source_uv_repeat_per_human_metre']-12.6946210861)<.03 and abs(roles['Wool_Cream']['source_uv_repeat_per_human_metre']-16.0450286865)<.03
bones=[g['nodes'][i]['name'] for i in g['skins'][0]['joints']];assert len(bones)==17
# Source images genuinely decoded; no generated enlargement. Old other roles explicitly lower res.
img=[]
for k in ['Color','NormalGL','Roughness']:
 f=P/'art/native-r145-woven'/f'Fabric019_2K-JPG_{k}.jpg.bin';im=Image.open(f);im.load();assert im.size==(2048,2048) and sha(f)==S[str(f.relative_to(P))]
 img.append({'role':k,'path':str(f.relative_to(P)),'sha256':sha(f),'bytes':f.stat().st_size,'decoded_pixels':im.size,'license':'ambientCG Fabric019 CC0 source-authored procedural PBR'})
legacy=[]
for f in sorted((P/'art/native-r83-workers').glob('vinish-farmer-detail-body*.jpg')):
 im=Image.open(f);im.load();legacy.append({'path':str(f.relative_to(P)),'decoded_pixels':im.size,'sha256':sha(f)})
# Read exact previously exported immutable PCK; verify each runtime pin differs
# from full editor .import when necessary. No export/test/run/engine.
sys.path.insert(0,'vc-r114-main-source-repo/webgpu/direct/compatibility-expansion-r55/native-four-integration')
from inspect_spacing_pck import Pack
pack=Pack(Path('/tmp/vc-r308-native-export-artifacts/output/frontier-r308-native-playable-private.pck'))
s=(C/'frontier_r316_six_worker_wool.gd').read_text();packed={}
for name,pin in re.findall(r'"path":"res://([^"]+)","sha":"([a-f0-9]{64})"',s):
 assert name in pack.entries and digest(pack.read(name))==pin
 if name.startswith('.godot/imported/'):assert I[name]==pin
 packed[name]=pin
assert len(packed)==25
for x in img:
 assert digest(pack.read(x['path']))==x['sha256']
assert len(S)==n+1 and len(F)==full+1 and all(F[k]==v for k,v in I.items())
receipt={'schema':'vc-r316-six-original-worker-wool-source-prep/1','status':'source_only_no_runtime','base':'R314 actual import 4e9227d2303defff5f70097aa52344d190bdbcd032ab01a55436449eb271d8a2','source_delta':pins,'patch_sha256':sha(O/'r316.patch'),'complete_candidate_source_ledger_sha256':sha(O/'candidate-source-files.json'),'complete_candidate_full_ledger_sha256':sha(O/'candidate-full-files.json'),'source_counts':[n,len(S)],'full_counts':[full,len(F)],'imports_unchanged':len(I),'raw_auth':{'authored_body':asset,'sha256':S[asset],'roles':roles,'bones':bones,'native_rig_sha256':S['art/frontier_donor/vinish-farmer-work-native.scn']},'authentic_original_2k_images':img,'remaining_original_legacy_material_images':legacy,'previous_exact_R308_pack_sha256':'d8f31c683fcf5967134dafebac61e0927d476a91392540c9b3f890b81e3fe019','prior_actual_packed_source_closure':packed,'source_license_notices':['art/native-r83-workers/SOURCE-CREDITS.md','art/native-r145-woven/SOURCE-CREDITS.md','art/frontier_donor/ASSET-CREDITS.txt'],'body_old_triangles':5150,'body_candidate_triangles':16816,'unchanged_native_tool_triangles':264,'native_clips_expected':['Idle','Run','Walk','build','carry_walk','gather_food','gather_wood','repair'],'candidate_max_current_own_onscreen_workers':3,'candidate_min_logical_projected_height':12,'candidate_hysteresis_min':10,'changed_native_pose_or_authoritative_rules':False,'full_hd_claim':False,'runtime_or_raster_verified':False,'actual_native_rig_pose_query_not_tested':True,'forward_inverse_patch_exact':True}
dump(O/'receipt.json',receipt);print(json.dumps({k:receipt[k] for k in ['status','source_delta','patch_sha256','complete_candidate_source_ledger_sha256','complete_candidate_full_ledger_sha256','source_counts','full_counts','imports_unchanged']},indent=2))
