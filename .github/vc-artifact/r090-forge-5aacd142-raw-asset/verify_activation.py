#!/usr/bin/env python3
"""Fail closed unless the exact separately approved file is the sole push."""
import hashlib,json,os,re,subprocess,sys
from pathlib import Path
D=Path(__file__).resolve().parent
pin=json.loads((D/'asset-pins.json').read_text())
approved_path,out=map(Path,sys.argv[1:3])
raw=approved_path.read_bytes();a=json.loads(raw)
assert raw==(json.dumps(a,sort_keys=True,indent=2)+'\n').encode()
expect={'schema':'vc-r090-forge-5aacd142-public-raw-asset-approval-v1','publish_pages':False,'artifact_only':True,'source_commit':pin['source_commit'],'source_tree':pin['source_tree'],'artifact':pin['attestation'],'pack':pin['pack'],'archive':pin['archive'],'orphan':pin['expected_orphan'],'tag':pin['tag'],'base_commit':'6c264aa1cb2da6197aa73102d02690d4a80abf91','base_tree':'a3b7f320d957ec49e2a55b372841593ae979d6e3'}
assert set(a)==set(expect)|{'install_tree','actual_raw_browser_qualification'} and all(a[k]==v for k,v in expect.items()) and re.fullmatch('[0-9a-f]{40}',a['install_tree'])
# The sole explicit activation binds the actual browser receipt from
# the exact *raw CI pack*, not the distinct local PCK or prior
# R047 build. The owner-reviewed receipt is held privately; the public
# pin stores only its SHA and minimal non-sensitive qualification facts.
q=a['actual_raw_browser_qualification']
# No fallback or broad qualification. This placeholder is replaced by exact
# terminal real browser proof and its SHA only after independent review.
# Until that evidence exists this template cannot approve anything.
expected_local_browser = {'actual_r090_core': {'actual_age_ii_research_started': True, 'actual_completed_barracks': True, 'actual_group5': True, 'actual_pause_resume': True, 'actual_receipt_sha256': 'b646d0e2297ab4aa9d4de05b2d9410b71a4142cee2393033e88397c7636aef10', 'actual_screenshot_sha256': {'001-actual-fresh-title.png': '58066bdf7912f8a14cd360de24371895a8a10cb7ec7ac14ba43304709777a024', '002-actual-fresh-ordinary-primary.png': '99eee78b9f42d439374bf8488388066dc4a4a3e6e1e026d23c5828c1c38db610', '003-actual-fresh-regional-title.png': '1f070ca40f210f40df6a8d7739e12910e55f26eb0801432c3bda8715d9bf0ccb', '004-actual-fresh-actual-field.png': 'dd78e77d6b4879f8c5ecc74d4f960030b20b056930deb201c8051a44ac3bc2ee', '005-actual-raw-box.png': '0082d353e2843c52c3f0f3c2cfa358ed7270d5aaf08c9c30b4632272c2b8f29a', '006-actual-world-or-ui-tap-2.png': '26fc99531256c02dc927f7326812972ebbc078e2f57fdc93619a9795ca273cd0', '007-actual-visible-button-4.png': '02441b1b8a87cb44e1b0467169044940b83b3e54becee62e90557933bc847dd4', '008-actual-visible-button-5.png': 'dbb2845c657ca8520f0d7d914ea0bf927f03de56c677b2fe2b721c7eed2182a4', '009-actual-world-or-ui-tap-6.png': '04fe3ae25a2c923f0b2d24b83158ddb1041beb1433d9696c1f7809403da24df1', '010-actual-world-or-ui-tap-7.png': '502dd73894ff5aa56aef5e4c98437ab980fdfedb3d870e9ea7521f3ebc36cdde', '011-actual-world-or-ui-tap-9.png': '9473d42fe3c5a2d412c11554b7937c91b5803240b1efc58ab5e3a8f4ecc562f0', '012-actual-visible-button-10.png': '202797098f75455ba50019c24ef94756a4ab0b4e617cc56eeac4f88d13f35f3b', '013-actual-ordinary-wait-11.png': '6c297fecde3abc51733e237b30ffaeae55fafc65ce8767e7f90d829816313533', '014-actual-visible-button-12.png': 'edecef256cd31ae6936f9cacbfce9c18b899f96f5610647e5e652e225f1e5cbf', '015-actual-visible-button-13.png': 'aa7c0002f7f1fd4cf7a229b65dcc436f0ef7bc71911f628c8c946d68af19374b', '016-actual-visible-button-14.png': 'defa41ca121082148ead6e5a41eea802075fbea783b48b93609aa7ef50e5fe14'}, 'actual_standard_selected': True, 'actual_unpaid_rejected_then_barracks_paid': True, 'actual_wood_order': True, 'dpr': 1, 'fresh_actual_royal4': True, 'fresh_storage_empty': True, 'network_exact': True, 'optional_workshop_web_unobserved_HOLD': True, 'retained_duplicate_aborts': 2, 'screenshot_count': 16, 'terminal_scope_complete': True, 'viewport': [844, 390], 'workshop_web_claim': False}, 'artifact_id': 17845641872, 'full_natural_match_claim': False, 'native_actual_60_receipt_sha256': 'f497ee2e3056a129fa4a5f89b9d72469a17c142f656237f0ce3ef28523d49cf3', 'native_cpu_2131_receipt_sha256': '047a8331983706f4f1b5cfc3b4996c6ff50db93129bd720890d1ba73ae2ac448', 'native_workshop_visual_distinct': True, 'ordinary_primary_user_args': [], 'physical_iphone_claim': False, 'public_network_claim': False, 'r090_new_save_cold_claim': False, 'raw_pck_sha256': '5aacd14205fbd7d9de3052f76049c9ed047c0b0b85ff5fea3c4f59e5e5872172'}
assert q==expected_local_browser and q['raw_pck_sha256']==pin['pack']['sha256'] and q['artifact_id']==pin['attestation']['artifact_id']
assert hashlib.sha256((json.dumps(q,sort_keys=True,indent=2)+'\n').encode()).hexdigest()=='656e11905aa090540f1cf283e9c804a1f77e80f68deaabdcbe4d2f7056669890'
assert os.environ['GITHUB_REPOSITORY']=='penny323mo/valley-crown' and os.environ['GITHUB_REF']=='refs/heads/main' and os.environ['GITHUB_EVENT_NAME']=='push'
sha=os.environ['GITHUB_SHA'];assert re.fullmatch('[0-9a-f]{40}',sha)
def api(path):
 return json.loads(subprocess.check_output(['gh','api','repos/penny323mo/valley-crown/'+path],text=True))
act=api('commits/'+sha);assert act['sha']==sha and len(act['parents'])==1
files=act['files'];path='.github/vc-artifact/r090-forge-5aacd142-raw-asset/approved.json'
assert len(files)==1 and files[0]['filename']==path and files[0]['status']=='added'
assert files[0]['sha']==hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
parent=api('commits/'+act['parents'][0]['sha']);assert parent['commit']['tree']['sha']==a['install_tree'] and len(parent['parents'])==1 and parent['parents'][0]['sha']==a['base_commit']
# Exact additive install lease: parent changed ONLY the installed packet
# and workflow, never old runtime or any other branch/path.
install_files={'.github/vc-artifact/r090-forge-5aacd142-raw-asset/'+k for k in ['asset-pins.json','orphan-blob-rows.json','prepare_asset.py','make_orphan.sh','verify_ci_artifact.py','readback_raw.py','publish_once.sh','verify_activation.py','SHA256SUMS']}|{'.github/workflows/reviewed-r090-forge-5aacd142-public-raw-asset.yml'}
assert {r['filename'] for r in parent['files']}==install_files and all(r['status']=='added' for r in parent['files'])
# Ref must still point at this exact approved activation, not a newer
# runtime source commit. Never execute from another branch or amended lease.
ref=api('git/ref/heads/main');assert ref['object']['sha']==sha
assert not out.exists();out.write_text(json.dumps({'activation':sha,'activation_tree':act['commit']['tree']['sha'],'install':parent['sha'],'install_tree':a['install_tree'],'sole_path':path,'approved_sha256':hashlib.sha256(raw).hexdigest(),'no_pages':True},indent=2)+'\n')
