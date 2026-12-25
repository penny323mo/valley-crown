#!/usr/bin/env python3
"""Fail closed unless the exact separately approved file is the sole push."""
import hashlib,json,os,re,subprocess,sys
from pathlib import Path
D=Path(__file__).resolve().parent
pin=json.loads((D/'asset-pins.json').read_text())
approved_path,out=map(Path,sys.argv[1:3])
raw=approved_path.read_bytes();a=json.loads(raw)
assert raw==(json.dumps(a,sort_keys=True,indent=2)+'\n').encode()
expect={'schema':'vc-royal-adaptive-1cba01359-public-raw-asset-approval-v1','publish_pages':False,'artifact_only':True,'source_commit':pin['source_commit'],'source_tree':pin['source_tree'],'artifact':pin['attestation'],'pack':pin['pack'],'archive':pin['archive'],'orphan':pin['expected_orphan'],'tag':pin['tag'],'base_commit':'d73f2ab360ba230b7cc580e61bc5bd201d7d48e8','base_tree':'fbb290af9e0598e7f64f268247f12d7b5ebf90c3'}
assert set(a)==set(expect)|{'install_tree','actual_raw_browser_qualification'} and all(a[k]==v for k,v in expect.items()) and re.fullmatch('[0-9a-f]{40}',a['install_tree'])
# The sole explicit activation binds the actual browser receipt from
# the exact *raw CI pack*, not the distinct local PCK or prior
# R047 build. The owner-reviewed receipt is held privately; the public
# pin stores only its SHA and minimal non-sensitive qualification facts.
q=a['actual_raw_browser_qualification']
# No fallback or broad qualification. This placeholder is replaced by exact
# terminal real browser proof and its SHA only after independent review.
# Until that evidence exists this template cannot approve anything.
expected_local_browser = {'actual_adaptive': {'actual_cancel_preserved': True, 'actual_confirmed_save_and_overwrite': True, 'actual_explicit_adaptive_new4': True, 'actual_receipt_sha256': '562875b5e03aa8fa6dfbc23c905dd8f1fe6856244a3d8ca714b1d44088846df7', 'cold_resume_actual': True, 'dpr': 1, 'natural_tick_progress': {'from': 43, 'to': 121}, 'network_exact': True, 'old_key_count': 7, 'old_keys_unchanged': True, 'old_standard_continue': True, 'retained_duplicate_aborts': 3, 'screenshot_count': 24, 'terminal_scope_complete': True, 'viewport': [844, 390]}, 'actual_natural_ai_adoption_web_claim': False, 'artifact_id': 17841500303, 'full_natural_match_claim': False, 'human_paid_web_claim': False, 'ordinary_primary_user_args': [], 'physical_iphone_claim': False, 'public_network_claim': False, 'raw_pck_sha256': '1cba01359ceb5dbe43becbf987a74d987380a54cb7b5f1463e3201a70646f93c', 'universal_ai_strength_claim': False, 'independent_actual_adaptive_review_sha256': 'af275b32713f21ac29dc0d5d76d6bb02672824ca652ceee25f0de7d9255a67fd', 'actual_prior_combined_raw': {'commit': '777737dbfe0d3fdee4d755c9bc8eb17971691824', 'tag': 'vc-web-2bd680f953e9c11b', 'tree': '465ec14fb09e8f115f303c318574bd0c181caca6', 'raw_sha256': '2bd680f953e9c11b1ff125fe71e7aa33f9287e16eb59103ef5d66e9075bacdb2', 'raw_bytes': 55113996, 'all_40_anonymous_http_exact': True, 'independent_receipt_sha256': '4cbdadaedc2836210f68be079999a51e8bc02e2bdb2b9d89983f7c326ab7c4cf', 'actual_ref_readback_sha256': '0084b5f5bdfc070ea96dccae95b125fbfca722e74d06d7b8fbbe7a2c454c61fe'}}
assert q==expected_local_browser and q['raw_pck_sha256']==pin['pack']['sha256'] and q['artifact_id']==pin['attestation']['artifact_id']
assert hashlib.sha256((json.dumps(q,sort_keys=True,indent=2)+'\n').encode()).hexdigest()=='a407e77f9914620da5159c2548411312368ae69e669684a08bdc0d39dc18bed3'
assert os.environ['GITHUB_REPOSITORY']=='penny323mo/valley-crown' and os.environ['GITHUB_REF']=='refs/heads/main' and os.environ['GITHUB_EVENT_NAME']=='push'
sha=os.environ['GITHUB_SHA'];assert re.fullmatch('[0-9a-f]{40}',sha)
def api(path):
 return json.loads(subprocess.check_output(['gh','api','repos/penny323mo/valley-crown/'+path],text=True))
act=api('commits/'+sha);assert act['sha']==sha and len(act['parents'])==1
files=act['files'];path='.github/vc-artifact/royal-adaptive-1cba01359-raw-asset/approved.json'
assert len(files)==1 and files[0]['filename']==path and files[0]['status']=='added'
assert files[0]['sha']==hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
parent=api('commits/'+act['parents'][0]['sha']);assert parent['commit']['tree']['sha']==a['install_tree'] and len(parent['parents'])==1 and parent['parents'][0]['sha']==a['base_commit']
# Exact additive install lease: parent changed ONLY the installed packet
# and workflow, never old runtime or any other branch/path.
install_files={'.github/vc-artifact/royal-adaptive-1cba01359-raw-asset/'+k for k in ['asset-pins.json','orphan-blob-rows.json','prepare_asset.py','make_orphan.sh','verify_ci_artifact.py','readback_raw.py','publish_once.sh','verify_activation.py','SHA256SUMS']}|{'.github/workflows/reviewed-royal-adaptive-1cba01359-public-raw-asset.yml'}
assert {r['filename'] for r in parent['files']}==install_files and all(r['status']=='added' for r in parent['files'])
# Ref must still point at this exact approved activation, not a newer
# runtime source commit. Never execute from another branch or amended lease.
ref=api('git/ref/heads/main');assert ref['object']['sha']==sha
assert not out.exists();out.write_text(json.dumps({'activation':sha,'activation_tree':act['commit']['tree']['sha'],'install':parent['sha'],'install_tree':a['install_tree'],'sole_path':path,'approved_sha256':hashlib.sha256(raw).hexdigest(),'no_pages':True},indent=2)+'\n')
