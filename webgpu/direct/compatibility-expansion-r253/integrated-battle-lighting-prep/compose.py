#!/usr/bin/env python3
from pathlib import Path
import hashlib,json,sys
D=Path(__file__).resolve().parent;W=D.parent;B=W/'vc-r248-integrated-private-source';P=B/'project'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(p,h):assert sha(p)==h,p;return json.loads(p.read_text())
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
base_pin='d0b1a4b8dd4abc8413b74f832426fe8bc962bcc5a973fb88ec490a1368dc56bd';bi=load(B/'actual-import-receipt.json',base_pin)
old=load(B/'actual-full-files.json',bi['full_files_sha256']);source=load(B/'actual-source-files.json',bi['source_files_sha256']);imports=load(B/'actual-import-files.json',bi['import_files_sha256'])
assert len(source)==2614 and len(imports)==804 and len(old)==3507 and source=={k:v for k,v in old.items() if not k.startswith('.godot/')} and imports=={k:v for k,v in old.items() if k.startswith('.godot/imported/')}
assert sha(B/'source-receipt.json')==bi['source_receipt_sha256'];pins={};changes={};gen=D/'generated';gen.mkdir(exist_ok=True)
def carry(p,h):pins[str(p.relative_to(W))]=h;return load(p,h)
def add(rel,p,before,after):
 assert rel not in changes and old.get(rel)==before and sha(p)==after and (before is None or sha(P/rel)==before),rel
 changes[rel]={'before':before,'after':after,'bytes':p.stat().st_size,'from':str(p.relative_to(W))}
def apply(t,a,b):
 assert t.count(a)==1 and b not in t,(a,t.count(a));return t.replace(a,b,1)
prior=carry(W/'vc-r248-integrated-current-touch-prep/source-receipt.json',bi['candidate_overlay_receipt_sha256'])
p249=W/'vc-r249-native-committed-battle-cues-prep/receipt.json';r249=carry(p249,'516028521fada58291e54c1a12611de04bda3aad0a4e6fabbd7c9ef73b29d0ea')
assert r249['base']==str(W/'vc-r243-integrated-private-source/project') and r249['status']=='source-only; no actual run/import/raster/remote' and r249['future_uid']=='frontier_r249_native_battle_cues.gd.uid'
b243=Path(r249['base']);old243=load(b243.parent/'actual-import-receipt.json','607bdf399e71eb0049ceb07370759fbd82777ca36fcf244188c376ca3e4450c5'); assert sha(P/'frontier_battle_fx.gd')==source['frontier_battle_fx.gd']==r249['exact_existing_fx_sha256']
rel='frontier_r51_spacing_view.gd';view=(P/rel).read_text()
for row in r249['changes']:
 name=row['path'];f=p249.parent/name;assert sha(f)==row['after_sha256']
 if row['before_sha256'] is not None:
  assert sha(b243/name)==row['before_sha256'];t=(b243/name).read_text();u=t
  for a in row['anchors']:u=apply(u,a['before'],a['after'])
  assert u==f.read_text()
  for a in reversed(row['anchors']):assert u.count(a['after'])==1;u=u.replace(a['after'],a['before'],1)
  assert u==t
 if name!=rel:add(name,f,row['before_sha256'],row['after_sha256'])
row=next(r for r in r249['changes'] if r['path']==rel)
# R245 actual current readback must stay FIRST after genuine base refresh.
# Split R249 original refresh insertion, move only cue tick after exact
# existing R245 aim call, retain its first-publication performance intent.
anchor=row['anchors'][0];assert anchor['before']=='func refresh(delta:float):\n\tsuper.refresh(delta)' and anchor['after'].endswith('\n\tr249_battle_cues.tick(self,delta)')
head=anchor['after'].removesuffix('\n\tr249_battle_cues.tick(self,delta)')
current_aim='\tr90_compact_aim.tick(self)'
assert view.count(current_aim)==1 and '\tsuper.refresh(delta)\n\t# The actual base refresh already commits native actor transforms' in view
steps=[(anchor['before'],head),(current_aim,current_aim+'\n\tr249_battle_cues.tick(self,delta)')]+[(a['before'],a['after']) for a in row['anchors'][1:]]
merged=view
for a,b in steps:merged=apply(merged,a,b)
back=merged
for a,b in reversed(steps):assert back.count(b)==1;back=back.replace(b,a,1)
assert back==view and merged.index('r90_compact_aim.tick(self)')<merged.index('r249_battle_cues.tick(self,delta)')
R249_VIEW=merged
# R252 optional exact IBL final source owner receipt/anchors appended after
# frozen current battle-cue integration. No blind full view overwrite.
assert len(sys.argv)==3,'usage compose.py <exact R252 receipt path> <sha>'
p252=Path(sys.argv[1]).resolve();assert p252.is_relative_to(W);r252=carry(p252,sys.argv[2])
assert sys.argv[2]=='718174e867d0b43df7632c6ed18a99a7ebbad7c5371425546bc3358e5a5cf7a7' and r252['actual_base_r243_source_receipt_sha256']==old243['source_receipt_sha256'] and r252['actual_active_battle_stability_gate_preserved'] and r252['default_off'] and not r252['actual_runtime'] and not r252['actual_import'] and not r252['actual_browser'] and not r252['public'] and r252['new_uid_expectations']==0 and r252['new_resources']==[] and r252['soft_loading_limit_ms']==1500 and r252['one_native_postdraw_or_timeout'] and r252['explicit_dual_flags']==['--r220-native-static-sky-ibl-private','--r252-native-sky-loading-private']
for name,h in r252['source_files'].items():assert sha(p252.parent/name)==h
carry(W/'vc-r250-native-ibl-browser-proof/receipt.json',r252['actual_r250_hold_receipt_sha256'])
# Verify source owner pins and replay exact functions; no execution of
# their __main__ generation or any native/engine process.
import importlib.util
q=p252.parent/'compose.py';assert sha(q)=='deedef2c3ba7c59c5fe1ddf132fe959c7573215e7f058030e6dc684c80f38e8f'
assert sha(p252.parent/'frontier_r51_spacing_view.gd')=='2b03f2c169cb727bef9800cb38e9c0ce1035384e96a1e5c99865f9317bbbd898' and sha(p252.parent/'frontier_r220_native_sky_ibl.gd')=='e71b3b07f19d2e5d17ee70011c285b3860d60829f6a2dd1ff6bdc48d859351c8'
spec=importlib.util.spec_from_file_location('r252_source_replay',q);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
assert mod.oldv==(b243/rel).read_text() and mod.patch_view(mod.oldv)==(p252.parent/rel).read_text()
helper='frontier_r220_native_sky_ibl.gd';assert sha(P/helper)==sha(b243/helper)=='0f7214e8d2c89fdfb3adf403740f4ab89e4c34f25a48a77275956134f3fbea89';assert mod.patch_helper((P/helper).read_text())==(p252.parent/helper).read_text()
add(helper,p252.parent/helper,source[helper],sha(p252.parent/helper))
# R245's exact touch clear line occupies one old R252 anchor. Remove it
# temporarily only for forward anchor replay, reinsert after R252 loading
# input fence and before original command trace. Reverse all edits exactly.
r245_clear='\tif event is InputEventScreenTouch and event.device!=InputEvent.DEVICE_ID_EMULATION:r245_direct_pick_resolution.clear()\n'
base_input='func _unhandled_input(event:InputEvent):\n'
trace='\tif is_instance_valid(r123_command_trace):r123_command_trace.world_unhandled(self,event)'
old_input=base_input+r245_clear+trace
stripped=apply(R249_VIEW,old_input,base_input+trace)
record=[]
def track(s,a,b):record.append((a,b));return apply(s,a,b)
mod.one=track
forward=mod.patch_view(stripped)
fenced=base_input+'\tif r252_loading:\n\t\tget_viewport().set_input_as_handled();return\n'+trace
final=apply(forward,fenced,fenced.replace(trace,r245_clear+trace,1))
inv=final.replace(fenced.replace(trace,r245_clear+trace,1),fenced,1);assert inv==forward
for a,b in reversed(record):
 assert inv.count(b)==1,(a,inv.count(b));inv=inv.replace(b,a,1)
assert inv==stripped and inv.replace(base_input+trace,old_input,1)==R249_VIEW
assert final.index('r90_compact_aim.tick(self)')<final.index('r249_battle_cues.tick(self,delta)') and final.count(r245_clear)==1
p=gen/rel;p.write_text(final);add(rel,p,source[rel],sha(p));changes[rel]['r249_standalone']=row['after_sha256'];changes[rel]['r252_standalone']=sha(p252.parent/rel);changes[rel]['exact_forward_inverse_preserves_r248']=True;changes[rel]['r245_compact_aim_before_optional_art']=True;changes[rel]['r245_touch_clear_after_loading_fence']=True
# Every R247 2P current touch, loaded authority and HUD remain exact.
guard={k:old[k] for k in prior['unchanged_critical_source_pins'] if k not in changes}
for k in ['frontier_r62_duel_art_view.gd','frontier_r235_duel_move_aim.gd','frontier_r90_native_compact_aim.gd','frontier_r239_duel_field_hud.gd','frontier_team_match.gd','frontier_v17_civic_crossroads_timber_match.gd','frontier_battle_fx.gd','frontier_r115_paid_market_witness.gd','frontier_r220_native_sky_ibl.gdshader','export_presets.cfg']:
 assert k not in changes;guard[k]=old[k]
assert all(sha(P/k)==v for k,v in guard.items())
target=old|{k:v['after'] for k,v in changes.items()};ts={k:v for k,v in target.items() if not k.startswith('.godot/')};ti={k:v for k,v in target.items() if k.startswith('.godot/imported/')}
assert ti==imports and len(changes)==4 and len(ts)==2615 and len(target)==3508
sides=['frontier_r249_native_battle_cues.gd.uid'];assert set(k+'.uid' for k,v in changes.items() if v['before'] is None)==set(sides)
for n,x in [('source',ts),('import',ti),('pre-import-full',target)]:dump(D/f'expected-{n}-files.json',x)
flags=prior['ordinary_private_launch_flags'];optional=prior['explicit_optional_four_flags']+['--r249-native-battle-cues','--r252-native-sky-loading-private'];assert len(flags)==11 and not set(flags)&set(optional)
receipt={**{k:prior[k] for k in ['ordinary_private_launch_flags','specialized_private_paid_horse_web_flags','horse_observer_requires_horse_flag','optional_aa_and_ibl_mutually_exclusive','optional_flags_default_off','private_native_direct_six_variant_flag','private_web_admitted','original_public_web_admitted','r247_readback_global','r247_readback_schema','r247_native_age_limit_ms']},'explicit_optional_four_flags':optional,'explicit_private_committed_battle_cue_flags':flags+['--r249-native-battle-cues'],'explicit_private_fresh_ibl_loading_flags':flags+['--r220-native-static-sky-ibl-private','--r252-native-sky-loading-private'],'r252_requires_existing_ibl_and_excludes_aa':True,'schema':'vc-r253-integrated-committed-battle-and-fresh-lighting-source/1','actual_base_import':True,'actual_new_import':False,'actual_native':False,'actual_raster':False,'actual_browser':False,'actual_export':False,'public':False,'base':str(P),'base_actual_import_receipt_sha256':base_pin,'base_source_receipt_sha256':bi['source_receipt_sha256'],'base_source_files_sha256':bi['source_files_sha256'],'base_import_files_sha256':bi['import_files_sha256'],'base_full_files_sha256':bi['full_files_sha256'],'source_component_receipt_pins':pins,'changed_source':changes,'unchanged_critical_source_pins':guard,'new_immutable_raw':{},'actual_expected_new_source_sidecars':sides,'expected_pre_import_source_count':len(ts),'expected_pre_import_import_count':len(ti),'expected_pre_import_full_count':len(target),'expected_postimport_source_count':len(ts)+len(sides),'expected_postimport_import_count':len(ti),'expected_source_files_sha256':sha(D/'expected-source-files.json'),'expected_import_files_sha256':sha(D/'expected-import-files.json'),'expected_pre_import_full_files_sha256':sha(D/'expected-pre-import-full-files.json'),'scope':'R249 optional actual native unit hit cues only after genuine HP loss, visible current projection/fog and existing FX; R252 dual-opt-in exact same-model pre-tick0 fresh loading, existing one-shot native drawing and bounded 1500ms soft deadline restoring original if unqualified, no active battle stability override. Current R245 early native aim untouched before optional art and current R247 2P route/loaded worker/HUD untouched. R240 rider not included. No actual new proof.'}
dump(D/'source-receipt.json',receipt);print(sha(D/'source-receipt.json'));print(len(ts),len(ti),len(target))
