#!/usr/bin/env python3
"""Exact actual R270 (paid horse tack) + sole R273 proven Web R178 source delta.
No materialization, runtime, import, export or Git actions.
"""
from pathlib import Path
import hashlib,json,subprocess
D=Path(__file__).resolve().parent;W=D.parent
B=W/'vc-r270-integrated-private-source';P=B/'project';R273=W/'vc-r273-integrated-private-source'
def need(x,m):
 if not x:raise ValueError('HOLD '+m)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(p,h):
 need(sha(p)==h,'exact pin '+str(p));return json.loads(p.read_text())
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def scan(p):
 out={}
 for q in p.rglob('*'):
  need(not q.is_symlink(),'unexpected symlink '+str(q))
  if q.is_file():out[q.relative_to(p).as_posix()]=sha(q)
 return out
I='df40c0e5947a79351424e312fdf2b26865cd4f638f2c044b59f48f6ebbf01a6d';S='dc36974aadee2cabc2c2695d8a9529fb4bbf43bbc7f81184f8b6e00a64e18921'
bi=load(B/'actual-import-receipt.json',I);bs=load(B/'source-receipt.json',S);need(bi['source_receipt_sha256']==S and bi['actual_import_exit']==0 and bi['changed_imports']=={} and bi['shared_mutable_inode_count']==0 and bs['actual_materialization'] and bs['candidate_overlay_receipt_sha256']==bi['candidate_overlay_receipt_sha256'],'actual R270 frozen source closure')
old=load(B/'actual-full-files.json',bi['full_files_sha256']);source=load(B/'actual-source-files.json',bi['source_files_sha256']);imports=load(B/'actual-import-files.json',bi['import_files_sha256'])
need(len(source)==2626 and len(imports)==806 and len(old)==3522 and source=={k:v for k,v in old.items() if not k.startswith('.godot/')} and imports=={k:v for k,v in old.items() if k.startswith('.godot/imported/')} and scan(P)==old,'actual R270 source/import/full bytes')
priorp=W/'vc-r270-integrated-guarded-horse-tack-prep/source-receipt.json';prior=load(priorp,bi['candidate_overlay_receipt_sha256'])
need(prior['schema']=='vc-r270-integrated-guarded-native-horse-tack-source/1' and prior['private_web_admitted']==[2,4] and prior['optional_flags_default_off'],'exact private mode defaults')
nativep=W/'vc-r270-native-paid-tack-proof/actual-native-paid-tack-receipt.json';native=load(nativep,'7caeb81f18b3c488ae920e6073a4d2880fd6ab1fc107394f51a959726d23ff55')
na=native['actual'];need(na['pass'] and native['actual_native_exit']==0 and native['actual_r270_import_receipt_sha256']==I and native['actual_r270_source_receipt_sha256']==S and native['actual_r270_complete_file_ledger_sha256']==bi['full_files_sha256'] and native['actual_complete_project_3522_bytes_unchanged'],'actual paid R270 native source pin')
need(na['actual_compact_tack']['tack_pack_active_exact_raw'] and na['actual_compact_tack']['current_bound_rows'][0]['actual_tack_triangles']==[240,868] and na['actual_compact_tack']['current_bound_rows'][0]['actual_existing_shared_source_2k_pixels']==[2048,2048,2048] and na['stable_payment']['fee']==[0,84,0] and na['horse_payment']['fee']==[43,12,15] and na['original_visual_restored'],'actual paid original horse tack proof')
staticp=B/'actual-static-asset-receipt.json';static=load(staticp,'b730b9824fd1d5e3a69621564b286476e857ba1916f56d850ef2ba925c081c0a');need(static['actual']['pass'] and static['actual_import_receipt_sha256']==I and len(static['actual']['actual_scene_dependencies'])==3,'actual horse original coat dependencies')
r273p=W/'vc-r273-r269-web-safe-understory-prep/source-receipt.json';r273=load(r273p,'5b15c0caa60cfee53a794817611d67e89ff5dbe95e06c719c2fd0f6de2d8c9b0')
r273s=load(R273/'source-receipt.json','97785d7a887e10c1ba08cc8a61f942b2f1d9a325ce284eed3c7694ab9c040152')
r273i=load(R273/'actual-import-receipt.json','309a9d1d54ee6b907a5f66b2bf49e009e32b9dd16d59c3229a113c99ff28eeba')
need(r273s['candidate_overlay_receipt_sha256']==sha(r273p) and r273i['source_receipt_sha256']==sha(R273/'source-receipt.json') and r273i['actual_import_exit']==0 and r273i['changed_imports']=={} and r273i['import_count']==804,'actual separately imported R273 source closure')
e273p=W/'vc-r273-split-native-only-export/export-receipt.json';e273=load(e273p,'93c64198ab12bf92bf4887a069588f2f191630015e14aae405fd788d6af2e266')
need(e273['actual_export'] and e273['source_receipt_sha256']==sha(R273/'source-receipt.json') and e273['actual_import_receipt_sha256']==sha(R273/'actual-import-receipt.json'),'actual R273 Web package source pin')
webp=W/'vc-r274-native-web-safe-understory-browser-proof/receipt.json';web=load(webp,'624ae0839210c91c3ee81aa027d9c6da5bcd10a28004e6bfc10a2509360c4501')
need(web['pass'] and web['actual_raster'] and web['actual_masonry_bracket_qualified'] and web['actual_regular_pool_bracket_qualified'] and web['actual_same_current_camera_bracket'] and web['actual_same_current_camera_bracket'] and web['pack_sha256']==e273['pack_sha256'] and web['actual_understory_scope']['pre_regular_count']==21 and web['actual_understory_scope']['post_regular_count']==21 and web['actual_masonry_scope']['current_role_triangles']==9766,'actual R274 real Web pool/masonry proof')
manualp=webp.parent/'manual-visual-repair-review.json';manual=load(manualp,'b6124a23ffcdaa13e5c50ae5b304114ed70b01d606e9d476ef990fd4e5b7d303')
need(manual['actual_current_raw_receipt_sha256']==sha(webp) and manual['manual_visible_obstruction_regression_check_pass'] and manual['actual_current_full_keep_clearly_visible'] and not manual['actual_current_giant_foreground_leaf_or_stretched_strip_observed'] and not manual['actual_root_cause_proven'],'actual independent manual severe obstruction comparison')
image=webp.parent/web['screenshot']['path'];need(sha(image)==web['screenshot']['sha256']==manual['actual_current_raw_image_sha256'],'actual R274 raw raster pin')
for row in manual['matched_localized_original_pixel_crops'].values():
 need(sha(webp.parent/row['path'])==row['sha256'] and not row['resized_or_enhanced'],'actual original pixel crop pin')
r272p=W/'vc-r272-web-understory-safe-presentation-prep/source-receipt.json';r272=load(r272p,'2d39a4dd748920e8d9dc029e9f20ea8433ef7a4d09366670cae2331474a941d8')
k='frontier_r178_native_meadow_understory.gd';need(set(r273['changed_source'])=={k} and set(r272['source_changes'])=={k},'only R178 Web presentation change')
row=r273['changed_source'][k];after=W/row['from'];patch=r272p.parent/(k+'.patch')
need(source[k]==row['before']==r272['source_changes'][k]['before'] and sha(P/k)==row['before'] and sha(after)==row['after']==r272['source_changes'][k]['after'] and after.stat().st_size==row['bytes'] and sha(R273/'project'/k)==row['after'] and sha(patch)==r272['source_changes'][k]['patch'],'exact shared R178 before/after')
need(subprocess.run(['patch','--silent','--output','-','--input',str(patch),str(P/k)],check=True,capture_output=True).stdout==after.read_bytes(),'exact forward R270')
need(subprocess.run(['patch','--silent','-R','--output','-','--input',str(patch),str(after)],check=True,capture_output=True).stdout==(P/k).read_bytes(),'exact inverse restores R270')
# Actual separately qualified R273 and R270 differ only in intended R270 horse lane and
# the R178 replacement, not in game rules, map, camera, fort or other art sources.
other_source=load(R273/'actual-source-files.json',r273i['source_files_sha256'])
allowed=set(prior['changed_source'])|set(bi['new_source_sidecars'])|{k}
delta={name for name in (set(other_source)|set(source)) if other_source.get(name)!=source.get(name)}
need(delta==allowed,'exact independent branch delta: '+str(sorted(delta^allowed)))
other_imports=load(R273/'actual-import-files.json',r273i['import_files_sha256'])
need(imports==other_imports|bi['new_derived_imports'] and len(bi['new_derived_imports'])==2,'all R270 original existing and new horse imports preserved')
guard={n:h for n,h in prior['unchanged_critical_source_pins'].items() if n!=k}
for n,q in prior['changed_source'].items():guard[n]=source[n]
for n,h in bi['new_source_sidecars'].items():guard[n]=h
for n in ['frontier_r82_native_environment.gd','frontier_r78_native_detailed_keep.gd','frontier_r82_native_architecture.gd','frontier_r51_spacing_ai.gd','frontier_r51_spacing_view.gd','frontier_r51_spacing_scope.gd','frontier_r121_native_match_router.gd','frontier_r83_startup_transition_bridge.gd','frontier_r50_timber_reserved_contacts_candidate.gd','candidate-layout-balanced-r218.json','export_presets.cfg']:guard[n]=source[n]
need(all(sha(P/n)==h for n,h in guard.items()),'actual R270 guarded maps, AI, fort, routes, saved state, provider unchanged')
target=old|{k:row['after']};ts=source|{k:row['after']};ti=imports
need(len(target)==3522 and len(ts)==2626 and len(ti)==806 and {n for n in old if target[n]!=old[n]}=={k},'one changed source with zero sidecars/import additions')
for n,x in [('source',ts),('import',ti),('pre-import-full',target)]:dump(D/f'expected-{n}-files.json',x)
exclude={'schema','scope','base','base_actual_import_receipt_sha256','base_source_receipt_sha256','base_source_files_sha256','base_import_files_sha256','base_full_files_sha256','source_component_receipt_pins','changed_source','new_immutable_raw','unchanged_critical_source_pins','actual_expected_new_source_sidecars','actual_expected_new_import_paths','expected_pre_import_source_count','expected_pre_import_import_count','expected_pre_import_full_count','expected_postimport_source_count','expected_postimport_import_count','expected_source_files_sha256','expected_import_files_sha256','expected_pre_import_full_files_sha256'}
out={n:v for n,v in prior.items() if n not in exclude}
out.update({'schema':'vc-r276-integrated-paid-horse-web-safe-understory-source/1','base':str(P),'base_actual_import_receipt_sha256':I,'base_source_receipt_sha256':S,'base_source_files_sha256':bi['source_files_sha256'],'base_import_files_sha256':bi['import_files_sha256'],'base_full_files_sha256':bi['full_files_sha256'],'source_component_receipt_pins':{str(p.relative_to(W)):sha(p) for p in [priorp,nativep,staticp,r273p,R273/'source-receipt.json',R273/'actual-import-receipt.json',e273p,webp,manualp,r272p]},'changed_source':{k:{'before':row['before'],'after':row['after'],'bytes':after.stat().st_size,'from':str(after.relative_to(W)),'exact_forward_inverse_restores_r270':True}},'new_immutable_raw':{},'unchanged_critical_source_pins':guard,'actual_expected_new_source_sidecars':[],'actual_expected_new_import_paths':[],'expected_pre_import_source_count':len(ts),'expected_pre_import_import_count':len(ti),'expected_pre_import_full_count':len(target),'expected_postimport_source_count':len(ts),'expected_postimport_import_count':len(ti),'expected_source_files_sha256':sha(D/'expected-source-files.json'),'expected_import_files_sha256':sha(D/'expected-import-files.json'),'expected_pre_import_full_files_sha256':sha(D/'expected-pre-import-full-files.json'),'r272_native_proof_flag':r272['native_proof_flag'],'web_safe_path_default':True,'actual_combined_new_import':False,'actual_combined_native':False,'actual_combined_web_raster':False,'actual_qualified_prior_r270_paid_native_receipt_sha256':sha(nativep),'actual_qualified_prior_r274_web_obstruction_repair_receipt_sha256':sha(webp),'actual_qualified_prior_r274_manual_review_sha256':sha(manualp),'actual_prior_r274_visible_obstruction_repair_observed_one_frame':True,'actual_prior_r274_gpu_root_cause_unproven':True,'actual_prior_r274_private_source_only_no_public_release':True,'actual_prior_r270_paid_horse_tack_triangles':1108,'actual_prior_r274_masonry_triangle_scope':9766,'actual_prior_r274_regular_pool_count':21,'actual_r270_derived_horse_imports_preserved':bi['new_derived_imports'],'actual_r270_expected_existing_horse_source_sidecars_preserved':bi['new_source_sidecars'],'r272_six_player_web_not_integrated':True,'r275_forest_fallback_not_integrated':True,'r266_ai_maintenance_not_integrated_no_actual_proof_yet':True,'scope':'Exact current actual R270 source/806 imports (native paid horse with 1108 actual original 2K tack faces independently qualified) + sole exact R273 R178 Web-safe regular understory source patch. Previous R274 (separate R273) real 1280x720 frame and manual same-camera review show severe giant foliage obstruction absent, full keep and 21 legal regular shrubs, 9766 current masonry faces original 2K auxiliary maps. Root GPU cause unknown; no claim that combined R276 has actually rendered or been imported. R270 horse raw/import identities, R269 masonry, controls, maps, native authority, 2/4 routes and default flags preserved; no R272 six Web, R266 AI or R275 speculative forest fallback. No new assets/sidecars/imports or public deployment.'})
dump(D/'source-receipt.json',out)
print('R276_SOURCE_ONLY',sha(D/'source-receipt.json'),len(ts),len(ti),len(target))
