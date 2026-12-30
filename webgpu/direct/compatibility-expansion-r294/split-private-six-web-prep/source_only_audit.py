#!/usr/bin/env python3
"""Read-only exact imported R294 and retained R287 pack check. No export."""
import hashlib,json,pathlib,sys
from recipe import D,W,S,PINDATA,FLAGS,SOURCE_RECIPE,sha,get,need,audit_source,disk_plan,H,uid_rows
source=audit_source();r=get(SOURCE_RECIPE);old=get(W/'vc-r287-integrated-private-source/actual-source-files.json')
prior_path=W/'vc-r287-split-native-only-export/export-receipt.json';prior=get(prior_path)
need(sha(prior_path)==PINDATA['prior_export_receipt_sha256'] and prior['actual_export'] and not prior['public'],'exact retained prior actual private export')
pack_path=pathlib.Path('/tmp/vc-r287-native-export-artifacts/output/frontier-r287-native-playable-private.pck')
need(sha(pack_path)==PINDATA['prior_pack_sha256']==prior['pack_sha256'],'exact prior pack')
sys.path.insert(0,str(H.parent));from inspect_spacing_pck import Pack
p=Pack(pack_path);h=lambda x:hashlib.sha256(x).hexdigest()
raw=prior['audit']['raw_native_hd_sources'];imports=prior['audit']['packed_imports']
need(len(raw)==145 and len(imports)==403 and all(old[k]==source[k]==v==h(p.read(k)) for k,v in raw.items()),'retained exact raw closure')
need(all(source[k]==v==h(p.read(k)) for k,v in imports.items()),'retained exact packed imports')
changes={}
for k,row in r['changed_source'].items():
 need(source[k]==row['after'],'exact candidate source '+k)
 if row['before'] is None:
  need(k not in old and k not in p.entries and k+'.remap' not in p.entries and k.removesuffix('.gd')+'.gdc' not in p.entries,'new source absent prior pack '+k)
  changes[k]={'prior_packed_absent':True,'candidate_source_sha256':row['after'],'candidate_packed_unverified':True}
 else:
  remap=p.remap(k);data=p.read(remap);need(old[k]==row['before'] and data.startswith(b'GDSC'),'prior actual compiled bytes '+k)
  changes[k]={'prior_packed_path':remap,'prior_packed_sha256':h(data),'prior_packed_bytes':len(data),'prior_source_sha256':row['before'],'candidate_source_sha256':row['after'],'candidate_packed_unverified':True}
need(len(changes)==4 and sum(row['before'] is None for row in r['changed_source'].values())==2,'exact four current source paths')
retained=prior['audit']['compiled_resources']['compiled_scripts'];kept={}
for k,v in retained.items():
 if k in changes:continue
 b=p.read(p.remap(k));need(h(b)==v['sha256'] and b.startswith(b'GDSC'),'retained prior compiled script '+k);kept[k]=v['sha256']
old_uid=uid_rows(p.read('.godot/uid_cache.bin'));new_uid=uid_rows((S/'project/.godot/uid_cache.bin').read_bytes())
need({k:v for k,v in new_uid.items() if k in old_uid}==old_uid and set(new_uid)-set(old_uid)=={'res://frontier_r293_six_woodland.gd','res://frontier_r296_six_forecourt.gdshader'},'actual two new UID source entries and exact prior packed UID retained')
for k,v in PINDATA['new_source_sidecar_pins'].items():need(source[k]==sha(S/'project'/k)==v,'actual source UID sidecar')
layout='candidate-layout-balanced-r218.json';need(source[layout]==h(p.read(layout))==r['exact_r218_raw_manifest'][layout],'exact original R218 source and packed manifest')
w=W/'vc-r293-six-authored-woodland-prep/receipt.json';c=W/'vc-r296-six-masonry-forecourt-prep/receipt.json';wood=get(w);cast=get(c)
need(sha(w)=='a5c12505f487fbe93687c949b84867144e584ebd9040f2f06c075989bedeadc1' and sha(c)=='4b883042145834e004b3abf8186ffb83cff2a857c45e8d59cec5cbc9119a311f','exact woodland/castle source receipt')
for row in wood['actual_source_asset_decodes']:need(source[row['path']]==sha(S/'project'/row['path'])==row['asset_sha256'],'original woodland source '+row['path'])
for row in cast['actual_original_assets']:need(source[row['path']]==sha(S/'project'/row['path'])==row['sha256'],'original masonry source '+row['path'])
need(len(FLAGS)==16 and FLAGS[-2:]==['--r263-original-fort-masonry-private','--r272-private-six-balanced-web'] and not any('r278' in f or 'r286' in f for f in FLAGS),'exact sixteen existing flags; no new woodland/castle flag')
plan=disk_plan()
o={'schema':'vc-r294-six-web-split-source-preflight/1','actual_source_import_verified':True,'actual_source_materialization_receipt_sha256':PINDATA['source_receipt_sha256'],'actual_source_import_receipt_sha256':PINDATA['import_receipt_sha256'],'actual_preimport_check_receipt_sha256':PINDATA['actual_preimport_check_receipt_sha256'],'source_overlay_receipt_sha256':sha(SOURCE_RECIPE),'prior_export_receipt_sha256':sha(prior_path),'prior_pack_sha256':PINDATA['prior_pack_sha256'],'actual_prior_pack_bytes':pack_path.stat().st_size,'exact_four_changed_source_paths':changes,'prior_retained_compiled_scripts':kept,'all_prior_import_count':806,'retained_actual_packed_import_count':len(imports),'retained_actual_raw_assets_count':len(raw),'actual_new_uid_source_records':{k:new_uid[k] for k in sorted(set(new_uid)-set(old_uid))},'actual_new_uid_sidecar_pins':PINDATA['new_source_sidecar_pins'],'raw_layout_sha256':source[layout],'private_user_args':FLAGS,'default_web':[2,4],'explicit_private_web':[2,4,6],'private_r278_round_shoulders_enabled':False,'private_r286_crown_enabled':False,'r293_existing_r218_scope':True,'r296_existing_r218_r263_scope':True,'actual_export':False,'actual_stage':False,'actual_browser':False,'actual_runtime':False,'actual_raster':False,'public':False,'disk_preflight_observation':plan}
print(json.dumps(o,sort_keys=True,indent=2))
