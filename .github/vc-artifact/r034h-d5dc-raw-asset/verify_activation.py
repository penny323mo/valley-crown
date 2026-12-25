#!/usr/bin/env python3
"""Fail closed unless the exact separately approved file is the sole push."""
import hashlib,json,os,re,subprocess,sys
from pathlib import Path
D=Path(__file__).resolve().parent
pin=json.loads((D/'asset-pins.json').read_text())
approved_path,out=map(Path,sys.argv[1:3])
raw=approved_path.read_bytes();a=json.loads(raw)
assert raw==(json.dumps(a,sort_keys=True,indent=2)+'\n').encode()
expect={'schema':'vc-r034h-d5dc-exact-public-raw-asset-approval-v1','publish_pages':False,'artifact_only':True,'source_commit':pin['source_commit'],'source_tree':pin['source_tree'],'artifact':pin['attestation'],'pack':pin['pack'],'archive':pin['archive'],'orphan':pin['expected_orphan'],'tag':pin['tag'],'base_commit':'00df0d57da5bcc37b1269f1c88fac0d2860e3501','base_tree':'03c24e8c6d858c4e519c9d71b91b22e150699f3d'}
assert set(a)==set(expect)|{'install_tree','actual_raw_browser_qualification'} and all(a[k]==v for k,v in expect.items()) and re.fullmatch('[0-9a-f]{40}',a['install_tree'])
# The sole explicit activation binds the actual browser receipt from
# the exact *raw CI pack*, not the distinct local PCK or prior
# c676 build. The owner-reviewed receipt is held privately; the public
# pin stores only its SHA and minimal non-sensitive qualification facts.
q=a['actual_raw_browser_qualification']
# Actual reviewed local-only receipts are frozen by SHA; neither is
# a public network or market-ready art claim. PCK cancellation retained as
# warning only after complete hash exact server body and full observed browser
# resource byte counts at both new and cold starts, not duplicate assumption.
expected_local_browser = {'arms': {'6': {'actual_all_sibling_slots_unchanged': True, 'actual_cancel_before_confirm': True, 'actual_errors_count': 0, 'actual_natural_resume_bank_and_motion': True, 'actual_raw_world_action': True, 'actual_save_and_cold_resume': True, 'actual_scope_complete': True, 'actual_natural_resume_tick_progress': {'from': 168, 'to': 306}, 'full_exact_served_body_and_browser_counts': True, 'receipt_sha256': '061eaab05cc1394f1ca1b696d84a6bf37946b6669f693004ac28c1e587aacef3', 'retained_pck_abort_warnings': 2}}, 'artifact_id': 17818247642, 'local_browser_only': True, 'public_network_pending': True, 'raw_pck_sha256': 'd5dc61d20c460563fe61163b91988a918960a7e3f46ecdb87e56031b35ca7ec1', 'actual_native_receipt_sha256': '70aba6f87b9d416fae64062629397ef3dfc8caf5d26fc8fad952ae29f6ac7c30', 'actual_typed_cold_sha256': '059714eeb690ec47843971349c8dffc1d159bfb8e3da27c63611726d612a6576', 'actual_integrated_headless_sha256': '7d555547ca74cb5a4d32dd8eb0897b9304cec686144965aeedad6888137e2786'}
assert q==expected_local_browser and q['raw_pck_sha256']==pin['pack']['sha256'] and q['artifact_id']==pin['attestation']['artifact_id']
assert os.environ['GITHUB_REPOSITORY']=='penny323mo/valley-crown' and os.environ['GITHUB_REF']=='refs/heads/main' and os.environ['GITHUB_EVENT_NAME']=='push'
sha=os.environ['GITHUB_SHA'];assert re.fullmatch('[0-9a-f]{40}',sha)
def api(path):
 return json.loads(subprocess.check_output(['gh','api','repos/penny323mo/valley-crown/'+path],text=True))
act=api('commits/'+sha);assert act['sha']==sha and len(act['parents'])==1
files=act['files'];path='.github/vc-artifact/r034h-d5dc-raw-asset/approved.json'
assert len(files)==1 and files[0]['filename']==path and files[0]['status']=='added'
assert files[0]['sha']==hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
parent=api('commits/'+act['parents'][0]['sha']);assert parent['commit']['tree']['sha']==a['install_tree'] and len(parent['parents'])==1 and parent['parents'][0]['sha']==a['base_commit']
# Exact additive install lease: parent changed ONLY the installed packet
# and workflow, never old runtime or any other branch/path.
install_files={'.github/vc-artifact/r034h-d5dc-raw-asset/'+k for k in ['asset-pins.json','prepare_asset.py','make_orphan.sh','verify_ci_artifact.py','readback_raw.py','publish_once.sh','verify_activation.py','SHA256SUMS']}|{'.github/workflows/reviewed-r034h-d5dc-public-raw-asset.yml'}
assert {r['filename'] for r in parent['files']}==install_files and all(r['status']=='added' for r in parent['files'])
# Ref must still point at this exact approved activation, not a newer
# runtime source commit. Never execute from another branch or amended lease.
ref=api('git/ref/heads/main');assert ref['object']['sha']==sha
assert not out.exists();out.write_text(json.dumps({'activation':sha,'activation_tree':act['commit']['tree']['sha'],'install':parent['sha'],'install_tree':a['install_tree'],'sole_path':path,'approved_sha256':hashlib.sha256(raw).hexdigest(),'no_pages':True},indent=2)+'\n')
