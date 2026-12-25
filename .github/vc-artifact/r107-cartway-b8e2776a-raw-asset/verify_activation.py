#!/usr/bin/env python3
"""Fail closed unless the exact separately approved file is the sole push."""
import hashlib,json,os,re,subprocess,sys
from pathlib import Path
D=Path(__file__).resolve().parent
pin=json.loads((D/'asset-pins.json').read_text())
approved_path,out=map(Path,sys.argv[1:3])
raw=approved_path.read_bytes();a=json.loads(raw)
assert raw==(json.dumps(a,sort_keys=True,indent=2)+'\n').encode()
expect={'schema':'vc-r107-cartway-b8e2776a-public-raw-asset-approval-v1','publish_pages':False,'artifact_only':True,'source_commit':pin['source_commit'],'source_tree':pin['source_tree'],'artifact':pin['attestation'],'pack':pin['pack'],'archive':pin['archive'],'orphan':pin['expected_orphan'],'tag':pin['tag'],'base_commit':'ebb8fbf4a742081aaa31be4258241e4fda19315c','base_tree':'be75a98b47b50df7f8bee1f238dc64fb0bfd2dd0'}
assert set(a)==set(expect)|{'install_tree','actual_raw_browser_qualification'} and all(a[k]==v for k,v in expect.items()) and re.fullmatch('[0-9a-f]{40}',a['install_tree'])
# The sole explicit activation binds the actual browser receipt from
# the exact *raw CI pack*, not the distinct local PCK or prior
# R047 build. The owner-reviewed receipt is held privately; the public
# pin stores only its SHA and minimal non-sensitive qualification facts.
q=a['actual_raw_browser_qualification']
# No fallback or broad qualification. This placeholder is replaced by exact
# terminal real browser proof and its SHA only after independent review.
# Until that evidence exists this template cannot approve anything.
expected_local_browser = {'actual_r107_core': {'actual_all_selected_moved_claim': False, 'actual_cancel_preserved': True, 'actual_cold_loaded_exact': True, 'actual_direct_partial': True, 'actual_direct_world_order': True, 'actual_first_save_sha256': '14aa03f9cf151e07e0036bd1e2935e9760d74056272dcf2009cb17df9d68ff13', 'actual_group_box': [180, 70, 500, 222], 'actual_group_literal': '已選 村7 槍1 弓1', 'actual_natural_resume': True, 'actual_natural_tick_progress': {'from': 208, 'to': 247}, 'actual_pause_css': [44, 50], 'actual_raw_visible_order_literal': '部分已下令 戰員1未移', 'actual_receipt_sha256': '0a6bcbabd9ac4c6412b906c3de95898780a6fdba6fe6709f527eafcadff52b7c', 'actual_screenshot_sha256': {'001-actual-fresh-title.png': '0276fc62ba5017244691b142b9b50c444698ffc8b169d7df052d123b6d8bb253', '002-actual-fresh-ordinary-primary.png': 'f80efdfdfd77cf14cc997e9db59e13071daf71d613b29e91ebe9f11d76f1add2', '003-actual-fresh-regional-title.png': '32dbda608bec003ae6a98faa2ab3cf91af1bba738b567b326b4e40303cd3169a', '004-actual-fresh-actual-field.png': '26f8591476b15de4fbcc6f01c5802ccc94a382d2fc49f52a3ed0508cb3e58d2a', '005-actual-opening-pause.png': '3c6f222636d2526bcce959d9bbdcdb40cd7d16b2ba3d8ec98d0d44844bd33ec8', '006-actual-opening-resume.png': '4655d702dd9d363ec8bbdc2c785d2d4cc86c854bbf2888902eead8f25d4a66f0', '007-actual-raw-box.png': '5ef92ee678d6429f63d30b5c7425819be7984ee275fe1c4960a6a8c0d959c21b', '008-actual-ground-direct.png': '127be2734fe2dc7545a45a29e8aed8bfbb1b836da571c31503af441d1a3291df', '009-actual-first-pause.png': '40df454b99354b356a3516c3abcfb4d01cf4553c9395c99570dc4fa26a2e6398', '010-actual-first-save-confirmation.png': '8f3f541499623e08b11255b977a3a6222ca2dc618c4122d1e8c5889a6aec57bf', '011-actual-first-save-cancel.png': '40df454b99354b356a3516c3abcfb4d01cf4553c9395c99570dc4fa26a2e6398', '012-actual-first-save-confirmation-again.png': '8f3f541499623e08b11255b977a3a6222ca2dc618c4122d1e8c5889a6aec57bf', '013-firstSave-actual-written-paused.png': 'dd3d2cf0722875cb5fe01800f20b523b2383979a8c31749e52d87903d522c8e9', '014-actual-cold-title.png': '7ea6b0d1dc3f5f992f9200e9d42060d3b91b4fa6c54570e61cf9e105fafc6aef', '015-actual-cold-ordinary-primary.png': 'f80efdfdfd77cf14cc997e9db59e13071daf71d613b29e91ebe9f11d76f1add2', '016-actual-cold-regional-title.png': 'f6957a5b6ab3e0480d594d69c60456c0e60736d124a02d3d147d4f9998c24207', '017-actual-cold-actual-field.png': 'a2c15ba390787984383fc020ba01d7a09e740c1fc4bfe4625e1c171014340b4c', '018-actual-cold-frozen-pause-sampling.png': 'a2c15ba390787984383fc020ba01d7a09e740c1fc4bfe4625e1c171014340b4c', '019-actual-cold-resumed.png': '7ff8b4867be1db0283e1a17766fa5d4e872b759b62ef2e23b8082f4c026be349', '020-actual-second-pause-after-natural-resume.png': '29e3dee4678f30e905a07949f7100f2d1254aa50370e6d8c05f2ada5f339eaa0', '021-actual-overwrite-confirmation.png': '5d958eee1c1cf5c8c82d80e719ab8473ab9a5403a88af24c372be07749e77bb9', '022-secondSave-actual-written-paused.png': 'bede42e56d2ce34544c321c2e50ae4fd667ec023d0aa4e7a854043a199d32385'}, 'actual_second_save_sha256': '2ea2b9b07370f5b836b7ff175ad91b2a7fbc931921f7f5718f94ccf751383d86', 'actual_standard_new4': True, 'dpr': 3, 'fresh_storage_only_actual_royal4': True, 'network_exact': True, 'paid_road_web_claim': False, 'retained_duplicate_aborts': 2, 'screenshot_count': 22, 'terminal_scope_complete': True, 'viewport': [568, 320]}, 'artifact_id': 17850278805, 'full_natural_match_claim': False, 'native_paid_scope_distinct_sha256': 'd79f492d9bfc2268bc6537009c388ef5340a9c6e3e074027596343cd338f7843', 'ordinary_primary_user_args': [], 'physical_iphone_claim': False, 'public_network_claim': False, 'raw_pck_sha256': 'b8e2776a3a7160656c4e717443b00140c1c3d5d6f38937caa5ae45d4d812775d'}
assert q==expected_local_browser and q['raw_pck_sha256']==pin['pack']['sha256'] and q['artifact_id']==pin['attestation']['artifact_id']
assert hashlib.sha256((json.dumps(q,sort_keys=True,indent=2)+'\n').encode()).hexdigest()=='056319f4730c7d8c9023b477018225d8e1ed5606bfa9164f8157fbbff3a74435'
assert os.environ['GITHUB_REPOSITORY']=='penny323mo/valley-crown' and os.environ['GITHUB_REF']=='refs/heads/main' and os.environ['GITHUB_EVENT_NAME']=='push'
sha=os.environ['GITHUB_SHA'];assert re.fullmatch('[0-9a-f]{40}',sha)
def api(path):
 return json.loads(subprocess.check_output(['gh','api','repos/penny323mo/valley-crown/'+path],text=True))
act=api('commits/'+sha);assert act['sha']==sha and len(act['parents'])==1
files=act['files'];path='.github/vc-artifact/r107-cartway-b8e2776a-raw-asset/approved.json'
assert len(files)==1 and files[0]['filename']==path and files[0]['status']=='added'
assert files[0]['sha']==hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
parent=api('commits/'+act['parents'][0]['sha']);assert parent['commit']['tree']['sha']==a['install_tree'] and len(parent['parents'])==1 and parent['parents'][0]['sha']==a['base_commit']
# Exact additive install lease: parent changed ONLY the installed packet
# and workflow, never old runtime or any other branch/path.
install_files={'.github/vc-artifact/r107-cartway-b8e2776a-raw-asset/'+k for k in ['asset-pins.json','orphan-blob-rows.json','prepare_asset.py','make_orphan.sh','verify_ci_artifact.py','readback_raw.py','publish_once.sh','verify_activation.py','SHA256SUMS']}|{'.github/workflows/reviewed-r107-cartway-b8e2776a-public-raw-asset.yml'}
assert {r['filename'] for r in parent['files']}==install_files and all(r['status']=='added' for r in parent['files'])
# Ref must still point at this exact approved activation, not a newer
# runtime source commit. Never execute from another branch or amended lease.
ref=api('git/ref/heads/main');assert ref['object']['sha']==sha
assert not out.exists();out.write_text(json.dumps({'activation':sha,'activation_tree':act['commit']['tree']['sha'],'install':parent['sha'],'install_tree':a['install_tree'],'sole_path':path,'approved_sha256':hashlib.sha256(raw).hexdigest(),'no_pages':True},indent=2)+'\n')
