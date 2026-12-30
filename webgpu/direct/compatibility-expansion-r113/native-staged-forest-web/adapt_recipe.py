from pathlib import Path
import hashlib
d=Path(__file__).parent
s=(d.parent/'vc-r112-native-hd-performance-web/recipe.py').read_text().replace('R112','R113').replace('r112','r113')
s=s.replace("BOOT:'802087ba806d18bc495a3c00aefd8d3b090ecf0dae19108fa48b157692e088d9'","BOOT:'"+hashlib.sha256((d/'native-only-boot.template.mjs').read_bytes()).hexdigest()+"'")
a=s.index(" oldsrc=W/'vc-r111-four-hd-material-witness-private-source'");b=s.index(" return r",a)
s=s[:a]+''' oldsrc=W/'vc-r112-four-hd-performance-private-source'
 need(sha(oldsrc/'source-receipt.json')=='0de23779184daab589ceacd312468ceb1a79fb53e7e8f61c1df17c992119f855' and sha(oldsrc/'actual-import-receipt.json')=='d995dfbe3c2f404baa34e2ec0c73ecaf2e0f5dd017137ac907459ca476c014ce','exact prior no-AA source/import provenance')
 b=get(oldsrc/'actual-source-files.json');ns=sub(r,'source');need(set(ns)==set(b) and {k for k in ns if ns[k]!=b[k]}=={'frontier_r82_native_environment.gd'},'distinct staged forest helper only; all exact original no-AA project and 2K source/model bytes unchanged')
 need(ns['frontier_r82_native_environment.gd']=='705f7242127e76aa016c523a8056a3375a3c0b673b063122c722a238dba418b8' and ns['project.godot']=='2ffbdb43878d530ebecd59cd1e59020f5ea2ddacf4c6cb01d5b8720f7d534d42' and sub(r,'import')==get(oldsrc/'actual-import-files.json'),'exact staged forest helper and no-AA source, unchanged imported assets')
 prior112=W/'vc-r112-native-960-corrected-browser-proof/receipt.json'
 need(sha(prior112)=='65ba268120d08ded152b585ee817cf0e76d26bf7f533ae55c708f1afead48dba' and get(prior112)['pass'] and get(prior112)['screenshot']['qualified'],'actual prior R112 real native 960 raster baseline')
'''+s[b:]
a=s.index('NATIVE_RECEIPT=');b=s.index('def stage(',a)
s=s[:a]+'''NATIVE_RECEIPT=PINDATA.get('native_receipt_sha256','')
def verify_native_art(proof,psha):
 need(NATIVE_RECEIPT and psha==NATIVE_RECEIPT and sha(proof/'actual-native-receipt.json')==psha,'exact actual R113 current staged native proof')
 v=get(proof/'actual-native-receipt.json')
 need(v['schema']=='vc-r113-native-staged-forest-proof-receipt/1' and v['source_receipt_sha256']==SRC_SHA and v['actual_import_receipt_sha256']==IMPORT_SHA and v['actual_project_bytes_unchanged'] and v['actual_native_run'] and v['actual_native_exit']==0 and not v['actual_raster'] and not v['public'],'actual current native staged forest PASS')
 log=proof/v['raw_native_log_file'];text=log.read_text()
 need(v['raw_native_log_sha256']==sha(log) and not re.search(r'(?mi)^(SHADER ERROR|SCRIPT ERROR|ERROR|FAIL)[: ]',text),'actual clean current native log')
 prefix=v['actual_log_marker'];markers=[json.loads(l.split(prefix+' ',1)[1]) for l in text.splitlines() if l.startswith(prefix+' ')]
 need(len(markers)==1 and markers[0]==v['actual'],'actual exact native staged receipt')
 a=v['actual'];p=a['actual_bound_before_reset'];c=a['actual_court'];e=a['actual_environment'];f=e['forest_staged_work'];tr=f['actual_trace'];frames=[x['actual_native_process_frame'] for x in tr]
 need(a['pass'] and not a['failures'] and a['actual_reset_complete'] and a['actual_presentation_state_unchanged_each_refresh'] and p['actual_bound'] and p['actual_aux_bound'] and p['actual_authorized_aux_shader_enabled'] and p['same_material_shader_and_legal_masks'] and any(x['seat']==0 and x['actual_existing_gate_stone_pixels']==2048 and x['actual_occupied_cells']==81 for x in c['actual_current_retired_paving']),'actual current native 2K paver, exact reset and per-refresh model invariance')
 need(e['actual_active_grove_count']==2 and e['actual_leaf_source_dimensions']=={'spruce':2048,'beech':2048} and e['actual_hd_bark_mip_textures_bound'] and not e['native_authored_forest_admitted'] and f['phase']=='ready' and not f['partial_mesh_mount_allowed'] and len(frames)==len(set(frames))==a['actual_unique_work_frames'] and all(x['completed'] for x in tr) and len(a['actual_atomic_mount_frames'])==2,'actual current native staged complete foliage at distinct process frames')
 need(a['actual_keep']['actual_visible_detail'] and a['actual_keep']['original_visible_query_body_retained'] and len(a['actual_keep']['actual_curtain_masonry'])==2 and len(a['actual_architecture']['current_onscreen_castle_roles'])==3 and a['actual_lead_roof']['actual_bound'],'actual current native castle and roof roles')
 need(v['fixture_sha256']==sha(pathlib.Path(v['fixture_path'])) and scan(S/'project')==audit_source(),'actual exact external fixture and frozen source')
 hp=W/'vc-r111-four-hd-material-witness-private-source';house=hp/'house-actual-native-receipt.json';hh=sha(house)
 need(hh=='c884ad5dbc0671b3101784f3fe73bde715131f390a84bee796201aea438a93a1' and get(house)['actual']['pass'] and get(house)['actual_native_exit']==0,'actual prior paid house material proof retained, not current browser action')
 return {'current_r113_staged_native_pass':True,'current_native_unique_work_frames':a['actual_unique_work_frames'],'current_native_atomic_mount_frames':a['actual_atomic_mount_frames'],'current_native_actual_forest_refresh_frames':a['actual_forest_refresh_frames'],'prior_r111_native_house_pass':True,'prior_r111_house_receipt_sha256':hh,'full_integrated_native_pass':True,'native_observation_engine':v['actual_native_engine'],'target_engine':v['target_import_export_engine'],'native_receipt_sha256':psha,'quality_admitted':False,'actual_native_raster':False,'combined_browser_actual_proof_required':True,'current_capture_backing_target':[960,540],'not_fps_or_mobile_performance':True}
'''+s[b:]
(d/'recipe.py').write_text(s)
