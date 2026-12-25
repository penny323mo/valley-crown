#!/usr/bin/env python3
"""Fail closed unless the exact separately approved file is the sole push."""
import hashlib,json,os,re,subprocess,sys
from pathlib import Path
D=Path(__file__).resolve().parent
pin=json.loads((D/'asset-pins.json').read_text())
approved_path,out=map(Path,sys.argv[1:3])
raw=approved_path.read_bytes();a=json.loads(raw)
assert raw==(json.dumps(a,sort_keys=True,indent=2)+'\n').encode()
expect={'schema':'vc-r137-civic-13fb0bb8-public-raw-asset-approval-v1','publish_pages':False,'artifact_only':True,'source_commit':pin['source_commit'],'source_tree':pin['source_tree'],'artifact':pin['attestation'],'pack':pin['pack'],'archive':pin['archive'],'orphan':pin['expected_orphan'],'tag':pin['tag'],'base_commit':'71abd43db3f42fcf15db618888ed31ba085078f7','base_tree':'894725182f92d7531858c1a21e6226ecc21987c8'}
assert set(a)==set(expect)|{'install_tree','actual_raw_browser_qualification'} and all(a[k]==v for k,v in expect.items()) and re.fullmatch('[0-9a-f]{40}',a['install_tree'])
# The sole explicit activation binds the actual browser receipt from
# the exact *raw CI pack*, not the distinct local PCK or prior
# R047 build. The owner-reviewed receipt is held privately; the public
# pin stores only its SHA and minimal non-sensitive qualification facts.
q=a['actual_raw_browser_qualification']
# No fallback or broad qualification. This placeholder is replaced by exact
# terminal real browser proof and its SHA only after independent review.
# Until that evidence exists this template cannot approve anything.
expected_local_browser = {'actual_r137_target_visual_review_pass': True, 'actual_selected_new_route_cold_pass': True, 'actual_web_activation': '0413bd24205696e8d7d0da6ec3ad469b04e0b957', 'actual_web_independent_core_pass': True, 'actual_web_matrix': {'2': {'activation': '0413bd24205696e8d7d0da6ec3ad469b04e0b957', 'actual_receipt_sha256': 'f4a160da746849f2a8719d516f1768629350ba70c48058b9299b8411bab78407', 'artifact_id': 17872142700, 'artifact_sha256': '6ec38d5e4c3b4427fb5f2bf4ef06597b190d8474af95dabfbb46dc5dee966e18', 'core_pass': True, 'independent_review_sha256': 'fc849cb7a418a1af215092c9259ffb67576e4834ccb80aa5b29374c92edcffa3', 'job_id': 160286191243, 'players': 2, 'root_visual_review_sha256': 'ddd8c09e38bfdea5cbb45a5bbb410e30f4ef0087d605e2dc4982f7acd8393cd0', 'run_id': 51845591917, 'selected_new_route_cold_pass': True}, '4': {'activation': '0413bd24205696e8d7d0da6ec3ad469b04e0b957', 'actual_receipt_sha256': '0a0dc19388cf97ed4dd00a4baa4819f92bda412226eefb29d3f40f74c43ee66a', 'artifact_id': 17872985252, 'artifact_sha256': '49a1ac3adfa9e0c99601500ca089d207d8c82761a600af9bd3239069177bbe68', 'core_pass': True, 'independent_review_sha256': 'c747f841d6c1b3027406590dcb3e7ec73783c25ea62fe5f011e41945e2738445', 'job_id': 160286191218, 'players': 4, 'root_visual_review_sha256': '58b43f35161308ec9dcb5c5596110b6c6383adcd0a03894e3c5f414ace5f3814', 'run_id': 51845591917, 'selected_new_route_cold_pass': True}, '6': {'activation': '0413bd24205696e8d7d0da6ec3ad469b04e0b957', 'actual_receipt_sha256': '7022e2b6f9fbee4fa169acd205c80a019d7e0b34a5d72727bf8f4af8c97c6ae4', 'artifact_id': 17871949532, 'artifact_sha256': 'f171d5feadf59fdc6943d8872d6030f5a7a70785c1a5fcf2452bfa1868032cef', 'core_pass': True, 'independent_review_sha256': '720b59f07542e119e6e8375a314ce218e5f19a34b9e4b98bf2f02c55aa23de47', 'job_id': 160286190853, 'players': 6, 'root_visual_review_sha256': 'dbdfc9e282a769eba78006405e0337e3e8600f4f1da866ab63600217bf3734eb', 'run_id': 51845591917, 'selected_new_route_cold_pass': True}}, 'actual_web_run': 51845591917, 'artifact_id': 17869984708, 'full_natural_match_claim': False, 'independent_auditor_sha256': '83ad5d4365490b6192a571cc1f098d9657157cb3d0b1a42cf6137ba2d96285c2', 'independent_official_artifact_audit_sha256': '82d6f374208c5c60426467604a33885ac5b64793f4b5d075d2533c0129625342', 'official_headless_r137_247_exit0_actual': True, 'ordinary_primary_user_args': [], 'physical_iphone_claim': False, 'public_network_claim': False, 'qualifying_harness_payload_sha256': 'c1bdd344b2fdd4835128481af83f0156a7d2dd16590ce0b9c2c95922cb7b46eb', 'qualifying_harness_pin_sha256': '391709fd2f7f95b0b5839cf8396549b05f630bb218185769e47e5ac12dbd6dc9', 'raw_pck_sha256': '13fb0bb841912b5236c2b1822c690e3de82316e481911ea010ce989487ddfec5', 'reviewer_scope': 'Actual R4b private 2/4/6 844x390 CSS DPR3 browser core, selected new route cold readback, authentic genuine old slot preserved, two genuine field captures separately reviewed by root; no paid/full natural/public/physical iPhone claim.', 'schema': 'vc-r137-crossroads-official-actual-web-r4b-matrix-v1', 'source_commit': '834ada923bdbd09bc9815229183ea73acd051cb2', 'source_tree': '1a4b192b58c22ab3d18f4a20360832b0f40b4a59'}
assert q==expected_local_browser and q['raw_pck_sha256']==pin['pack']['sha256'] and q['artifact_id']==pin['attestation']['artifact_id']
assert hashlib.sha256((json.dumps(q,sort_keys=True,indent=2)+'\n').encode()).hexdigest()=='5cb6a6c010adb88422c712006c45daf5ebbe64de9c2ca28874261b846e1c5e4e'
assert os.environ['GITHUB_REPOSITORY']=='penny323mo/valley-crown' and os.environ['GITHUB_REF']=='refs/heads/main' and os.environ['GITHUB_EVENT_NAME']=='push'
sha=os.environ['GITHUB_SHA'];assert re.fullmatch('[0-9a-f]{40}',sha)
def api(path):
 return json.loads(subprocess.check_output(['gh','api','repos/penny323mo/valley-crown/'+path],text=True))
act=api('commits/'+sha);assert act['sha']==sha and len(act['parents'])==1
files=act['files'];path='.github/vc-artifact/r137-civic-13fb0bb8-raw-asset/approved.json'
assert len(files)==1 and files[0]['filename']==path and files[0]['status']=='added'
assert files[0]['sha']==hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
parent=api('commits/'+act['parents'][0]['sha']);assert parent['commit']['tree']['sha']==a['install_tree'] and len(parent['parents'])==1 and parent['parents'][0]['sha']==a['base_commit']
# Exact additive install lease: parent changed ONLY the installed packet
# and workflow, never old runtime or any other branch/path.
install_files={'.github/vc-artifact/r137-civic-13fb0bb8-raw-asset/'+k for k in ['asset-pins.json','orphan-blob-rows.json','prepare_asset.py','make_orphan.sh','verify_ci_artifact.py','readback_raw.py','publish_once.sh','verify_activation.py','SHA256SUMS']}|{'.github/workflows/reviewed-r137-civic-13fb0bb8-public-raw-asset.yml'}
assert {r['filename'] for r in parent['files']}==install_files and all(r['status']=='added' for r in parent['files'])
# Ref must still point at this exact approved activation, not a newer
# runtime source commit. Never execute from another branch or amended lease.
ref=api('git/ref/heads/main');assert ref['object']['sha']==sha
assert not out.exists();out.write_text(json.dumps({'activation':sha,'activation_tree':act['commit']['tree']['sha'],'install':parent['sha'],'install_tree':a['install_tree'],'sole_path':path,'approved_sha256':hashlib.sha256(raw).hexdigest(),'no_pages':True},indent=2)+'\n')
