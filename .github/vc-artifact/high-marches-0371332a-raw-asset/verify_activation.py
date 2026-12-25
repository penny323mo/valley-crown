#!/usr/bin/env python3
"""Fail closed unless the exact separately approved file is the sole push."""
import hashlib,json,os,re,subprocess,sys
from pathlib import Path
D=Path(__file__).resolve().parent
pin=json.loads((D/'asset-pins.json').read_text())
approved_path,out=map(Path,sys.argv[1:3])
raw=approved_path.read_bytes();a=json.loads(raw)
assert raw==(json.dumps(a,sort_keys=True,indent=2)+'\n').encode()
expect={'schema':'vc-high-marches-0371332a-public-raw-asset-approval-v1','publish_pages':False,'artifact_only':True,'source_commit':pin['source_commit'],'source_tree':pin['source_tree'],'artifact':pin['attestation'],'pack':pin['pack'],'archive':pin['archive'],'orphan':pin['expected_orphan'],'tag':pin['tag'],'base_commit':'71079879cefbf77a0185bbc22b68da33a69b3a1a','base_tree':'4742282485d4f818227c0962c62109aca5d1fb57'}
assert set(a)==set(expect)|{'install_tree','actual_raw_browser_qualification'} and all(a[k]==v for k,v in expect.items()) and re.fullmatch('[0-9a-f]{40}',a['install_tree'])
# The sole explicit activation binds the actual browser receipt from
# the exact *raw CI pack*, not the distinct local PCK or prior
# R047 build. The owner-reviewed receipt is held privately; the public
# pin stores only its SHA and minimal non-sensitive qualification facts.
q=a['actual_raw_browser_qualification']
# No fallback or broad qualification. This placeholder is replaced by exact
# terminal real browser proof and its SHA only after independent review.
# Until that evidence exists this template cannot approve anything.
expected_local_browser = {'actual_marches': {'actual_cancel_preserved': True, 'actual_confirmed_save_and_overwrite': True, 'actual_explicit_marches_new6': True, 'actual_receipt_sha256': '8524975cb203a10da37d2efa35f8b0f418f9cad12a32ead284e59f023e44e9b8', 'cold_resume_actual': True, 'dpr': 1, 'natural_tick_progress': {'from': 44, 'to': 114}, 'network_exact': True, 'old_key_count': 8, 'old_keys_unchanged': True, 'ordinary_selector_verified': True, 'retained_duplicate_aborts': 2, 'screenshot_count': 18, 'terminal_scope_complete': True, 'viewport': [844, 390]}, 'actual_natural_ai_adoption_web_claim': False, 'artifact_id': 17843797339, 'full_natural_match_claim': False, 'human_paid_web_claim': False, 'ordinary_primary_user_args': [], 'physical_iphone_claim': False, 'public_network_claim': False, 'raw_pck_sha256': '0371332a4510c689ca4bb8ce40919a2ba50b4d5128ca87410dce10207780f248', 'universal_ai_strength_claim': False, 'universal_map_fairness_claim': False, 'independent_actual_high_marches_review_sha256': '8052700609a41ed3ef89c327fa83ce5861539e2b6c82ec2aa0420ca672ec7bb7', 'actual_prior_r080_raw': {'commit': '7788fcd361feae223a7f7494c65dff0301f0ab0c', 'tag': 'vc-web-2e70d3cd98c16fd6', 'tree': 'f4ff5096305f2ba5d5ca5c0850a7f012ef1e31a5', 'raw_sha256': '2e70d3cd98c16fd6bf99b676a465d3cd844b87a94c8cf150234bdc679c75c25d', 'raw_bytes': 55180864, 'all_40_anonymous_http_exact': True, 'independent_receipt_sha256': '612dcc318af1375aeb4e4c0fdea6ea21c05467f365b6254edb498a89f9c05a40', 'actual_ref_readback_sha256': 'a9d2a96e7ce21321225c88bf46a6c6e2cc0ea51f5c76f30b65993527da9c4fc8'}}
assert q==expected_local_browser and q['raw_pck_sha256']==pin['pack']['sha256'] and q['artifact_id']==pin['attestation']['artifact_id']
assert hashlib.sha256((json.dumps(q,sort_keys=True,indent=2)+'\n').encode()).hexdigest()=='cd45b5e687866b61b199c0f83c49657c3060b35e709d81d96857c98b6e22c5ef'
assert os.environ['GITHUB_REPOSITORY']=='penny323mo/valley-crown' and os.environ['GITHUB_REF']=='refs/heads/main' and os.environ['GITHUB_EVENT_NAME']=='push'
sha=os.environ['GITHUB_SHA'];assert re.fullmatch('[0-9a-f]{40}',sha)
def api(path):
 return json.loads(subprocess.check_output(['gh','api','repos/penny323mo/valley-crown/'+path],text=True))
act=api('commits/'+sha);assert act['sha']==sha and len(act['parents'])==1
files=act['files'];path='.github/vc-artifact/high-marches-0371332a-raw-asset/approved.json'
assert len(files)==1 and files[0]['filename']==path and files[0]['status']=='added'
assert files[0]['sha']==hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
parent=api('commits/'+act['parents'][0]['sha']);assert parent['commit']['tree']['sha']==a['install_tree'] and len(parent['parents'])==1 and parent['parents'][0]['sha']==a['base_commit']
# Exact additive install lease: parent changed ONLY the installed packet
# and workflow, never old runtime or any other branch/path.
install_files={'.github/vc-artifact/high-marches-0371332a-raw-asset/'+k for k in ['asset-pins.json','orphan-blob-rows.json','prepare_asset.py','make_orphan.sh','verify_ci_artifact.py','readback_raw.py','publish_once.sh','verify_activation.py','SHA256SUMS']}|{'.github/workflows/reviewed-high-marches-0371332a-public-raw-asset.yml'}
assert {r['filename'] for r in parent['files']}==install_files and all(r['status']=='added' for r in parent['files'])
# Ref must still point at this exact approved activation, not a newer
# runtime source commit. Never execute from another branch or amended lease.
ref=api('git/ref/heads/main');assert ref['object']['sha']==sha
assert not out.exists();out.write_text(json.dumps({'activation':sha,'activation_tree':act['commit']['tree']['sha'],'install':parent['sha'],'install_tree':a['install_tree'],'sole_path':path,'approved_sha256':hashlib.sha256(raw).hexdigest(),'no_pages':True},indent=2)+'\n')
