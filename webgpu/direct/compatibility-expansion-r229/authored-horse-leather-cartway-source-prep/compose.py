#!/usr/bin/env python3
from pathlib import Path
import hashlib,json,sys,re
D=Path(__file__).resolve().parent;W=D.parent;Q=W/'vc-r228-minimap-indent-corrected-integrated-prep';B=W/'vc-r228-integrated-private-source';P=B/'project'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p,h):assert sha(p)==h,(p,sha(p));return json.loads(p.read_text())
def dump(p,x):p.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
rb=read(Q/'source-receipt.json','38f31112c689c3c7b3e330eab5663b898b56870e1c483a596778c49de6666c8a')
old=read(Q/'expected-pre-import-full-files.json',rb['expected_pre_import_full_files_sha256']);os=read(Q/'expected-source-files.json',rb['expected_source_files_sha256']);oi=read(Q/'expected-import-files.json',rb['expected_import_files_sha256'])
assert len(old)==3474 and len(os)==2590 and len(oi)==796 and os=={k:v for k,v in old.items() if not k.startswith('.godot/')} and oi=={k:v for k,v in old.items() if k.startswith('.godot/imported/')}
changes={};raw={};pins={};guards={}
def add(rel,src,before,after,immutable=False):
 assert rel not in changes and old.get(rel)==before and sha(src)==after,rel
 if before is not None:assert sha(P/rel)==before,rel
 row={'before':before,'after':after,'from':str(src.relative_to(W)),'bytes':src.stat().st_size}
 changes[rel]=row
 if immutable:
  assert before is None;raw[rel]=row
def carry(p,h):pins[str(p.relative_to(W))]=h;return read(p,h)
def guard(rows):
 for rel,h in rows.items():
  assert os.get(rel)==h and sha(P/rel)==h,rel
  assert guards.get(rel,h)==h,rel;guards[rel]=h
# R227 is based on provisional R223; replay original R219 anchors against exact
# expected R228 source. Exact R228 view and export presets are byte-identical
# to those R227 two source predecessors; inverse anchor replay proves this.
hdir=W/'vc-r227-native-authored-horse-source-prep'
r227=carry(hdir/'source-receipt.json','f0e01c6bc3fd89625eafb21dcf9b60ec37cfde459f5aad520c2850dd9ccfbda9')
r219dir=W/'vc-r219-prep/native-mounted-art';r219=carry(r219dir/'receipt.json',r227['source_overlay_r219_sha256']);guard(r219['actual_native_current_source_pins'])
hooks=carry(r219dir/'view-hooks.json',r219['view_hooks_sha256'])['hooks'];preset=carry(r219dir/'preset-hooks.json',r219['preset_hooks_sha256'])
assert len(hooks)==4
for rel,rows in [('frontier_r51_spacing_view.gd',hooks),('export_presets.cfg',[preset])]:
 original=(P/rel).read_text();text=original;ref=r227['changes'][rel]
 assert sha(P/rel)==ref['before']==os[rel]
 for row in rows:
  assert text.count(row['anchor'])==1 and row['replacement'] not in text; text=text.replace(row['anchor'],row['replacement'],1)
 back=text
 for row in reversed(rows):
  assert back.count(row['replacement'])==1;back=back.replace(row['replacement'],row['anchor'],1)
 assert back==original and text==(W/ref['from']).read_text()
 out=D/rel;out.write_text(text);add(rel,out,os[rel],ref['after'])
for rel,row in r227['changes'].items():
 if rel in changes:continue
 add(rel,W/row['from'],row['before'],row['after'],rel.endswith('.glb'))
assert raw['art/native-r219-mounted/original-author-horse-lod1.glb']['bytes']==3813704
assert sha(Path(r219['existing_source_raw_origin']))==r219['existing_source_original_model_sha256']
# Verify exact horse anticipated importer plan, not fake actual closure.
imp=carry(hdir/'import-closure-plan.json',r227['import_closure_plan_sha256'])
assert imp['source_sha256']==r219['existing_source_original_model_sha256'] and len(imp['source_texture_rows'])==3 and all(x['decoded_dimensions']==[2048,2048] for x in imp['source_texture_rows'])
guard({r['path']:r['sha256'] for r in imp['reference_actual_glb_cache']} if False else {})
for row in imp['reference_actual_glb_cache']:
 assert oi[row['path']]==row['sha256'] and sha(P/row['path'])==row['sha256']
assert sha(P/(imp['reference_actual_preserved_glb']+'.import'))==imp['reference_actual_glb_sidecar_sha256']
for r in imp['reference_actual_extracted_images']:
 for row in r['observed_generated']:
  assert old[row['path']]==row['sha256'] and sha(P/row['path'])==row['sha256']
# R224 exact full original 2K worker leather sources, explicit opt-in.
x=W/'vc-r224-native-worker-original-leather-2k-prep';r224=carry(x/'receipt.json','0999c92c0386b250c56824877895be2cb48f3595856096e2c3a2aa13fd5ec650')
guard(r224['guard_pins'])
for rel,row in r224['changed_source'].items():add(rel,x/rel,row['before'],row['after'])
assert not r224['new_raw_assets'] and r224['private_flag']=='--r224-worker-leather-2k-pilot'
# R225 exact shader + four hash owners. Original R203, R207, R208 assets/masks
# and normal source state verified; no overwrite of R220 IBL or R210 AA.
x=W/'vc-r225-native-coherent-cartway-depth-prep';r225=carry(x/'receipt.json','9ab307ded1002b93d49b27834b477608f0f6edde79005b6ae5da7ce1bcf54693')
guard(r225['guard_pins'])
for rel,row in r225['changed_source'].items():add(rel,x/rel,row['before'],row['after'])
assert r225['new_raw_bytes']==0 and len(r225['changed_source'])==5 and r225['R203_R207_R208_preserved']
target=old|{k:v['after'] for k,v in changes.items()};ts={k:v for k,v in target.items() if not k.startswith('.godot/')}
assert oi=={k:v for k,v in target.items() if k.startswith('.godot/imported/')}
for name,data in [('expected-provisional-full-files',target),('expected-provisional-source-files',ts),('expected-provisional-import-files',oi)]:dump(D/(name+'.json'),data)
new_uids=[imp['anticipated_new_script_uid'],'frontier_r224_native_worker_leather.gd.uid','frontier_r224_worker_leather.gdshader.uid']
other_src=[imp['anticipated_glb_sidecar']]
new_import=[imp['anticipated_glb_scene'],imp['anticipated_glb_md5']]
for row in imp['source_texture_rows']:
 other_src.extend([row['anticipated_extracted_path'],row['anticipated_texture_import_sidecar']]);new_import.extend([row['anticipated_ctex'],row['anticipated_md5']])
assert len(new_uids)==3 and len(other_src)==7 and len(new_import)==8 and not (set(new_uids+other_src)&set(ts)) and not (set(new_import)&set(oi))
meta={'schema':'vc-r229-provisional-authored-horse-leather-cartway-source-integration/1','actual_base_import':False,'actual_new_import':False,'actual_native':False,'actual_raster':False,'actual_public':False,'base_expected_recipe':str((Q/'source-receipt.json').relative_to(W)),'base_expected_recipe_sha256':sha(Q/'source-receipt.json'),'observed_base_R228_import_HOLD_log_sha256':sha(B/'actual-import.log'),'observed_base_R228_import_HOLD':'actual import log reports R212 Cannot infer type of screen at line151; no admitted actual base. Require exact clean actual successor with explicit correction and UID proof.','base_expected_preimport_source_files_sha256':rb['expected_source_files_sha256'],'base_expected_preimport_import_files_sha256':rb['expected_import_files_sha256'],'base_expected_preimport_full_files_sha256':rb['expected_pre_import_full_files_sha256'],'base_expected_predicted_uid_sidecars':rb['actual_expected_new_source_sidecars'],'source_component_receipt_pins':pins,'guard_pins':guards,'changed_source':changes,'new_immutable_raw':raw,'actual_new_raw_bytes':sum(x['bytes'] for x in raw.values()),'expected_provisional_full_files_sha256':sha(D/'expected-provisional-full-files.json'),'expected_provisional_source_files_sha256':sha(D/'expected-provisional-source-files.json'),'expected_provisional_import_files_sha256':sha(D/'expected-provisional-import-files.json'),'expected_provisional_source_count':len(ts),'expected_provisional_import_count':len(oi),'expected_provisional_full_count':len(target),'anticipated_new_uids':new_uids,'anticipated_new_source_extraction':other_src,'anticipated_new_import_cache':new_import,'source_texture_rows':imp['source_texture_rows'],'horse_import_plan_sha256':r227['import_closure_plan_sha256'],'ordinary_launch_flags_unchanged':rb['ordinary_private_launch_flags'],'explicit_private_opt_ins_only':[r219['private_flag'],r224['private_flag']],'ordinary_R225_current_gate_shader_guarded':True,'actual_original_horse_source_sha256':r219['existing_source_original_model_sha256'],'future_import_scope':'No exact UID values or postimport count asserted yet. New source predicted horse GLB .import and three embedded original PNG plus 3 .png.import, 3 new script/shader .uid, and 8 new import cache paths. Exact actual imported source pixels/hash/old closure unchanged required; no fake UID. Nova base R228 currently HOLD; must rebase on actual clean successor receipt with explicit exact corrected source guards before candidate. No new materialization or actual runtime.'}
dump(D/'source-receipt.json',meta);print(sha(D/'source-receipt.json'),len(changes),len(ts),len(target))
