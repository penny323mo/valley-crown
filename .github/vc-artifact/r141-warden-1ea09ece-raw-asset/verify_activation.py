#!/usr/bin/env python3
"""Fail closed unless the exact separately approved file is the sole push."""
import hashlib,json,os,re,subprocess,sys
from pathlib import Path
D=Path(__file__).resolve().parent
pin=json.loads((D/'asset-pins.json').read_text())
approved_path,out=map(Path,sys.argv[1:3])
raw=approved_path.read_bytes();a=json.loads(raw)
assert raw==(json.dumps(a,sort_keys=True,indent=2)+'\n').encode()
expect={'schema':'vc-r141-warden-1ea09ece-public-raw-asset-approval-v1','publish_pages':False,'artifact_only':True,'source_commit':pin['source_commit'],'source_tree':pin['source_tree'],'artifact':pin['attestation'],'pack':pin['pack'],'archive':pin['archive'],'orphan':pin['expected_orphan'],'tag':pin['tag'],'base_commit':'50ac3de6cc1485c355633e787e4d1943082251fa','base_tree':'090764ff6eaf672d1fe42145887e2b05776671cc'}
assert set(a)==set(expect)|{'install_tree','actual_raw_browser_qualification'} and all(a[k]==v for k,v in expect.items()) and re.fullmatch('[0-9a-f]{40}',a['install_tree'])
# The sole explicit activation binds the actual browser receipt from
# the exact *raw CI pack*, not the distinct local PCK or prior
# R047 build. The owner-reviewed receipt is held privately; the public
# pin stores only its SHA and minimal non-sensitive qualification facts.
q=a['actual_raw_browser_qualification']
# No fallback or broad qualification. This placeholder is replaced by exact
# terminal real browser proof and its SHA only after independent review.
# Until that evidence exists this template cannot approve anything.
expected_local_browser = {'actual_official_pin_sha256': 'e7dfaa95a71dd106948c6fc79ee45c5dc5c0882203dd3146a0070ec61c1274d2', 'actual_private_stage_a_2_4_6_pass': True, 'actual_private_stage_b_same_v2_2p_pass': True, 'actual_stage_ab_sha256': '6c807eae504c2c34db0a12e59d1472373620f35fb195d83514586e33cb9d0477', 'artifact_id': 17873843198, 'full_natural_match_claim': False, 'official_actual_log_exit0_count': 254, 'ordinary_primary_user_args': [], 'paid_ui_claim': False, 'physical_iphone_claim': False, 'private_stage_a_counts': [2, 4, 6], 'private_stage_b_same_v2_counts': [2], 'public_claim': False, 'r139_strict_actual_artifact': 17881596492, 'r139_strict_actual_job': 160345328308, 'r139_strict_actual_run': 51864010319, 'r139_strict_independent_scope_sha256': '741abeb0bb6f62e168ea54d017bfdc0de6439e1d704b65ac34ad34eb5ff796d3', 'r139_strict_old_new_compatibility_actual_pass': True, 'r139_strict_root_gate_sha256': 'c05517ef5cb1d7a22cc240e1a513de95459fb122cc35e910fd605a1cbb68ee23', 'r139_strict_root_visual_review_pass': True, 'r139_to_r141_actual_compatibility_chain_scope': 'Actual R137→R139 strict old V1/new V2 picker 2P; separate exact R139→R141 same V2 2P acceptance. No direct R137 V1→R141 picker claim.', 'raw_pck_sha256': '1ea09ecef0fbd397298a4b0e0ed08d7b6d86567c0bf24cb64d576555014377af', 'root_actual_visual_all_pass': True, 'schema': 'vc-r141-reviewed-direct-release-proof-v1', 'source_commit': '0726033238ef70154e9f68d140899e781f719eba', 'source_tree': '409f8101a595249993c86535ecbb126102bfd9f5'}
assert q==expected_local_browser and q['raw_pck_sha256']==pin['pack']['sha256'] and q['artifact_id']==pin['attestation']['artifact_id']
assert hashlib.sha256((json.dumps(q,sort_keys=True,indent=2)+'\n').encode()).hexdigest()=='64d350029f00330d2bac97618f341da15a41af0c931bb425e25fc2e506e8c279'
assert os.environ['GITHUB_REPOSITORY']=='penny323mo/valley-crown' and os.environ['GITHUB_REF']=='refs/heads/main' and os.environ['GITHUB_EVENT_NAME']=='push'
sha=os.environ['GITHUB_SHA'];assert re.fullmatch('[0-9a-f]{40}',sha)
def api(path):
 return json.loads(subprocess.check_output(['gh','api','repos/penny323mo/valley-crown/'+path],text=True))
act=api('commits/'+sha);assert act['sha']==sha and len(act['parents'])==1
files=act['files'];path='.github/vc-artifact/r141-warden-1ea09ece-raw-asset/approved.json'
assert len(files)==1 and files[0]['filename']==path and files[0]['status']=='added'
assert files[0]['sha']==hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
parent=api('commits/'+act['parents'][0]['sha']);assert parent['commit']['tree']['sha']==a['install_tree'] and len(parent['parents'])==1 and parent['parents'][0]['sha']==a['base_commit']
# Exact additive install lease: parent changed ONLY the installed packet
# and workflow, never old runtime or any other branch/path.
install_files={'.github/vc-artifact/r141-warden-1ea09ece-raw-asset/'+k for k in ['asset-pins.json','orphan-blob-rows.json','prepare_asset.py','make_orphan.sh','verify_ci_artifact.py','readback_raw.py','publish_once.sh','verify_activation.py','SHA256SUMS']}|{'.github/workflows/reviewed-r141-warden-1ea09ece-public-raw-asset.yml'}
assert {r['filename'] for r in parent['files']}==install_files and all(r['status']=='added' for r in parent['files'])
# Ref must still point at this exact approved activation, not a newer
# runtime source commit. Never execute from another branch or amended lease.
ref=api('git/ref/heads/main');assert ref['object']['sha']==sha
assert not out.exists();out.write_text(json.dumps({'activation':sha,'activation_tree':act['commit']['tree']['sha'],'install':parent['sha'],'install_tree':a['install_tree'],'sole_path':path,'approved_sha256':hashlib.sha256(raw).hexdigest(),'no_pages':True},indent=2)+'\n')
