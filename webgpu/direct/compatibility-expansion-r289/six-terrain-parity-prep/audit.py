from pathlib import Path
from PIL import Image
import hashlib,json,math,tempfile,subprocess,shutil
B=Path("vc-r284-integrated-private-source")
P=B/"project"
O=Path("vc-r289-six-terrain-parity-prep")
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def add(a,b):return a[0]+b[0],a[1]+b[1]
def sub(a,b):return a[0]-b[0],a[1]-b[1]
def refl(c,s):return c if s<3 else (-c[0],c[0]+c[1])
def dist(c):return max(abs(c[0]),abs(c[1]),abs(c[0]+c[1]))
def area(c,r):return {add(c,(q,s)) for q in range(-r,r+1) for s in range(-r,r+1) if dist((q,s))<=r}
proof=[]
for fn,expected in [('candidate-layout-balanced-r102.json','c7fa574901421f4dfe15f4d37d30956362c8204cd01a8dc6625680ec69c441c2'),('candidate-layout-balanced-r218.json','8ea6980ea1149125344aefafb012b066d59b30af3f8e9e660e813d1949c8eeaf')]:
 path=P/fn; assert sha(path)==expected
 d=json.loads(path.read_text()); masks={};blocked=set(map(tuple,d['terrain_ridge_cells']));stock_cells=set(); keeps=set()
 for i,s in enumerate(d['seats']):
  keep=tuple(s['keep']); home={add(keep,refl(tuple(c),i)) for c in d['home_local_polygon_cells']}
  k={add(keep,refl(tuple(c),i)) for c in d['keep_local_cells']}
  assert len(k)==60 and not k&keeps; keeps|=k
  for row in d['local_stocks']:
   c=add(keep,refl(tuple(row['cell']),i));mask=area(c,row['radius'])
   assert c not in masks and not mask&stock_cells and mask<=home
   masks[c]=mask;stock_cells|=mask
 for r in d['neutral_stocks']:
  c=tuple(r['cell']);mask=area(c,r['radius']);assert c not in masks and not mask&stock_cells
  masks[c]=mask;stock_cells|=mask
 assert len(masks)==109 and len(d['neutral_stocks'])==49
 assert not stock_cells&keeps and not blocked&stock_cells and not blocked&keeps
 blocked|=keeps|stock_cells
 assert all(dist(c)<168 for c in blocked)
 count=0;artery=set();segments=0
 flags=set(map(tuple,d['flags']))
 for s in d['seats']:
  e=tuple(s['entry']);assert len(s['routes'])==3
  for path in s['routes']:
   pts=list(map(tuple,path));assert pts[0]==e and pts[-1] in flags
   assert all(dist(sub(a,b))==1 for a,b in zip(pts,pts[1:]))
   for p in pts:
    lane=area(p,1);assert not lane&blocked and all(dist(c)<168 for c in lane)
    artery|=lane
   count+=1;segments+=len(pts)-1
 assert count==18
 proof.append({"manifest":fn,"sha256":expected,"identity":d['schema'],"actual_source_home_stocks":60,"actual_source_neutral_stocks":49,"actual_source_stock_disjoint_cells":len(stock_cells),"actual_source_primary_routes":count,"actual_source_primary_segments":segments,"actual_source_artery_union_cells":len(artery),"all_source_routes_native_adjacent_clear_width1":True})
assets=[]
for path,expected in [
('art/native-r70-hd/leafy_grass_diff_2k.jpg.bin','8e1c6d21365d4b89bc5a35ab664da98a78dbc3ab9ba6100474881c8619a5b113'),
('art/native-r70-hd/grass_path_2_diff_2k.jpg.bin','e6b353085d0fc0062832e70cfdf1b77f8b886a1fbb303541479e4f99a3b3ee79'),
('art/native-r82-environment/leafy_grass_nor_gl_2k.jpg.bin','df0cf0ce96e653f033e5b934d5b12995464bda027aa53bd12e329be889aa9f45'),
('art/native-r82-environment/grass_path_2_nor_gl_2k.jpg.bin','e25c3e4574021fafb3737c56a2b7373c84f1f0b9bce99b94c2b565b8cd7fd55e')]:
 f=P/path;assert sha(f)==expected; im=Image.open(f);im.load();assert im.size==(2048,2048)
 assets.append({"path":path,"sha256":expected,"bytes":f.stat().st_size,"actual_decoded_size":im.size,"actual_encoding":im.format,"source_license":"CC0"})
# Verify source patch forward/inverse on tiny exact copies; preserve resident.
manifest=json.loads((O/'manifest.json').read_text());ledger=json.loads((B/'actual-source-files.json').read_text())
full=json.loads((B/'actual-full-files.json').read_text())
base_count=len(ledger)
with tempfile.TemporaryDirectory(prefix="vc-r289-patch-check-") as temp:
 t=Path(temp)
 for p,x in manifest.items():
  assert sha(P/p)==x["base_sha256"]==ledger[p]==full[p]
  shutil.copyfile(P/p,t/p)
  ledger[p]=full[p]=x['candidate_sha256']
 for flags,field in [([],"candidate_sha256"),(["-R"],"base_sha256")]:
  proc=subprocess.run(["patch","-p1","--batch",*flags],cwd=t,input=(O/'r289.patch').read_bytes(),capture_output=True);assert proc.returncode==0,proc.stdout
  for p,x in manifest.items():assert sha(t/p)==x[field] and sha(P/p)==x["base_sha256"]
(O/'candidate-source-files.json').write_text(json.dumps(ledger,sort_keys=True,indent=2)+"\n")
(O/'candidate-full-files.json').write_text(json.dumps(full,sort_keys=True,indent=2)+"\n")
rec={"schema":"vc-r289-six-native-terrain-parity-source-only/1","base_r284_import_receipt_sha256":sha(B/'actual-import-receipt.json'),"r286_actual_low_res_ground_admission_failure":"authored axial static mask / primary paths unavailable","actual_source_assets":assets,"actual_source_manifest_static_checks":proof,"source_paths_changed":manifest,"source_count":base_count,"unchanged_import_count":len(json.loads((B/'actual-import-files.json').read_text())),"candidate_source_ledger_sha256":sha(O/'candidate-source-files.json'),"candidate_full_ledger_sha256":sha(O/'candidate-full-files.json'),"patch_sha256":sha(O/'r289.patch'),"exact_forward_inverse":True,"native_world_axial_authority_changed":False,"canonical_axial_legal_mask_resolution":[337,337],"candidate_world_road_mask_resolution":[674,674],"candidate_world_texel_m":.425,"candidate_road_mask_gpu_bytes_rg8":674*674*2,"matched_source_texture_uv_repeat_per_m":[.32,.41],"private_six_shader_photo_derivative_factor_before":1.65,"candidate_photo_derivative_factor":1.18,"real_2k_roughness_source_found":False,"roughness_unchanged":True,"actual_import":False,"actual_runtime":False,"actual_raster":False,"actual_push":False}
(O/'receipt.json').write_text(json.dumps(rec,indent=2))
print(json.dumps(rec,indent=2))
