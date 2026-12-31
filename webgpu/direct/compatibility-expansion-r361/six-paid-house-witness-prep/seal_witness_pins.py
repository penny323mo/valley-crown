#!/usr/bin/env python3
"""Source preflight or seal one exact future corrected private stage; no browser/export."""
from pathlib import Path
import argparse,hashlib,json,re
D=Path(__file__).resolve().parent;W=D.parent
P=W/'vc-r346-next-six-live-house-roof-witness-prep/frozen-pins.json'
BASE=W/'vc-r358-integrated-private-source'
R358S='ee43c9347c78af80d7408416eb66deed16fe5c0a49aee3d7a89eb40d2ce03940'
R358I='4cd3c77c60138677d0fb9155d40a92261dfc93e52622adc5e7267934ed352086'
R358Q='eca57b8a8e93b40231736b347dc8edad043a84204585db6e952bb087dc1160aa'
R354='5a0890ad11e0978280a9a14549a85a743f950a8b9a82949046caa0609a7a509e'
R346='33064b8d280e546d39ccbee43e18d7a23504ac94842c7d1c580fa775ea4375cf'
FIX='4fbf73469aae089582cb5f69be96125385e4b032e0503a6aa1bf923b25a8d6da'
R360_OLD='e5a303fb4153e66063c2eaa29527e55b532d5979f2fd9552ac017b8103f8e275'
R361_RECIPE='24df70654fbd553092aa01df5cf89fc2b0b52d5a86634f8e696addb7f9e532f8'
R361_SOURCE='ed4058cf57bb17e25a4b77c3ba8f13c76b2e0a47626e934c73f8a582a3e0d95d'
R361_CORR='8c2057093ea431643966bb137a373ba28242fe63ce7b226647475a58c848968c' 
FIXRECEIPT='d5ee2af563f062d429a1371c65ceb7ad753e48abe5dbd50975966db176b4dbbb'
p=argparse.ArgumentParser()
for name in ('source','recipe','export','stage'):
 p.add_argument('--'+name,type=Path,required=name in ('source','recipe'));p.add_argument('--'+name+'-sha',required=name in ('source','recipe'))
p.add_argument('--import-sha',required=True);p.add_argument('--check-source-only',action='store_true');a=p.parse_args()
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
read=lambda p:json.loads(p.read_text())
sp=a.source/'source-receipt.json';ip=a.source/'actual-import-receipt.json';s=read(sp);i=read(ip);q=read(a.recipe)
assert sha(sp)==a.source_sha and sha(ip)==a.import_sha and sha(a.recipe)==a.recipe_sha and s['actual_materialization'] and s['candidate_overlay_receipt_sha256']==i['candidate_overlay_receipt_sha256']==a.recipe_sha and i['source_receipt_sha256']==a.source_sha and i['actual_import_exit']==0 and q['final_sealed'] and not s['public'] and not i['public'] and not q['public']
assert sha(BASE/'source-receipt.json')==R358S and sha(BASE/'actual-import-receipt.json')==R358I
old=read(BASE/'actual-source-files.json');cur=read(a.source/'actual-source-files.json')
for name in ('source','import','full'):assert sha(a.source/f'actual-{name}-files.json')==i[f'{name}_files_sha256']
assert i['source_count']==q['expected_source_count'] and i['import_count']==q['expected_import_count'] and i['full_count']==q['expected_full_count'] and i['actual_uid_path_to_id_map_exact'] and not i['actual_uid_changed'] and not i['actual_uid_removed'] and i['actual_uid_serialization_order_changed'] is False and not i['changed_imports'] and i['no_import_rerun']
old_uid=read(BASE/'actual-uid-path-map-files.json');new_uid=read(a.source/'actual-uid-path-map-files.json')
assert len(old_uid)==1201 and all(new_uid.get(k)==v for k,v in old_uid.items()) and sha(a.source/'actual-uid-path-map-files.json')==i['actual_uid_semantic_map_sha256']
assert read(BASE/'actual-import-files.json')==read(a.source/'actual-import-files.json')
isbase=a.source_sha==R358S
if isbase:
 assert a.import_sha==R358I and a.recipe_sha==R358Q and cur==old
else:
 assert q['base_source_receipt_sha256']==R358S and q['base_actual_import_receipt_sha256']==i['base_actual_import_receipt_sha256']==R358I
 assert set(old)<=set(cur) and set(cur)-set(old)==set(q['new_source_paths'])|set(q['new_source_sidecars']) and {k for k in old if old[k]!=cur[k]}==set(q['changed_source'])-set(q['new_source_paths'])
 assert set(new_uid)-set(old_uid)==set(q['expected_new_uid_cache_paths'])
 for k,v in q['changed_source'].items():assert old.get(k)==v['before'] and cur[k]==v['after'] and sha(a.source/'project'/k)==v['after']
 assert cur['frontier_r351_six_keep_materials.gd']==FIX and sha(a.source/'project/frontier_r351_six_keep_materials.gd')==FIX
 assert a.source_sha==R361_SOURCE and a.recipe_sha==R361_RECIPE
 # Independent byte-exact indentation-only correction; no strict gates relaxed.
 corr=W/'vc-r361-indent-correction-prep/correction-receipt.json';c=read(corr)
 held=W/'vc-r361-indent-correction-prep/held-r359-original.gd.txt';corrected=a.source/'project/frontier_r351_six_keep_materials.gd'
 assert sha(corr)==R361_CORR==q['source_component_receipt_pins']['vc-r361-indent-correction-prep/correction-receipt.json'] and sha(held)==R360_OLD and sha(corrected)==FIX
 assert c['exact_before']==R360_OLD and c['exact_after']==FIX and c['nonindent_bytes_exact'] and c['exact_forward_inverse'] and c['changed_line_count']==65 and not c['actual_import'] and not c['actual_export']
 raw=held.read_bytes().splitlines(keepends=True);new=corrected.read_bytes().splitlines(keepends=True)
 assert len(raw)==len(new) and sum(x!=y for x,y in zip(raw,new))==65
 assert all(x==y or (x.startswith(b' ') and (len(x)-len(x.lstrip(b' ')))>0 and not x.lstrip(b' ').startswith(b'\t') and y==b'\t'*(len(x)-len(x.lstrip(b' ')))+x.lstrip(b' ')) for x,y in zip(raw,new))

 assert q['source_component_receipt_pins']['vc-r360-keep-authored-partition-prep/source-receipt.json']==FIXRECEIPT and sha(W/'vc-r360-keep-authored-partition-prep/source-receipt.json')==FIXRECEIPT
for k,digest in q['source_component_receipt_pins'].items():assert sha(W/k)==digest
# Exact house stage, leather, roof diagnostic APIs must remain source-identical.
for k in ('frontier_team_role_occupancy.gd','frontier_map_layout.gd','frontier_realm_construction_art.gd','frontier_r341_six_house_thatch.gd','frontier_r316_six_worker_wool.gd','frontier_r224_native_worker_leather.gd'):
 assert cur[k]==old[k] and sha(a.source/'project'/k)==cur[k]
def methods(path,names):
 t=path.read_text()
 out={}
 for name in names:
  m=re.search(r'^func '+name+r'\([^\n]*\n(?:\t[^\n]*\n|\n)*',t,re.M);assert m,name
  out[name]=m.group()
 return out
# HUD may acquire additional batch-training buttons. Pin the actual file in
# the reviewed overlay and preserve exact prior selection/roof publication.
hud='frontier_r301_six_native_hud.gd'
assert sha(a.source/'project'/hud)==cur[hud]
assert methods(BASE/'project'/hud,['_r341_worker_shortcut_observation'])==methods(a.source/'project'/hud,['_r341_worker_shortcut_observation'])
for literal in ('"r341_native_worker_shortcut":_r341_worker_shortcut_observation(v)','"r341_native_house_thatch":v.r341_house_thatch_receipt() if v.has_method("r341_house_thatch_receipt") else {}'):
 assert literal in (a.source/'project'/hud).read_text()
# Anticipated R359 military/AI additions must not alter paid placement semantics.
for k,names in [('frontier_r46_parallel_fronts_view.gd',['_r316_local_placement','_r316_current_placement_candidates','_r312_native_paid_transition','_r312_current_own_site','r356_construction_receipt']),('frontier_team_match.gd',['site_footprint','site_contact','_build_site']),('frontier_v45_civic_parallel_fronts_match_candidate.gd',['setup','_allocate_parallel'])]:
 assert methods(BASE/'project'/k,names)==methods(a.source/'project'/k,names)
h346=W/'vc-r346-six-live-house-roof-browser-proof/receipt.json';h354=W/'vc-r354-six-paid-barracks-spear-browser-proof/receipt.json';h=read(h346);held=read(h354)
assert sha(h346)==R346 and h['actual_gameplay_house_completed_pass'] and h['actual_exact_event_time_debit_seen'] and not h['actual_roof_binding_bracket_qualified'] and sha(h354)==R354 and held['actual_barracks_armed'] and not held['actual_paid_barracks_dispatch_pass'] and held['actual_R354_dense_tree_bracket_qualified']
assert sha(P)=='ef6e22591239fc14b22bddd2474dc48c48b6ea0f84c149fffce60f8e9bb37f1b' and read(P).get('schema')=='vc-r346-live-native-house-roof-witness-pins/1'
b=read(P);prep=D/'source-receipt.json'
if prep.exists():
 for k,v in read(prep)['files'].items():assert sha(D/k)==v
f=D/'frozen-pins.json';assert not f.exists()
if a.check_source_only:
 assert a.export is None and a.stage is None and a.export_sha is None and a.stage_sha is None
 print(json.dumps({'source_preflight_pass':True,'source':a.source_sha,'import':a.import_sha,'recipe':a.recipe_sha,'actual_source_count':i['source_count'],'actual_uid_count':i['actual_uid_records'],'prior_R346':R346,'prior_R354_HOLD':R354,'corrected_R360_partition_source_present':not isbase,'R358_known_dependency_HOLD':isbase,'future_stage_sealed':False,'actual_browser':False},sort_keys=True));raise SystemExit(0)
assert not isbase and a.source_sha==R361_SOURCE and a.recipe_sha==R361_RECIPE,'DO NOT RUN R358 OR R359 KNOWN HOLD: exact R361 indentation-only correction, actual import and fresh stage required'
assert prep.exists() and all((a.export,a.export_sha,a.stage,a.stage_sha))
ep=a.export/'export-receipt.json';rp=a.stage/'stage-receipt.json';mp=a.stage/'native-only-manifest.json';e=read(ep);r=read(rp);m=read(mp)
assert sha(rp)==a.stage_sha and sha(ep)==a.export_sha==r['actual_export_sha256'] and sha(mp)==r['manifest_sha256'] and r['actual_current_source_receipt_sha256']==a.source_sha and r['actual_current_import_receipt_sha256']==a.import_sha and e['source_receipt_sha256']==a.source_sha and e['actual_import_receipt_sha256']==a.import_sha and e['actual_export'] and e['actual_corrected_source_recipe_sha256']==a.recipe_sha and e['pack_sha256']==r['pack_sha256']==m['pack']['sha256']
assert r['private'] and not r['public'] and r['native_only_private'] and r['transport_variant']=='r179-exclusive-verified-mainpack-adoption' and not r['actual_pack_adoption_runtime_proven'] and not r['actual_memory_rss_proven'] and r['pack_sha256'] not in (h['pack_sha256'],held['pack_sha256'])
flags=m['private_user_args'];assert flags==b['flags'] and len(flags)==16 and flags[-1]=='--r272-private-six-balanced-web'
version=re.fullmatch(r'vc-(r\d+)-native-only-stage-receipt/1',r['schema']).group(1)
assert int(version[1:])>=359 and m['schema']==f'vc-{version}-private-native-only-stage/1' and m['engine_glue']['sha256']==r['actual_private_engine_glue_sha256']
boot=re.sub(r'\s+','',(a.stage/'runtime/native-only-boot.mjs').read_text()).replace('"',"'")
guard='JSON.stringify(m.private_user_args)===JSON.stringify(['+','.join("'"+x+"'" for x in flags)+'])'
assert guard in boot and boot.index(guard)<boot.index("args:['--main-pack',p.path,'--',...m.private_user_args]")
o=dict(b);o.update(schema='vc-next-live-native-house-stages-witness-pins/1',source_sha256=a.source_sha,source_directory=str(a.source.resolve()),recipe_sha256=a.recipe_sha,import_sha256=a.import_sha,export_sha256=a.export_sha,stage_sha256=a.stage_sha,manifest_sha256=sha(mp),pack_sha256=r['pack_sha256'],readback_version=version.upper(),prep_receipt_sha256=sha(prep),actual_prior_R346_completed_house_receipt_sha256=R346,actual_prior_R354_compact_barracks_HOLD_sha256=R354,actual_house_mask_offsets=read(D/'verified-house-mask.json')['offsets'],corrected_R360_partition_source_present=True,actual_R361_indentation_only_correction_sha256=R361_CORR,actual_r341_worker_shortcut_observer_source_sha256=cur[hud])
f.write_text(json.dumps(o,sort_keys=True,indent=2)+'\n');print(sha(f))
