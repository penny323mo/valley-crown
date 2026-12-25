#!/usr/bin/env python3
"""Fail closed unless the exact separately approved file is the sole push."""
import hashlib,json,os,re,subprocess,sys
from pathlib import Path
D=Path(__file__).resolve().parent
pin=json.loads((D/'asset-pins.json').read_text())
approved_path,out=map(Path,sys.argv[1:3])
raw=approved_path.read_bytes();a=json.loads(raw)
assert raw==(json.dumps(a,sort_keys=True,indent=2)+'\n').encode()
expect={'schema':'vc-r085-crown-03e9928d-retry-public-raw-asset-approval-v1','publish_pages':False,'artifact_only':True,'source_commit':pin['source_commit'],'source_tree':pin['source_tree'],'artifact':pin['attestation'],'pack':pin['pack'],'archive':pin['archive'],'orphan':pin['expected_orphan'],'tag':pin['tag'],'base_commit':'4adabebafdf78ec7829d2ef108b7e6ee151681eb','base_tree':'cb81e5dc1d38a58ae25cb04c511988d8913745e9'}
assert set(a)==set(expect)|{'install_tree','actual_raw_browser_qualification'} and all(a[k]==v for k,v in expect.items()) and re.fullmatch('[0-9a-f]{40}',a['install_tree'])
# The sole explicit activation binds the actual browser receipt from
# the exact *raw CI pack*, not the distinct local PCK or prior
# R047 build. The owner-reviewed receipt is held privately; the public
# pin stores only its SHA and minimal non-sensitive qualification facts.
q=a['actual_raw_browser_qualification']
# No fallback or broad qualification. This placeholder is replaced by exact
# terminal real browser proof and its SHA only after independent review.
# Until that evidence exists this template cannot approve anything.
expected_local_browser = {'actual_r085_core': {'actual_adaptive_selected': True, 'actual_receipt_sha256': '120db492b2527c28b81e1b739b68c435feb9b6cd2f48db41087536ff23893ba9', 'actual_spear_move': True, 'actual_spear_screenshots': {'007-actual-scout-tap-1.png': '0442aa19aa9f9e86915ef70e156b253480b25baceb6db71623829159f865ef5d', '008-actual-scout-tap-2.png': 'bba7a2d100f66620049fc18d9ba0bfa207e9b25c0832d08578a66ce3669e2152', '009-actual-scout-pan-3.png': '79b1bbdc1d9072578f3c9bed8ef889a19a44a35f8843b99e4a5394cac502df1d', '011-actual-scout-tap-5.png': 'bf2d92c36f06841760f4fa1cf7d05bf60fb9abb83f77ff71196255d361f92ea6', '012-actual-natural-scout-wait-6.png': '6d59c25ed6da1fbc46a04c8ae33d2cf4a371802992329f29b7017cfde118d25c'}, 'dpr': 1, 'fresh_actual_royal4': True, 'fresh_storage_empty': True, 'network_exact': True, 'neutral_retreat_web_claim': False, 'neutral_ruin_web_claim': False, 'optional_reveal_retreat_HOLD': True, 'pan_web_claim': False, 'pause_resume_web_claim': False, 'retained_duplicate_aborts': 1, 'screenshot_count': 12, 'terminal_scope_complete': True, 'viewport': [844, 390]}, 'artifact_id': 17843234758, 'full_natural_match_claim': False, 'headless_all_seat_tests': 136, 'native4_tests': 52, 'native_and_headless_proof_sha256': 'fb9f5fa025d884ad118736c5bab44b75eb67edc8b2d204c84d2c84bf51cbec89', 'native_ruin_reveal_retreat_distinct': True, 'ordinary_primary_user_args': [], 'physical_iphone_claim': False, 'prior_high_marches_tag_scope_distinct_sha256': '186103da5f4f4c80a20f3d2d89fcbfb52d4d80efa8903581c7782d8be089e8cf', 'public_network_claim': False, 'r085_new_save_cold_claim': False, 'r085_paid_web_claim': False, 'raw_pck_sha256': '03e9928decb2e0e11fcc70c8fd25d0bd7c4bad95ff4ce60d50d40ad34ecf00b5', 'whole_game_art_maturity_claim': False}
assert q==expected_local_browser and q['raw_pck_sha256']==pin['pack']['sha256'] and q['artifact_id']==pin['attestation']['artifact_id']
assert hashlib.sha256((json.dumps(q,sort_keys=True,indent=2)+'\n').encode()).hexdigest()=='7073d7bf92e851dde5ed9333a816bee720619b30bb04e2363356307e9e073b70'
assert os.environ['GITHUB_REPOSITORY']=='penny323mo/valley-crown' and os.environ['GITHUB_REF']=='refs/heads/main' and os.environ['GITHUB_EVENT_NAME']=='push'
sha=os.environ['GITHUB_SHA'];assert re.fullmatch('[0-9a-f]{40}',sha)
def api(path):
 return json.loads(subprocess.check_output(['gh','api','repos/penny323mo/valley-crown/'+path],text=True))
act=api('commits/'+sha);assert act['sha']==sha and len(act['parents'])==1
files=act['files'];path='.github/vc-artifact/r085-crown-03e9928d-retry-raw-asset/approved.json'
assert len(files)==1 and files[0]['filename']==path and files[0]['status']=='added'
assert files[0]['sha']==hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
parent=api('commits/'+act['parents'][0]['sha']);assert parent['commit']['tree']['sha']==a['install_tree'] and len(parent['parents'])==1 and parent['parents'][0]['sha']==a['base_commit']
# Exact additive install lease: parent changed ONLY the installed packet
# and workflow, never old runtime or any other branch/path.
install_files={'.github/vc-artifact/r085-crown-03e9928d-retry-raw-asset/'+k for k in ['asset-pins.json','orphan-blob-rows.json','prepare_asset.py','make_orphan.sh','verify_ci_artifact.py','readback_raw.py','publish_once.sh','verify_activation.py','SHA256SUMS']}|{'.github/workflows/reviewed-r085-crown-03e9928d-retry-public-raw-asset.yml'}
assert {r['filename'] for r in parent['files']}==install_files and all(r['status']=='added' for r in parent['files'])
# Ref must still point at this exact approved activation, not a newer
# runtime source commit. Never execute from another branch or amended lease.
ref=api('git/ref/heads/main');assert ref['object']['sha']==sha
assert not out.exists();out.write_text(json.dumps({'activation':sha,'activation_tree':act['commit']['tree']['sha'],'install':parent['sha'],'install_tree':a['install_tree'],'sole_path':path,'approved_sha256':hashlib.sha256(raw).hexdigest(),'no_pages':True},indent=2)+'\n')
