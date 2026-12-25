#!/usr/bin/env python3
"""Fail closed unless the exact separately approved file is the sole push."""
import hashlib,json,os,re,subprocess,sys
from pathlib import Path
D=Path(__file__).resolve().parent
pin=json.loads((D/'asset-pins.json').read_text())
approved_path,out=map(Path,sys.argv[1:3])
raw=approved_path.read_bytes();a=json.loads(raw)
assert raw==(json.dumps(a,sort_keys=True,indent=2)+'\n').encode()
expect={'schema':'vc-r046-06ba2c-exact-public-raw-asset-approval-v1','publish_pages':False,'artifact_only':True,'source_commit':pin['source_commit'],'source_tree':pin['source_tree'],'artifact':pin['attestation'],'pack':pin['pack'],'archive':pin['archive'],'orphan':pin['expected_orphan'],'tag':pin['tag'],'base_commit':'1f7bbb3248052c4b86626b2500cb9c188f517b8d','base_tree':'3f966f5cfc527b21186e75f3d742fa3b866de811'}
assert set(a)==set(expect)|{'install_tree','actual_raw_browser_qualification'} and all(a[k]==v for k,v in expect.items()) and re.fullmatch('[0-9a-f]{40}',a['install_tree'])
# The sole explicit activation binds the actual browser receipt from
# the exact *raw CI pack*, not the distinct local PCK or prior
# c676 build. The owner-reviewed receipt is held privately; the public
# pin stores only its SHA and minimal non-sensitive qualification facts.
q=a['actual_raw_browser_qualification']
# Exact separately reviewed local arms; first retains short-touch HOLD,
# second only save/cold, Outer fresh only opening, prior Outer donor only
# old-slot compatibility, native paired/paid separately. No public/phone claim.
expected_local_browser = {'all_one_run': False, 'arms': {'bounded-role-direct': {'actual_idle_military_group_count': 2, 'actual_old_continue_tick': 1014, 'actual_raw_direct_move_feedback': True, 'actual_short_touch_positive': False, 'actual_visible_worker_role_taps': 2, 'all_six_old_keys_exact': True, 'errors_count': 0, 'receipt_sha256': '3e9c43caf50b8c5ff55ed80b51b25073ea0de699e967407be4d722db29eef997', 'retained_hold': 'Error: HOLD actual short touch smoke not observed', 'retained_transport_aborts': [{'error': 'net::ERR_ABORTED', 'exact_stream_bytes': 51781464, 'exact_stream_sha256': '06ba2cbddc0184fb5eac5ae346a9dfac68fc023c91dd8edc417cd181eabc14ec', 'file': 'index.pck', 'independent_browser_encoded_decoded_bytes': 51781464, 'stage': 'r046-local'}], 'terminal_scope_complete': False}, 'bounded-save-cold': {'actual_cancel_all_six_exact': True, 'actual_cold_resume': True, 'actual_confirm_saved_tick': 201, 'actual_role': True, 'actual_save_bytes_sha256': '6739e208b8fb569d5406daa15b4235a22404aa8a25a29d2061bfbde87bd75efd', 'actual_saved_and_cold_paused_bank': [163, 150, 56], 'errors_count': 0, 'five_other_keys_exact': True, 'receipt_sha256': '080ca4265ac6aef1b4f9f9d737067738986a6a3b2a5009cad06d4e3b172d69bf', 'retained_transport_aborts': [{'error': 'net::ERR_ABORTED', 'exact_stream_bytes': 37700666, 'exact_stream_sha256': '26b61ce95247012ab3dca3ff51e96d1cdbff44ee91a8c20a83e150afca83f1b6', 'file': 'index.wasm', 'independent_browser_encoded_decoded_bytes': 37700666, 'stage': 'r046-local'}, {'error': 'net::ERR_ABORTED', 'exact_stream_bytes': 51781464, 'exact_stream_sha256': '06ba2cbddc0184fb5eac5ae346a9dfac68fc023c91dd8edc417cd181eabc14ec', 'file': 'index.pck', 'independent_browser_encoded_decoded_bytes': 51781464, 'stage': 'r046-local'}, {'error': 'net::ERR_ABORTED', 'exact_stream_bytes': 51781464, 'exact_stream_sha256': '06ba2cbddc0184fb5eac5ae346a9dfac68fc023c91dd8edc417cd181eabc14ec', 'file': 'index.pck', 'independent_browser_encoded_decoded_bytes': 51781464, 'stage': 'actual-role-cold'}], 'second_decoded_tick_claim': False, 'terminal_scope_complete': True}, 'outer-exact-new': {'actual_tick_from': 126, 'actual_tick_to': 230, 'errors_count': 0, 'fresh_origin_only': True, 'paid_outer_scope_complete': False, 'receipt_sha256': 'ee5286cf7d69bce732c22360ccb138cde20259a01fdd57dc15aae445cccd9820', 'retained_transport_aborts': [{'error': 'net::ERR_ABORTED', 'exact_stream_bytes': 51781464, 'exact_stream_sha256': '06ba2cbddc0184fb5eac5ae346a9dfac68fc023c91dd8edc417cd181eabc14ec', 'file': 'index.pck', 'independent_browser_encoded_decoded_bytes': 51781464, 'stage': 'new-outer'}, {'error': 'net::ERR_ABORTED', 'exact_stream_bytes': 51781464, 'exact_stream_sha256': '06ba2cbddc0184fb5eac5ae346a9dfac68fc023c91dd8edc417cd181eabc14ec', 'file': 'index.pck', 'independent_browser_encoded_decoded_bytes': 51781464, 'stage': 'cold-outer-opening'}], 'sole_new_slot_no_old_claim': True, 'terminal_opening_scope_complete': True}, 'outer-prior-pack-opening': {'actual_cold_opening_complete': True, 'actual_tick_from': 251, 'actual_tick_to': 332, 'cold_receipt_sha256': '55b3aea02c1ce9c9ce6d89985f70278d0f85e929378a49fc1f7a975ca3f8d884', 'different_prior_pack_sha256': '49fa6f9d8fa51bde28fd1cf22ea6b277d86d638d15da7d7de0f7e02b7b7d2ec8', 'errors_count': 0, 'first_receipt_sha256': '6d7258ca7b1511cfae7c351ae9fb4f2fa589d4285b0300c82a686bcd817f9543', 'old_seven_keys_exact': True, 'paid_outer_scope_complete': False}}, 'artifact_id': 17822389125, 'local_browser_only': True, 'native_headless': {'moving_worker_pair_sha256': '9550bb859b35563528509c777d51a07a8f0a833168f47e701d4f01380718a1f8', 'outer_paid_native_72_sha256': 'dbca5e72d121a1d597f9a53253be2ffa89c939a70f5b6d3004d2e6632efdc2fb', 'visible_role_headless_195_sha256': '2a56d110dcb5d4a5aafe77694ede0dea6b447e8687e9aead17f5a5061b025836', 'visible_role_native_142_sha256': '8a342d87cf99cdd5fc9c793d9d5d03e235ed4bed0742115745391070469e6b47'}, 'outer_paid_web_claim': False, 'physical_iphone_claim': False, 'pristine_transport': False, 'public_network_pending': True, 'raw_pck_sha256': '06ba2cbddc0184fb5eac5ae346a9dfac68fc023c91dd8edc417cd181eabc14ec'}
assert q==expected_local_browser and q['raw_pck_sha256']==pin['pack']['sha256'] and q['artifact_id']==pin['attestation']['artifact_id']
assert hashlib.sha256((json.dumps(q,sort_keys=True,indent=2)+'\n').encode()).hexdigest()=='1ad9291d1e5a24d2d4abcd41e7b0db94178d663bcc1a17f53805d47b27a84c4b'
assert os.environ['GITHUB_REPOSITORY']=='penny323mo/valley-crown' and os.environ['GITHUB_REF']=='refs/heads/main' and os.environ['GITHUB_EVENT_NAME']=='push'
sha=os.environ['GITHUB_SHA'];assert re.fullmatch('[0-9a-f]{40}',sha)
def api(path):
 return json.loads(subprocess.check_output(['gh','api','repos/penny323mo/valley-crown/'+path],text=True))
act=api('commits/'+sha);assert act['sha']==sha and len(act['parents'])==1
files=act['files'];path='.github/vc-artifact/r046-06ba2c-raw-asset/approved.json'
assert len(files)==1 and files[0]['filename']==path and files[0]['status']=='added'
assert files[0]['sha']==hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
parent=api('commits/'+act['parents'][0]['sha']);assert parent['commit']['tree']['sha']==a['install_tree'] and len(parent['parents'])==1 and parent['parents'][0]['sha']==a['base_commit']
# Only two review files differ from the original exact dormant Main; no runtime.
install_files={'.github/vc-artifact/r046-06ba2c-raw-asset/'+k for k in ['verify_activation.py','SHA256SUMS']}
assert {r['filename'] for r in parent['files']}==install_files and all(r['status']=='modified' for r in parent['files'])
assert parent['parents'][0]['sha']=='1f7bbb3248052c4b86626b2500cb9c188f517b8d'
# Ref must still point at this exact approved activation, not a newer
# runtime source commit. Never execute from another branch or amended lease.
ref=api('git/ref/heads/main');assert ref['object']['sha']==sha
assert not out.exists();out.write_text(json.dumps({'activation':sha,'activation_tree':act['commit']['tree']['sha'],'install':parent['sha'],'install_tree':a['install_tree'],'sole_path':path,'approved_sha256':hashlib.sha256(raw).hexdigest(),'no_pages':True},indent=2)+'\n')
