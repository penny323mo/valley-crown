#!/usr/bin/env python3
"""Read-only exact actual source/import + retained R284 pack preflight; no export."""
import hashlib,json,pathlib,sys
from recipe import D,W,S,PINDATA,FLAGS,SOURCE_RECIPE,sha,get,need,audit_source,disk_plan,H
source=audit_source(); r=get(SOURCE_RECIPE); old=get(W/'vc-r284-integrated-private-source/actual-source-files.json')
prior_path=W/'vc-r284-split-native-only-export/export-receipt.json';prior=get(prior_path)
need(sha(prior_path)==PINDATA['prior_export_receipt_sha256'] and prior['actual_export'] and not prior['public'],'exact retained prior actual private export')
pack_path=pathlib.Path('/tmp/vc-r284-native-export-artifacts/output/frontier-r284-native-playable-private.pck')
need(sha(pack_path)==PINDATA['prior_pack_sha256']==prior['pack_sha256'],'exact retained prior pack bytes')
sys.path.insert(0,str(H.parent));from inspect_spacing_pck import Pack
p=Pack(pack_path);h=lambda x:hashlib.sha256(x).hexdigest()
raw=prior['audit']['raw_native_hd_sources'];imports=prior['audit']['packed_imports']
need(len(raw)==145 and len(imports)==403 and all(old[k]==source[k]==v==h(p.read(k)) for k,v in raw.items()),'retained exact raw asset closure')
need(all(source[k]==v==h(p.read(k)) for k,v in imports.items()),'retained exact packed import closure')
changes={}
for k,row in r['changed_source'].items():
 remap=p.remap(k) if k.endswith('.gd') else k; data=p.read(remap)
 need(old[k]==row['before'] and source[k]==row['after'] and (data.startswith(b'GDSC') if k.endswith('.gd') else h(data)==row['before']),'prior exact changed path bytes '+k)
 changes[k]={'prior_packed_path':remap,'prior_packed_sha256':h(data),'prior_packed_bytes':len(data),'prior_source_sha256':row['before'],'candidate_source_sha256':row['after'],'new_packed_bytes_unverified':True}
retained=prior['audit']['compiled_resources']['compiled_scripts'];kept={}
for k,v in retained.items():
 if k in changes:continue
 b=p.read(p.remap(k));need(h(b)==v['sha256'] and b.startswith(b'GDSC'),'retained prior compiled script '+k);kept[k]=v['sha256']
need(len(changes)==6 and sum(k.endswith('.gd') for k in changes)==5,'exact six path plan')
terrain_receipt=W/'vc-r289-six-terrain-parity-prep/receipt.json';terrain=get(terrain_receipt)
need(sha(terrain_receipt)=='9d0bd3542d56dbc14bc6f3b3bb505a05a88f8b9da3b4c4d78a10cdab1fe341b1','exact terrain receipt')
for row in terrain['actual_source_assets']:need(raw[row['path']]==source[row['path']]==row['sha256'] and row['actual_decoded_size']==[2048,2048],'retained original terrain 2K')
need(len(FLAGS)==16 and FLAGS[-2:]==['--r263-original-fort-masonry-private','--r272-private-six-balanced-web'] and not any('r278' in f or 'r286' in f for f in FLAGS),'exact 16 launch flags, no tower or crown')
layout='candidate-layout-balanced-r218.json';need(source[layout]==h(p.read(layout))==r['exact_r218_raw_manifest'][layout],'exact original R218 packed and source manifest')
plan=disk_plan()
o={'schema':'vc-r287-six-web-split-source-preflight/1','actual_source_import_verified':True,'actual_source_materialization_receipt_sha256':PINDATA['source_receipt_sha256'],'actual_source_import_receipt_sha256':PINDATA['import_receipt_sha256'],'actual_preimport_check_receipt_sha256':PINDATA['actual_preimport_check_receipt_sha256'],'source_overlay_receipt_sha256':sha(SOURCE_RECIPE),'prior_export_receipt_sha256':sha(prior_path),'prior_pack_sha256':PINDATA['prior_pack_sha256'],'actual_prior_pack_bytes':pack_path.stat().st_size,'exact_six_changed_source_paths':changes,'prior_retained_compiled_scripts':kept,'all_prior_import_count':806,'retained_actual_packed_import_count':len(imports),'retained_actual_raw_assets_count':len(raw),'raw_layout_sha256':source[layout],'private_user_args':FLAGS,'default_web':[2,4],'explicit_private_web':[2,4,6],'private_r278_round_shoulders_enabled':False,'private_r286_crown_enabled':False,'true_original_terrain_asset_rows':terrain['actual_source_assets'],'actual_export':False,'actual_stage':False,'actual_browser':False,'actual_runtime':False,'actual_raster':False,'public':False,'disk_preflight_observation':plan}
print(json.dumps(o,sort_keys=True,indent=2))
