#!/usr/bin/env python3
"""R236 source-only exact additive current authority composition."""
from pathlib import Path
import hashlib,json
D=Path(__file__).resolve().parent;W=D.parent
B=W/'vc-r229-integrated-private-source';P=B/'project'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(p,h):
 assert sha(p)==h,p
 return json.loads(p.read_text())
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def scan(root):
 return {str(p.relative_to(root)):sha(p) for p in root.rglob('*') if p.is_file()}
base_pin='f5b73ac23a28eed047a2d5b5a24826562950397de98718867d21cbdfec1f11cd'
bi=load(B/'actual-import-receipt.json',base_pin)
assert sha(B/'source-receipt.json')==bi['source_receipt_sha256']
old=load(B/'actual-full-files.json',bi['full_files_sha256'])
source=load(B/'actual-source-files.json',bi['source_files_sha256'])
imports=load(B/'actual-import-files.json',bi['import_files_sha256'])
assert source=={k:v for k,v in old.items() if not k.startswith('.godot/')}
assert imports=={k:v for k,v in old.items() if k.startswith('.godot/imported/')} and len(imports)==804
changes={};pins={};raw={}
def carry(p,h):
 pins[str(p.relative_to(W))]=h
 return load(p,h)
def add(rel,src,before,after):
 assert rel not in changes and old.get(rel)==before and sha(src)==after,rel
 if before is not None:assert sha(P/rel)==before,rel
 changes[rel]={'before':before,'after':after,'bytes':src.stat().st_size,'from':str(src.relative_to(W))}
p229=W/'vc-r229-r231-actual-base-source-prep/source-receipt.json'
r229=carry(p229,'4509fb348b0e5fbd4521ec9fa5be4220bf9b75c0bae9369d64fa443eeeb313bb')
assert bi['candidate_overlay_receipt_sha256']==sha(p229)
horse=carry(B/'actual-native-paid-horse-receipt.json','48844e07513f7bc0991aafc7861dec9cf9afa73ab3be8c990c97d013b325e775')
# Earlier base actual R231 proof and source receipt constrain the original
# independent R232/R235 overlays; never copy stale complete R231 view.
b231=W/'vc-r231-integrated-private-source'
bi231=carry(b231/'actual-import-receipt.json','2c4b88d7bf88262a4651a880bb56ec133a3ae5056807586457062b6e98c5a0d9')
prior_source=load(b231/'actual-source-files.json',bi231['source_files_sha256'])
p232=W/'vc-r232-native-assault-contact-formation-prep/receipt.json'
r232=carry(p232,'92a42ca94f73b673fe93c30799bd03a2d457f88a07b7fe831e73e9509146129f')
assert r232['bounds']['same_native_target'] and r232['bounds']['dual_current_visibility'] and r232['bounds']['max_extra_BFS_per_actor']==1
gen=D/'generated';gen.mkdir(exist_ok=True)
for row in r232['changes']:
 rel=row['path'];anchor=row['anchor'];addition=row['addition']
 old_prior=b231/'project'/rel
 assert prior_source[rel]==row['before_sha256'] and sha(old_prior)==row['before_sha256']
 base_text=old_prior.read_text()
 assert base_text.count(anchor)==1 and addition not in base_text
 prior_after=base_text.replace(anchor,addition+anchor,1)
 standalone=p232.parent/rel
 assert prior_after==standalone.read_text() and sha(standalone)==row['after_sha256'],rel
 # Exact inverse proves independent added path/command logic does not
 # discard R229 current horse, leather or other previously integrated hooks.
 current=(P/rel).read_text()
 assert current.count(anchor)==1 and addition not in current
 combined=current.replace(anchor,addition+anchor,1)
 assert combined.count(addition+anchor)==1 and combined.replace(addition+anchor,anchor,1)==current
 file=gen/rel;file.write_text(combined)
 add(rel,file,old[rel],sha(file))
 changes[rel]['exact_replay']={'R231_original':row['before_sha256'],'R232_standalone':row['after_sha256'],'anchor':anchor,'inverse_restores_actual_R229':True}
# R235 distinct horse observer: one exact current view command hook on
# same R229 base, replay after R232 group_attack addition; independent
# existing witness helper. No new gameplay or raw asset.
p235h=W/'vc-r235-private-web-paid-horse-witness-prep/source-receipt.json'
r235h=carry(p235h,'eb9e0d602d0ccbf9f946f4a6a8c666dbf645abf73aa22aea9650d7323a86aedd')
assert r235h['actual_base_import_receipt_sha256']==base_pin and r235h['actual_base_source_files_sha256']==bi['source_files_sha256'] and r235h['actual_paid_native_horse_proof_sha256']==sha(B/'actual-native-paid-horse-receipt.json') and r235h['ordinary_flags_unchanged'] and r235h['new_raw_bytes']==0
rel='frontier_r51_spacing_view.gd';vrow=r235h['changed_source'][rel]
before_line='var before_event:Dictionary=r115_paid_market_witness.before(self,action) if action=="grand_age" else {}'
after_line='var before_event:Dictionary=r115_paid_market_witness.before(self,action) if action=="grand_age" or (action=="horse" and r115_paid_market_witness.horse_witness_enabled()) else {}'
standalone=p235h.parent/'overlay'/rel
base_text=(P/rel).read_text()
assert sha(P/rel)==vrow['before'] and sha(standalone)==vrow['after'] and base_text.count(before_line)==1 and base_text.replace(before_line,after_line,1)==standalone.read_text()
prior=changes[rel]
r232_view=W/prior['from'];t=r232_view.read_text()
assert t.count(before_line)==1 and after_line not in t
u=t.replace(before_line,after_line,1)
assert u.count(after_line)==1 and u.replace(after_line,before_line,1)==t
# Both inverse replays must reconstruct exact original R229 view.
a=next(x for x in r232['changes'] if x['path']==rel)
assert u.replace(after_line,before_line,1).replace(a['addition']+a['anchor'],a['anchor'],1)==base_text
f=gen/'frontier_r51_spacing_view.r232-horse.gd';f.write_text(u)
del changes[rel];add(rel,f,vrow['before'],sha(f))
changes[rel]['composition']={'R232_forward_view_sha256':prior['after'],'R235_horse_standalone_sha256':vrow['after'],'both_exact_inverse_restore_R229':True}
rel='frontier_r115_paid_market_witness.gd';row=r235h['changed_source'][rel]
add(rel,p235h.parent/'overlay'/rel,row['before'],row['after'])
# Preserve exact private current model, router, title, old native input.
p235=W/'vc-r235-duel-native-current-move-aim-prep/receipt.json'
r235=carry(p235,'ef777cfc8db3850d817ffd020f5ced93587f79b55ac553f328bfa0e984a48317')
assert r235['actual_base_import_sha256']==sha(b231/'actual-import-receipt.json') and r235['actual_original_native_order_authority_untouched'] and r235['native_age_limit_ms']==1500
carry(W/'vc-r233-native-duel-physical-browser-proof/receipt.json',r235['prior_actual_r233_partial_sha256'])
assert sha(p235.parent/'proof_r235_duel_move_aim_native.gd')==r235['fixture_sha256']
for rel,row in r235['changed_source'].items():
 if row['before'] is not None:assert prior_source[rel]==row['before']==old[rel]
 add(rel,p235.parent/'overlay'/rel,row['before'],row['after'])
duel=(W/changes['frontier_r62_duel_art_view.gd']['from']).read_text()
assert 'delete window.ValleyCrownR235DuelAim;' in duel and 'super._unhandled_input(event)' in duel and 'r235_aim.before_event(self,event)' in duel
# Dedicated readback cleared by actual duel native scene exit; R222 router
# admission/dispatch is byte-identical, no stale-global bypass or new host.
unchanged=['frontier_r121_native_match_router.gd','frontier_r158_native_title_modes.gd','frontier_r122_cinematic_direct_title.gd','frontier_r47_duel_private.gd','frontier_r62_duel_art_scope.gd','frontier_r47_duel_slot_fence.gd','frontier_r62_duel_art_bridge.gd','frontier_r219_native_horse_detail.gd','frontier_r224_native_worker_leather.gd','frontier_r220_native_sky_ibl.gd','frontier_r220_native_sky_ibl.gdshader','frontier_v45_civic_parallel_fronts_geometry_candidate.gd','frontier_v45_civic_parallel_fronts_match_candidate.gd','candidate-layout-balanced-r218.json','export_presets.cfg']
guard={k:old[k] for k in unchanged}
assert all(k not in changes and sha(P/k)==h for k,h in guard.items())
# R229 optional source flags kept available, never silently promoted.
flags=r229['ordinary_launch_flags_unchanged'];horse_flags=r229['explicit_private_opt_ins_only']
assert len(flags)==11 and set(horse_flags)=={'--r219-native-authored-horse-pilot','--r224-worker-leather-2k-pilot'}
p231=W/'vc-r231-explicit-screen-corrected-integrated-prep/source-receipt.json'
r231=carry(p231,'78f5b684b4dad9883e7911ee25ca65a29bcf443291fdbaded42c1c8967eb9919')
assert r231['ordinary_private_launch_flags']==flags
optional=[r231['optional_four_aa_flag'],r231['optional_four_ibl_flag'],*horse_flags,'--r235-private-paid-horse-observer']
assert r235h['new_flags']==['--r219-native-authored-horse-pilot','--r235-private-paid-horse-observer'] and r235h['optional_existing_worker_leather_flag']=='--r224-worker-leather-2k-pilot'
specialized=flags+horse_flags+['--r235-private-paid-horse-observer']
assert not set(optional)&set(flags)
target=old|{k:v['after'] for k,v in changes.items()}
ts={k:v for k,v in target.items() if not k.startswith('.godot/')}
ti={k:v for k,v in target.items() if k.startswith('.godot/imported/')}
assert ti==imports and len(changes)==5
sides=[k+'.uid' for k,v in changes.items() if v['before'] is None and Path(k).suffix=='.gd']
assert sides==[r235['new_expected_uid_sidecar']]
for n,x in [('source',ts),('import',ti),('pre-import-full',target)]:dump(D/f'expected-{n}-files.json',x)
receipt={'schema':'vc-r236-native-assault-and-duel-aim-integrated-source/1','actual_base_import':True,'actual_new_import':False,'actual_native':False,'actual_raster':False,'actual_browser':False,'actual_export':False,'public':False,'base':str(P),'base_actual_import_receipt_sha256':base_pin,'base_source_receipt_sha256':bi['source_receipt_sha256'],'base_source_files_sha256':bi['source_files_sha256'],'base_import_files_sha256':bi['import_files_sha256'],'base_full_files_sha256':bi['full_files_sha256'],'actual_prior_paid_horse_receipt_sha256':sha(B/'actual-native-paid-horse-receipt.json'),'source_component_receipt_pins':pins,'changed_source':changes,'unchanged_critical_source_pins':guard,'new_immutable_raw':raw,'actual_expected_new_source_sidecars':sides,'expected_pre_import_source_count':len(ts),'expected_pre_import_import_count':len(ti),'expected_pre_import_full_count':len(target),'expected_postimport_source_count':len(ts)+len(sides),'expected_postimport_import_count':len(ti),'expected_source_files_sha256':sha(D/'expected-source-files.json'),'expected_import_files_sha256':sha(D/'expected-import-files.json'),'expected_pre_import_full_files_sha256':sha(D/'expected-pre-import-full-files.json'),'ordinary_private_launch_flags':flags,'explicit_optional_four_flags':optional,'specialized_private_paid_horse_web_flags':specialized,'horse_observer_requires_horse_flag':True,'optional_aa_and_ibl_mutually_exclusive':True,'optional_flags_default_off':True,'private_native_direct_six_variant_flag':r231['private_native_direct_six_variant_flag'],'private_web_admitted':[2,4],'original_public_web_admitted':[4],'r235_readback_global':r235['readback_global'],'r235_readback_schema':r235['readback_schema'],'r235_native_age_limit_ms':1500,'r232_native_group_structure_contact_bounds':r232['bounds'],'scope':'Includes R235 distinct optional passive stable build/horse queue/current authored horse projection observation from actual native commands only. Exact R229 current native horse/leather/cartway source and 804 actual imported assets preserved. R232 actual same-target group native structure assault contact distribution only after accepted normal attack; R235 read-only current visible selected own worker aim/actual native event observation for native 2P. No direct action, hidden data, extra public admission, hardware/raster guarantee, or automatic optional flags.'}
dump(D/'source-receipt.json',receipt);print(sha(D/'source-receipt.json'))
