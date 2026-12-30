#!/usr/bin/env python3
from pathlib import Path
import hashlib,json,sys
D=Path(__file__).resolve().parent;W=D.parent; B=W/'vc-r236-integrated-private-source';P=B/'project'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(p,h):
 assert sha(p)==h,p
 return json.loads(p.read_text())
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
base_pin='8c14a6afaeab5b4800aff1c400a301c456cea3d843e969360376bc982c1b128b'
bi=load(B/'actual-import-receipt.json',base_pin)
old=load(B/'actual-full-files.json',bi['full_files_sha256']); source=load(B/'actual-source-files.json',bi['source_files_sha256']); imports=load(B/'actual-import-files.json',bi['import_files_sha256'])
assert len(source)==2612 and len(imports)==804 and len(old)==3505 and source=={k:v for k,v in old.items() if not k.startswith('.godot/')} and imports=={k:v for k,v in old.items() if k.startswith('.godot/imported/')}
assert sha(B/'source-receipt.json')==bi['source_receipt_sha256']; pins={}; changes={}; gen=D/'generated';gen.mkdir(exist_ok=True)
def carry(p,h):pins[str(p.relative_to(W))]=h;return load(p,h)
def add(rel,p,before,after):
 assert rel not in changes and old.get(rel)==before and sha(p)==after and (before is None or sha(P/rel)==before),rel
 changes[rel]={'before':before,'after':after,'bytes':p.stat().st_size,'from':str(p.relative_to(W))}
def replace(t,a,b):assert t.count(a)==1 and b not in t,(a,t.count(a));return t.replace(a,b,1)
p242=W/'vc-r242-duel-loaded-ground-motion-prep/source-receipt.json';r242=carry(p242,'753b7d4b38c2b51fa17a00a633c976e9e4fb4f7b2e8d0f409d96b97e536a0e7f')
assert r242['base_import_receipt']==base_pin and r242['source_only'] and not r242['actual_runtime']
for rel,row in r242['files'].items():
 assert old[rel]==row['before'] and sha(p242.parent/'overlay'/rel)==row['after'] and sha(P/rel)==row['before']
 if rel in ['frontier_team_match.gd','frontier_team_view.gd']:add(rel,p242.parent/'overlay'/rel,row['before'],row['after'])
# R243 one passive native observation, no stored actor/model save fields.
rel='frontier_v17_civic_crossroads_timber_match.gd';f=p242.parent/'overlay'/rel;t=f.read_text()
signal_anchor='func r242_loaded_worker_eligible(seat:int,id:int)->bool:';signal_insert='signal r243_loaded_waypoint_stopped(actor_id:int,cell:Vector2i,cargo:int,material:int,job:int,native_tick:int)\n\n'+signal_anchor
emit_anchor='\ta.mode="gather"\n\t_go_home(a)\n\treturn true\n';emit_insert='\tr243_loaded_waypoint_stopped.emit(a.id,a.pos,a.cargo,a.material,a.job,ticks)\n'+emit_anchor
u=replace(replace(t,signal_anchor,signal_insert),emit_anchor,emit_insert)
assert u.replace(emit_insert,emit_anchor,1).replace(signal_insert,signal_anchor,1)==t
p=gen/rel;p.write_text(u);add(rel,p,old[rel],sha(p));changes[rel]['r242_forward']=r242['files'][rel]['after'];changes[rel]['passive_signal_only_after_r242']=True
# Exact standalone R241 and R239 replay, inverse proves current R242 view preserved.
p241=W/'vc-r241-duel-native-current-selection-aim-prep/receipt.json';r241=carry(p241,'6621bc0cb032f28bbcb3be5761ff3b6115b0e92c901f54918db5d6eb3b3c98ea')
ph=W/'vc-r242-r239-duel-hud-forward-merge-prep/receipt.json';rh=carry(ph,'b6d646450a8efe578ff6fc4eb0e321fca67d5eb97de6b6ef5c617e95caf21d4a')
rel='frontier_r62_duel_art_view.gd';original=(P/rel).read_text();standalone=(p241.parent/'overlay'/rel).read_text();assert sha(p241.parent/'overlay'/rel)==r241['changed_source'][rel]['after']
anchors=[('window.ValleyCrownR235DuelAim=Object.assign(', 'window.ValleyCrownR241DuelAim=Object.assign('),('delete window.ValleyCrownR235DuelAim;', 'delete window.ValleyCrownR235DuelAim;delete window.ValleyCrownR241DuelAim;')]
z=original
for a,b in anchors:z=replace(z,a,b)
assert z==standalone
hudrow=next(row for row in rh['changes'] if row['path']==rel); hud=[(row['before'],row['after']) for row in hudrow['anchors']];z=original
for a,b in hud:z=replace(z,a,b)
assert z==(ph.parent/rel).read_text() and sha(ph.parent/rel)==hudrow['after']
t=(p242.parent/'overlay'/rel).read_text();u=t
for a,b in anchors+hud:u=replace(u,a,b)
inv=u
for a,b in reversed(anchors+hud):assert inv.count(b)==1;inv=inv.replace(b,a,1)
assert inv==t
# Distinct R243 observer schema gets its own global and clears all earlier names.
a='window.ValleyCrownR241DuelAim=Object.assign(';b='window.ValleyCrownR243DuelAim=Object.assign('
c='delete window.ValleyCrownR235DuelAim;delete window.ValleyCrownR241DuelAim;';d=c+'delete window.ValleyCrownR243DuelAim;'
prior_view=u;u=replace(replace(u,a,b),c,d);assert u.replace(d,c,1).replace(b,a,1)==prior_view
p=gen/rel;p.write_text(u);add(rel,p,old[rel],sha(p));changes[rel]['exact_standalone_r241_view']=r241['changed_source'][rel]['after'];changes[rel]['exact_standalone_r239_view']=hudrow['after'];changes[rel]['exact_r242_view']=r242['files'][rel]['after'];changes[rel]['inverse_preserves_r242']=True
rel='frontier_r239_duel_field_hud.gd';row=next(row for row in rh['changes'] if row['path']==rel);add(rel,ph.parent/rel,None,row['after'])
# R241 helper adaptation provided by owner; require exact receipt arguments.
assert len(sys.argv)==3,'usage compose.py <adaptation receipt path under workspace> <sha>'
pa=Path(sys.argv[1]).resolve();assert pa.is_relative_to(W);ra=carry(pa,sys.argv[2])
# Frozen adaptation source path and hash will be checked from receipt with
# narrow explicit contract rather than any unverified source replacement.
rel='frontier_r235_duel_move_aim.gd';ha=pa.parent/'frontier_r235_duel_move_aim.gd'
if not ha.exists():ha=pa.parent/'overlay'/rel
assert ra['base_r241_receipt_sha256']==sha(p241) and ra['source_r242_loaded_manual_receipt_sha256']==sha(p242) and ra['source_only'] and not ra['actual_runtime'] and ra['requested_readback_global']=='ValleyCrownR243DuelAim' and ra['readback_schema']=='vc-r243-duel-current-selection-loaded-move-aim/1' and ra['native_age_limit_ms']==1500
assert ha.is_file() and sha(ha)==ra['changed_source'][rel]['after'] and r241['changed_source'][rel]['after']==ra['changed_source'][rel]['before']
assert 'r242_loaded_worker_eligible' in ha.read_text() and 'r243_loaded_waypoint_stopped' in ha.read_text()
add(rel,ha,old[rel],sha(ha))
# Prior current route/quality/horse/production authority unchanged except
# no-op hooks on base shared model/view and scoped exact V17 duel command.
prior=carry(W/'vc-r236-native-duel-aim-assault-contact-prep/source-receipt.json',bi['candidate_overlay_receipt_sha256'])
guard={k:old[k] for k in prior['unchanged_critical_source_pins']};guard.update({k:old[k] for k in ['frontier_r51_spacing_view.gd','frontier_r115_paid_market_witness.gd','frontier_r130_native_armored_spear.gd','frontier_r49_timber_native_traffic_candidate.gd']});assert all(k not in changes and sha(P/k)==h for k,h in guard.items())
target=old|{k:v['after'] for k,v in changes.items()};ts={k:v for k,v in target.items() if not k.startswith('.godot/')};ti={k:v for k,v in target.items() if k.startswith('.godot/imported/')};assert ti==imports and len(changes)==6 and len(ts)==2613 and len(target)==3506
for n,x in [('source',ts),('import',ti),('pre-import-full',target)]:dump(D/f'expected-{n}-files.json',x)
receipt={**{k:prior[k] for k in ['ordinary_private_launch_flags','explicit_optional_four_flags','specialized_private_paid_horse_web_flags','horse_observer_requires_horse_flag','optional_aa_and_ibl_mutually_exclusive','optional_flags_default_off','private_native_direct_six_variant_flag','private_web_admitted','original_public_web_admitted']},'schema':'vc-r243-integrated-duel-hud-manual-loaded-native-source/1','actual_base_import':True,'actual_new_import':False,'actual_native':False,'actual_raster':False,'actual_browser':False,'actual_export':False,'public':False,'base':str(P),'base_actual_import_receipt_sha256':base_pin,'base_source_receipt_sha256':bi['source_receipt_sha256'],'base_source_files_sha256':bi['source_files_sha256'],'base_import_files_sha256':bi['import_files_sha256'],'base_full_files_sha256':bi['full_files_sha256'],'source_component_receipt_pins':pins,'changed_source':changes,'unchanged_critical_source_pins':guard,'new_immutable_raw':{},'actual_expected_new_source_sidecars':['frontier_r239_duel_field_hud.gd.uid'],'expected_pre_import_source_count':len(ts),'expected_pre_import_import_count':len(ti),'expected_pre_import_full_count':len(target),'expected_postimport_source_count':len(ts)+1,'expected_postimport_import_count':len(ti),'expected_source_files_sha256':sha(D/'expected-source-files.json'),'expected_import_files_sha256':sha(D/'expected-import-files.json'),'expected_pre_import_full_files_sha256':sha(D/'expected-pre-import-full-files.json'),'r243_readback_global':ra['requested_readback_global'],'r243_readback_schema':ra['readback_schema'],'r243_native_age_limit_ms':1500,'native_fixture_path':str((p242.parent/'proof_r242_native_loaded_motion.gd').relative_to(W)),'native_fixture_sha256':sha(p242.parent/'proof_r242_native_loaded_motion.gd'),'scope':'R239 duel HUD; R241 fresh exact compact readback with R242 human single loaded ground eligibility and passive R243 actual native waypoint stopped (only compare actual position to exact accepted waypoint); native original cargo and paid physical deposit unchanged. All other route/AI/ordinary order_move, current paid horse, saves and public defaults preserved. No actual new proof yet.'}
dump(D/'source-receipt.json',receipt);print(sha(D/'source-receipt.json'));print(len(ts),len(ti),len(target))
