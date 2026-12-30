#!/usr/bin/env python3
"""Source-only preflight or seal exactly one distinct future actual R346 private adopted stage. No browser/export."""
from pathlib import Path
import argparse,hashlib,json,re
D=Path(__file__).resolve().parent;W=D.parent
SOURCE='3f94475c5d98a7d53ae136e52a9d9b8873ba6421e492c52779f9334a1b9b54c2'
IMPORT='7930706671769f84317e937cce53907e6f75030fd6aacf08637e70877b78d415'
RECIPE='1d918520d8a95d8d9b8a76520e054104a01ef0f28d80e403c976822cc7a7942d'
OLD='c3c47aff1706d62ba7a512b5df3d3bbb92533f68de8739117b89d09c7f7c2012'
HOLD='bebc8f850eb3628eea4fb8ec8eb33fd67348285ef10b16cbfded00523e1c32d9'
LIVE='058b25749405c3ee0e422d00d32bba978b4b9a93cc82a2218a3a68b136944cef'
SEM='35e903ed44402e05d2be56159a3c92cf262c5a045c1308162f65c686eaddde83'
p=argparse.ArgumentParser()
for name in ('stage','export','source','recipe'):
 p.add_argument('--'+name,type=Path,required=name in ('source','recipe'));p.add_argument('--'+name+'-sha',required=name in ('source','recipe'))
p.add_argument('--import-sha',required=True);p.add_argument('--check-source-only',action='store_true');a=p.parse_args()
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
get=lambda p:json.loads(p.read_text());sp=a.source/'source-receipt.json';ip=a.source/'actual-import-receipt.json';s=get(sp);i=get(ip);q=get(a.recipe)
prior=W/'vc-r341-next-six-house-roof-witness-prep/frozen-pins.json';assert sha(prior)==OLD;b=get(prior);oldroot=W/'vc-r342-integrated-private-source';oldi=get(oldroot/'actual-import-receipt.json')
priorhold=W/'vc-r342-six-house-roof-browser-proof/receipt.json';h=get(priorhold);assert sha(priorhold)==HOLD and h['blocked_phase']=='place_native_house_fresh_compact_candidate' and h['actual_native_worker_shortcut_dispatch_pass'] and h['actual_house_armed'] and not h['actual_paid_house_dispatch_pass'] and h['actual_gameplay_stopped_without_retry'] and 'place_native_house' not in h['touches'] and h['actual_opening_pine_fallback_bracket_qualified'] and sha(priorhold.parent/h['screenshot']['path'])==h['screenshot']['sha256']=='583f47396aeaf979178363ef9183f6e8046b6db9e3297016098a45ba334454c2'
live=W/'vc-r344-next-six-live-placement-witness-prep';assert sha(live/'source-receipt.json')==LIVE
for k,digest in get(live/'source-receipt.json')['files'].items():assert sha(live/k)==digest
assert sha(D/'compact.js')=='9ea142bc445ed5036680a0a2005b2a05aab7bb2f57aca783f25775c324ee7198'
alt=W/'vc-r341-next-six-barracks-hud-witness-prep';assert sha(alt/'source-receipt.json')=='0e8988104c898eff65393d60e081bd1feadde184904264a31add12b3e355a302'
for k,digest in get(alt/'source-receipt.json')['files'].items():assert sha(alt/k)==digest
assert sha(a.recipe)==a.recipe_sha==RECIPE and sha(sp)==a.source_sha==SOURCE and sha(ip)==a.import_sha==IMPORT
assert s['actual_materialization'] and s['candidate_overlay_receipt_sha256']==i['candidate_overlay_receipt_sha256']==RECIPE and i['source_receipt_sha256']==SOURCE and i['actual_import_exit']==0 and i['base_actual_import_receipt_sha256']==q['base_actual_import_receipt_sha256']==b['import_sha256'] and q['base_source_receipt_sha256']==b['source_sha256'] and sha(oldroot/'actual-import-receipt.json')==b['import_sha256']
assert i['actual_uid_path_to_id_map_exact'] and i['actual_uid_records']==1198 and i['actual_uid_added']==2 and i['actual_uid_changed']==i['actual_uid_removed']==0 and i['source_count']==2657 and i['import_count']==810 and i['full_count']==3559 and not i['changed_imports'] and i['no_import_rerun'] and i['actual_uid_serialization_order_changed'] is False
for name in ('source','import','full'):assert sha(a.source/f'actual-{name}-files.json')==i[f'{name}_files_sha256'] and sha(oldroot/f'actual-{name}-files.json')==oldi[f'{name}_files_sha256']
old_uid=get(oldroot/'actual-uid-path-map-files.json');new_uid=get(a.source/'actual-uid-path-map-files.json');assert len(old_uid)==1196 and len(new_uid)==1198 and all(new_uid.get(k)==v for k,v in old_uid.items()) and set(new_uid)-set(old_uid)==set(q['expected_new_uid_cache_paths']) and sha(a.source/'actual-uid-path-map-files.json')==i['actual_uid_semantic_map_sha256']=='7684d97a0c0b0537b61086c1722b3d67dec62d050ee56d515f4852f8fb6059f8'
assert {k:new_uid[k] for k in q['expected_new_uid_cache_paths']}==i['actual_new_uid_cache_rows']=={'res://frontier_r345_six_military_formation.gd':30398493956777199,'res://frontier_r345_six_paid_barracks_masonry.gd':2815289328108289049}
old=get(oldroot/'actual-source-files.json');cur=get(a.source/'actual-source-files.json');ch=q['changed_source'];assert set(old)<=set(cur) and set(cur)-set(old)==set(q['new_source_paths'])|set(q['new_source_sidecars']) and {k for k in old if old[k]!=cur[k]}==set(ch)-set(q['new_source_paths'])
for k,v in ch.items():assert old.get(k)==v['before'] and cur[k]==v['after'] and sha(a.source/'project'/k)==v['after']
assert set(i['new_source_sidecars'])==set(q['new_source_sidecars']) and all(sha(a.source/'project'/k)==digest==cur[k] for k,digest in i['new_source_sidecars'].items());assert get(oldroot/'actual-import-files.json')==get(a.source/'actual-import-files.json')
for k,digest in q['source_component_receipt_pins'].items():assert sha(W/k)==digest
observer='frontier_r301_six_native_hud.gd';assert sha(a.source/'project'/observer)==cur[observer]=='bffe4e6482a22404e786a51225d212600edca3784d9a24162486c213391a3187'
roofassets=b['actual_R341_house_roof_original_asset_pins']
for k,digest in roofassets.items():assert sha(a.source/'project'/k)==digest
semantic=D/'native-source-semantics.json';assert sha(semantic)==SEM;ns=get(semantic)
for k,digest in ns['source_hashes'].items():assert sha(a.source/'project'/k)==digest==cur[k]
assert len(ns['barracks_43_native_hex_mask_offsets_source_exact_sat'])==43 and ns['native_barracks_fee']==[0,70,0] and ns['native_barracks_definition_work_seconds']==19 and ns['native_spear_fee']==[30,20,0] and ns['native_spear_definition_work_seconds']==6 and ns['native_barracks_done_threshold_seconds']==.00001 and ns['native_source_initial_6_seats_9_actors_each']==54
assert ch['frontier_r332_six_pine_alpha.gd']['after']=='4b16f0cebc9a3644c5cfbda1620c7eb47c72cba26b29550480f9630d8b8e19e2'
# Exact actual R346 imports retain native paid train contract and masonry source.
masonry=W/'vc-r345-six-paid-barracks-masonry-prep/source-receipt.json';assert sha(masonry)=='c951a9ec355beb030313b7e324d4edf9908b936c2b55e379ebee5141ecc2c10c';art=get(masonry)
assert art['candidate_role_slots']==8 and art['candidate_triangle_count']==3252
for x in art['source_assets']+art['authored_geometry_source']:assert sha(a.source/'project'/x['path'])==x['sha256']
assert cur['frontier_r345_six_paid_barracks_masonry.gd']==ch['frontier_r345_six_paid_barracks_masonry.gd']['after']=='d35712a42c039b6d2e8c130034a0fb1ec3794620e000c0580277fce31298b864'
base_hud=a.source/'project'/observer;candidate=D/'frontier_r301_six_native_hud.gd';key='"r341_native_house_thatch":v.r341_house_thatch_receipt() if v.has_method("r341_house_thatch_receipt") else {},'
new_key='"r345_native_paid_barracks_masonry":v.r345_barracks_masonry_receipt() if v.has_method("r345_barracks_masonry_receipt") else {},'
assert 'r345_native_paid_barracks_masonry' not in base_hud.read_text() and base_hud.read_text().count(key)==1 and candidate.read_text()==base_hud.read_text().replace(key,key+new_key)
assert sha(candidate)=='026ec78aec49027817e6961386c3705c593d5c58068454e43e534da4768a03b7'
m=a.source/'project/frontier_team_match.gd';train=m.read_text().split('func train(seat:int,facility:int,kind:String)->bool:',1)[1].split('func _deployment_routes()',1)[0];assert train.index('if population>=troop_cap(seat) or not _pay(seat,spec.cost):return false')<train.index('s.queue.append({"kind":kind,"left":training_seconds(seat,kind)})')
assert '"spear":{"hp":95.0,"hit":12.0,"speed":7.0,"range":2,"cost":[30,20,0],"time":6.0,"facility":"barracks"}' in m.read_text()
assert 'func r345_barracks_masonry_receipt()' in (a.source/'project/frontier_v15_civic_crossroads_product_preview_view.gd').read_text()
f=D/'frozen-pins.json';assert not f.exists()
if a.check_source_only:
 assert a.stage is None and a.export is None and a.stage_sha is None and a.export_sha is None
 print(json.dumps({'source_preflight_pass':True,'source':SOURCE,'import':IMPORT,'recipe':RECIPE,'source_count':i['source_count'],'import_count':i['import_count'],'full_count':i['full_count'],'uid_count':i['actual_uid_records'],'prior_actual_hold':HOLD,'live_correction_pin':LIVE,'future_stage_sealed':False,'actual_runtime':False,'actual_R346_masonry_web_publisher_present':False,'future_observer_additive_source_sha256':sha(candidate),'actual_masonry_source_asset_verified':True,'actual_training_source_normal_fee_contract_verified':True}))
 raise SystemExit(0)
assert all((a.stage,a.export,a.stage_sha,a.export_sha))
ep=a.export/'export-receipt.json';rp=a.stage/'stage-receipt.json';mp=a.stage/'native-only-manifest.json';e=get(ep);r=get(rp);m=get(mp)
assert sha(rp)==a.stage_sha and sha(ep)==a.export_sha==r['actual_export_sha256'] and sha(mp)==r['manifest_sha256'] and r['actual_current_source_receipt_sha256']==SOURCE and r['actual_current_import_receipt_sha256']==IMPORT and e['source_receipt_sha256']==SOURCE and e['actual_import_receipt_sha256']==IMPORT and e['actual_export'] and e['pack_sha256']==r['pack_sha256']==m['pack']['sha256'] and e['actual_corrected_source_recipe_sha256']==RECIPE
assert r['private'] and not r['public'] and r['native_only_private'] and r['transport_variant']=='r179-exclusive-verified-mainpack-adoption' and not r['actual_pack_adoption_runtime_proven'] and not r['actual_memory_rss_proven']
assert r['pack_sha256']!=h['pack_sha256'] and a.stage_sha!=h['stage_sha256'] and a.export_sha!=h['export_sha256']
flags=m['private_user_args'];assert flags==b['flags'] and len(flags)==16 and flags[-1]=='--r272-private-six-balanced-web'
version=re.fullmatch(r'vc-(r\d+)-native-only-stage-receipt/1',r['schema']).group(1);assert int(version[1:])>=346 and m['schema']==f'vc-{version}-private-native-only-stage/1' and m['engine_glue']['sha256']==r['actual_private_engine_glue_sha256']
boot=re.sub(r'\s+','',(a.stage/'runtime/native-only-boot.mjs').read_text()).replace('"',"'");guard='JSON.stringify(m.private_user_args)===JSON.stringify(['+','.join("'"+x+"'" for x in flags)+'])';assert guard in boot and boot.index(guard)<boot.index("args:['--main-pack',p.path,'--',...m.private_user_args]")
o=dict(b);o.update(schema='vc-r346-live-native-barracks-witness-pins/1',source_sha256=SOURCE,source_directory=str(a.source.resolve()),recipe_sha256=RECIPE,import_sha256=IMPORT,export_sha256=a.export_sha,stage_sha256=a.stage_sha,manifest_sha256=sha(mp),pack_sha256=r['pack_sha256'],readback_version=version.upper(),actual_prior_R342_raw_hold_receipt_sha256=HOLD,actual_R344_live_placement_source_receipt_sha256=LIVE,actual_R342_witness_parent_pins_sha256=OLD,actual_R346_native_source_semantics_sha256=SEM,actual_R346_new_UID_sidecars=i['new_source_sidecars'],actual_R343_pine_source_sha256=ch['frontier_r332_six_pine_alpha.gd']['after'],actual_R346_masonry_web_publisher_present=False,actual_R345_masonry_source_receipt_sha256=sha(masonry),actual_future_masonry_observer_candidate_sha256=sha(candidate))
f.write_text(json.dumps(o,sort_keys=True,indent=2)+'\n');print(sha(f))
