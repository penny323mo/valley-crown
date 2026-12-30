#!/usr/bin/env python3
from pathlib import Path
import hashlib,json,importlib.util
D=Path(__file__).resolve().parent;W=D.parent;B=W/'vc-r258-integrated-private-source';P=B/'project'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(p,h):assert sha(p)==h,p;return json.loads(p.read_text())
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
base_pin='ec6525a382e20cad7e6b92fe09a1d3e0e31eedccd2f9e46502df260551e69234';bi=load(B/'actual-import-receipt.json',base_pin);old=load(B/'actual-full-files.json',bi['full_files_sha256']);source=load(B/'actual-source-files.json',bi['source_files_sha256']);imports=load(B/'actual-import-files.json',bi['import_files_sha256']);assert len(source)==2616 and len(imports)==804 and len(old)==3509 and source=={k:v for k,v in old.items() if not k.startswith('.godot/')} and imports=={k:v for k,v in old.items() if k.startswith('.godot/imported/')};assert sha(B/'source-receipt.json')==bi['source_receipt_sha256'];pins={};changes={};gen=D/'generated';gen.mkdir(exist_ok=True)
def carry(p,h):pins[str(p.relative_to(W))]=h;return load(p,h)
def add(rel,p,before,after):assert rel not in changes and old.get(rel)==before and sha(p)==after and (before is None or sha(P/rel)==before),rel;changes[rel]={'before':before,'after':after,'bytes':p.stat().st_size,'from':str(p.relative_to(W))}
def apply(s,a,b):assert s.count(a)==1 and b not in s,(a,s.count(a));return s.replace(a,b,1)
prior=carry(W/'vc-r258-integrated-explicit-visual-loading-prep/source-receipt.json',bi['candidate_overlay_receipt_sha256'])
# Exact independently actual R257 model-only proof against R253 source.
p257=W/'vc-r257-four-loaded-move-save-compat-prep/source-receipt.json';r257=carry(p257,'700e9dbf823c27756b428eafa4ba4ae556942b43a7176bd9bd24d2fedadd7acd')
proofdir=W/'vc-r257-isolated-native-save-actual';rproof=carry(proofdir/'actual-native-save-receipt.json','c625c1c1f404774e77f77a6fc24d1279080a0f8f3948e124118c5749f0efb994')
pr257=carry(W/'vc-r257-isolated-native-save-proof-prep/source-receipt.json',rproof['overlay_receipt_sha256']);a=rproof['actual'];assert a['pass'] and a['existing_save_result']['ok'] and a['origin']['cargo']==a['arrival']['cargo']==a['deposit']['amount']==8 and a['origin']['target']==a['arrival']['cell'] and a['origin']['id']==a['deposit']['actor'] and not a['actual_physical_input'] and not a['actual_view_save_continue'] and rproof['actual_complete_source_and_cache_unchanged'] and rproof['actual_original_r253_unchanged'] and sha(proofdir/'actual-native.log')==rproof['actual_native_log_sha256']
assert rproof['fixture_sha256']==r257['future_native_fixture']['sha256'] and sha(W/r257['future_native_fixture']['path'])==rproof['fixture_sha256']
actual257=load(W/'vc-r257-isolated-native-save-proof-prep/expected-source-files.json',rproof['actual_source_files_sha256']);assert rproof['actual_import_files_sha256']==bi['import_files_sha256']
base253=W/'vc-r253-integrated-private-source/project';base253_source=load(base253.parent/'actual-source-files.json',load(base253.parent/'actual-import-receipt.json',r257['actual_base_import_receipt_sha256'])['source_files_sha256'])
rel='frontier_r51_spacing_view.gd';original=(P/rel).read_text()
for name,row in r257['changed_source'].items():
 f=p257.parent/'overlay'/name;assert sha(f)==actual257[name]==row['after'] and sha(base253/name)==base253_source[name]==row['before'];t=(base253/name).read_text();a=row['anchor'];b=row['addition']+a;assert apply(t,a,b)==f.read_text() and f.read_text().replace(b,a,1)==t
 if name!=rel:
  assert source[name]==sha(P/name)==row['before'];add(name,f,row['before'],row['after'])
 else:
  r257_merged=apply(original,a,b);assert r257_merged.replace(b,a,1)==original
  r257_inverse=(a,b)
# Exact R261 current compact native pulse source and actual R260 HOLD.
p261=W/'vc-r261-native-ibl-compact-pulse-prep/source-receipt.json';r261=carry(p261,'2d0e2c52437f4ec5d5be47b65bfedffe7a5c7a067ad0c8af15d129da5dc7289c');assert r261['actual_base_r258_import_sha256']==base_pin and r261['actual_base_r258_source_sha256']==bi['source_receipt_sha256'] and not r261['actual_runtime'] and not r261['actual_import'] and not r261['actual_browser'] and not r261['public'] and not r261['host_wire_changed'] and not r261['new_timer_or_snapshot'] and r261['strict_age_max_ms_unchanged']==1500 and not r261['full_art_current_claimed']
carry(W/'vc-r260-native-ibl-extended-browser-proof/receipt.json',r261['actual_prior_r260_hold_sha256'])
for name,h in r261['source_files'].items():assert sha(p261.parent/name)==h
spec=importlib.util.spec_from_file_location('r261_source_replay',p261.parent/'compose.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
assert sha(P/rel)==r261['base_view_sha256'] and mod.patch_view(original)==(p261.parent/rel).read_text()
bridge='frontier_r83_startup_transition_bridge.gd';bridge_original=(P/bridge).read_text();assert sha(P/bridge)==source[bridge]==r261['base_bridge_sha256'] and mod.patch_bridge(bridge_original)==(p261.parent/bridge).read_text()
# R261 inserts compact readback before R255 helper; R257 inserts explicit
# loaded command before existing native point. Exact disjoint replay and
# inverse on the current R258 view, not a stale full R253/R261 replacement.
steps=[]
def track(s,a,b):steps.append((a,b));return apply(s,a,b)
mod.one=track;merged=mod.patch_view(r257_merged);inv=merged
for a,b in reversed(steps):assert inv.count(b)==1;inv=inv.replace(b,a,1)
assert inv==r257_merged and inv.replace(r257_inverse[1],r257_inverse[0],1)==original
assert merged.index('r90_compact_aim.tick(self)')<merged.index('r249_battle_cues.tick(self,delta)') and 'const R255_EXTENDED_LOAD_LIMIT_MS:=8000' in merged and 'const R252_LOAD_LIMIT_MS:=1500' in merged and merged.count('func r242_manual_loaded_ground_move(screen:Vector2,cell:Vector2i)->bool:')==1
v=gen/rel;v.write_text(merged);add(rel,v,source[rel],sha(v));changes[rel]['actual_r257_standalone']=actual257[rel];changes[rel]['r261_standalone']=r261['source_files'][rel];changes[rel]['exact_forward_inverse_restores_r258']=True
steps.clear();bridge_replay=mod.patch_bridge(bridge_original);assert bridge_replay==(p261.parent/bridge).read_text();inv=bridge_replay
for a,b in reversed(steps):assert inv.count(b)==1;inv=inv.replace(b,a,1)
assert inv==bridge_original;add(bridge,p261.parent/bridge,source[bridge],sha(p261.parent/bridge))
# All existing native save/Continue ABI, exact 2P loaded/hud/touch and
# existing lighting shader, true 804 imported bytes remain unchanged.
guard={k:old[k] for k in prior['unchanged_critical_source_pins'] if k not in changes}
for k,h in r257['unchanged_exact_pins'].items():
 if k in changes:continue
 assert source[k]==h, (k,source[k],h);guard[k]=h
assert all(k not in changes and sha(P/k)==h for k,h in guard.items())
target=old|{k:v['after'] for k,v in changes.items()};ts={k:v for k,v in target.items() if not k.startswith('.godot/')};ti={k:v for k,v in target.items() if k.startswith('.godot/imported/')};assert len(changes)==3 and len(ts)==2616 and len(target)==3509 and ti==imports and all(v['before'] is not None for v in changes.values())
for n,x in [('source',ts),('import',ti),('pre-import-full',target)]:dump(D/f'expected-{n}-files.json',x)
receipt={**{k:prior[k] for k in ['ordinary_private_launch_flags','specialized_private_paid_horse_web_flags','explicit_optional_four_flags','horse_observer_requires_horse_flag','optional_aa_and_ibl_mutually_exclusive','optional_flags_default_off','private_native_direct_six_variant_flag','private_web_admitted','original_public_web_admitted','r247_readback_global','r247_readback_schema','r247_native_age_limit_ms','explicit_private_committed_battle_cue_flags','explicit_private_fresh_ibl_loading_flags','explicit_private_extended_ibl_loading_flags','r252_requires_existing_ibl_and_excludes_aa','r255_triple_flags_required','r255_default_soft_limit_preserved_ms','r255_explicit_extended_soft_limit_ms']},'schema':'vc-r262-integrated-four-loaded-save-compact-ibl-source/1','actual_base_import':True,'actual_new_import':False,'actual_native':False,'actual_raster':False,'actual_browser':False,'actual_export':False,'public':False,'base':str(P),'base_actual_import_receipt_sha256':base_pin,'base_source_receipt_sha256':bi['source_receipt_sha256'],'base_source_files_sha256':bi['source_files_sha256'],'base_import_files_sha256':bi['import_files_sha256'],'base_full_files_sha256':bi['full_files_sha256'],'source_component_receipt_pins':pins,'changed_source':changes,'unchanged_critical_source_pins':guard,'new_immutable_raw':{},'actual_expected_new_source_sidecars':[],'expected_pre_import_source_count':len(ts),'expected_pre_import_import_count':len(ti),'expected_pre_import_full_count':len(target),'expected_postimport_source_count':len(ts),'expected_postimport_import_count':len(ti),'expected_source_files_sha256':sha(D/'expected-source-files.json'),'expected_import_files_sha256':sha(D/'expected-import-files.json'),'expected_pre_import_full_files_sha256':sha(D/'expected-pre-import-full-files.json'),'prior_actual_r257_native_model_save_receipt_sha256':rproof and sha(proofdir/'actual-native-save-receipt.json'),'r261_compact_global':r261['compact_global'],'r261_compact_schema':r261['compact_schema'],'r261_strict_age_max_ms':1500,'scope':'R257 exact native current 4P single-human loaded movement with actual prior ordinary home wood model-only mid-leg R106 save/restore/arrival/deposit proof; managed-origin and physical Web/Continue UI unverified; satellite/outpost excluded, 6P untouched. R261 compact exact same native packet tick/session/sequence/model IBL pulse, existing host wire/snapshot cadence unchanged; R258 explicit extended loading remains, current R245/R247 touch, R249 committed battle cues and 2P loaded/HUD preserved. No new runtime/renderer/asset/UID or public changes.'}
dump(D/'source-receipt.json',receipt);print(sha(D/'source-receipt.json'));print(len(ts),len(ti),len(target))
