from pathlib import Path
import hashlib
d=Path(__file__).parent
s=(d.parent/'vc-r111-native-hd-cobble-web/recipe.py').read_text().replace('R111','R112').replace('r111','r112')
s=s.replace("BOOT:'a8fbcfd243fa84b028da3192309442dd64fa24f86841a227da75412e39de3ce7'","BOOT:'"+hashlib.sha256((d/'native-only-boot.template.mjs').read_bytes()).hexdigest()+"'")
a=s.index(" paid=W/'vc-r104");b=s.index(" return r",a)
s=s[:b]+''' prior111=W/'vc-r111-native-only-browser-proof/receipt.json'
 need(sha(prior111)=='6f54724d0fe95391fe02d9c28802c859c227474a3b9846dafd4284b41a8c5740' and not get(prior111)['actual_native_capture'] and not get(prior111)['native_opening_pass'],'prior actual R111 1280 freshness HOLD retained')
 oldsrc=W/'vc-r111-four-hd-material-witness-private-source'
 need(sha(oldsrc/'source-receipt.json')=='08859753a86070bd7fe2d667375326b8f02e46b04a2a1d6d976356df57d5e165' and sha(oldsrc/'actual-import-receipt.json')=='e1a768739266ed6bdd3a7f3f92766a7907d3e7779a3fc83b72cc73635f5051b6','exact prior native evidence source/import provenance')
 b=get(oldsrc/'actual-source-files.json');ns=sub(r,'source');need(set(ns)==set(b) and {k for k in ns if ns[k]!=b[k]}=={'project.godot'},'distinct explicit R112 no-AA setting only, all actual 2K source/model/art bytes exact')
 need(ns['project.godot']==PINDATA['project_no_aa_sha256'] and sub(r,'import')==get(oldsrc/'actual-import-files.json'),'exact deliberate no-AA setting and unchanged imported source assets')
'''+s[b:]
a=s.index('NATIVE_RECEIPT=');b=s.index('def stage(',a)
s=s[:a]+'''NATIVE_RECEIPT='e68ed3b17198afbe361feaab25d2f109bc7765ea962cfab549ec009eac93ba4a'
def verify_native_art(proof,psha):
 # Prior actual R111 native source; no new R112 native run claimed. Current
 # R112 exact source difference is ONLY explicit no-AA project setting.
 need(psha==NATIVE_RECEIPT and sha(proof/'actual-native-receipt.json')==psha,'exact prior R111 native paver proof receipt')
 v=get(proof/'actual-native-receipt.json')
 need(v['schema']=='vc-r111-native-paver-proof-receipt/1' and v['source_receipt_sha256']=='08859753a86070bd7fe2d667375326b8f02e46b04a2a1d6d976356df57d5e165' and v['actual_import_receipt_sha256']=='e1a768739266ed6bdd3a7f3f92766a7907d3e7779a3fc83b72cc73635f5051b6' and v['actual_project_bytes_unchanged'] and v['actual_native_run'] and v['actual_native_exit']==0 and not v['actual_raster'] and not v['public'],'actual prior native exact paver proof')
 log=proof/v['raw_native_log_file'];text=log.read_text()
 need(v['raw_native_log_sha256']==sha(log) and not re.search(r'(?mi)^(SHADER ERROR|SCRIPT ERROR|ERROR|FAIL)[: ]',text),'actual prior clean native log')
 prefix=v['actual_log_marker'];markers=[json.loads(l.split(prefix+' ',1)[1]) for l in text.splitlines() if l.startswith(prefix+' ')]
 need(len(markers)==1 and markers[0]==v['actual'],'actual prior exact native marker')
 a=v['actual'];p=a['actual_bound_before_reset'];c=a['actual_court']
 need(a['pass'] and not a['failures'] and a['actual_reset_complete'] and p['actual_bound'] and p['actual_aux_bound'] and p['actual_authorized_aux_shader_enabled'] and p['same_material_shader_and_legal_masks'] and len(p['actual_rows'])==3 and any(x['seat']==0 and x['actual_existing_gate_stone_pixels']==2048 and x['actual_occupied_cells']==81 for x in c['actual_current_retired_paving']),'actual prior native 2K paver, exact reset and legal masks')
 r=audit_source()
 prior=W/'vc-r108-four-hd-materials-private-source/actual-native-receipt.json'
 need(sha(prior)=='afb230b3ea077b161e616357563f59d295a38c7da369d6ea7f19711ebee774be' and get(prior)['private_partial_art_only'] and not get(prior)['full_integrated_pass'] and get(prior)['actual']['actual_castle']['actual_visible_detail'] and get(prior)['actual']['actual_environment']['actual_leaf_source_dimensions']=={'spruce':2048,'beech':2048},'prior actual castle/leaf proof and paver HOLD retained')
 need(v['fixture_sha256']==sha(W/v['fixture_path']) and r==scan(S/'project'),'prior exact fixture, current exact source')
 return {'prior_r111_native_paver_pass':True,'prior_r108_native_castle_foliage_partial_pass':True,'actual_current_r112_native_runtime':False,'distinct_no_aa_source_only':True,'full_integrated_native_pass':False,'native_observation_engine':v['actual_native_engine'],'target_engine':v['target_import_export_engine'],'native_receipt_sha256':psha,'quality_admitted':False,'actual_native_raster':False,'combined_browser_actual_proof_required':True,'current_capture_backing_target':[960,540]}
'''+s[b:]
(d/'recipe.py').write_text(s)
