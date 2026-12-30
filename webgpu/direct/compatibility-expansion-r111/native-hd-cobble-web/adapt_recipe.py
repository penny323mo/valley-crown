from pathlib import Path
import hashlib
d=Path(__file__).parent
s=(d.parent/'vc-r108-native-hd-materials-web/recipe.py').read_text().replace('R108','R111').replace('r108','r111')
s=s.replace("S=W/'vc-r111-four-hd-materials-private-source'","S=W/'vc-r111-four-hd-materials-private-source'")
s=s.replace("PINDATA=json.loads(PINFILE.read_text()) if PINFILE.is_file() else {}","PINDATA=json.loads(PINFILE.read_text()) if PINFILE.is_file() else {}\nS=W/PINDATA.get('source_directory','vc-r111-four-hd-materials-private-source')")
s=s.replace("BOOT:'05d5c598b2ad63b73d0f85220ce54837b888c29ab7b8e55bb0c0dea28a81b91b'","BOOT:'"+hashlib.sha256((d/'native-only-boot.template.mjs').read_bytes()).hexdigest()+"'")
s=s.replace("a['schema']=='vc-r111-hd-materials-private-source/1' and imp['schema']=='vc-r111-hd-materials-actual-import/1'","a['schema']==PINDATA.get('source_schema') and imp['schema']==PINDATA.get('import_schema')")
s=s.replace("and all(k.startswith('.godot/imported/house.png-') for k in changes)","and not changes")
s=s.replace("'actual exact corrected icon cache delta only'","'actual exact inherited R110 cache unchanged'")
s=s.replace("old=W/'vc-r105-native-only-browser-proof/receipt.json';need(sha(old)=='d22676aed25af9ff304b0662289cd4845be1fd2ce4716e87f6505f8d9ff9ac65' and get(old)['screenshot']['qualified'],'actual R105 rejected visual evidence retained')","old=W/'vc-r105-native-only-browser-proof/receipt.json';need(sha(old)=='d22676aed25af9ff304b0662289cd4845be1fd2ce4716e87f6505f8d9ff9ac65' and get(old)['screenshot']['qualified'],'actual R105 rejected visual evidence retained');prior=W/'vc-r108-native-only-browser-proof/receipt.json';need(sha(prior)=='19018054c14aeb70ab203d6e3b0f4da57c578961c1aaaa8798ab9fefe9044a08' and not get(prior)['actual_native_capture'],'actual R108 no screenshot HOLD retained')")
s=s.replace("'art/native-r106-cobblestone/'))","'art/native-r106-cobblestone/','art/native-r110-thatch/'))")
s=s.replace("'art/native-r96-forest/R107-OFFICIAL-2K-ATLAS-PROVENANCE.json' in raw","'art/native-r96-forest/R107-OFFICIAL-2K-ATLAS-PROVENANCE.json' in raw and 'art/native-r110-thatch/SOURCE-CREDITS.md' in raw and 'art/native-r110-thatch/SOURCE-RECEIPT.json' in raw")
s=s.replace("sum(k.endswith('.bin') for k in raw)==42","sum(k.endswith('.bin') for k in raw)==45").replace("actual forty-two exact","actual forty-five exact")
a=s.index('NATIVE_RECEIPT=');b=s.index('def stage(',a)
s=s[:a]+'''NATIVE_RECEIPT=PINDATA.get('native_receipt_sha256','')
def verify_native_art(proof,psha):
 need(NATIVE_RECEIPT and psha==NATIVE_RECEIPT and sha(proof/'actual-native-receipt.json')==psha,'exact actual R111 native paver proof receipt')
 v=get(proof/'actual-native-receipt.json')
 need(v['schema']=='vc-r111-native-paver-proof-receipt/1' and v['source_receipt_sha256']==SRC_SHA and v['actual_import_receipt_sha256']==IMPORT_SHA and v['actual_project_bytes_unchanged'] and v['actual_native_run'] and v['actual_native_exit']==0 and not v['actual_raster'] and not v['public'],'actual private exact current native paver proof')
 log=proof/v['raw_native_log_file'];text=log.read_text()
 need(v['raw_native_log_sha256']==sha(log) and not re.search(r'(?mi)^(SHADER ERROR|SCRIPT ERROR|ERROR|FAIL)[: ]',text),'actual clean current native log')
 need(v['actual_native_engine'] in text and v['target_import_export_engine']=='Godot Engine v4.6.3.stable.official.7d41c59c4','actual exact target native runtime')
 prefix=v['actual_log_marker']
 markers=[json.loads(l.split(prefix+' ',1)[1]) for l in text.splitlines() if l.startswith(prefix+' ')]
 need(len(markers)==1 and markers[0]==v['actual'],'actual exact native paver marker')
 a=v['actual'];p=a['actual_bound_before_reset'];c=a['actual_court']
 need(a['pass'] and not a['failures'] and a['actual_reset_complete'] and not a['actual_raster'] and p['actual_bound'] and p['actual_aux_bound'] and p['actual_authorized_aux_shader_enabled'] and p['same_material_shader_and_legal_masks'] and len(p['actual_rows'])==3 and any(x['seat']==0 and x['actual_existing_gate_stone_pixels']==2048 and x['actual_occupied_cells']==81 and x['actual_original_query_body_retained'] for x in c['actual_current_retired_paving']),'actual exact current native 2K paid-only paver and reset')
 prior=W/'vc-r108-four-hd-materials-private-source/actual-native-receipt.json'
 need(sha(prior)=='afb230b3ea077b161e616357563f59d295a38c7da369d6ea7f19711ebee774be' and get(prior)['private_partial_art_only'] and not get(prior)['full_integrated_pass'] and get(prior)['actual']['actual_castle']['actual_visible_detail'] and get(prior)['actual']['actual_environment']['actual_leaf_source_dimensions']=={'spruce':2048,'beech':2048},'exact separate earlier castle/current foliage proof, its paver HOLD preserved')
 fixture=W/v['fixture_path']
 need(v['fixture_sha256']==sha(fixture) and scan(S/'project')==audit_source(),'actual exact external fixture and frozen source')
 return {'native_current_paver_pass':True,'prior_native_castle_foliage_partial_pass':True,'prior_paver_hold_retained':True,'full_integrated_native_pass':False,'native_observation_engine':v['actual_native_engine'],'target_engine':v['target_import_export_engine'],'native_receipt_sha256':psha,'quality_admitted':False,'actual_native_raster':False,'combined_browser_actual_proof_required':True}
'''+s[b:]
(d/'recipe.py').write_text(s)
