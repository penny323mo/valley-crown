#!/usr/bin/env python3
"""Seal actual R262 exact source/import/export/stage. No runtime and no overwrite."""
from pathlib import Path
import argparse,hashlib,json,re
D=Path(__file__).resolve().parent;W=D.parent
p=argparse.ArgumentParser();p.add_argument('--stage',required=True,type=Path);p.add_argument('--stage-sha',required=True);p.add_argument('--export',required=True,type=Path);p.add_argument('--export-sha',required=True);p.add_argument('--source',default=W/'vc-r262-integrated-private-source',type=Path);p.add_argument('--source-sha',required=True);p.add_argument('--import-sha',required=True);a=p.parse_args()
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
get=lambda p:json.loads(p.read_text());src=a.source.resolve();assert src.parent==W and src.is_dir()
s=get(src/'source-receipt.json');imp=get(src/'actual-import-receipt.json');rpath=a.stage/'stage-receipt.json';r=get(rpath);m=get(a.stage/'native-only-manifest.json');e=get(a.export/'export-receipt.json')
S=a.source_sha;I=a.import_sha;R='41a67a2dd0518cc2577c7db26899738af300223d90113d93df755e86eb887146'
prior=W/'vc-r260-native-ibl-extended-browser-proof/receipt.json';pr=get(prior)
assert sha(prior)=='08e437f1bdc14b5fceebef1a2db6ded4900ee078539eef8e6d87d74e68a40b98' and not pr['actual_raster'] and not pr['pass'] and pr['native_opening_pass']
assert sha(W/'vc-r262-integrated-four-loaded-compact-ibl-prep/source-receipt.json')==R
assert s['schema']=='vc-r262-integrated-private-source/1' and s['actual_materialization'] is True and s['candidate_overlay_receipt_sha256']==R and s['source_count']==2616 and s['import_count']==804 and s['full_count']==3509
assert imp['schema']=='vc-r262-integrated-product-actual-import/1' and imp['candidate_overlay_receipt_sha256']==R and imp['actual_import_exit']==0 and imp['source_receipt_sha256']==S and imp['source_count']==2616 and imp['import_count']==804 and imp['full_count']==3509 and not imp['changed_imports'] and not imp['new_source_sidecars']
assert sha(src/'project/frontier_r51_spacing_view.gd')=='a2d6e6567927dfcec06954436962c4df3a877a3f5947e393742f5439ec13b4a6'
assert sha(src/'project/frontier_r83_startup_transition_bridge.gd')=='60f6f5e6ad6ee844f35418e2da7126120deba55fd3e9108ecd310807d0e5ca9f'
assert sha(src/'project/frontier_r50_timber_reserved_contacts_candidate.gd')=='3183219a9d43c1bb0f05125e96a5227c793371881e59043dcdcd6450a76e2854'
assert sha(src/'source-receipt.json')==S and sha(src/'actual-import-receipt.json')==I and sha(rpath)==a.stage_sha and sha(a.export/'export-receipt.json')==a.export_sha==r['actual_export_sha256'] and sha(a.stage/'native-only-manifest.json')==r['manifest_sha256']
assert r['private'] and not r['public'] and r['native_only_private'] and r['actual_current_source_receipt_sha256']==S and r['actual_current_import_receipt_sha256']==I and e['source_receipt_sha256']==S and e['actual_import_receipt_sha256']==I and e['actual_export'] and e['pack_sha256']==r['pack_sha256']==m['pack']['sha256'] and e['actual_corrected_source_recipe_sha256']==R and e['pack_sha256']!=pr['pack_sha256']
flags=m['private_user_args'];expected=['--r126-native-quality-private','--r130-armored-spear-pilot','--r133-armored-leather-pilot','--r140-armored-chainmail-pilot','--r145-armored-woven-pilot','--r148-native-continue-private','--r159-archer-wool-private','--r161-native-clarity-private','--r170-armored-helmet-pilot','--r193-worker-wool-pilot','--r199-armored-stitched-garment-pilot','--r219-native-authored-horse-pilot','--r224-worker-leather-2k-pilot','--r235-private-paid-horse-observer','--r220-native-static-sky-ibl-private','--r252-native-sky-loading-private','--r255-native-sky-extended-loading-private'];assert flags==expected
cs=e['audit']['compiled_resources']['compiled_scripts']
assert e['audit']['actual_current_shader_bytes']['frontier_r220_native_sky_ibl.gdshader']=='b6a2989fee107b1f0b232a02019058d33136f716d509d854b9ead555e9a2b4b6'
assert all(x in cs for x in ('frontier_r220_native_sky_ibl.gd','frontier_r51_spacing_view.gd','frontier_r83_startup_transition_bridge.gd','frontier_r50_timber_reserved_contacts_candidate.gd'))
version=re.fullmatch(r'vc-(r\d+)-native-only-stage-receipt/1',r['schema']).group(1);assert m['schema']==f'vc-{version}-private-native-only-stage/1'
old=get(W/'vc-r197-high-output-diagnostic-observation-prep/frozen-pins.json');out={**old,'source_directory':src.name,'source_receipt_name':'source-receipt.json','source_receipt_sha256':S,'import_receipt_sha256':I,'readback_version':version.upper(),'actual_export_directory':str(a.export.resolve()),'actual_export_sha256':a.export_sha,'actual_stage_sha256':a.stage_sha,'stage_schema':r['schema'],'manifest_schema':m['schema'],'private_user_args':flags,'actual_native_proof_sha256':r['actual_native_art_proof_sha256'],'prior_stage_sha256':r['actual_prior_stage_sha256'],'native_export_reused':r.get('native_export_reused',False),'actual_pack_sha256':r['pack_sha256'],'adopted_engine_js_sha256':r['actual_private_engine_glue_sha256'],'transport_patch_sha256':r['transport_patch_sha256'],'actual_r262_candidate_sha256':R,'actual_prior_r260_hold_sha256':sha(prior)}
f=D/'frozen-pins.json';assert not f.exists();f.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(sha(f))
