#!/usr/bin/env python3
"""Fail closed unless the exact separately approved file is the sole push."""
import hashlib,json,os,re,subprocess,sys
from pathlib import Path
D=Path(__file__).resolve().parent
pin=json.loads((D/'asset-pins.json').read_text())
approved_path,out=map(Path,sys.argv[1:3])
raw=approved_path.read_bytes();a=json.loads(raw)
assert raw==(json.dumps(a,sort_keys=True,indent=2)+'\n').encode()
expect={'schema':'vc-r080-unified-2e70d3cd-public-raw-asset-approval-v1','publish_pages':False,'artifact_only':True,'source_commit':pin['source_commit'],'source_tree':pin['source_tree'],'artifact':pin['attestation'],'pack':pin['pack'],'archive':pin['archive'],'orphan':pin['expected_orphan'],'tag':pin['tag'],'base_commit':'7e59f5e4c81159238cef12f335dc4cf36aed1ec2','base_tree':'129430258cc1dd7dae8147020084a963d166f19b'}
assert set(a)==set(expect)|{'install_tree','actual_raw_browser_qualification'} and all(a[k]==v for k,v in expect.items()) and re.fullmatch('[0-9a-f]{40}',a['install_tree'])
# The sole explicit activation binds the actual browser receipt from
# the exact *raw CI pack*, not the distinct local PCK or prior
# R047 build. The owner-reviewed receipt is held privately; the public
# pin stores only its SHA and minimal non-sensitive qualification facts.
q=a['actual_raw_browser_qualification']
# No fallback or broad qualification. This placeholder is replaced by exact
# terminal real browser proof and its SHA only after independent review.
# Until that evidence exists this template cannot approve anything.
expected_local_browser = {'actual_r080_narrow_ui': None, 'actual_r080_ui': {'actual_adaptive_selected': True, 'actual_group_context': 'group 已選 村3 槍1 弓1', 'actual_receipt_sha256': '3cc77a94b17679c1c13c605fc67d1b56a055db2a98836c99245a9a764a93f2cd', 'dpr': 1, 'fresh_actual_royal4': True, 'fresh_storage_empty': True, 'network_exact': True, 'pager_location': 'right wide', 'raw_pages': [1, 2], 'raw_previous': True, 'retained_duplicate_aborts': 1, 'screenshot_count': 10, 'terminal_scope_complete': True, 'viewport': [844, 390]}, 'artifact_id': 17843422724, 'full_natural_match_claim': False, 'ordinary_primary_user_args': [], 'physical_iphone_claim': False, 'prior_adaptive_actual_core_distinct': True, 'prior_adaptive_actual_receipt_sha256': '562875b5e03aa8fa6dfbc23c905dd8f1fe6856244a3d8ca714b1d44088846df7', 'prior_adaptive_actual_tick_progress': {'from': 43, 'to': 121}, 'prior_river_actual_core_distinct': True, 'prior_river_actual_receipt_sha256': 'b2af09b12f4947d229470c6ea3b7738ae3dbcb2cee40bf1bfb41f6f03cc0a74e', 'prior_river_actual_tick_progress': {'from': 245, 'to': 316}, 'public_network_claim': False, 'r080_native_scope_prior_route_only': True, 'r080_native_scope_sha256': 'f2364759db74e10458e17b55c077f88ebb626cc13279d5048f8bad034207ed84', 'r080_new_save_cold_claim': False, 'r080_paid_web_claim': False, 'raw_pck_sha256': '2e70d3cd98c16fd6bf99b676a465d3cd844b87a94c8cf150234bdc679c75c25d', 'whole_game_art_maturity_claim': False}
assert q==expected_local_browser and q['raw_pck_sha256']==pin['pack']['sha256'] and q['artifact_id']==pin['attestation']['artifact_id']
assert hashlib.sha256((json.dumps(q,sort_keys=True,indent=2)+'\n').encode()).hexdigest()=='e8baea718a8736eff9cf4457b2367186e87c13523a29bbc63eeb30e354c6438f'
assert os.environ['GITHUB_REPOSITORY']=='penny323mo/valley-crown' and os.environ['GITHUB_REF']=='refs/heads/main' and os.environ['GITHUB_EVENT_NAME']=='push'
sha=os.environ['GITHUB_SHA'];assert re.fullmatch('[0-9a-f]{40}',sha)
def api(path):
 return json.loads(subprocess.check_output(['gh','api','repos/penny323mo/valley-crown/'+path],text=True))
act=api('commits/'+sha);assert act['sha']==sha and len(act['parents'])==1
files=act['files'];path='.github/vc-artifact/r080-unified-2e70d3cd-raw-asset/approved.json'
assert len(files)==1 and files[0]['filename']==path and files[0]['status']=='added'
assert files[0]['sha']==hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
parent=api('commits/'+act['parents'][0]['sha']);assert parent['commit']['tree']['sha']==a['install_tree'] and len(parent['parents'])==1 and parent['parents'][0]['sha']==a['base_commit']
# Exact additive install lease: parent changed ONLY the installed packet
# and workflow, never old runtime or any other branch/path.
install_files={'.github/vc-artifact/r080-unified-2e70d3cd-raw-asset/'+k for k in ['asset-pins.json','orphan-blob-rows.json','prepare_asset.py','make_orphan.sh','verify_ci_artifact.py','readback_raw.py','publish_once.sh','verify_activation.py','SHA256SUMS']}|{'.github/workflows/reviewed-r080-unified-2e70d3cd-public-raw-asset.yml'}
assert {r['filename'] for r in parent['files']}==install_files and all(r['status']=='added' for r in parent['files'])
# Ref must still point at this exact approved activation, not a newer
# runtime source commit. Never execute from another branch or amended lease.
ref=api('git/ref/heads/main');assert ref['object']['sha']==sha
assert not out.exists();out.write_text(json.dumps({'activation':sha,'activation_tree':act['commit']['tree']['sha'],'install':parent['sha'],'install_tree':a['install_tree'],'sole_path':path,'approved_sha256':hashlib.sha256(raw).hexdigest(),'no_pages':True},indent=2)+'\n')
