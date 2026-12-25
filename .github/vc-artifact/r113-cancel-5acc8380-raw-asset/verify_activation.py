#!/usr/bin/env python3
"""Fail closed unless the exact separately approved file is the sole push."""
import hashlib,json,os,re,subprocess,sys
from pathlib import Path
D=Path(__file__).resolve().parent
pin=json.loads((D/'asset-pins.json').read_text())
approved_path,out=map(Path,sys.argv[1:3])
raw=approved_path.read_bytes();a=json.loads(raw)
assert raw==(json.dumps(a,sort_keys=True,indent=2)+'\n').encode()
expect={'schema':'vc-r113-cancel-5acc8380-public-raw-asset-approval-v1','publish_pages':False,'artifact_only':True,'source_commit':pin['source_commit'],'source_tree':pin['source_tree'],'artifact':pin['attestation'],'pack':pin['pack'],'archive':pin['archive'],'orphan':pin['expected_orphan'],'tag':pin['tag'],'base_commit':'f9894ab9efbbf92155cec21a4a7254e77912c0f3','base_tree':'1d0b8e4b0206abd30c96110403c6f278ed75742c'}
assert set(a)==set(expect)|{'install_tree','actual_raw_browser_qualification'} and all(a[k]==v for k,v in expect.items()) and re.fullmatch('[0-9a-f]{40}',a['install_tree'])
# The sole explicit activation binds the actual browser receipt from
# the exact *raw CI pack*, not the distinct local PCK or prior
# R047 build. The owner-reviewed receipt is held privately; the public
# pin stores only its SHA and minimal non-sensitive qualification facts.
q=a['actual_raw_browser_qualification']
# No fallback or broad qualification. This placeholder is replaced by exact
# terminal real browser proof and its SHA only after independent review.
# Until that evidence exists this template cannot approve anything.
expected_local_browser = {'actual_r113_core': {'actual_banks_before_after': [[115, 110, 24], [179, 190, 80]], 'actual_baseline_save_sha256': 'f75779078ab1ca64fca1e625e6a498dc4054c7605aa597b3f0057f3273a436c5', 'actual_cancel_save_sha256': 'b6d298995922f779e2aee8b0c742ecfaa212a18784286ef760e47286b41aa16e', 'actual_credits': [64, 80, 56], 'actual_header_targets_44plus_before_after': True, 'actual_new6': True, 'actual_own_sites_flags_empty': True, 'actual_portrait_landscape_retained_pending': True, 'actual_raw_cancel_qualified': True, 'actual_receipt_sha256': '6fac805e5ee4990351320edecb91d4ed2b528bc954b4cde648547ec54ff6dda3', 'actual_same_seven_workers': True, 'actual_screenshot_sha256': {'001-actual-fresh-title.png': '88c443f75afaac51ddc96451d7e19a54447c4ef0f7b02c218bff347c81724212', '002-actual-fresh-ordinary-primary.png': '5312b5a8abaf21f3e7360382ba718ae854e4ed872206be83948057b17721ad36', '003-actual-fresh-marches-title.png': '9e3fd3441d23389d5cb21dcab4ac30c8225380688371d991c936f51c7b16418b', '004-actual-fresh-frontier-v3-title.png': 'efc84daba22b554424066bd03c9fd2f80f293734931ae3271317a657415ad257', '005-actual-fresh-actual-field.png': 'ce19f248d0168cd3a35d838ae1e6df69ca7bb3a66ad9d821e4988b98b08181d0', '006-actual-baseline-pause.png': '2e6a3b815542536a7528219b24da49e3de843edbe3e5de64e3e8df7ecaa806c4', '007-baselineSave-save-dialog.png': '35bf8b28ed825cfedbe2e93e75016aba025cfb32c5fcef524bad98dd7973524f', '008-baselineSave-actual-written-paused.png': '8ff5a2d649c9fec03bb4bcb391e668dc8ae310c35bf94bb210484d2bbc2d880b', '009-actual-baseline-resume.png': 'b8e70c320a17d51ac7365e0edb586465fea7169ec3b9187aa04633de2e440935', '010-actual-raw-box.png': '7879f216b87b4971108901190734cb735ebdd24a64590dd132498db7d2a003f3', '011-before-rotation-expand.png': 'a1622a6447455246557e813738251552f5352ce979893738fd2c33e0e0606d9c', '012-before-rotation-arm.png': 'a1fb9eff868e5e8d59143ae4253a0765ee8bb8de2cc28b392ef378e65d0f2fcc', '013-actual-portrait-pending.png': '095c9107416fdbf6d90a4b3d5606d80d6823e7c16b4cf2f44f5b42c83468e598', '014-actual-landscape-return.png': 'a0d469aff45eab05047a78739db3a61e86a502816030c2f3bbd88cdbac496507', '015-actual-landscape-explicit-resume.png': 'a667705a8f900cc26fe7c1d7bb74515eb4e6d1f9f0e35d06df99d9d075481440', '016-actual-pending-cancel.png': 'e0f8cd235e99f4f54c53254de270b13c57484f933d0fb994436b424dcface9f1', '017-actual-after-cancel-pause.png': '328fd7c1101db545b1029ec7d22fc926f7ce2c99710274e84c84ba477b0954ba', '018-cancelSave-save-dialog.png': 'ca454af96fe832464856addeb97350368d4933cf813aff9906cc26762244d463', '019-cancelSave-actual-written-paused.png': 'f0db493d98041d1633698b0685396bbb2a83fa40d0a4b0b4fe2666a2f5b4007f'}, 'actual_ticks': [33, 303], 'actual_zero_debit': [0, 0, 0], 'dpr': 3, 'network_exact': True, 'old_nine_keys_exact': True, 'paid_web_claim': False, 'retained_duplicate_aborts': 1, 'screenshot_count': 19, 'terminal_scope_complete': True, 'viewport': [844, 390], 'web_cold_claim': False}, 'artifact_id': 17854385972, 'full_natural_match_claim': False, 'native_and_headless_scope_distinct_sha256': '0160530c6016216d0bc2c049a1fa0cb3ff59f8bc308ff7c3fe6baabb2677b2e9', 'ordinary_primary_user_args': [], 'physical_iphone_claim': False, 'public_network_claim': False, 'raw_pck_sha256': '5acc8380cfc9afc11115ff91a631ce19483a364ebe500c6816de765040674c77'}
assert q==expected_local_browser and q['raw_pck_sha256']==pin['pack']['sha256'] and q['artifact_id']==pin['attestation']['artifact_id']
assert hashlib.sha256((json.dumps(q,sort_keys=True,indent=2)+'\n').encode()).hexdigest()=='6b36edc9e054aed82b61c65abf6613d1ae7d63c5bf95ab3c9fb482a70dd9dd5f'
assert os.environ['GITHUB_REPOSITORY']=='penny323mo/valley-crown' and os.environ['GITHUB_REF']=='refs/heads/main' and os.environ['GITHUB_EVENT_NAME']=='push'
sha=os.environ['GITHUB_SHA'];assert re.fullmatch('[0-9a-f]{40}',sha)
def api(path):
 return json.loads(subprocess.check_output(['gh','api','repos/penny323mo/valley-crown/'+path],text=True))
act=api('commits/'+sha);assert act['sha']==sha and len(act['parents'])==1
files=act['files'];path='.github/vc-artifact/r113-cancel-5acc8380-raw-asset/approved.json'
assert len(files)==1 and files[0]['filename']==path and files[0]['status']=='added'
assert files[0]['sha']==hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
parent=api('commits/'+act['parents'][0]['sha']);assert parent['commit']['tree']['sha']==a['install_tree'] and len(parent['parents'])==1 and parent['parents'][0]['sha']==a['base_commit']
# Exact additive install lease: parent changed ONLY the installed packet
# and workflow, never old runtime or any other branch/path.
install_files={'.github/vc-artifact/r113-cancel-5acc8380-raw-asset/'+k for k in ['asset-pins.json','orphan-blob-rows.json','prepare_asset.py','make_orphan.sh','verify_ci_artifact.py','readback_raw.py','publish_once.sh','verify_activation.py','SHA256SUMS']}|{'.github/workflows/reviewed-r113-cancel-5acc8380-public-raw-asset.yml'}
assert {r['filename'] for r in parent['files']}==install_files and all(r['status']=='added' for r in parent['files'])
# Ref must still point at this exact approved activation, not a newer
# runtime source commit. Never execute from another branch or amended lease.
ref=api('git/ref/heads/main');assert ref['object']['sha']==sha
assert not out.exists();out.write_text(json.dumps({'activation':sha,'activation_tree':act['commit']['tree']['sha'],'install':parent['sha'],'install_tree':a['install_tree'],'sole_path':path,'approved_sha256':hashlib.sha256(raw).hexdigest(),'no_pages':True},indent=2)+'\n')
