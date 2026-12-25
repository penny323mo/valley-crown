#!/usr/bin/env python3
"""Fail closed unless the exact separately approved file is the sole push."""
import hashlib,json,os,re,subprocess,sys
from pathlib import Path
D=Path(__file__).resolve().parent
pin=json.loads((D/'asset-pins.json').read_text())
approved_path,out=map(Path,sys.argv[1:3])
raw=approved_path.read_bytes();a=json.loads(raw)
assert raw==(json.dumps(a,sort_keys=True,indent=2)+'\n').encode()
expect={'schema':'vc-r057-22ea9467-public-raw-asset-approval-v1','publish_pages':False,'artifact_only':True,'source_commit':pin['source_commit'],'source_tree':pin['source_tree'],'artifact':pin['attestation'],'pack':pin['pack'],'archive':pin['archive'],'orphan':pin['expected_orphan'],'tag':pin['tag'],'base_commit':'76e52a6c3bfd41ccdb4dc1cb0711b350f047d7c9','base_tree':'d3590131bb174708598eb8f44d3a2a0ff5ec52c0'}
assert set(a)==set(expect)|{'install_tree','actual_raw_browser_qualification'} and all(a[k]==v for k,v in expect.items()) and re.fullmatch('[0-9a-f]{40}',a['install_tree'])
# The sole explicit activation binds the actual browser receipt from
# the exact *raw CI pack*, not the distinct local PCK or prior
# R047 build. The owner-reviewed receipt is held privately; the public
# pin stores only its SHA and minimal non-sensitive qualification facts.
q=a['actual_raw_browser_qualification']
# No fallback or broad qualification. This placeholder is replaced by exact
# terminal real browser proof and its SHA only after independent review.
# Until that evidence exists this template cannot approve anything.
expected_local_browser = {'actual_baseline_failure_sha256': '83136a26c6f6ce68f2bcf08a7085245af7779c5f8ba8e9d99447151fc953b3f4', 'actual_native_proof_sha256': '4900f3fedb677357eb294002f55b71fea609ad5092757102a443a85a4d17457b', 'actual_retina4': {'actual_field_sha256': 'da98072e79c14a14444d3243b3eeb08763165f8bacff0155c7955a6ff40decca', 'actual_post_resume_sha256': '8307f064a788ced9ad03ef82b2ad4c5f4538d86add4ac1128b51f9f5e6e8f301', 'actual_raw_8css_keep_tap_sha256': '18e71a42e16466f291fa511420be37751054834faf8092075fedfab8af85df4f', 'actual_raw_box_sha256': 'a1df8e5f15d2be28691239e203811ef357db27dd0868d0323353e925b131761d', 'backing': [2532, 1170], 'css44_all_measured': True, 'dimensions_css': [844, 390], 'dpr': 3, 'measurements': [{'label': 'retina-map', 'rect': [8, 270, 152, 382], 'sha256': 'da98072e79c14a14444d3243b3eeb08763165f8bacff0155c7955a6ff40decca', 'sizeCss': [144, 112], 'source': '004-retina-actual-field.png'}, {'label': 'retina-home', 'rect': [608, 8, 662, 69], 'sha256': 'da98072e79c14a14444d3243b3eeb08763165f8bacff0155c7955a6ff40decca', 'sizeCss': [54, 61], 'source': '004-retina-actual-field.png'}, {'label': 'retina-pause', 'rect': [724, 8, 778, 69], 'sha256': 'da98072e79c14a14444d3243b3eeb08763165f8bacff0155c7955a6ff40decca', 'sizeCss': [54, 61], 'source': '004-retina-actual-field.png'}, {'label': 'retina-resume', 'rect': [426, 200, 604, 255], 'sha256': 'ea5e5868fc85b6c346b06af463f459a8ac6e55ebbe80dc9ecbdc816135dee191', 'sizeCss': [178, 55], 'source': '005-retina-pause.png'}, {'label': 'retina-save', 'rect': [240, 200, 418, 255], 'sha256': 'ea5e5868fc85b6c346b06af463f459a8ac6e55ebbe80dc9ecbdc816135dee191', 'sizeCss': [178, 55], 'source': '005-retina-pause.png'}, {'label': 'retina-return', 'rect': [426, 262, 604, 317], 'sha256': 'ea5e5868fc85b6c346b06af463f459a8ac6e55ebbe80dc9ecbdc816135dee191', 'sizeCss': [178, 55], 'source': '005-retina-pause.png'}, {'label': 'retina-return-resume', 'rect': [426, 200, 604, 255], 'sha256': '9a1d2458972785bacdd34b554139d38794ad944c2705c8cf9c5cbfb3e893e46c', 'sizeCss': [178, 55], 'source': '007-retina-landscape-return.png'}, {'label': 'restored-map', 'rect': [8, 270, 152, 382], 'sha256': '8307f064a788ced9ad03ef82b2ad4c5f4538d86add4ac1128b51f9f5e6e8f301', 'sizeCss': [144, 112], 'source': '008-retina-return-resume.png'}, {'label': 'restored-home', 'rect': [608, 8, 662, 69], 'sha256': '8307f064a788ced9ad03ef82b2ad4c5f4538d86add4ac1128b51f9f5e6e8f301', 'sizeCss': [54, 61], 'source': '008-retina-return-resume.png'}, {'label': 'restored-pause', 'rect': [724, 8, 778, 69], 'sha256': '8307f064a788ced9ad03ef82b2ad4c5f4538d86add4ac1128b51f9f5e6e8f301', 'sizeCss': [54, 61], 'source': '008-retina-return-resume.png'}], 'network_duplicate_aborts_retained': [{'disposition': 'aborted request retained; full exact same-URL response stream + independent browser complete body observation; no claim pristine transport', 'stage': 'retina', 'text': 'net::ERR_ABORTED', 'type': 'criticalRequestFailed', 'url': 'http://127.0.0.1:46339/index.pck'}], 'raw_gesture_actual': True, 'receipt_sha256': '852c3baa4563e7303e8a0449a24daedb217a8d66ddb00eb05cceb4e75506e545', 'rotation_resume_actual': True, 'terminal_scope_complete': True}, 'artifact_id': 17833014979, 'full_natural_match_claim': False, 'ordinary_primary_user_args': [], 'paid_save_claim': False, 'physical_iphone_claim': False, 'public_network_claim': False, 'raw_pck_sha256': '22ea9467440375ceab331f1a428f864414f2f1fffec274b40ca043b10362400a'}
assert q==expected_local_browser and q['raw_pck_sha256']==pin['pack']['sha256'] and q['artifact_id']==pin['attestation']['artifact_id']
assert hashlib.sha256((json.dumps(q,sort_keys=True,indent=2)+'\n').encode()).hexdigest()=='4ffc2579ae799720a5747092977502323ca7c81ee543f74f73fc387e5597da4f'
assert os.environ['GITHUB_REPOSITORY']=='penny323mo/valley-crown' and os.environ['GITHUB_REF']=='refs/heads/main' and os.environ['GITHUB_EVENT_NAME']=='push'
sha=os.environ['GITHUB_SHA'];assert re.fullmatch('[0-9a-f]{40}',sha)
def api(path):
 return json.loads(subprocess.check_output(['gh','api','repos/penny323mo/valley-crown/'+path],text=True))
act=api('commits/'+sha);assert act['sha']==sha and len(act['parents'])==1
files=act['files'];path='.github/vc-artifact/r057-22ea9467-raw-asset/approved.json'
assert len(files)==1 and files[0]['filename']==path and files[0]['status']=='added'
assert files[0]['sha']==hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
parent=api('commits/'+act['parents'][0]['sha']);assert parent['commit']['tree']['sha']==a['install_tree'] and len(parent['parents'])==1 and parent['parents'][0]['sha']==a['base_commit']
# Exact additive install lease: parent changed ONLY the installed packet
# and workflow, never old runtime or any other branch/path.
install_files={'.github/vc-artifact/r057-22ea9467-raw-asset/'+k for k in ['asset-pins.json','orphan-blob-rows.json','prepare_asset.py','make_orphan.sh','verify_ci_artifact.py','readback_raw.py','publish_once.sh','verify_activation.py','SHA256SUMS']}|{'.github/workflows/reviewed-r057-22ea9467-public-raw-asset.yml'}
assert {r['filename'] for r in parent['files']}==install_files and all(r['status']=='added' for r in parent['files'])
# Ref must still point at this exact approved activation, not a newer
# runtime source commit. Never execute from another branch or amended lease.
ref=api('git/ref/heads/main');assert ref['object']['sha']==sha
assert not out.exists();out.write_text(json.dumps({'activation':sha,'activation_tree':act['commit']['tree']['sha'],'install':parent['sha'],'install_tree':a['install_tree'],'sole_path':path,'approved_sha256':hashlib.sha256(raw).hexdigest(),'no_pages':True},indent=2)+'\n')
