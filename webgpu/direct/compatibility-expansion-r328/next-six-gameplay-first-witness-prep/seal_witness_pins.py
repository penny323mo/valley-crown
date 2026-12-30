#!/usr/bin/env python3
"""Explicit exact combined source pins deferred to root's next actual stage."""
from pathlib import Path
import argparse,hashlib,json,re
D=Path(__file__).resolve().parent;W=D.parent
p=argparse.ArgumentParser()
for name in ('stage','export','source','recipe'):p.add_argument('--'+name,required=True,type=Path);p.add_argument('--'+name+'-sha',required=True)
p.add_argument('--import-sha',required=True);a=p.parse_args()
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
get=lambda p:json.loads(p.read_text());sp=a.source/'source-receipt.json';ip=W/'vc-r326-semantic-uid-closure/actual-semantic-import-receipt.json';rp=a.stage/'stage-receipt.json';mp=a.stage/'native-only-manifest.json';ep=a.export/'export-receipt.json';s=get(sp);i=get(ip);r=get(rp);m=get(mp);e=get(ep)
assert sha(a.recipe)==a.recipe_sha and sha(sp)==a.source_sha and sha(ip)==a.import_sha and s['actual_materialization'] and s['candidate_overlay_receipt_sha256']==a.recipe_sha and i['candidate_overlay_receipt_sha256']==a.recipe_sha and i['source_receipt_sha256']==a.source_sha and i['actual_import_exit']==0 and set(i['new_source_sidecars'])==set(get(a.recipe)['new_source_sidecars']) and all(sha(a.source/'project'/name)==digest for name,digest in i['new_source_sidecars'].items())
assert sha(a.recipe)==a.recipe_sha=='924b5a7c97a128a045b6efad5c09ecd654b4e2f16825dd70aca24388af84bb01'
prior_recipe=W/'vc-r321-integrated-six-hk-worker-cap-prep/source-receipt.json';prior_source=W/'vc-r321-integrated-private-source';closure=ip.parent
assert sha(prior_recipe)=='ae273e1d2c94f4b58cebe716d761775f14d2bd7ef9ff7d330391a5ee911527c0' and sha(prior_source/'source-receipt.json')=='8836c69adcc54bb3a89d309d46a6b7767cff78edede7979d3eb96c81c10dfb2b'
assert i['actual_uid_path_to_id_map_exact'] and i['actual_uid_records']==1192 and i['actual_uid_added']==i['actual_uid_removed']==i['actual_uid_changed']==0 and i['original_sealed_strict_hold_preserved'] and i['no_import_rerun'] and i['actual_uid_binary_exact'] is False and i['actual_uid_serialization_order_changed'] and i['source_count']==2643 and i['import_count']==810 and i['full_count']==3545 and not i['new_source_sidecars'] and not i['changed_imports']
assert sha(closure/'actual-uid-path-map-files.json')==i['actual_uid_semantic_map_sha256'] and sha(closure/'actual-source-files.json')==i['source_files_sha256'] and sha(closure/'actual-full-files.json')==i['full_files_sha256'] and sha(closure/'actual-import-files.json')==i['import_files_sha256']
base_import=W/'vc-r314-integrated-private-source/actual-import-files.json';current_import=closure/'actual-import-files.json';bi=get(base_import);ci=get(current_import);pi=get(prior_source/'actual-import-files.json');br=get(prior_recipe)
assert sha(base_import)=='e272b51df9ef4475ebbf206157c25b62be36af3b2a9533a8d26e0ab70fe3c5d2' and len(bi)==806 and len(ci)==810 and ci==pi and all(ci.get(k)==v for k,v in bi.items()) and set(ci)-set(bi)==set(br['new_imports']) and all(sha(a.source/'project'/k)==ci[k] for k in set(ci)-set(bi))
prior_src=get(prior_source/'actual-source-files.json');current_src=get(closure/'actual-source-files.json');changed=get(a.recipe)['changed_source'];assert set(prior_src)==set(current_src) and {k for k in prior_src if prior_src[k]!=current_src[k]}==set(changed) and all(prior_src[k]==v['before'] and current_src[k]==v['after'] and sha(a.source/'project'/k)==v['after'] for k,v in changed.items())
for path,digest in get(a.recipe)['source_component_receipt_pins'].items():assert sha(W/path)==digest
assert sha(rp)==a.stage_sha and sha(ep)==a.export_sha==r['actual_export_sha256'] and sha(mp)==r['manifest_sha256'] and r['actual_current_source_receipt_sha256']==a.source_sha and r['actual_current_import_receipt_sha256']==a.import_sha and e['source_receipt_sha256']==a.source_sha and e['actual_import_receipt_sha256']==a.import_sha and e['actual_export'] and e['pack_sha256']==r['pack_sha256']==m['pack']['sha256'] and e['actual_corrected_source_recipe_sha256']==a.recipe_sha
assert r['private'] and not r['public'] and r['native_only_private'] and r['transport_variant']=='r179-exclusive-verified-mainpack-adoption' and not r['actual_pack_adoption_runtime_proven'] and not r['actual_memory_rss_proven']
aim=W/'vc-r289-six-current-touch-aim-prep';terrain=W/'vc-r289-six-terrain-parity-prep'
assert sha(aim/'receipt.json')=='249b829e8eebc695b9ae889b121d21bc23e6dafdf57f1369365d539f4dbdf915' and sha(aim/'WITNESS.md')=='5728a714addc3d69087b63e208e5ac847505d4df8a82866d4c0449c7caa05c79'
assert sha(terrain/'receipt.json')=='9d0bd3542d56dbc14bc6f3b3bb505a05a88f8b9da3b4c4d78a10cdab1fe341b1'
# Exact observer block preserved, allow additional reviewed integration elsewhere in same view.
a1=(aim/'frontier_r46_parallel_fronts_view.gd').read_text();a2=(a.source/'project/frontier_r46_parallel_fronts_view.gd').read_text()
block=a1[a1.index('# R289: compact observation'):a1.index('# Only explicit direct native scene test',a1.index('# R289: compact observation'))]
assert block.replace('\tsuper._process(delta)\n','\tsuper._process(delta)\n\tr293_woodland.refresh(self)\n\tr316_worker.tick(self)\n',1) in a2 and sha(aim/'frontier_r46_parallel_fronts_view.gd')==get(aim/'receipt.json')['candidate'] 
for name,v in get(terrain/'manifest.json').items():assert sha(a.source/'project'/name)==v['candidate_sha256']
for asset in get(terrain/'receipt.json')['actual_source_assets']:assert sha(a.source/'project'/asset['path'])==asset['sha256'] and asset['actual_decoded_size']==[2048,2048]
dispatch=W/'vc-r291-six-native-dispatch-receipt-prep';woods=W/'vc-r293-six-authored-woodland-prep';court=W/'vc-r296-six-masonry-forecourt-prep'
assert sha(dispatch/'receipt.json')=='2edbe6b156b20a0b48c4dad23af332df435d50928e5002f346179b5162b15751' and sha(dispatch/'WITNESS.md')=='9e3dd1c5c6aa3fdb2567d1956593f8e76b8a3118a2ac0434eb2e1ead60f607e3'
assert sha(woods/'receipt.json')=='a5c12505f487fbe93687c949b84867144e584ebd9040f2f06c075989bedeadc1' and sha(court/'receipt.json')=='4b883042145834e004b3abf8186ffb83cff2a857c45e8d59cec5cbc9119a311f'
ds=(dispatch/'frontier_r46_parallel_fronts_view.gd').read_text();db=ds[ds.index('# R291: record actual native unhandled'):ds.index('# Only explicit direct native scene test',ds.index('# R291: record actual native unhandled'))];paid=W/'vc-r312-six-native-paid-dispatch-readback-prep';assert sha(paid/'receipt.json')=='731659d92c46cedd7fd61133444cf96dd4781a2afcbc5593a4eeb08d92603762' and sha(a.source/'project/frontier_r46_parallel_fronts_view.gd')==br['changed_source']['frontier_r46_parallel_fronts_view.gd']['after']=='553e7f430b27bf79ef1085e41789ce9c4552763ea79b79a7b5f7007d7ae3af91'
for source in (woods,court):
 for name,v in get(source/'manifest.json').items():
  if name not in ('frontier_r46_parallel_fronts_view.gd','frontier_r293_six_woodland.gd','frontier_r142_six_detailed_keep.gd'):assert sha(a.source/'project'/name)==v['candidate_sha256']
assert 'r293_woodland.receipt(self)' in a2 and 'r293_woodland.refresh(self)' in a2 and 'r293_woodland.reset()' in a2
for asset in get(woods/'receipt.json')['actual_source_asset_decodes']:assert sha(a.source/'project'/asset['path'])==asset['asset_sha256']
for asset in get(court/'receipt.json')['actual_original_assets']:assert sha(a.source/'project'/asset['path'])==asset['sha256']
router=W/'vc-r298-six-current-selected-readback-prep';auth=W/'vc-r299-six-woodland-packed-source-auth-prep';hud=W/'vc-r301-six-native-hud-prep'
assert sha(router/'source-receipt.json')=='c6690932857c0dc6f459d697f22b95536af1222f1e8e94ae4ce75985835faea5' and sha(auth/'receipt.json')=='c9a5cf569d701b1018f08a3915d00274293b1519691a36344ec107476d78b439' and sha(hud/'receipt.json')=='2016afdacf46eab4bc19c589c1283815ace8d18196e313849f650f5f57b0ea68'
assert sha(a.source/'project/frontier_r121_native_match_router.gd')==sha(router/'frontier_r121_native_match_router.gd')=='b70685e1ebd33d4cb306c83e03c0f9330de009a243afe96d0412b1cf3fbafa25'
assert sha(a.source/'project/frontier_r293_six_woodland.gd')==get(auth/'receipt.json')['after_sha256']=='6571500e6ed7819219e450d7c8d89c3d625a23ad17ccd7f1bca2762b6faf2494'
for name,v in get(hud/'manifest.json').items():
 if name!='frontier_r46_parallel_fronts_view.gd':assert sha(a.source/'project'/name)==changed.get(name,{}).get('after',v['candidate_sha256'])
for asset in get(hud/'receipt.json')['licensed_existing_portrait_assets']:assert sha(a.source/'project'/asset.get('path',asset.get('source_credit_file')))==asset['sha256']
context=W/'vc-r305-six-paid-construction-context-prep';title=W/'vc-r306-native-battlefield-title-prep';caps=W/'vc-r306-six-authentic-fort-caps-prep'
assert sha(context/'receipt.json')=='ed02637bb689bf4d811114c19956151dce930f923c0159eac543a86179259a4f' and sha(title/'source-receipt.json')=='1d5b0b4310aea3fd08d3a63b08999654ff854b031b25118ff37a7d28a3beeb50' and sha(caps/'receipt.json')=='0f2228279c9ec9f8344ef01315c6bbfe173a5a403b451b23b0eee0fad375f36f'
assert sha(a.source/'project/frontier_v9_pocket_console_restore_base.gd')==get(context/'receipt.json')['after_sha256']=='0c142fcad5a0706ffe011cd76c8676d8e7c9fc672f2d7211151cb7cc6bab36a0'
for name,v in get(title/'source-receipt.json')['changed_source'].items():
 expected=changed.get(name,br.get('changed_source',{}).get(name,{})).get('after',v['after']);assert sha(a.source/'project'/name)==expected
for name,v in get(caps/'manifest.json').items():
 if name!='frontier_r306_six_fort_caps.gd':assert sha(a.source/'project'/name)==changed.get(name,{}).get('after',v['candidate_sha256'])
# Changed source exact merged overlay; unchanged authoritative native match/view pinned by R305.
for name,v in get(a.recipe)['changed_source'].items():assert sha(a.source/'project'/name)==v['after']
for name,digest in get(context/'receipt.json')['unchanged_source_pins'].items():
 if name!='frontier_r46_parallel_fronts_view.gd':assert sha(a.source/'project'/name)==changed.get(name,{}).get('after',digest)
for name,digest in get(paid/'receipt.json')['unchanged_native_authority_sources'].items():assert sha(a.source/'project'/name)==digest
placement=W/'vc-r316-six-placement-footprint-preview-prep';font=W/'vc-r316-title-hk-glyph-spacing-prep';worker=W/'vc-r316-six-authentic-worker-wool-prep';capfix=W/'vc-r317-six-caps-active-scene-correction-prep'
assert sha(placement/'receipt.json')=='0d38e33e80b8370f7031dd9efd728c492f7bff2e1d536ddddc4c80be2c6e5ce8' and sha(font/'receipt.json')=='986c2e6d23d7e250ec76a336c2cf05e9b9afe4dc2630eb6de4d4f0ab3c740d67' and sha(worker/'receipt.json')=='95e7346ed3e61e06dfcfd9fabc7c5057e2c8b55bab2e4d34f4cd46e75c84d483' and sha(capfix/'receipt.json')=='2c037ab1e615eea61fda50394a56ab109c83d0c8881f101163c9a9db3eaa6ddd'
ps=(paid/'frontier_r46_parallel_fronts_view.gd').read_text();assert ps[ps.index('func _r312_current_own_site'):ps.index('func _r291_native_touch_state')] in a2 and ps[ps.index('func _r291_native_touch_state'):ps.index('func _unhandled_input',ps.index('func _r291_native_touch_state'))] in a2
pv=(placement/'frontier_r46_parallel_fronts_view.gd').read_text();assert pv[pv.index('func _r316_local_placement'):pv.index('func _r291_native_touch_state',pv.index('func _r316_local_placement'))] in a2
for name,v in get(worker/'manifest.json').items():
 if name!='frontier_r46_parallel_fronts_view.gd':assert sha(a.source/'project'/name)==changed.get(name,{}).get('after',v['candidate_sha256'])
for name,v in get(capfix/'manifest.json').items():
 if name=='frontier_r306_six_fort_caps.gd':
  correction=br['corrected_source_delta_from_failed_R320'][name]; assert v['candidate_sha256']==correction['failed_candidate_sha256'] and sha(a.source/'project'/name)==correction['corrected_sha256']=='69999256aa1d4ea9bd628fa08bc4f8c89a3208560bce2d6e70edd9e399bff631'
 else:assert sha(a.source/'project'/name)==changed.get(name,{}).get('after',v['candidate_sha256'])
from fontTools.ttLib import TTFont
fcp=font/'font-coverage.json';fc=get(fcp);assert sha(fcp)==get(font/'receipt.json')['font_coverage_sha256']=='2890964299fcff0aa7d54bdebbf330eee18a90e3ac3f478ea381cdd12abe3aa1';required=set(map(ord,fc['required_codepoints']));assert len(required)==fc['required_codepoint_count']==290
font_binding=[]
for f in fc['fonts']:
 base=a.source/'project'/f['base_file'];extra=a.source/'project'/f['file'];assert sha(base)==f['base_sha256'] and sha(extra)==f['sha256'] and f['exact_original_outline_and_advance_per_glyph_verified']
 bc=set(TTFont(base).getBestCmap());ec=set(TTFont(extra).getBestCmap());assert required<=bc|ec and set(map(ord,f['real_missing_glyphs']))<=ec and len(ec)==31
 font_binding.append({'actual_source_path':f['file'],'actual_source_sha256':sha(extra),'actual_source_cmap_missing_glyphs_covered':True,'actual_static_required_coverage_count':290,'actual_import_paths':br['expected_font_import_layout'][f['file']]})
flags=m['private_user_args'];expected=['--r126-native-quality-private','--r130-armored-spear-pilot','--r133-armored-leather-pilot','--r140-armored-chainmail-pilot','--r145-armored-woven-pilot','--r148-native-continue-private','--r159-archer-wool-private','--r161-native-clarity-private','--r170-armored-helmet-pilot','--r193-worker-wool-pilot','--r199-armored-stitched-garment-pilot','--r219-native-authored-horse-pilot','--r224-worker-leather-2k-pilot','--r235-private-paid-horse-observer','--r263-original-fort-masonry-private','--r272-private-six-balanced-web'];assert flags==expected
version=re.fullmatch(r'vc-(r\d+)-native-only-stage-receipt/1',r['schema']).group(1);assert m['schema']==f'vc-{version}-private-native-only-stage/1' and m['engine_glue']['sha256']==r['actual_private_engine_glue_sha256']
boot=re.sub(r'\s+','',(a.stage/'runtime/native-only-boot.mjs').read_text()).replace('"',"'");guard='JSON.stringify(m.private_user_args)===JSON.stringify(['+','.join("'"+x+"'" for x in flags)+'])';assert guard in boot and boot.index(guard)<boot.index("args:['--main-pack',p.path,'--',...m.private_user_args]")
o={'schema':'vc-r327-six-native-local-build-font-worker-witness-pins/1','source_sha256':a.source_sha,'source_directory':str(a.source.resolve()),'recipe_sha256':a.recipe_sha,'import_sha256':a.import_sha,'export_sha256':a.export_sha,'stage_sha256':a.stage_sha,'manifest_sha256':sha(mp),'pack_sha256':r['pack_sha256'],'readback_version':version.upper(),'flags':flags,'actual_aim_source_sha256':sha(aim/'receipt.json'),'actual_terrain_source_sha256':sha(terrain/'receipt.json'),'actual_dispatch_source_sha256':sha(dispatch/'receipt.json'),'actual_woodland_source_sha256':sha(woods/'receipt.json'),'actual_masonry_forecourt_source_sha256':sha(court/'receipt.json'),'actual_router_source_sha256':sha(router/'source-receipt.json'),'actual_r299_source_sha256':sha(auth/'receipt.json'),'actual_hud_source_sha256':sha(hud/'receipt.json'),'actual_new_uid_sidecars':i['new_source_sidecars'],'actual_paid_context_source_sha256':sha(context/'receipt.json'),'actual_paid_dispatch_source_sha256':sha(paid/'receipt.json'),'actual_title_source_sha256':sha(title/'source-receipt.json'),'actual_caps_source_sha256':sha(caps/'receipt.json'),'actual_r316_placement_source_sha256':sha(placement/'receipt.json'),'actual_r316_title_font_source_sha256':sha(font/'receipt.json'),'actual_r316_worker_source_sha256':sha(worker/'receipt.json'),'actual_r317_cap_fix_source_sha256':sha(capfix/'receipt.json'),'actual_font_source_cmap_and_import_paths':font_binding,'actual_new_import_files':{k:ci[k] for k in set(ci)-set(bi)}}
f=D/'frozen-pins.json';assert not f.exists();f.write_text(json.dumps(o,sort_keys=True,indent=2)+'\n');print(sha(f))
