#!/usr/bin/env python3
"""Fail closed unless the exact separately approved file is the sole push."""
import hashlib,json,os,re,subprocess,sys
from pathlib import Path
D=Path(__file__).resolve().parent
pin=json.loads((D/'asset-pins.json').read_text())
approved_path,out=map(Path,sys.argv[1:3])
raw=approved_path.read_bytes();a=json.loads(raw)
assert raw==(json.dumps(a,sort_keys=True,indent=2)+'\n').encode()
expect={'schema':'vc-royal-v4-7df63e9b-public-raw-asset-approval-v1','publish_pages':False,'artifact_only':True,'source_commit':pin['source_commit'],'source_tree':pin['source_tree'],'artifact':pin['attestation'],'pack':pin['pack'],'archive':pin['archive'],'orphan':pin['expected_orphan'],'tag':pin['tag'],'base_commit':'4a720ac270950a65576f46dec716cd66f0a3b1ed','base_tree':'c8e3a26af4a5e823c5c5b9e5b5f1e8b5e6481246'}
assert set(a)==set(expect)|{'install_tree','actual_raw_browser_qualification'} and all(a[k]==v for k,v in expect.items()) and re.fullmatch('[0-9a-f]{40}',a['install_tree'])
# The sole explicit activation binds the actual browser receipt from
# the exact *raw CI pack*, not the distinct local PCK or prior
# R047 build. The owner-reviewed receipt is held privately; the public
# pin stores only its SHA and minimal non-sensitive qualification facts.
q=a['actual_raw_browser_qualification']
# No fallback or broad qualification. This placeholder is replaced by exact
# terminal real browser proof and its SHA only after independent review.
# Until that evidence exists this template cannot approve anything.
expected_local_browser = {'actual_royal4': {'actual_receipt_sha256': 'd540a1ee0249a8161de3cb52e67839626af1c96d63355fe1bf9328d3a9c781c7', 'cancel_preserved': True, 'cold_exact': True, 'dpr': 3, 'duplicate_pck_abort_warnings': 3, 'first_save_tick': 22, 'local_complete_pck_wasm_streams': True, 'network_exact': True, 'new_royal_actual_route': True, 'old_keys_preserved': 6, 'old_v3_continue_exact': True, 'old_v3_original_unchanged': True, 'old_v3_tick': 801, 'optional_paid_barracks_qualified': False, 'pristine_transport_claim': False, 'real_screenshots': 23, 'requested_scope': 'paid', 'requested_scope_fully_qualified': False, 'second_save_tick': 50, 'terminal_scope_complete': True, 'viewport_css': [844, 390]}, 'artifact_id': 17836226825, 'full_natural_match_claim': False, 'ordinary_primary_user_args': [], 'physical_iphone_claim': False, 'public_network_claim': False, 'raw_pck_sha256': '7df63e9bfcd7ca07d4c2c52d432de89118e64f5c379b9fc41333e0b0e88ae2d2', 'royal_council_paid_web_claim': False, 'schema': 'reviewed-royal-v4-actual-local-browser-core-v1'}
assert q==expected_local_browser and q['raw_pck_sha256']==pin['pack']['sha256'] and q['artifact_id']==pin['attestation']['artifact_id']
assert hashlib.sha256((json.dumps(q,sort_keys=True,indent=2)+'\n').encode()).hexdigest()=='c2e4d649db20129cbac6b61c53a36a7458a4f5e1d80e503f21a60bd57aab41c4'
assert os.environ['GITHUB_REPOSITORY']=='penny323mo/valley-crown' and os.environ['GITHUB_REF']=='refs/heads/main' and os.environ['GITHUB_EVENT_NAME']=='push'
sha=os.environ['GITHUB_SHA'];assert re.fullmatch('[0-9a-f]{40}',sha)
def api(path):
 return json.loads(subprocess.check_output(['gh','api','repos/penny323mo/valley-crown/'+path],text=True))
act=api('commits/'+sha);assert act['sha']==sha and len(act['parents'])==1
files=act['files'];path='.github/vc-artifact/royal-v4-7df63e9b-raw-asset/approved.json'
assert len(files)==1 and files[0]['filename']==path and files[0]['status']=='added'
assert files[0]['sha']==hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
parent=api('commits/'+act['parents'][0]['sha']);assert parent['commit']['tree']['sha']==a['install_tree'] and len(parent['parents'])==1 and parent['parents'][0]['sha']==a['base_commit']
# Exact additive install lease: parent changed ONLY the installed packet
# and workflow, never old runtime or any other branch/path.
install_files={'.github/vc-artifact/royal-v4-7df63e9b-raw-asset/'+k for k in ['asset-pins.json','orphan-blob-rows.json','prepare_asset.py','make_orphan.sh','verify_ci_artifact.py','readback_raw.py','publish_once.sh','verify_activation.py','SHA256SUMS']}|{'.github/workflows/reviewed-royal-v4-7df63e9b-public-raw-asset.yml'}
assert {r['filename'] for r in parent['files']}==install_files and all(r['status']=='added' for r in parent['files'])
# Ref must still point at this exact approved activation, not a newer
# runtime source commit. Never execute from another branch or amended lease.
ref=api('git/ref/heads/main');assert ref['object']['sha']==sha
assert not out.exists();out.write_text(json.dumps({'activation':sha,'activation_tree':act['commit']['tree']['sha'],'install':parent['sha'],'install_tree':a['install_tree'],'sole_path':path,'approved_sha256':hashlib.sha256(raw).hexdigest(),'no_pages':True},indent=2)+'\n')
