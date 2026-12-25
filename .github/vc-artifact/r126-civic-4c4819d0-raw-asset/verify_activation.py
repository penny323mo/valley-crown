#!/usr/bin/env python3
"""Fail closed unless the exact separately approved file is the sole push."""
import hashlib,json,os,re,subprocess,sys
from pathlib import Path
D=Path(__file__).resolve().parent
pin=json.loads((D/'asset-pins.json').read_text())
approved_path,out=map(Path,sys.argv[1:3])
raw=approved_path.read_bytes();a=json.loads(raw)
assert raw==(json.dumps(a,sort_keys=True,indent=2)+'\n').encode()
expect={'schema':'vc-r126-civic-4c4819d0-public-raw-asset-approval-v1','publish_pages':False,'artifact_only':True,'source_commit':pin['source_commit'],'source_tree':pin['source_tree'],'artifact':pin['attestation'],'pack':pin['pack'],'archive':pin['archive'],'orphan':pin['expected_orphan'],'tag':pin['tag'],'base_commit':'319af13cccf0e0138215f69595652deae3115618','base_tree':'160f26d5b215fa261ab89edcce3648aef115a3a6'}
assert set(a)==set(expect)|{'install_tree','actual_raw_browser_qualification'} and all(a[k]==v for k,v in expect.items()) and re.fullmatch('[0-9a-f]{40}',a['install_tree'])
# The sole explicit activation binds the actual browser receipt from
# the exact *raw CI pack*, not the distinct local PCK or prior
# R047 build. The owner-reviewed receipt is held privately; the public
# pin stores only its SHA and minimal non-sensitive qualification facts.
q=a['actual_raw_browser_qualification']
# No fallback or broad qualification. This placeholder is replaced by exact
# terminal real browser proof and its SHA only after independent review.
# Until that evidence exists this template cannot approve anything.
expected_local_browser = {'actual_r126_target_visual_review_pass': True, 'actual_web_arm_r126_receipt_sha256': '7aa73ffa3b2b25e4fe39d92ff332e39752e5ec978e8cb18ba22c758af0cc8088', 'actual_web_artifact_sha256': '201c47b406f3a6eb0f7bb425d4055448666a1b97d6c5f90b1a4caa6fcdb42649', 'actual_web_independent_core_pass': True, 'actual_web_job': 160216094825, 'actual_web_pair_receipt_sha256': '2d60cdaaabbc6c701b0531ed246601d0632854f6ef542dfb42809967a3e603ed', 'actual_web_run': 51823633317, 'artifact_id': 17862827120, 'frozen_png_sha256': {'r116': 'b182f5036ec023d9acbbc7ee00df0c3a63bf68cc5c5f13a6a488bb09f0013806', 'r120': '32efa6505cfa3e7a1ecb68116e7fae69555a852b222d9d43ddb31f6cb948bb76', 'r126': 'ae7a5bd442023a782642b90ecfafccf1e562b5eb4912b490fb7a1eedba8663da'}, 'full_natural_match_claim': False, 'independent_web_audit_sha256': '701936adb40d2dd64359ee873394a6ea7f39d09959aa8d32407748626e9d1026', 'official_headless_cold_259_actual': True, 'ordinary_primary_user_args': [], 'physical_iphone_claim': False, 'public_network_claim': False, 'raw_pck_sha256': '4c4819d0ad3c2d6e158d61b9cea0ad4682d34ecba1f8976aa5874b47a32905eb', 'reviewer_scope': 'Exact official R116/R120/R126 private actual 844x390 DPR3 paused restored 4P tick128, exact frozen save and resave. Inspected all actual same-view full frames and R120/R126 nearest-neighbor identical-size ROI crops: three tree crowns are taller and fuller than prior sparse crop; no claim of ambient or whole-map art increase. Raw actual touchscreen title/Continue/save/confirm, no errors. Scoped target visual pass only.', 'schema': 'vc-r126-civic-frozen-actual-browser-v1', 'source_commit': 'd710830481bd6e2eb8563458edbc4e47b1581920', 'source_tree': '6e6f13f13c015a895fceecc95ab7f826dc74fd56'}
assert q==expected_local_browser and q['raw_pck_sha256']==pin['pack']['sha256'] and q['artifact_id']==pin['attestation']['artifact_id']
assert hashlib.sha256((json.dumps(q,sort_keys=True,indent=2)+'\n').encode()).hexdigest()=='2baa80489aa81be8d5dccf98ef6fa799a7cfd7086f2a791fd246ce74f06da0fa'
assert os.environ['GITHUB_REPOSITORY']=='penny323mo/valley-crown' and os.environ['GITHUB_REF']=='refs/heads/main' and os.environ['GITHUB_EVENT_NAME']=='push'
sha=os.environ['GITHUB_SHA'];assert re.fullmatch('[0-9a-f]{40}',sha)
def api(path):
 return json.loads(subprocess.check_output(['gh','api','repos/penny323mo/valley-crown/'+path],text=True))
act=api('commits/'+sha);assert act['sha']==sha and len(act['parents'])==1
files=act['files'];path='.github/vc-artifact/r126-civic-4c4819d0-raw-asset/approved.json'
assert len(files)==1 and files[0]['filename']==path and files[0]['status']=='added'
assert files[0]['sha']==hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
parent=api('commits/'+act['parents'][0]['sha']);assert parent['commit']['tree']['sha']==a['install_tree'] and len(parent['parents'])==1 and parent['parents'][0]['sha']==a['base_commit']
# Exact additive install lease: parent changed ONLY the installed packet
# and workflow, never old runtime or any other branch/path.
install_files={'.github/vc-artifact/r126-civic-4c4819d0-raw-asset/'+k for k in ['asset-pins.json','orphan-blob-rows.json','prepare_asset.py','make_orphan.sh','verify_ci_artifact.py','readback_raw.py','publish_once.sh','verify_activation.py','SHA256SUMS']}|{'.github/workflows/reviewed-r126-civic-4c4819d0-public-raw-asset.yml'}
assert {r['filename'] for r in parent['files']}==install_files and all(r['status']=='added' for r in parent['files'])
# Ref must still point at this exact approved activation, not a newer
# runtime source commit. Never execute from another branch or amended lease.
ref=api('git/ref/heads/main');assert ref['object']['sha']==sha
assert not out.exists();out.write_text(json.dumps({'activation':sha,'activation_tree':act['commit']['tree']['sha'],'install':parent['sha'],'install_tree':a['install_tree'],'sole_path':path,'approved_sha256':hashlib.sha256(raw).hexdigest(),'no_pages':True},indent=2)+'\n')
