#!/usr/bin/env python3
"""Source-only prepared candidate; never modify base or run/import/export."""
import difflib, hashlib, json, struct, subprocess, tempfile
from pathlib import Path
from PIL import Image
root=Path(__file__).resolve().parent
base=root.parent/'vc-r342-integrated-private-source'
project=base/'project'
out=root/'project'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
pins=(
 ('art/native-r70-hd/modular_fort_01_wall_diff_2k.jpg.bin','de442faf434b186b2008d55dbeaee9c5cb2c46c472e40e58c5e4907854462041',3768092,'wall','diffuse'),
 ('art/native-r70-hd/modular_fort_01_wall_nor_gl_2k.jpg.bin','86fbbf2cbac7dd3975860ed6a7805d6fcaddaa214de5336821e36f67b36bec0f',4606374,'wall','normal'),
 ('art/native-r70-hd/modular_fort_01_wall_arm_2k.jpg.bin','41b149fc7f1668a4e98d2bcd508c4fff445b64dc6a2681a7e61b5bb6fd9239de',3485850,'wall','ARM'),
 ('art/native-r82-architecture/medieval_blocks_03_diff_2k.jpg.bin','63cc2220ed9e72c8dda620474c10fc26657552c5309c77c114b5ac725edfb902',3839924,'ashlar','diffuse'),
 ('art/native-r82-architecture/medieval_blocks_03_nor_gl_2k.jpg.bin','16c8a4e4828752992725a57b2b69d32021f15dbc3548bced3f786a03e40cf5fe',5073770,'ashlar','normal'),
 ('art/native-r82-architecture/medieval_blocks_03_arm_2k.jpg.bin','50b7486187a39cf92bdd27f2723b45d048458dae8eca20723f447bbfe7057b8c',2286192,'ashlar','ARM')
)
assets=[]
for k,d,n,band,role in pins:
 p=project/k
 assert p.stat().st_size==n and sha(p)==d
 with Image.open(p) as im:
  assert im.format=="JPEG" and im.size==(2048,2048)
  dimensions=list(im.size)
 model='modular_fort_01' if band=='wall' else 'medieval_blocks_03'
 assets.append(dict(path=k,sha256=d,bytes=n,dimensions=dimensions,band=band,role=role,author='Rico Cilliers' if band=='wall' else 'Rob Tuytel',license='CC0-1.0',source_page='https://polyhaven.com/a/'+model,source_url='https://dl.polyhaven.org/file/ph-assets/'+('Models' if band=='wall' else 'Textures')+'/jpg/2k/'+model+'/'+p.name.removesuffix('.bin'),no_new_binary=True))
def mesh(path,name):
 p=project/path
 if p.suffix=='.glb':
  b=p.read_bytes();sz,typ=struct.unpack_from('<II',b,12);assert typ==0x4e4f534a;j=json.loads(b[20:20+sz])
 else:j=json.loads(p.read_text())
 n=next(row for row in j['nodes'] if row.get('name')==name)
 rows={j['materials'][row['material']]['name']:j['accessors'][row['indices']]['count']//3 for row in j['meshes'][n['mesh']]['primitives']}
 return dict(path=path,sha256=sha(p),node=name,source_material_triangles=rows)
body=mesh('art/settlement/barracks.glb','Tithe_Barn')
gate=mesh('art/fort/fort.gltf','wall_thin_gate_01')
pier=mesh('art/fort/fort_curtain_bastion.gltf','modular_fort_01_wall_thick_end_01')
assert body['source_material_triangles']['Stone']==592 and body['source_material_triangles']['Stone_Trim']==408
assert gate['source_material_triangles']=={'modular_fort_01_wall_1':384,'modular_fort_01_trim_1':984}
assert pier['source_material_triangles']=={'modular_fort_01_wall_1':128,'modular_fort_01_trim_1':314}
rows=[];fwd='';rev=''
for p in sorted(out.glob('*.gd')):
 name=p.name;b=project/name
 prior=b.read_text() if b.exists() else ''
 candidate=p.read_text()
 fwd+=''.join(difflib.unified_diff(prior.splitlines(keepends=True),candidate.splitlines(keepends=True),fromfile='a/'+name if b.exists() else '/dev/null',tofile='b/'+name))
 rev+=''.join(difflib.unified_diff(candidate.splitlines(keepends=True),prior.splitlines(keepends=True),fromfile='a/'+name,tofile='b/'+name if b.exists() else '/dev/null'))
 rows.append(dict(path=name,prior_sha256=sha(b) if b.exists() else None,candidate_sha256=sha(p),prior_bytes=b.stat().st_size if b.exists() else 0,candidate_bytes=p.stat().st_size))
(root/'r345.patch').write_text(fwd)
(root/'r345-inverse.patch').write_text(rev)
with tempfile.TemporaryDirectory(dir=root) as tmp:
 t=Path(tmp)
 for row in rows:
  if row['prior_sha256']:(t/row['path']).write_bytes((project/row['path']).read_bytes())
 subprocess.run(['patch','--batch','--forward','-p1','-i',str(root/'r345.patch')],cwd=t,check=True,capture_output=True)
 assert all(sha(t/row['path'])==row['candidate_sha256'] for row in rows)
 subprocess.run(['patch','--batch','--forward','-p1','-i',str(root/'r345-inverse.patch')],cwd=t,check=True,capture_output=True)
 assert all((sha(t/row['path'])==row['prior_sha256']) if row['prior_sha256'] else not (t/row['path']).exists() for row in rows)
proof={
 'schema':'vc-r345-six-paid-barracks-original-masonry-source-only/1',
 'base_actual_import_receipt_sha256':sha(base/'actual-import-receipt.json'),
 'base_source_ledger_sha256':sha(base/'actual-source-files.json'),
 'base_full_ledger_sha256':sha(base/'actual-full-files.json'),
 'base_full_file_count':3555,'base_source_file_count':2653,'base_exact_import_count':810,
 'candidate_preimport_source_file_count':2654,'candidate_preimport_full_file_count':3556,'expected_new_real_uid_after_import':1,
 'source_assets':assets,
 'source_license_ledgers':{name:sha(project/name) for name in ['art/native-r70-hd/SOURCE-CREDITS.json','art/native-r82-architecture/SOURCE-MAPS.json','art/native-r82-architecture/R198-ORIGINAL-DRESSED-STONE-CC0.json']},
 'authored_geometry_source':[body,gate,pier],
 'prior_source_material_inputs':{'widths':[512,512,512],'source_role':'native Stone.stone_wall/Stone.facade_detail; covered source body and portal slots guarded by old texture/role path checks','old_texture_paths':{'diffuse':'art/native-r??? (see frontier_realm_stone_forecourt.gd constants)','normal':'same actual Stone.WALL_NORMAL','arm':'same actual Stone.WALL_ARM'}},
 'candidate_role_slots':8,'candidate_triangle_count':3252,
 'candidate_material_scope':'One real current fully visible own completed Warden drill hall on exact R218 six route: body Stone/Stone_Trim 1000 tris plus portal wall/trim 2252 tris across 3 authored meshes. 2 original CC0 2048^2 photographic diff/normal/ARM trios shared from already authenticated R142/R263/R296 native castle caches. Preserve native source mesh, existing pose, query, collision, footprint, fog, tint and shadows. No fake HD upscaling, no new texture decode/upload or binary file. Existing native house-thatch deferred lane gets priority. Body original triplanar material scale retained (trim .5); portal prior R184 physical world repeats .75/.67. No other old materials (roof, door, iron, window, unadmitted variants) changed.',
 'source_patch_sha256':sha(root/'r345.patch'),'source_inverse_patch_sha256':sha(root/'r345-inverse.patch'),'exact_patch_forward_reverse_byte_replay':True,'changed_paths':rows,
 'no_new_asset_bytes':True,'runtime_receipt_accessor':'V15 r345_barracks_masonry_receipt; no public readback or new input path',
 'actual_parser_import_export_runtime':False,'actual_render_verified':False,'phone_verified':False,'remote_write':False,
 'required_future_checks':['Parse exact new helper and modified V15 on actual isolated source materialization; verify real added UID and unchanged imported files.','One actual paid 6P barracks (70W source cost) completion, current full footprint; inspect real native R345 receipt of 8 active slots, actual triangles and map objects. Verify no regression in native training/rally/clicks or geometry.','Actual same-camera localized old/new drill hall and portal capture. If previous material absent or caches unavailable, explicit HOLD and old material remains.']
}
# Fill truthful exact source constants, no guessed path.
stone=(project/'frontier_realm_stone_forecourt.gd').read_text()
import re
folder=re.search(r'const FOLDER:?=\s*"([^"]+)"',stone)
if folder is None: print(stone[:500]);raise AssertionError('source folder identity')
for key,const in [('diffuse','WALL_DIFF'),('normal','WALL_NORMAL'),('arm','WALL_ARM')]:
 m=re.search(r'const '+const+r':?=\s*FOLDER\+"([^"]+)"',stone)
 assert m
 proof['prior_source_material_inputs']['old_texture_paths'][key]=folder.group(1)+m.group(1)
(root/'source-receipt.json').write_text(json.dumps(proof,indent=2,ensure_ascii=False)+'\n')
print(sha(root/'source-receipt.json'))
