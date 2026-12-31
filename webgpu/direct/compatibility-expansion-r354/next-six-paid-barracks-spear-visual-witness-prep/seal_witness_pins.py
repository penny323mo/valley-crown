#!/usr/bin/env python3
"""Seal actual R354 import and one future exclusive adopted private stage. No browser."""
from pathlib import Path
import argparse,hashlib,json,re
D=Path(__file__).resolve().parent; W=D.parent
SOURCE='5e8476dfdbf6af4d96f19f2c5b0995b1705d797bd3e5b9b44db8d370b02fe85e'
IMPORT='63e223d93545d4bb0520a15793bc95e06fc46b87ab5d41a6c3489e819e9b73b6'
RECIPE='bdb002ea9e9047726b42fc7f216a9d5c6ff6b7aa5b188b945898a95f48118682'
R346='33064b8d280e546d39ccbee43e18d7a23504ac94842c7d1c580fa775ea4375cf'
R346SOURCE='3f94475c5d98a7d53ae136e52a9d9b8873ba6421e492c52779f9334a1b9b54c2'
R346IMPORT='7930706671769f84317e937cce53907e6f75030fd6aacf08637e70877b78d415'
p=argparse.ArgumentParser()
for key in ('source','recipe','export','stage'):p.add_argument('--'+key,type=Path,required=key in ('source','recipe'));p.add_argument('--'+key+'-sha',required=key in ('source','recipe'))
p.add_argument('--import-sha',required=True);p.add_argument('--check-source-only',action='store_true');a=p.parse_args()
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
read=lambda p:json.loads(p.read_text())
parent=W/'vc-r341-next-six-house-roof-witness-prep/frozen-pins.json';assert sha(parent)=='c3c47aff1706d62ba7a512b5df3d3bbb92533f68de8739117b89d09c7f7c2012';b=read(parent)
prior=W/'vc-r346-six-live-house-roof-browser-proof/receipt.json';h=read(prior)
assert sha(prior)==R346 and h['actual_gameplay_house_completed_pass'] and h['actual_exact_event_time_debit_seen'] and h['actual_authoritative_site_completion_pass'] and not h['actual_roof_binding_bracket_qualified'] and not h['errors'] and h['actual_later_art_screenshot']['actual_post_draw_bracket_qualified']
assert sha(prior.parent/h['actual_later_art_screenshot']['path'])=='ee62c72fdd954c4a30e6626176c92b47fd99148f33ef0ca66d392e856a3fbb3a' and sha(prior.parent/h['completion_screenshot']['path'])=='742b06a7c83aef2ed34207fc2b0667aae7a333a715e366ed95a4ed9c4d8e09e6'
old=W/'vc-r346-integrated-private-source';sp=a.source/'source-receipt.json';ip=a.source/'actual-import-receipt.json'
assert sha(sp)==a.source_sha==SOURCE and sha(ip)==a.import_sha==IMPORT and sha(a.recipe)==a.recipe_sha==RECIPE and sha(old/'source-receipt.json')==R346SOURCE and sha(old/'actual-import-receipt.json')==R346IMPORT
i=read(ip);s=read(sp);q=read(a.recipe);oi=read(old/'actual-import-receipt.json')
assert s['actual_materialization'] and s['candidate_overlay_receipt_sha256']==i['candidate_overlay_receipt_sha256']==RECIPE and i['source_receipt_sha256']==SOURCE and i['actual_import_exit']==0 and i['base_actual_import_receipt_sha256']==q['base_actual_import_receipt_sha256']==R346IMPORT and q['base_source_receipt_sha256']==R346SOURCE
assert i['actual_uid_path_to_id_map_exact'] and i['actual_uid_records']==1201 and i['actual_uid_added']==3 and i['actual_uid_changed']==i['actual_uid_removed']==0 and i['source_count']==2665 and i['import_count']==810 and i['full_count']==3567 and not i['changed_imports'] and i['no_import_rerun'] and i['actual_uid_serialization_order_changed'] is False
for name in ('source','import','full'):
 assert sha(a.source/f'actual-{name}-files.json')==i[f'{name}_files_sha256'] and sha(old/f'actual-{name}-files.json')==oi[f'{name}_files_sha256']
old_uid=read(old/'actual-uid-path-map-files.json');new_uid=read(a.source/'actual-uid-path-map-files.json')
assert len(old_uid)==1198 and len(new_uid)==1201 and all(new_uid.get(k)==v for k,v in old_uid.items()) and set(new_uid)-set(old_uid)==set(q['expected_new_uid_cache_paths']) and sha(a.source/'actual-uid-path-map-files.json')==i['actual_uid_semantic_map_sha256']=='847b9a2f96e034deea957bc44f20bbc1618e02fbef661af8627342f24ebf7174'
assert {k:new_uid[k] for k in q['expected_new_uid_cache_paths']}==i['actual_new_uid_cache_rows']=={'res://frontier_r350_six_native_ore.gd':3944779794454819934,'res://frontier_r351_six_keep_iron.gdshader':7584630358243883756,'res://frontier_r351_six_keep_materials.gd':2629364153284339358}
oldfiles=read(old/'actual-source-files.json');cur=read(a.source/'actual-source-files.json');ch=q['changed_source']
assert set(oldfiles)<=set(cur) and set(cur)-set(oldfiles)==set(q['new_source_paths'])|set(q['new_source_sidecars']) and {k for k in oldfiles if oldfiles[k]!=cur[k]}==set(ch)-set(q['new_source_paths'])
for k,v in ch.items():assert oldfiles.get(k)==v['before'] and cur[k]==v['after'] and sha(a.source/'project'/k)==v['after']
assert read(old/'actual-import-files.json')==read(a.source/'actual-import-files.json')
assert set(i['new_source_sidecars'])==set(q['new_source_sidecars']) and all(sha(a.source/'project'/k)==digest==cur[k] for k,digest in i['new_source_sidecars'].items())
for k,digest in q['source_component_receipt_pins'].items():assert sha(W/k)==digest
alt=W/'vc-r346-alternate-six-live-barracks-witness-prep/source-receipt.json';ah=read(alt)
assert sha(alt)=='371b1f24a1fecab236d74f9a516631f6abb9acc278434f8d0637de0a43331b14'
for key in ('compact.js','observe.js','proof-gates.mjs','webgl-actual-target-witness.js'):
 assert sha(D/key)==sha(alt.parent/key)
ns=read(D/'native-source-semantics.json')
assert len(ns['barracks_43_native_hex_mask_offsets_source_exact_sat'])==43 and ns['native_barracks_fee']==[0,70,0] and ns['native_barracks_definition_work_seconds']==19 and ns['native_spear_fee']==[30,20,0] and ns['native_spear_definition_work_seconds']==6 and ns['native_barracks_done_threshold_seconds']==.00001 and ns['native_source_initial_6_seats_9_actors_each']==54
for k,digest in ns['source_hashes'].items():assert sha(a.source/'project'/k)==cur[k]==digest
m=a.source/'project/frontier_team_match.gd';train=m.read_text().split('func train(seat:int,facility:int,kind:String)->bool:',1)[1].split('func _deployment_routes()',1)[0]
assert train.index('if population>=troop_cap(seat) or not _pay(seat,spec.cost):return false')<train.index('s.queue.append({"kind":kind,"left":training_seconds(seat,kind)})')
assert '"spear":{"hp":95.0,"hit":12.0,"speed":7.0,"range":2,"cost":[30,20,0],"time":6.0,"facility":"barracks"}' in m.read_text()
observer=a.source/'project/frontier_r301_six_native_hud.gd';assert sha(observer)==cur[observer.name]=='026ec78aec49027817e6961386c3705c593d5c58068454e43e534da4768a03b7' and '"r345_native_paid_barracks_masonry":v.r345_barracks_masonry_receipt()' in observer.read_text()
masonry=W/'vc-r345-six-paid-barracks-masonry-prep/source-receipt.json';assert sha(masonry)=='c951a9ec355beb030313b7e324d4edf9908b936c2b55e379ebee5141ecc2c10c';art=read(masonry)
assert art['candidate_role_slots']==8 and art['candidate_triangle_count']==3252
for x in art['source_assets']+art['authored_geometry_source']:assert sha(a.source/'project'/x['path'])==x['sha256']
assert cur['frontier_r345_six_paid_barracks_masonry.gd']=='d35712a42c039b6d2e8c130034a0fb1ec3794620e000c0580277fce31298b864'
assert cur['frontier_r293_six_woodland.gd']=='2ca6840944cd252ee82779ce5d6a08e3c03976406e0dd015fa9eb682fe0de889'
assert cur['art/native-r80-paid-halls/medieval_wood_nor_gl_2k.jpg.bin']=='499b784619a59b140155120a51e3b9ac24a88d8cc15fa186706b521f39f61a56' and cur['art/native-r80-paid-halls/medieval_wood_arm_2k.jpg.bin']=='73732e3f545e7a3f1daf25b741a1262ce7d69f9326a87addb87b7f578bbb1bf2'
assert 'r351_native_six_keep_wood_iron' in (a.source/'project/frontier_r142_six_detailed_keep.gd').read_text()
f=D/'frozen-pins.json';assert not f.exists()
if a.check_source_only:
 assert not any((a.stage,a.export,a.stage_sha,a.export_sha))
 print(json.dumps({'source_preflight_pass':True,'source':SOURCE,'import':IMPORT,'recipe':RECIPE,'source_count':i['source_count'],'import_count':i['import_count'],'full_count':i['full_count'],'uid_count':i['actual_uid_records'],'prior_R346_actual_completed_house':R346,'actual_masonry_observer_source_present':True,'actual_normal_training_fee_source_verified':True,'actual_new_2k_timber_aux_source_verified':True,'future_stage_sealed':False,'actual_runtime':False}));raise SystemExit(0)
assert all((a.stage,a.export,a.stage_sha,a.export_sha))
ep=a.export/'export-receipt.json';rp=a.stage/'stage-receipt.json';mp=a.stage/'native-only-manifest.json';e=read(ep);r=read(rp);m=read(mp)
assert sha(rp)==a.stage_sha and sha(ep)==a.export_sha==r['actual_export_sha256'] and sha(mp)==r['manifest_sha256'] and r['actual_current_source_receipt_sha256']==SOURCE and r['actual_current_import_receipt_sha256']==IMPORT and e['source_receipt_sha256']==SOURCE and e['actual_import_receipt_sha256']==IMPORT and e['actual_export'] and e['pack_sha256']==r['pack_sha256']==m['pack']['sha256'] and e['actual_corrected_source_recipe_sha256']==RECIPE
assert r['private'] and not r['public'] and r['native_only_private'] and r['transport_variant']=='r179-exclusive-verified-mainpack-adoption' and not r['actual_pack_adoption_runtime_proven'] and not r['actual_memory_rss_proven']
assert r['pack_sha256']!=h['pack_sha256'] and a.stage_sha!=h['stage_sha256'] and a.export_sha!=h['export_sha256']
flags=m['private_user_args'];assert flags==b['flags'] and len(flags)==16 and flags[-1]=='--r272-private-six-balanced-web'
version=re.fullmatch(r'vc-(r\d+)-native-only-stage-receipt/1',r['schema']).group(1);assert version=='r354' and m['schema']==f'vc-{version}-private-native-only-stage/1' and m['engine_glue']['sha256']==r['actual_private_engine_glue_sha256']
boot=re.sub(r'\s+','',(a.stage/'runtime/native-only-boot.mjs').read_text()).replace('"',"'");guard='JSON.stringify(m.private_user_args)===JSON.stringify(['+','.join("'"+x+"'" for x in flags)+'])';assert guard in boot and boot.index(guard)<boot.index("args:['--main-pack',p.path,'--',...m.private_user_args]")
o=dict(b);o.update(schema='vc-r354-live-native-barracks-witness-pins/1',source_sha256=SOURCE,source_directory=str(a.source.resolve()),recipe_sha256=RECIPE,import_sha256=IMPORT,export_sha256=a.export_sha,stage_sha256=a.stage_sha,manifest_sha256=sha(mp),pack_sha256=r['pack_sha256'],readback_version=version.upper(),actual_prior_R342_raw_hold_receipt_sha256='bebc8f850eb3628eea4fb8ec8eb33fd67348285ef10b16cbfded00523e1c32d9',actual_R344_live_placement_source_receipt_sha256='058b25749405c3ee0e422d00d32bba978b4b9a93cc82a2218a3a68b136944cef',actual_prior_R346_completed_house_receipt_sha256=R346,actual_R354_native_source_semantics_sha256=sha(D/'native-source-semantics.json'),actual_R354_masonry_web_publisher_present=True,actual_R345_masonry_source_receipt_sha256=sha(masonry))
f.write_text(json.dumps(o,sort_keys=True,indent=2)+'\n');print(sha(f))
