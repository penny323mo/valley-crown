#!/usr/bin/env python3
"""Exact R262 actual base + R263 source-only 3 material masonry upgrade; no runtime."""
from pathlib import Path
import hashlib,json,subprocess
from PIL import Image
D=Path(__file__).resolve().parent; W=D.parent
B=W/'vc-r262-integrated-private-source';P=B/'project';PREP=W/'vc-r263-original-fort-masonry-prep'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(p,h):
 assert sha(p)==h,(str(p),sha(p),h);return json.loads(p.read_text())
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
I='eb4aaf6d240416c1b53e701e729e269eafa5a1eebd5b0a1e4dcc26b0ebadd1f2';S='55f4e95b644935452b35c985301a1c3c77d1a6eb64d3ee92302baec34929dabd'
bi=load(B/'actual-import-receipt.json',I);assert bi['source_receipt_sha256']==S and bi['actual_import_exit']==0 and not bi['changed_imports'] and bi['shared_mutable_inode_count']==0 and not bi['new_source_sidecars']
actual=load(B/'source-receipt.json',S);assert actual['actual_materialization'] and actual['candidate_overlay_receipt_sha256']==bi['candidate_overlay_receipt_sha256']
old=load(B/'actual-full-files.json',bi['full_files_sha256']);source=load(B/'actual-source-files.json',bi['source_files_sha256']);imports=load(B/'actual-import-files.json',bi['import_files_sha256'])
assert len(source)==2616 and len(imports)==804 and len(old)==3509 and source=={k:v for k,v in old.items() if not k.startswith('.godot/')} and imports=={k:v for k,v in old.items() if k.startswith('.godot/imported/')}
priorp=W/'vc-r262-integrated-four-loaded-compact-ibl-prep/source-receipt.json';prior=load(priorp,bi['candidate_overlay_receipt_sha256'])
assert prior['private_web_admitted']==[2,4] and prior['optional_flags_default_off'] and prior['r261_strict_age_max_ms']==1500
rp=PREP/'source-receipt.json';r263=load(rp,'020b91a85157fc370623569f3e9ccd2f0f0aeaeb211edd2faadc681eac52cfd6')
assert r263['actual_source_original_bytes_verified'] and not r263['actual_runtime'] and not r263['new_raw_copied'] and not r263['actual_raster'] and not r263['public']
changes={};raw={}
def add(rel,p,before,after):
 assert rel not in changes and source.get(rel)==before and sha(p)==after and (before is None or sha(P/rel)==before)
 assert p.is_file() and not p.is_symlink()
 changes[rel]={'before':before,'after':after,'bytes':p.stat().st_size,'from':str(p.relative_to(W))}
for row in r263['source_changes']:
 rel=row['path'];dst=PREP/row.get('overlay_file',rel)
 after=dst.read_bytes();before=(P/rel).read_bytes()
 assert sha(dst)==row['after_sha256'] and sha(P/rel)==row['before_sha256']==source[rel]
 if rel.endswith('.gd'):
  patch=PREP/(rel+'.patch');assert sha(patch)==row['patch_sha256']
  assert subprocess.run(['patch','--silent','--output','-','--input',str(patch),str(P/rel)],check=True,capture_output=True).stdout==after
  assert subprocess.run(['patch','--silent','-R','--output','-','--input',str(patch),str(dst)],check=True,capture_output=True).stdout==before
  # Source-only actual byte proof of exact patch forward and inverse.
  add(rel,dst,row['before_sha256'],row['after_sha256']);changes[rel]['exact_forward_inverse_restores_r262']=True
 else:
  priorc=json.loads(before);newc=json.loads(after)
  assert newc.pop('r263_original_fort_aux_candidate') and newc==priorc
  add(rel,dst,row['before_sha256'],row['after_sha256'])
for row in r263['existing_exact_raw_assets_to_link_only_on_integration']:
 rel=row['target_path'];src=W/row['source_path'];assert rel not in old and rel.endswith('.jpg.bin') and src.stat().st_size==row['bytes'] and src.stat().st_dev==P.stat().st_dev and row['no_resample'] and row['license']=='CC0 1.0'
 with Image.open(src) as im:assert im.format=='JPEG' and im.size==(2048,2048)
 add(rel,src,None,row['sha256']);raw[rel]=row
assert len(changes)==5 and len(raw)==2 and sum(x['bytes'] for x in raw.values())==8092224
assert 'art/native-r70-hd/*.bin' in (P/'export_presets.cfg').read_text()
# Exact no changes to R262 save, touch, title, compact pulse or shader.
guard={k:h for k,h in prior['unchanged_critical_source_pins'].items() if k not in changes}
for k in prior['changed_source']:
 assert k not in changes and source[k]==prior['changed_source'][k]['after']
 guard[k]=source[k]
for k in ['export_presets.cfg','frontier_r70_native_four_hd.gd','frontier_r121_native_match_router.gd','frontier_r62_duel_art_view.gd','frontier_r51_spacing_scope.gd','frontier_r220_native_sky_ibl.gdshader']:
 assert k not in changes and k in source;guard[k]=source[k]
assert all(sha(P/k)==h for k,h in guard.items())
target=old|{k:v['after'] for k,v in changes.items()};ts={k:v for k,v in target.items() if not k.startswith('.godot/')};ti={k:v for k,v in target.items() if k.startswith('.godot/imported/')}
assert len(ts)==2618 and len(target)==3511 and ti==imports
for n,x in [('source',ts),('import',ti),('pre-import-full',target)]:dump(D/f'expected-{n}-files.json',x)
flags=prior['explicit_private_extended_ibl_loading_flags']+['--r263-original-fort-masonry-private']
assert len(flags)==15 and len(set(flags))==15 and '--r126-native-quality-private' in flags
full=prior['specialized_private_paid_horse_web_flags']+prior['explicit_private_extended_ibl_loading_flags'][-3:]+['--r263-original-fort-masonry-private']
assert len(full)==18 and len(set(full))==18 and '--r126-native-quality-private' in full
receipt={**{k:prior[k] for k in ['ordinary_private_launch_flags','specialized_private_paid_horse_web_flags','explicit_optional_four_flags','horse_observer_requires_horse_flag','optional_aa_and_ibl_mutually_exclusive','optional_flags_default_off','private_native_direct_six_variant_flag','private_web_admitted','original_public_web_admitted','r247_readback_global','r247_readback_schema','r247_native_age_limit_ms','explicit_private_committed_battle_cue_flags','explicit_private_fresh_ibl_loading_flags','explicit_private_extended_ibl_loading_flags','r252_requires_existing_ibl_and_excludes_aa','r255_triple_flags_required','r255_default_soft_limit_preserved_ms','r255_explicit_extended_soft_limit_ms','r261_compact_global','r261_compact_schema','r261_strict_age_max_ms','prior_actual_r257_native_model_save_receipt_sha256']},'schema':'vc-r269-integrated-original-fort-masonry-source/1','actual_base_import':True,'actual_new_import':False,'actual_native':False,'actual_raster':False,'actual_browser':False,'actual_export':False,'public':False,'base':str(P),'base_actual_import_receipt_sha256':I,'base_source_receipt_sha256':S,'base_source_files_sha256':bi['source_files_sha256'],'base_import_files_sha256':bi['import_files_sha256'],'base_full_files_sha256':bi['full_files_sha256'],'source_component_receipt_pins':{str(priorp.relative_to(W)):sha(priorp),str(rp.relative_to(W)):sha(rp)},'changed_source':changes,'unchanged_critical_source_pins':guard,'new_immutable_raw':raw,'actual_expected_new_source_sidecars':[],'expected_pre_import_source_count':len(ts),'expected_pre_import_import_count':len(ti),'expected_pre_import_full_count':len(target),'expected_postimport_source_count':len(ts),'expected_postimport_import_count':len(ti),'expected_source_files_sha256':sha(D/'expected-source-files.json'),'expected_import_files_sha256':sha(D/'expected-import-files.json'),'expected_pre_import_full_files_sha256':sha(D/'expected-pre-import-full-files.json'),'r263_private_flags':r263['r263_private_flags'],'r263_explicit_extended_ibl_and_masonry_flags':flags,'r263_specialized_paid_horse_extended_ibl_and_masonry_flags':full,'r263_source_triangle_scope':r263['source_triangle_scope'],'scope':'R263 current own visible Warden central structural stone and curtain original 2K normal/ARM opt-in only. Existing 2K diffuse, UV, mesh, pose, layers and shadow unchanged, exact source credit; no duplicate raw assets. Existing R262 4P loaded/save, 2P touch/HUD, compact IBL pulse, prior flag defaults and authoritative mechanics preserved. Material candidate only; no renderer/import/raster or phone claim.'}
dump(D/'source-receipt.json',receipt)
print(sha(D/'source-receipt.json'));print(len(ts),len(ti),len(target))
