#!/usr/bin/env python3
from pathlib import Path
import hashlib,json,sys
D=Path(__file__).resolve().parent;W=D.parent;B=W/'vc-r243-integrated-private-source';P=B/'project'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(p,h):assert sha(p)==h,p;return json.loads(p.read_text())
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
base_pin='607bdf399e71eb0049ceb07370759fbd82777ca36fcf244188c376ca3e4450c5';bi=load(B/'actual-import-receipt.json',base_pin)
old=load(B/'actual-full-files.json',bi['full_files_sha256']);source=load(B/'actual-source-files.json',bi['source_files_sha256']);imports=load(B/'actual-import-files.json',bi['import_files_sha256'])
assert len(source)==2614 and len(imports)==804 and len(old)==3507 and source=={k:v for k,v in old.items() if not k.startswith('.godot/')} and imports=={k:v for k,v in old.items() if k.startswith('.godot/imported/')}
assert sha(B/'source-receipt.json')==bi['source_receipt_sha256'];pins={};changes={}
def carry(p,h):pins[str(p.relative_to(W))]=h;return load(p,h)
def add(rel,p,before,after):
 assert rel not in changes and old.get(rel)==before and sha(p)==after and (before is None or sha(P/rel)==before),rel
 changes[rel]={'before':before,'after':after,'bytes':p.stat().st_size,'from':str(p.relative_to(W))}
prior=carry(W/'vc-r243-integrated-duel-loaded-hud-prep/source-receipt.json',bi['candidate_overlay_receipt_sha256'])
proof=carry(B/'actual-native-loaded-receipt.json','87363c42222eed05288c82ba90a5258e4b4fdb1b71bacabc58b7197318ef518a')
assert proof['import_receipt_sha256']==base_pin and proof['actual']['pass'] and proof['actual']['original']['cargo']==proof['actual']['arrival']['cargo']==proof['actual']['deposit']['amount']==8 and proof['actual']['original']['target']==proof['actual']['arrival']['cell'] and proof['actual']['deposit']['id']==proof['actual']['original']['id']
p245=W/'vc-r245-native-current-direct-pick-product-prep/receipt.json';r245=carry(p245,'f2bb9209c24e46de98c5f37ea41ab15bedd0285b7c698b77f9ac1b8a9e3d7da0')
# R245 was written against previous actual R236, but both direct files are
# byte-identical in R243; the only intervening inherited base view changes
# are exact R242 blank-ground no-op virtual/subclass hook, never R245 first touch.
b236=W/'vc-r236-integrated-private-source';old236=carry(b236/'actual-import-receipt.json',r245['actual_base_import_receipt_sha256']);source236=load(b236/'actual-source-files.json',old236['source_files_sha256'])
assert source236['frontier_team_view.gd']==r245['prior_base_native_team_view_unchanged_sha256'] and prior['changed_source']['frontier_team_view.gd']['before']==source236['frontier_team_view.gd'] and prior['changed_source']['frontier_team_view.gd']['after']==source['frontier_team_view.gd']
assert r245['no_causal_user_input_claim']
for rel,row in r245['changed_source'].items():
 assert row['before']==source236[rel]==source[rel] and (p245.parent/'overlay'/rel).stat().st_size==row['bytes']
 add(rel,p245.parent/'overlay'/rel,row['before'],row['after'])
assert len(sys.argv)==3,'usage compose.py <exact R247 receipt path under workspace> <sha>'
p247=Path(sys.argv[1]).resolve();assert p247.is_relative_to(W);r247=carry(p247,sys.argv[2])
assert sys.argv[2]=='6c1db3ad4f58d6d5b570b9db471526dc7948645dec4f6da31217ea56303a5200' and r247['actual_base_import_sha256']==base_pin and r247['actual_base_source_sha256']==bi['source_receipt_sha256'] and r247['source_only'] and not r247['actual_runtime'] and r247['actual_no_gameplay_model_changes'] and r247['native_age_limit_ms']==1500 and r247['retired_candidate_no_replacement_ms']==1500 and r247['new_expected_uid_sidecars']==[]
assert set(r247['changed_source'])=={'frontier_r62_duel_art_view.gd','frontier_r235_duel_move_aim.gd'} and r247['readback_global']=='ValleyCrownR247DuelAim' and r247['readback_schema']=='vc-r247-duel-current-selection-loaded-move-aim/1'
prior_hold=carry(W/'vc-r246-native-duel-loaded-physical-hud-browser-proof/receipt.json',r247['prior_actual_r246_partial_hold_sha256']);assert prior_hold['actual_new_duel_hud_qualified'] and prior_hold['actual_screenshot_pass'] and not prior_hold['actual_worker_selection_pass']
# Exact R247 direct overlay scope; no overlapping R245 files, no new raw
# assets, no new save/admission changes. Adapt only to actual receipt fields.
for rel,row in r247['changed_source'].items():
 p=p247.parent/'overlay'/rel
 if not p.exists():p=p247.parent/rel
 assert p.is_file() and row['before']==source.get(rel) and row['after']==sha(p) and rel not in changes
 add(rel,p,row['before'],row['after'])
# Preserve R243 native loaded gameplay authority and actual HUD bindings;
# 2P direct input/view observer may be modified only by exact R247 receipt.
guard={k:old[k] for k in prior['unchanged_critical_source_pins'] if k not in changes}
for k in ['frontier_v17_civic_crossroads_timber_match.gd','frontier_team_match.gd','frontier_r239_duel_field_hud.gd','frontier_r115_paid_market_witness.gd','frontier_r219_native_horse_detail.gd','frontier_r224_native_worker_leather.gd','export_presets.cfg']:
 assert k not in changes;guard[k]=old[k]
assert all(sha(P/k)==v for k,v in guard.items())
target=old|{k:v['after'] for k,v in changes.items()};ts={k:v for k,v in target.items() if not k.startswith('.godot/')};ti={k:v for k,v in target.items() if k.startswith('.godot/imported/')};assert ti==imports and len(ts)==2614 and len(target)==3507 and all(v['before'] is not None for v in changes.values())
for n,x in [('source',ts),('import',ti),('pre-import-full',target)]:dump(D/f'expected-{n}-files.json',x)
receipt={**{k:prior[k] for k in ['ordinary_private_launch_flags','explicit_optional_four_flags','specialized_private_paid_horse_web_flags','horse_observer_requires_horse_flag','optional_aa_and_ibl_mutually_exclusive','optional_flags_default_off','private_native_direct_six_variant_flag','private_web_admitted','original_public_web_admitted']},'schema':'vc-r248-integrated-native-current-touch-source/1','actual_base_import':True,'actual_new_import':False,'actual_native':False,'actual_raster':False,'actual_browser':False,'actual_export':False,'public':False,'base':str(P),'base_actual_import_receipt_sha256':base_pin,'base_source_receipt_sha256':bi['source_receipt_sha256'],'base_source_files_sha256':bi['source_files_sha256'],'base_import_files_sha256':bi['import_files_sha256'],'base_full_files_sha256':bi['full_files_sha256'],'source_component_receipt_pins':pins,'changed_source':changes,'unchanged_critical_source_pins':guard,'new_immutable_raw':{},'actual_expected_new_source_sidecars':[],'expected_pre_import_source_count':len(ts),'expected_pre_import_import_count':len(ti),'expected_pre_import_full_count':len(target),'expected_postimport_source_count':len(ts),'expected_postimport_import_count':len(ti),'expected_source_files_sha256':sha(D/'expected-source-files.json'),'expected_import_files_sha256':sha(D/'expected-import-files.json'),'expected_pre_import_full_files_sha256':sha(D/'expected-pre-import-full-files.json'),'r247_readback_global':r247['readback_global'],'r247_readback_schema':r247['readback_schema'],'r247_native_age_limit_ms':1500,'prior_actual_r243_native_loaded_receipt_sha256':sha(B/'actual-native-loaded-receipt.json'),'scope':'R245 4P current strict exact same-actor native release and early compact observation; R247 current 2P direct pick correction; R243 actual native loaded movement/deposit authority and actual HUD source unchanged. No public or optional default changes, no new imports, no actual R248 proof. R240 rider separate (new GLB/raw import scope not mixed).'}
dump(D/'source-receipt.json',receipt);print(sha(D/'source-receipt.json'));print(len(ts),len(ti),len(target))
