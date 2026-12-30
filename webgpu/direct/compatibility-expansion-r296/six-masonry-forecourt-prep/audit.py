from pathlib import Path
from PIL import Image
import hashlib,json,difflib,tempfile,subprocess,shutil,struct
B=Path('vc-r287-integrated-private-source');P=B/'project';O=Path('vc-r296-six-masonry-forecourt-prep')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
pins=[
('art/native-r70-hd/modular_fort_01_wall_diff_2k.jpg.bin','de442faf434b186b2008d55dbeaee9c5cb2c46c472e40e58c5e4907854462041'),
('art/native-r70-hd/modular_fort_01_wall_nor_gl_2k.jpg.bin','86fbbf2cbac7dd3975860ed6a7805d6fcaddaa214de5336821e36f67b36bec0f'),
('art/native-r70-hd/modular_fort_01_wall_arm_2k.jpg.bin','41b149fc7f1668a4e98d2bcd508c4fff445b64dc6a2681a7e61b5bb6fd9239de'),
('art/native-r82-architecture/medieval_blocks_03_diff_2k.jpg.bin','63cc2220ed9e72c8dda620474c10fc26657552c5309c77c114b5ac725edfb902'),
('art/native-r82-architecture/medieval_blocks_03_nor_gl_2k.jpg.bin','16c8a4e4828752992725a57b2b69d32021f15dbc3548bced3f786a03e40cf5fe'),
('art/native-r82-architecture/medieval_blocks_03_arm_2k.jpg.bin','50b7486187a39cf92bdd27f2723b45d048458dae8eca20723f447bbfe7057b8c'),
('art/native-r106-cobblestone/cobblestone_floor_001_diff_2k.jpg.bin','cb290db525b86cb9ce398fc42b5547ee79943b68fa2e35c9cf2c4ad3abd3f3bc'),
('art/native-r106-cobblestone/cobblestone_floor_001_nor_gl_2k.jpg.bin','f4a33714608a5ebf0895084a3821d64619f3e565f8840716177cd5be9655f50b'),
('art/native-r106-cobblestone/cobblestone_floor_001_arm_2k.jpg.bin','933b01765a5eb4851ce00eec7d657e005a89a0e5d45ab562cac999f36b16875a'),
('art/native-r70-hd/grass_path_2_diff_2k.jpg.bin','e6b353085d0fc0062832e70cfdf1b77f8b886a1fbb303541479e4f99a3b3ee79'),
('art/native-r82-environment/grass_path_2_nor_gl_2k.jpg.bin','e25c3e4574021fafb3737c56a2b7373c84f1f0b9bce99b94c2b565b8cd7fd55e')]
assets=[]
for path,expected in pins:
 p=P/path;assert sha(p)==expected;im=Image.open(p);im.load();assert im.size==(2048,2048)
 assets.append({"path":path,"sha256":expected,"actual_dimensions":im.size,"actual_codec":im.format,"license":"CC0 source original"})
p=P/'art/native-r76-title/tevy-castle-keep-lod1-standard.glb';assert sha(p)=='111aa8bbca34c97157c9ced3a20016c4b58b5660a9f19c00556c99958df6ad42'
b=p.read_bytes();n,_=struct.unpack_from('<II',b,12);d=json.loads(b[20:20+n]);roles={}
for mesh in d['meshes']:
 for prim in mesh['primitives']:
  role=d['materials'][prim['material']]['name'];roles[role]=roles.get(role,0)+d['accessors'][prim['indices']]['count']//3
assert roles['stone_l1']==7232 and roles['dressed_l1']==6702 and sum(roles.values())==15600
assets.append({"path":str(p.relative_to(P)),"sha256":sha(p),"actual_GLTF_role_triangles":roles,"license":"CC0 Tevy original"})
manifest=json.loads((O/'manifest.json').read_text());ledger=json.loads((B/'actual-source-files.json').read_text());full=json.loads((B/'actual-full-files.json').read_text());before=len(ledger)
with tempfile.TemporaryDirectory(prefix='r296-forward-inverse-') as temp:
 t=Path(temp)
 for name,pin in manifest.items():
  if pin["base_sha256"] is not None:
   assert sha(P/name)==pin['base_sha256']==ledger[name]==full[name];shutil.copyfile(P/name,t/name)
  else:assert not (P/name).exists()
  ledger[name]=full[name]=pin['candidate_sha256']
 for flags,key in [([], 'candidate_sha256'),(['-R'],'base_sha256')]:
  r=subprocess.run(['patch','-p1','--batch',*flags],input=(O/'r296.patch').read_bytes(),cwd=t,capture_output=True);assert r.returncode==0,r.stdout
  for name,pin in manifest.items():
   if pin[key] is None:assert not (t/name).exists()
   else:assert sha(t/name)==pin[key]
 for name,pin in manifest.items():
  if pin['base_sha256'] is not None:assert sha(P/name)==pin['base_sha256']
 # Check independent R293 source patch with R296 small view hook. No materialization.
 r293=Path('vc-r293-six-authored-woodland-prep/r293.patch').resolve()
 for patch in [r293,(O/'r296.patch').resolve()]:
  r=subprocess.run(['patch','-p1','--batch'],input=patch.read_bytes(),cwd=t,capture_output=True);assert r.returncode==0,r.stdout
 merged=(t/'frontier_r46_parallel_fronts_view.gd').read_text();assert 'r293_woodland.refresh(self)' in merged and 'r142_keep.r263_tick(self)' in merged
(O/'candidate-source-files.json').write_text(json.dumps(ledger,indent=2,sort_keys=True)+'\n');(O/'candidate-full-files.json').write_text(json.dumps(full,indent=2,sort_keys=True)+'\n')
rec={"schema":"vc-r296-six-native-masonry-forecourt-source-only/1","base_actual_r287_import_receipt_sha256":sha(B/'actual-import-receipt.json'),"actual_original_assets":assets,"actual_source_optional_curtain_static_fit":json.loads((O/'static-fit-proof.json').read_text()),"actual_inherited_v15_curtain_enabled":False,"central_donor_stone_triangles":7232,"visible_dressed_donor_triangles":6702,"candidate_original_2k_masonry_role_triangle_total_without_optional_curtain":13934,"actual_same_native_query_shape_planned":True,"existing_paving_triangle_count":366,"candidate_soft_edge_world_radius_m":[2.00,2.67],"candidate_zero_alpha_before_existing_edge":True,"new_ground_mesh":False,"source_paths":manifest,"source_count_before":before,"candidate_source_count":len(ledger),"unchanged_import_count":len(json.loads((B/'actual-import-files.json').read_text())),"candidate_source_ledger_sha256":sha(O/'candidate-source-files.json'),"candidate_full_ledger_sha256":sha(O/'candidate-full-files.json'),"patch_sha256":sha(O/'r296.patch'),"exact_forward_inverse":True,"separate_r293_view_hooks_patch_apply":True,"actual_import":False,"actual_runtime":False,"actual_raster":False,"actual_web_export":False,"actual_push":False}
(O/'receipt.json').write_text(json.dumps(rec,indent=2));print(json.dumps({k:v for k,v in rec.items() if k not in ('actual_original_assets','actual_source_optional_curtain_static_fit')},indent=2))
