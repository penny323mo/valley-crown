#!/usr/bin/env python3
"""Do not run any engine/browser. Seal exact fresh R366 actual import/export/adoption only."""
from pathlib import Path
import argparse,json,hashlib,re
D=Path(__file__).resolve().parent;W=D.parent
BASE=W/'vc-r361-integrated-private-source';Q=W/'vc-r366-integrated-product-prep/source-receipt.json';IMPORT_SEAL=W/'vc-r366-next-import-recipe-prep/seal.json'
PREV=W/'vc-r354-next-six-paid-barracks-spear-visual-witness-prep/frozen-pins.json';PREV_EXPORT=W/'vc-r361-split-native-only-export/export-receipt.json';PREV_STAGE=W/'vc-r361-native-adoption-proof/stage-receipt.json';HOLD=W/'vc-r354-six-paid-barracks-spear-browser-proof/receipt.json';HOUSE=W/'vc-r361-six-paid-house-stages-browser-proof/receipt.json';CORR=W/'vc-r359-future-six-compact-barracks-witness-prep/source-receipt.json'
BASE_S='ed4058cf57bb17e25a4b77c3ba8f13c76b2e0a47626e934c73f8a582a3e0d95d';BASE_I='176d2a89efaf241de08099160de4e939018b50b2fdc0f218b9555d23c5d6e9d1';RECIPE='4da2b9c940bd21477bcd1f69e2d81bfe77f4cf64915878d9c8d3a5a69fcd96ed';IMSEAL='e950f46a399cce590fbc25768ee80430bded571ca403c89ff671d051c78f1e5e'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_text())
def need(x,m):
 if not x:raise RuntimeError(m)
P=argparse.ArgumentParser();P.add_argument('--check-prepared',action='store_true');P.add_argument('--check-source-only',action='store_true');P.add_argument('--source',type=Path);P.add_argument('--source-sha');P.add_argument('--import-sha');P.add_argument('--export',type=Path);P.add_argument('--export-sha');P.add_argument('--stage',type=Path);P.add_argument('--stage-sha');A=P.parse_args()
for p,d in [(BASE/'source-receipt.json',BASE_S),(BASE/'actual-import-receipt.json',BASE_I),(Q,RECIPE),(IMPORT_SEAL,IMSEAL),(PREV,'6876a19149b0f8da2f6a44bbbd2674890c273ce42ecaaf9cd9a84597e63573ea'),(PREV_EXPORT,'8bf8a2d7a4ed103130afb92b50569510801f3c77196c6ae55b7caf238c069655'),(PREV_STAGE,'357919b5c850d796c921866d48ad75535a785a0d95fc0c753a429cbb759d79f6'),(HOLD,'5a0890ad11e0978280a9a14549a85a743f950a8b9a82949046caa0609a7a509e'),(CORR,'e0dfce212e90f391f96a392517bce2e88b36ddae0a7109eeac10b151456af7d5')]:need(sha(p)==d,'exact lineage '+str(p))
need(sha(HOUSE)=='921d96213a1594e3fa45e38b186a9aa863baf84dd9cd5c9d4785c0fee5cf9aa9','exact finalized R361 original visibility HOLD')
q=read(Q);base=read(BASE/'actual-source-files.json');target=read(Q.parent/'expected-source-files.json');oldimport=read(BASE/'actual-import-files.json');c=read(CORR);prior=read(HOLD);r361=read(PREV_EXPORT);r361s=read(PREV_STAGE)
need(prior['actual_barracks_armed'] and not prior['actual_paid_barracks_dispatch_pass'] and prior['actual_gameplay_stopped_without_retry'] and not any(k.startswith('place_native_barracks') for k in prior['touches']),'prior actual R354 no placement hold')
need(q['schema']=='vc-r366-reviewed-source-only-compose/1' and q['base_source_receipt_sha256']==BASE_S and q['base_actual_import_receipt_sha256']==BASE_I and q['source_only'] and not q['new_source_paths'] and not q['new_imports'] and not q['new_uid_paths'] and not q['new_raw_paths'],'reviewed exact R366 existing source-only overlay')
need(set(base)==set(target) and set(q['changed_source'])=={k for k in base if base[k]!=target[k]},'exact R366 source delta')
for k,row in q['changed_source'].items():need(row['before']==base[k] and row['after']==target[k] and sha(W/row['from'])==row['after'],'actual sealed candidate bytes '+k)
for lane in q['lanes']:need(sha(W/lane['receipt'])==lane['sha256'],'exact component receipt')
# All exact legal native authorities unchanged. R366 six view differs only the
# original scoped horse hook. Check methods against actual R361 source.
for k in ('frontier_team_match.gd','frontier_team_role_occupancy.gd','frontier_map_layout.gd','frontier_compact_storehouse_match.gd','frontier_v45_civic_parallel_fronts_match_candidate.gd','frontier_r301_six_native_hud.gd','frontier_r130_native_armored_spear.gd','frontier_r121_native_match_router.gd'):
 need(sha(BASE/'project'/k)==base[k]==target[k],'authority/observer unchanged '+k)
def methods(p,names):
 t=p.read_text();out={}
 for n in names:
  m=re.search(r'^func '+n+r'\([^\n]*\n(?:\t[^\n]*\n|\n)*',t,re.M);need(m is not None,'native method missing '+n);out[n]=m.group()
 return out
view='frontier_r46_parallel_fronts_view.gd';oldview=BASE/'project'/view;newview=W/q['changed_source'][view]['from'];ns=['_r316_local_placement','_r316_current_placement_candidates','_r312_native_paid_transition','_r312_current_own_site','_r289_current_aim_ready']
need(methods(oldview,ns)==methods(newview,ns),'native six current placement, site and input methods unchanged')
need('r366_horse.tick_six(self)' in newview.read_text() and 'r359_spear.tick_six(self)' in newview.read_text() and 'r359_spear.six_receipt(self)' in newview.read_text(),'existing new actor observers present')
need('r366_original_roof_door' in (W/q['changed_source']['frontier_r345_six_paid_barracks_masonry.gd']['from']).read_text(),'exact R366 paid observer present')
# Exact compact SAT derivation already compared against nine actual native
# rows; require identical occupancy/map/setup and unchanged model train.
for k in ('frontier_team_role_occupancy.gd','frontier_map_layout.gd','frontier_team_match.gd','frontier_compact_storehouse_match.gd','frontier_v45_civic_parallel_fronts_match_candidate.gd'):
 need(base[k]==c['exact_actual_native_source_hashes'][k],'exact corrected 19-cell authority base '+k)
need(c['compact_rotated_hex_SAT_cells']==19 and c['large_rotated_hex_SAT_cells']==43 or len(c['compact_rotated_hex_SAT_cells'])==19 and len(c['large_rotated_hex_SAT_cells'])==43,'exact compact 19 vs wide 43 SAT')
prep=D/'source-receipt.json';need(prep.is_file(),'exact prepared witness receipt')
for k,d in read(prep)['files'].items():need(sha(D/k)==d,'exact witness prep '+k)
if A.check_prepared:
 need(not any((A.source,A.source_sha,A.import_sha,A.export,A.export_sha,A.stage,A.stage_sha)),'prepared source-only arguments')
 print(json.dumps({'source_preflight_pass':True,'actual_new_runtime':False,'future_seal':False,'exact_R366_compose':RECIPE,'prior_R361_source':BASE_S,'prior_R361_import':BASE_I,'exact_19_cell_guard':True}));raise SystemExit(0)
need(A.source is not None and A.source.resolve()==(W/'vc-r366-integrated-private-source').resolve() and A.source_sha and A.import_sha,'fresh exact R366 direct actual materialization')
S=A.source;sp=S/'source-receipt.json';ip=S/'actual-import-receipt.json';sr=read(sp);ir=read(ip)
need(sha(sp)==A.source_sha and sha(ip)==A.import_sha and sr['schema']=='vc-r366-integrated-private-source/1' and ir['schema']=='vc-r366-integrated-product-actual-semantic-uid-import/1' and sr['actual_materialization'] and ir['actual_import_exit']==0 and sr['candidate_overlay_receipt_sha256']==ir['candidate_overlay_receipt_sha256']==RECIPE and sr['conditional_import_seal_sha256']==ir['conditional_import_seal_sha256']==IMSEAL and ir['base_actual_import_receipt_sha256']==BASE_I and ir['source_receipt_sha256']==A.source_sha and not sr['public'] and not ir['public'],'actual independent source/import identity')
for name in ('source','import','full'):need(sha(S/f'actual-{name}-files.json')==ir[f'{name}_files_sha256'],'actual '+name+' ledger')
need(read(S/'actual-source-files.json')==target and read(S/'actual-import-files.json')==oldimport and ir['actual_uid_records']==1201 and ir['actual_uid_binary_exact'] and ir['actual_uid_path_to_id_map_exact'] and not ir['actual_uid_serialization_order_changed'] and not ir['changed_imports'] and ir['no_import_rerun'] and ir['actual_post_uid_cache_sha256']==r361['audit']['actual_uid_cache_sha256'],'identical source ledgers/imports/UIDs except exact reviewed additions')
for k in (*q['changed_source'],*c['exact_actual_native_source_hashes']):need(sha(S/'project'/k)==target[k],'fresh actual imported source bytes '+k)
if A.check_source_only:
 need(not any((A.export,A.export_sha,A.stage,A.stage_sha)),'source only no stage')
 print(json.dumps({'source_preflight_pass':True,'actual_import':True,'future_seal':False,'source_sha256':A.source_sha,'import_sha256':A.import_sha}));raise SystemExit(0)
need(all((A.export,A.export_sha,A.stage,A.stage_sha)),'fresh actual export and exclusive adoption required')
# R361 separate actual house witness must be finalized; HOLD is retained, not
# retried, and does not imply a positive actual house art outcome.
h=read(HOUSE);need(h.get('actual_browser_run') is True and h.get('stage_sha256')==sha(PREV_STAGE) and isinstance(h.get('elapsed_seconds'),(int,float)),'finalized distinct previous R361 house witness required')
ep=A.export/'export-receipt.json';rp=A.stage/'stage-receipt.json';mp=A.stage/'native-only-manifest.json';e=read(ep);r=read(rp);m=read(mp)
need(sha(ep)==A.export_sha==r['actual_export_sha256'] and sha(rp)==A.stage_sha and sha(mp)==r['manifest_sha256'] and e.get('schema')=='vc-r366-private-native-only-actual-export/1' and e['actual_export'] and e['source_receipt_sha256']==r['actual_current_source_receipt_sha256']==A.source_sha and e['actual_import_receipt_sha256']==r['actual_current_import_receipt_sha256']==A.import_sha and e['pack_sha256']==r['pack_sha256']==m['pack']['sha256'],'distinct actual official R366 export/adoption chain')
need(r.get('schema')=='vc-r366-native-only-stage-receipt/1' and m.get('schema')=='vc-r366-private-native-only-stage/1' and r['transport_variant']=='r179-exclusive-verified-mainpack-adoption' and r['private'] and not r['public'] and not e['public'] and r['native_only_private'] and not r['actual_pack_adoption_runtime_proven'] and not r['actual_memory_rss_proven'] and r['pack_sha256'] not in (prior['pack_sha256'],r361['pack_sha256']),'exact new exclusive stage never spent R354/R361')
old=read(PREV);flags=m['private_user_args'];need(flags==old['flags'] and len(flags)==16 and flags[-1]=='--r272-private-six-balanced-web' and m['engine_glue']['sha256']==r['actual_private_engine_glue_sha256'],'exact reviewed native flags and glue')
boot=re.sub(r'\s+','',(A.stage/'runtime/native-only-boot.mjs').read_text()).replace('"',"'");guard='JSON.stringify(m.private_user_args)===JSON.stringify(['+','.join("'"+x+"'" for x in flags)+'])';need(guard in boot and boot.index(guard)<boot.index("args:['--main-pack',p.path,'--',...m.private_user_args]"),'native exact boot guard')
# Capture additionally rehashes every stage file before launch. No user input
# until actual current native route and exact physical/event-time guards.
out=dict(old);out.update(schema='vc-r366-live-native-compact-barracks-witness-pins/1',source_directory=str(S.resolve()),source_sha256=A.source_sha,recipe_sha256=RECIPE,import_sha256=A.import_sha,export_sha256=A.export_sha,stage_sha256=A.stage_sha,manifest_sha256=sha(mp),pack_sha256=r['pack_sha256'],readback_version='R366',prep_receipt_sha256=sha(prep),actual_prior_R354_compact_barracks_HOLD_sha256=sha(HOLD),actual_prior_R361_source_receipt_sha256=BASE_S,actual_prior_R361_import_receipt_sha256=BASE_I,actual_prior_R361_house_receipt_sha256=sha(HOUSE),actual_correction_receipt_sha256=sha(CORR),actual_19_cell_compact_sAT=True,actual_stage_sealed=True)
with (D/'frozen-pins.json').open('x') as f:f.write(json.dumps(out,sort_keys=True,indent=2)+'\n')
print(sha(D/'frozen-pins.json'))
