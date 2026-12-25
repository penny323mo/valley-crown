#!/usr/bin/env python3
"""Fail closed unless the exact separately approved file is the sole push."""
import hashlib,json,os,re,subprocess,sys
from pathlib import Path
D=Path(__file__).resolve().parent
pin=json.loads((D/'asset-pins.json').read_text())
approved_path,out=map(Path,sys.argv[1:3])
raw=approved_path.read_bytes();a=json.loads(raw)
assert raw==(json.dumps(a,sort_keys=True,indent=2)+'\n').encode()
expect={'schema':'vc-r032-bf27-exact-public-raw-asset-approval-v1','publish_pages':False,'artifact_only':True,'source_commit':pin['source_commit'],'source_tree':pin['source_tree'],'artifact':pin['attestation'],'pack':pin['pack'],'archive':pin['archive'],'orphan':pin['expected_orphan'],'tag':pin['tag'],'base_commit':'5d93103203394109c80b5edb6735a0fab1697670','base_tree':'a2db296ede4cd1ba1a347f98df4df9725d13b32f'}
assert set(a)==set(expect)|{'install_tree','actual_raw_browser_qualification'} and all(a[k]==v for k,v in expect.items()) and re.fullmatch('[0-9a-f]{40}',a['install_tree'])
# The sole explicit activation binds the actual browser receipt from
# the exact *raw CI pack*, not the distinct local PCK or prior
# c676 build. The owner-reviewed receipt is held privately; the public
# pin stores only its SHA and minimal non-sensitive qualification facts.
q=a['actual_raw_browser_qualification']
assert set(q)=={'raw_pck_sha256','artifact_id','arms'} and q['raw_pck_sha256']==pin['pack']['sha256'] and q['artifact_id']==pin['attestation']['artifact_id']
assert set(q['arms'])=={'2'}
r=q['arms']['2']
assert set(r)=={'qualification_receipt_sha256','ui_receipt_sha256','save_receipt_sha256','save_bank_additive_sha256','actual_scope_complete','actual_raw_worker','actual_city_population','actual_paging','actual_minimap','actual_direct_move','actual_cancel','actual_save_and_cold_resume','actual_natural_resume_tick_progress','actual_errors_count','native_309_receipt_sha256'}
assert all(re.fullmatch('[0-9a-f]{64}',r[k]) for k in ['qualification_receipt_sha256','ui_receipt_sha256','save_receipt_sha256','save_bank_additive_sha256']) and r['ui_receipt_sha256']!=r['save_receipt_sha256'] and r['native_309_receipt_sha256']=='1c91b659747d4ba29fd40b31f89ddbe3206c84b2c32fa6fc1bb989cbc9a23b87'
assert all(r[k]==v for k,v in {'qualification_receipt_sha256': '31637333c317d5ea2f45bf30b856c33f98dd4597fea40e3dd8b4dcf87e9b7069', 'ui_receipt_sha256': 'e8e3c48992c80de5baefb8ecb488406f256750ac162c5aa34b895e6789930294', 'save_receipt_sha256': '7567dfc423aa62adb3e3c2ac21924ad277ab865984b09ef75412f00c995598f9', 'save_bank_additive_sha256': '2a4e731e7e73c8f83e862caf0d58aa8f0f36fdca97d5f6f163fa32a5f43ae0fa'}.items())
assert all(r[k] is True for k in ('actual_scope_complete','actual_raw_worker','actual_city_population','actual_paging','actual_minimap','actual_direct_move','actual_cancel','actual_save_and_cold_resume','actual_natural_resume_tick_progress')) and r['actual_errors_count']==0
assert os.environ['GITHUB_REPOSITORY']=='penny323mo/valley-crown' and os.environ['GITHUB_REF']=='refs/heads/main' and os.environ['GITHUB_EVENT_NAME']=='push'
sha=os.environ['GITHUB_SHA'];assert re.fullmatch('[0-9a-f]{40}',sha)
def api(path):
 return json.loads(subprocess.check_output(['gh','api','repos/penny323mo/valley-crown/'+path],text=True))
act=api('commits/'+sha);assert act['sha']==sha and len(act['parents'])==1
files=act['files'];path='.github/vc-artifact/r032-bf27-raw-asset/approved.json'
assert len(files)==1 and files[0]['filename']==path and files[0]['status']=='added'
assert files[0]['sha']==hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
parent=api('commits/'+act['parents'][0]['sha']);assert parent['commit']['tree']['sha']==a['install_tree'] and len(parent['parents'])==1 and parent['parents'][0]['sha']==a['base_commit']
# Exact additive install lease: parent changed ONLY the installed packet
# and workflow, never old runtime or any other branch/path.
install_files={'.github/vc-artifact/r032-bf27-raw-asset/'+k for k in ['asset-pins.json','prepare_asset.py','make_orphan.sh','verify_ci_artifact.py','readback_raw.py','publish_once.sh','verify_activation.py','SHA256SUMS']}|{'.github/workflows/reviewed-r032-bf27-public-raw-asset.yml'}
assert {r['filename'] for r in parent['files']}==install_files and all(r['status']=='added' for r in parent['files'])
# Ref must still point at this exact approved activation, not a newer
# runtime source commit. Never execute from another branch or amended lease.
ref=api('git/ref/heads/main');assert ref['object']['sha']==sha
assert not out.exists();out.write_text(json.dumps({'activation':sha,'activation_tree':act['commit']['tree']['sha'],'install':parent['sha'],'install_tree':a['install_tree'],'sole_path':path,'approved_sha256':hashlib.sha256(raw).hexdigest(),'no_pages':True},indent=2)+'\n')
