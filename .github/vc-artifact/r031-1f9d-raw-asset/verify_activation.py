#!/usr/bin/env python3
"""Fail closed unless the exact separately approved file is the sole push."""
import hashlib,json,os,re,subprocess,sys
from pathlib import Path
D=Path(__file__).resolve().parent
pin=json.loads((D/'asset-pins.json').read_text())
approved_path,out=map(Path,sys.argv[1:3])
raw=approved_path.read_bytes();a=json.loads(raw)
assert raw==(json.dumps(a,sort_keys=True,indent=2)+'\n').encode()
expect={'schema':'vc-r031-1f9d-exact-public-raw-asset-approval-v1','publish_pages':False,'artifact_only':True,'source_commit':pin['source_commit'],'source_tree':pin['source_tree'],'artifact':pin['attestation'],'pack':pin['pack'],'archive':pin['archive'],'orphan':pin['expected_orphan'],'tag':pin['tag'],'base_commit':'e88f74cc82b38ec5a594b53b091adbec8857bbba','base_tree':'1f4842b656d1719d51efde91de1b0ac370ef6b44'}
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
expected_local_browser = {'arms': {'2': {'actual_all_sibling_slots_unchanged': True, 'actual_cancel_before_confirm': True, 'actual_errors_count': 0, 'actual_natural_resume_bank_and_motion': True, 'actual_raw_world_action': True, 'actual_save_and_cold_resume': True, 'actual_scope_complete': True, 'actual_natural_resume_tick_progress': {'from': 193, 'to': 336}, 'actual_bounded_renewal_proof_count': 0, 'full_exact_served_body_and_browser_counts': True, 'receipt_sha256': 'fa5a716b93360be0e3354b59c17f43478c530a7d02d3d67eec2296f93e6714fc', 'retained_pck_abort_warnings': 2}}, 'artifact_id': 17813454516, 'local_browser_only': True, 'public_network_pending': True, 'raw_pck_sha256': '1f9dfbf1286f190a5668a200e04d90968c8e7fda61b5ea081ec60bfa084e1d45', 'actual_native_receipt_sha256': '9d7a15fd7260e3c82fb72dfc808ca0080ebc88e1fca6da0b55278af5d187fe5f'}
assert q==expected_local_browser and q['raw_pck_sha256']==pin['pack']['sha256'] and q['artifact_id']==pin['attestation']['artifact_id']
assert os.environ['GITHUB_REPOSITORY']=='penny323mo/valley-crown' and os.environ['GITHUB_REF']=='refs/heads/main' and os.environ['GITHUB_EVENT_NAME']=='push'
sha=os.environ['GITHUB_SHA'];assert re.fullmatch('[0-9a-f]{40}',sha)
def api(path):
 return json.loads(subprocess.check_output(['gh','api','repos/penny323mo/valley-crown/'+path],text=True))
act=api('commits/'+sha);assert act['sha']==sha and len(act['parents'])==1
files=act['files'];path='.github/vc-artifact/r031-1f9d-raw-asset/approved.json'
assert len(files)==1 and files[0]['filename']==path and files[0]['status']=='added'
assert files[0]['sha']==hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
parent=api('commits/'+act['parents'][0]['sha']);assert parent['commit']['tree']['sha']==a['install_tree'] and len(parent['parents'])==1 and parent['parents'][0]['sha']==a['base_commit']
# Exact additive install lease: parent changed ONLY the installed packet
# and workflow, never old runtime or any other branch/path.
install_files={'.github/vc-artifact/r031-1f9d-raw-asset/'+k for k in ['asset-pins.json','prepare_asset.py','make_orphan.sh','verify_ci_artifact.py','readback_raw.py','publish_once.sh','verify_activation.py','SHA256SUMS']}|{'.github/workflows/reviewed-r031-1f9d-public-raw-asset.yml'}
assert {r['filename'] for r in parent['files']}==install_files and all(r['status']=='added' for r in parent['files'])
# Ref must still point at this exact approved activation, not a newer
# runtime source commit. Never execute from another branch or amended lease.
ref=api('git/ref/heads/main');assert ref['object']['sha']==sha
assert not out.exists();out.write_text(json.dumps({'activation':sha,'activation_tree':act['commit']['tree']['sha'],'install':parent['sha'],'install_tree':a['install_tree'],'sole_path':path,'approved_sha256':hashlib.sha256(raw).hexdigest(),'no_pages':True},indent=2)+'\n')
