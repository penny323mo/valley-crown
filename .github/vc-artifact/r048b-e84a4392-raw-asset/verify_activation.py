#!/usr/bin/env python3
"""Fail closed unless the exact separately approved file is the sole push."""
import hashlib,json,os,re,subprocess,sys
from pathlib import Path
D=Path(__file__).resolve().parent
pin=json.loads((D/'asset-pins.json').read_text())
approved_path,out=map(Path,sys.argv[1:3])
raw=approved_path.read_bytes();a=json.loads(raw)
assert raw==(json.dumps(a,sort_keys=True,indent=2)+'\n').encode()
expect={'schema':'vc-r048b-e84a4392-exact-public-raw-asset-approval-v1','publish_pages':False,'artifact_only':True,'source_commit':pin['source_commit'],'source_tree':pin['source_tree'],'artifact':pin['attestation'],'pack':pin['pack'],'archive':pin['archive'],'orphan':pin['expected_orphan'],'tag':pin['tag'],'base_commit':'728e740a5d74d5ce0c05b113aed11bc5eac42d52','base_tree':'ecab80fea63f92b2a40b733d12dac18bc3cd18ed'}
assert set(a)==set(expect)|{'install_tree','actual_raw_browser_qualification'} and all(a[k]==v for k,v in expect.items()) and re.fullmatch('[0-9a-f]{40}',a['install_tree'])
# The sole explicit activation binds the actual browser receipt from
# the exact *raw CI pack*, not the distinct local PCK or prior
# R047 build. The owner-reviewed receipt is held privately; the public
# pin stores only its SHA and minimal non-sensitive qualification facts.
q=a['actual_raw_browser_qualification']
# Exact reviewed scoped local browser arms: genuine opening gestures
# fresh4/6 and prior saved bounded2 cold/Resume/City no-gain; no paid
# Web or physical-phone claim. Actual native paid-art proof separate.
expected_local_browser = {'all_one_run': False, 'arms': {'fresh4': {'actual_group_selected': 6, 'actual_window': [844, 390], 'current_landscape_visual_authority': True, 'errors_count': 0, 'fresh_empty_storage_exact': True, 'paid_art_web_claim': False, 'raw_direct_actor_pick_web_claim': False, 'raw_new': True, 'raw_one_finger_box': True, 'raw_two_finger_pan': True, 'raw_two_finger_pinch': True, 'receipt_sha256': '5135fce119252befd7cebdeab16cd6a87d8a09724e410f90498a4899a6f92076', 'retained_transport_aborts': [{'error': 'net::ERR_ABORTED', 'exact_stream_bytes': 53970532, 'exact_stream_sha256': 'e84a4392ac2b6593754b660997f275466b72cbd1eeeca8b10821d2a7e26cf408', 'file': 'index.pck', 'independent_browser_encoded_decoded_bytes': 53970532, 'stage': 'actual-fresh-4'}], 'terminal_opening_scope_complete': True}, 'fresh6': {'actual_group_selected': 4, 'actual_window': [568, 320], 'current_landscape_visual_authority': True, 'errors_count': 0, 'fresh_empty_storage_exact': True, 'paid_art_web_claim': False, 'raw_direct_actor_pick_web_claim': False, 'raw_new': True, 'raw_one_finger_box': True, 'raw_two_finger_pan': True, 'raw_two_finger_pinch': True, 'receipt_sha256': '068073cb76e4ebba604199969ab7cba596cc9d7312cac2a5ae1f842ec86860a6', 'retained_transport_aborts': [{'error': 'net::ERR_ABORTED', 'exact_stream_bytes': 37700666, 'exact_stream_sha256': '26b61ce95247012ab3dca3ff51e96d1cdbff44ee91a8c20a83e150afca83f1b6', 'file': 'index.wasm', 'independent_browser_encoded_decoded_bytes': 37700666, 'stage': 'actual-fresh-6'}, {'error': 'net::ERR_ABORTED', 'exact_stream_bytes': 53970532, 'exact_stream_sha256': 'e84a4392ac2b6593754b660997f275466b72cbd1eeeca8b10821d2a7e26cf408', 'file': 'index.pck', 'independent_browser_encoded_decoded_bytes': 53970532, 'stage': 'actual-fresh-6'}], 'terminal_opening_scope_complete': True}, 'prior_cold2': {'actual_R047_city_no_gain_and_return': True, 'actual_continue_tick': 1117, 'actual_original_2p_art_route': True, 'actual_raw_resume': True, 'actual_saved_bank': [427, 139, 240], 'actual_saved_zoom': 22, 'errors_count': 0, 'old_slot_bytes_exact': True, 'old_slot_count': 1, 'previous_r047_receipt_sha256': 'bc59cd58255db70d730810fc794f51e92b76ebe7fd5d456bd12dba09e0511f25', 'receipt_sha256': '92de31aa73fc5c8c509fee52cfaaa7be78aa082a1e17578059bb745af179bf1c', 'retained_transport_aborts': [{'error': 'net::ERR_ABORTED', 'exact_stream_bytes': 53970532, 'exact_stream_sha256': 'e84a4392ac2b6593754b660997f275466b72cbd1eeeca8b10821d2a7e26cf408', 'file': 'index.pck', 'independent_browser_encoded_decoded_bytes': 53970532, 'stage': 'actual-prior-cold'}], 'storage_writes': False, 'terminal_scope_complete': True}}, 'artifact_id': 17825211637, 'local_browser_only': True, 'native_actual_paid_art': {'actual_paid_house_workshop': True, 'actual_same_pose_fog_raster_exact': True, 'checks4_844': 252, 'checks6_568': 325, 'proof_index_sha256': '896bf24ec878cd5f53da41038e966bea3421d88c47ad8dc5364ac5dfa9b793a4', 'total': 577}, 'paid_art_web_claim': False, 'physical_iphone_claim': False, 'pristine_transport': False, 'public_network_pending': True, 'raw_direct_actor_pick_web_claim': False, 'raw_pck_sha256': 'e84a4392ac2b6593754b660997f275466b72cbd1eeeca8b10821d2a7e26cf408', 'retained_first6_hold': {'actual_opening_rendered': True, 'failure': 'AssertionError [ERR_ASSERTION]: actual physical button >=44px', 'receipt_sha256': '53a019bcf6a4a41979e4aeea8610dfd5ae4a0a73ede9283920be4df5e95f6986', 'scope': 'separate first 6P attempt, retained; later retry must independently qualify', 'terminal_scope_complete': False}}
assert q==expected_local_browser and q['raw_pck_sha256']==pin['pack']['sha256'] and q['artifact_id']==pin['attestation']['artifact_id']
assert hashlib.sha256((json.dumps(q,sort_keys=True,indent=2)+'\n').encode()).hexdigest()=='17f38e35037729522bc7c317d41ca62af767e3d38e0d17bb37bd041bcf7ce634'
assert os.environ['GITHUB_REPOSITORY']=='penny323mo/valley-crown' and os.environ['GITHUB_REF']=='refs/heads/main' and os.environ['GITHUB_EVENT_NAME']=='push'
sha=os.environ['GITHUB_SHA'];assert re.fullmatch('[0-9a-f]{40}',sha)
def api(path):
 return json.loads(subprocess.check_output(['gh','api','repos/penny323mo/valley-crown/'+path],text=True))
act=api('commits/'+sha);assert act['sha']==sha and len(act['parents'])==1
files=act['files'];path='.github/vc-artifact/r048b-e84a4392-raw-asset/approved.json'
assert len(files)==1 and files[0]['filename']==path and files[0]['status']=='added'
assert files[0]['sha']==hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
parent=api('commits/'+act['parents'][0]['sha']);assert parent['commit']['tree']['sha']==a['install_tree'] and len(parent['parents'])==1 and parent['parents'][0]['sha']==a['base_commit']
# Only two review files differ from the exact fresh dormant Main;
# all other original runtime, old/public and independent paths preserved.
install_files={'.github/vc-artifact/r048b-e84a4392-raw-asset/'+k for k in ['verify_activation.py','SHA256SUMS']}
assert {r['filename'] for r in parent['files']}==install_files and all(r['status']=='modified' for r in parent['files'])
assert parent['parents'][0]['sha']=='728e740a5d74d5ce0c05b113aed11bc5eac42d52'
# Ref must still point at this exact approved activation, not a newer
# runtime source commit. Never execute from another branch or amended lease.
ref=api('git/ref/heads/main');assert ref['object']['sha']==sha
assert not out.exists();out.write_text(json.dumps({'activation':sha,'activation_tree':act['commit']['tree']['sha'],'install':parent['sha'],'install_tree':a['install_tree'],'sole_path':path,'approved_sha256':hashlib.sha256(raw).hexdigest(),'no_pages':True},indent=2)+'\n')
