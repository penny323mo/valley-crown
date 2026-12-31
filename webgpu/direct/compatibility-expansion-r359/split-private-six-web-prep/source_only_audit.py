#!/usr/bin/env python3
"""Exact imported R359 and retained actual R354 pack read-only audit. No export/stage."""
import hashlib,json,pathlib,sys,io
from recipe import D,W,S,PINDATA,FLAGS,SOURCE_RECIPE,sha,get,need,audit_source,disk_plan,H,uid_rows,prior_active_art,validate_font_payload,validate_pine,validate_retained_timber_source,validate_new_slate_source,exact_pack_changes
from PIL import Image
source=audit_source();r=get(SOURCE_RECIPE);base=W/'vc-r354-integrated-private-source';old=get(base/'actual-source-files.json')
prior_path=W/'vc-r354-split-native-only-export/export-receipt.json';prior=get(prior_path)
need(sha(prior_path)==PINDATA['prior_export_receipt_sha256'] and prior['actual_export'] and not prior['public'] and prior['audit']['actual_uid_count']==1201,'exact retained prior actual private export')
pack_path=pathlib.Path('/tmp/vc-r354-native-export-artifacts/output/frontier-r354-native-playable-private.pck')
need(sha(pack_path)==PINDATA['prior_pack_sha256']==prior['pack_sha256'],'exact prior pack')
sys.path.insert(0,str(H.parent));from inspect_spacing_pck import Pack
p=Pack(pack_path);h=lambda x:hashlib.sha256(x).hexdigest()
raw=prior['audit']['raw_native_hd_sources'];imports=prior['audit']['packed_imports']
need(len(raw)==149 and sum(k.endswith('.bin') for k in raw)==80 and len(imports)==405 and all(old[k]==source[k]==v==h(p.read(k)) for k,v in raw.items()),'retained exact raw art/notice closure')
need(all(source[k]==v==h(p.read(k)) for k,v in imports.items()),'retained exact packed imports')
changes={}
cumulative=exact_pack_changes(source)
for k,row in cumulative.items():
 if not k.endswith('.gd'):continue
 need(source[k]==row['after'],'exact candidate source '+k)
 if row['before'] is None:
  need(k not in old and k not in p.entries and k+'.remap' not in p.entries and k.removesuffix('.gd')+'.gdc' not in p.entries,'new source absent prior pack '+k)
  changes[k]={'prior_packed_absent':True,'candidate_source_sha256':row['after'],'candidate_packed_unverified':True}
 else:
  remap=p.remap(k);data=p.read(remap);need(old[k]==row['before'] and data.startswith(b'GDSC'),'prior actual compiled bytes '+k)
  changes[k]={'prior_packed_path':remap,'prior_packed_sha256':h(data),'prior_packed_bytes':len(data),'prior_source_sha256':row['before'],'candidate_source_sha256':row['after'],'candidate_packed_unverified':True}
need(len(changes)==9 and all(row['before'] is not None for k,row in cumulative.items() if k.endswith('.gd')),'exact nine cumulative existing changed script paths against actual R354 pack')
retained=prior['audit']['compiled_resources']['compiled_scripts'];kept={}
for k,v in retained.items():
 if k in changes:continue
 b=p.read(p.remap(k));need(h(b)==v['sha256'] and b.startswith(b'GDSC'),'retained prior compiled script '+k);kept[k]=v['sha256']
all_gdc={k:h(p.read(k)) for k in sorted(p.entries) if k.endswith('.gdc')}
all_shaders={k:h(p.read(k)) for k in sorted(p.entries) if k.endswith('.gdshader')}
changed_shaders=PINDATA['actual_changed_shader_pins']
need(not changed_shaders and len(all_gdc)==752 and len(all_shaders)==45 and all(source[k]==old[k]==v for k,v in all_shaders.items()),'exact all 752 previous compiled scripts and 45 unchanged raw shader source pins')
old_uid=uid_rows(p.read('.godot/uid_cache.bin'));new_uid=uid_rows((S/'project/.godot/uid_cache.bin').read_bytes())
need(len(old_uid)==len(new_uid)==1201 and old_uid==get(base/'actual-uid-path-map-files.json') and new_uid==get(S/'actual-uid-path-map-files.json') and new_uid==old_uid and list(new_uid)==list(old_uid) and not PINDATA['actual_new_uid_cache_rows'],'actual exact UID map and order retained')
need(h(p.read('.godot/uid_cache.bin'))==sha(base/'project/.godot/uid_cache.bin') and sha(S/'project/.godot/uid_cache.bin')==PINDATA['uid_cache_sha256'],'exact old packed and actual current raw UID bytes')
for k,v in PINDATA['new_source_sidecar_pins'].items():need(source[k]==sha(S/'project'/k)==v,'actual source UID sidecar')
layout='candidate-layout-balanced-r218.json';need(source[layout]==h(p.read(layout))==r['exact_r218_raw_manifest'][layout],'exact original R218 source and packed manifest')
w=W/'vc-r299-six-woodland-packed-source-auth-prep/receipt.json';u=W/'vc-r301-six-native-hud-prep/receipt.json';wood=get(w);hud=get(u)
need(sha(w)==PINDATA['woodland_auth_receipt_sha256'] and sha(u)==PINDATA['hud_receipt_sha256'],'exact Woodland/HUD pins')
auth={}
for row in wood['actual_packed_remaps_and_imported_dependencies']:
 k=row['path'].removeprefix('res://');need(h(p.read(k))==row['sha'],'actual prior packed auth '+k);auth[k]=row['sha']
need(len(auth)==10 and all(source[k]==sha(S/'project'/k)==v for k,v in wood['actual_original_import_binary_hashes_equal_packed'].items()),'exact ten prior packed woodland auth and actual imported source closure')
for row in hud['licensed_existing_portrait_assets']:
 k=row.get('path',row.get('source_credit_file'));need(source[k]==sha(S/'project'/k)==row['sha256'],'original HUD portrait or credits '+k)
need(len(FLAGS)==16 and FLAGS[-2:]==['--r263-original-fort-masonry-private','--r272-private-six-balanced-web'] and not any('r278' in f or 'r286' in f for f in FLAGS),'exact sixteen existing flags, no new HUD/roof/pursuit flag')
for k,v in PINDATA['fort_source_closure'].items():need(source[k]==sha(S/'project'/k)==v,'exact actual original fort donor source '+k)
for k,v in PINDATA['fort_packed_closure'].items():need(h(p.read(k))==v,'exact existing donor remap/import and 2K raw '+k)
need(PINDATA['fort_raw_donor_packed_status']=={k:k in p.entries for k in PINDATA['fort_raw_donor_packed_status']},'exact actual prior raw donor status')
prior_active_art(p)
for k,v in PINDATA['actual_new_font_import_closure'].items():
 need(k not in p.entries and k+'.import' in p.entries and h(p.read(v['imported_resource_path']))==v['imported_resource_sha256'],'exact retained prior imported original font')
 need(validate_font_payload((S/'project'/v['imported_resource_path']).read_bytes(),(S/'project'/k).read_bytes())==v['actual_uncompressed_sha256'],'exact current imported title FontFile')
for k,v in PINDATA['new_pine_raw_pins'].items():need(source[k]==sha(S/'project'/k)==h(p.read(k))==v,'actual retained pine raw source')
pine=validate_pine(p)
need(source['frontier_r142_six_ground.gdshader']==h(p.read('frontier_r142_six_ground.gdshader'))=='0093a5c15acb6f3811a7b4f061fb7d46341f13fa3e64207e582cb5a8f69c96c2','exact retained cartway shader')
beech='frontier_r338_beech_crown.gdshader';need(beech in p.entries and source[beech]==h(p.read(beech))==sha(S/'project'/beech)==PINDATA['r338_beech_shader_sha256'],'exact prior source and packed beech shader')
roof={}
for k,v in PINDATA['r341_roof_original_asset_pins'].items():
 data=p.read(k);need(h(data)==source[k]==old[k]==v,'exact prior already packed authentic roof/credits/donor '+k);roof[k]={'bytes':len(data),'sha256':v}
 if k.endswith('.jpg.bin'):
  with Image.open(io.BytesIO(data)) as im:need(im.size==(2048,2048),'exact genuine roof 2K original '+k);roof[k]['pixels']=list(im.size)
masonry={}
for k,h0 in PINDATA['r345_masonry_source_pins'].items():
 need(source[k]==old[k]==h0,'exact actual source masonry pin '+k)
 if k not in p.entries:continue
 data=p.read(k);need(h(data)==h0,'actual prior pack middleware masonry source pin '+k)
 masonry[k]={'bytes':len(data),'sha256':h0}
 if k.endswith('.jpg.bin'):
  with Image.open(io.BytesIO(data)) as im:need(im.size==(2048,2048),'authentic existing actual 2K masonry map '+k);masonry[k]['pixels']=list(im.size)
need(sum(k.endswith('.jpg.bin') for k in masonry)==6,'all six already packed original masonry 2K maps')
timber=validate_retained_timber_source(source,old)
retained_timber={}
for k,v in PINDATA['retained_timber_raw_assets'].items():
 need(k in p.entries and k in raw and old[k]==source[k]==h(p.read(k))==v['sha256'],'retained original timber exact previous packed raw page '+k)
 with Image.open(S/'project'/k) as im:need(im.size==(2048,2048) and im.format=='JPEG','original timber JPEG dimensions '+k)
 retained_timber[k]={'sha256':v['sha256'],'bytes':v['bytes'],'actual_source_pixels':v['source_dimensions'],'license':v['license'],'actual_prior_packed':True,'actual_current_packed':False}
need(len(retained_timber)==2 and sum(v['bytes'] for v in retained_timber.values())==3662178,'exact two retained genuine original timber maps')
slate=validate_new_slate_source(source,get(W/'vc-r358-integrated-private-source/actual-source-files.json'))
new_raw={}
for k,v in PINDATA['actual_new_raw_assets'].items():
 need(k not in p.entries and k not in raw and k not in old and source[k]==v['sha256'],'new original slate exact source not prior packed page '+k)
 with Image.open(S/'project'/k) as im:need(im.size==(2048,2048) and im.format=='JPEG','original slate JPEG dimensions '+k)
 new_raw[k]={'sha256':v['sha256'],'bytes':v['bytes'],'actual_source_pixels':v['source_dimensions'],'license':v['license'],'actual_current_packed':False}
need(len(new_raw)==2 and sum(v['bytes'] for v in new_raw.values())==3707273,'exact two new official original 2K raw slate files')
plan=disk_plan()
o={'schema':'vc-r359-six-web-split-source-preflight/1','actual_source_import_verified':True,'actual_source_materialization_receipt_sha256':PINDATA['source_receipt_sha256'],'actual_source_import_receipt_sha256':PINDATA['import_receipt_sha256'],'actual_preimport_check_receipt_sha256':PINDATA['actual_preimport_check_receipt_sha256'],'source_overlay_receipt_sha256':sha(SOURCE_RECIPE),'prior_export_receipt_sha256':sha(prior_path),'prior_pack_sha256':PINDATA['prior_pack_sha256'],'actual_prior_pack_bytes':pack_path.stat().st_size,'exact_nine_changed_existing_script_paths_against_actual_r354':changes,'exact_changed_shader_source_pins':changed_shaders,'expected_current_compiled_count':752,'expected_current_shader_count':45,'expected_current_raw_asset_count':151,'expected_current_raw_binary_count':82,'actual_retained_original_timber_source_pins':retained_timber,'actual_new_original_slate_source_pins':new_raw,'prior_retained_audited_compiled_scripts':kept,'actual_prior_all_compiled_path_hashes':all_gdc,'actual_prior_all_shader_hashes':all_shaders,'actual_retained_beech_shader_source_sha256':PINDATA['r338_beech_shader_sha256'],'actual_prior_beech_shader_raw_packed_verified':True,'actual_candidate_shader_raw_packed_unverified':True,'actual_retained_roof_source_closure':roof,'actual_retained_paid_masonry_source_closure':masonry,'all_prior_import_count':810,'retained_actual_packed_import_count':len(imports),'retained_actual_raw_assets_count':len(raw),'new_raw_art_count':len(new_raw),'actual_old_uid_count':len(old_uid),'actual_new_uid_count':len(new_uid),'actual_new_uid_source_records':{k:new_uid[k] for k in sorted(set(new_uid)-set(old_uid))},'actual_new_uid_sidecar_pins':PINDATA['new_source_sidecar_pins'],'actual_uid_cache_sha256':PINDATA['uid_cache_sha256'],'raw_layout_sha256':source[layout],'prior_exact_R299_packed_auth_paths':auth,'private_user_args':FLAGS,'default_web':[2,4],'explicit_private_web':[2,4,6],'private_r278_round_shoulders_enabled':False,'private_r286_crown_enabled':False,'r293_existing_r218_scope':True,'r296_existing_r218_r263_scope':True,'r301_existing_r218_scope':True,'actual_export':False,'actual_stage':False,'actual_browser':False,'actual_runtime':False,'actual_raster':False,'public':False,'actual_prior_fort_source_closure':PINDATA['fort_source_closure'],'actual_prior_fort_packed_closure':PINDATA['fort_packed_closure'],'actual_prior_fort_raw_donor_packed_status':PINDATA['fort_raw_donor_packed_status'],'raw_export_preset_exact_retained_OFL_notice':True,'actual_semantic_import_receipt':True,'actual_R359_raw_uid_equal_prior':sha(S/'project/.godot/uid_cache.bin')==sha(base/'project/.godot/uid_cache.bin'),'actual_uid_semantic_map_sha256':PINDATA['actual_uid_semantic_map_sha256'],'prior_R317_active_cap_packed_pins':PINDATA['r317_packed_pins'],'prior_R316_worker_packed_pins':PINDATA['r316_worker_packed_pins'],'actual_new_font_import_closure':PINDATA['actual_new_font_import_closure'],'retained_pine_raw_pins':pine,'disk_preflight_observation':plan}
print(json.dumps(o,sort_keys=True,indent=2))
