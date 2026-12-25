#!/usr/bin/env python3
"""Fail closed unless the exact separately approved file is the sole push."""
import hashlib,json,os,re,subprocess,sys
from pathlib import Path
D=Path(__file__).resolve().parent
pin=json.loads((D/'asset-pins.json').read_text())
approved_path,out=map(Path,sys.argv[1:3])
raw=approved_path.read_bytes();a=json.loads(raw)
assert raw==(json.dumps(a,sort_keys=True,indent=2)+'\n').encode()
expect={'schema':'vc-combined-r067-2bd680f9-public-raw-asset-approval-v1','publish_pages':False,'artifact_only':True,'source_commit':pin['source_commit'],'source_tree':pin['source_tree'],'artifact':pin['attestation'],'pack':pin['pack'],'archive':pin['archive'],'orphan':pin['expected_orphan'],'tag':pin['tag'],'base_commit':'e1d5097a268fc2327e5051a16644b1377ad62798','base_tree':'2119c41074cd3a20ddafe7f369de95ae3ad9c0fa'}
assert set(a)==set(expect)|{'install_tree','actual_raw_browser_qualification'} and all(a[k]==v for k,v in expect.items()) and re.fullmatch('[0-9a-f]{40}',a['install_tree'])
# The sole explicit activation binds the actual browser receipt from
# the exact *raw CI pack*, not the distinct local PCK or prior
# R047 build. The owner-reviewed receipt is held privately; the public
# pin stores only its SHA and minimal non-sensitive qualification facts.
q=a['actual_raw_browser_qualification']
# No fallback or broad qualification. This placeholder is replaced by exact
# terminal real browser proof and its SHA only after independent review.
# Until that evidence exists this template cannot approve anything.
expected_local_browser = {'actual_river': {'actual_direct_move': True, 'actual_receipt_sha256': 'b2af09b12f4947d229470c6ea3b7738ae3dbcb2cee40bf1bfb41f6f03cc0a74e', 'cold_resume_actual': True, 'dpr': 1, 'natural_tick_progress': {'from': 245, 'to': 316}, 'network_exact': True, 'old_seven_unchanged': True, 'retained_duplicate_aborts': 2, 'screenshot_count': 20, 'terminal_scope_complete': True, 'viewport': [844, 390]}, 'actual_royal_ui': {'actual_context_opened_by_command_plus': True, 'actual_receipt_sha256': '6ae6d2af92e1ee9b5aec349b0bc718f1cead58c64ea28bcddbd72ec350242d0b', 'arm_cancel': False, 'dpr': 3, 'fresh_storage_empty': True, 'full_requested_ui_scope_complete': False, 'locked_tap': False, 'mixed_group': '村3槍1弓1', 'network_exact': True, 'new_royal4_actual': True, 'prior_568_actor_selection_hold_sha256': '98b9e8cccf3bab889cb3c63da47d877441334c40079a6e185627b85a97b99399', 'prior_fixture_interior_width_hold_sha256': '70742c166e1c7acb5d61112ca9ff12c9283474a533db4a82c4bc0e5513acf7f5', 'raw_pages': [1, 2], 'retained_duplicate_aborts': 1, 'screenshot_count': 8, 'terminal_optional_hold': 'Error: operator HOLD', 'terminal_scope_complete': True, 'viewport': [844, 390]}, 'artifact_id': 17839844396, 'full_natural_match_claim': False, 'native_royal_matched_deck_proof_sha256': 'e70916c2ede86ab33ab8991beda32cf16e2d899e890aa3f8c556ce1d876d169d', 'native_royal_paid_and_cancel_proof_sha256': 'c224464226d14608729bb2165ab7e83e2e27a795d24ed2fc37adc8255743a0dc', 'ordinary_primary_user_args': [], 'physical_iphone_claim': False, 'public_network_claim': False, 'raw_pck_sha256': '2bd680f953e9c11b1ff125fe71e7aa33f9287e16eb59103ef5d66e9075bacdb2', 'royal_ui_lock_arm_cancel_web_claim': False, 'royal_ui_paid_web_claim': False, 'royal_ui_single_worker_claim': False, 'whole_game_art_maturity_claim': False}
assert q==expected_local_browser and q['raw_pck_sha256']==pin['pack']['sha256'] and q['artifact_id']==pin['attestation']['artifact_id']
assert hashlib.sha256((json.dumps(q,sort_keys=True,indent=2)+'\n').encode()).hexdigest()=='eebc8b0f590b9e7bb8433fe981c47dccd86fa82ee9c66a9db6ff4185678eb95e'
assert os.environ['GITHUB_REPOSITORY']=='penny323mo/valley-crown' and os.environ['GITHUB_REF']=='refs/heads/main' and os.environ['GITHUB_EVENT_NAME']=='push'
sha=os.environ['GITHUB_SHA'];assert re.fullmatch('[0-9a-f]{40}',sha)
def api(path):
 return json.loads(subprocess.check_output(['gh','api','repos/penny323mo/valley-crown/'+path],text=True))
act=api('commits/'+sha);assert act['sha']==sha and len(act['parents'])==1
files=act['files'];path='.github/vc-artifact/combined-r067-2bd680f9-raw-asset/approved.json'
assert len(files)==1 and files[0]['filename']==path and files[0]['status']=='added'
assert files[0]['sha']==hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
parent=api('commits/'+act['parents'][0]['sha']);assert parent['commit']['tree']['sha']==a['install_tree'] and len(parent['parents'])==1 and parent['parents'][0]['sha']==a['base_commit']
# Exact additive install lease: parent changed ONLY the installed packet
# and workflow, never old runtime or any other branch/path.
install_files={'.github/vc-artifact/combined-r067-2bd680f9-raw-asset/'+k for k in ['asset-pins.json','orphan-blob-rows.json','prepare_asset.py','make_orphan.sh','verify_ci_artifact.py','readback_raw.py','publish_once.sh','verify_activation.py','SHA256SUMS']}|{'.github/workflows/reviewed-combined-r067-2bd680f9-public-raw-asset.yml'}
assert {r['filename'] for r in parent['files']}==install_files and all(r['status']=='added' for r in parent['files'])
# Ref must still point at this exact approved activation, not a newer
# runtime source commit. Never execute from another branch or amended lease.
ref=api('git/ref/heads/main');assert ref['object']['sha']==sha
assert not out.exists();out.write_text(json.dumps({'activation':sha,'activation_tree':act['commit']['tree']['sha'],'install':parent['sha'],'install_tree':a['install_tree'],'sole_path':path,'approved_sha256':hashlib.sha256(raw).hexdigest(),'no_pages':True},indent=2)+'\n')
