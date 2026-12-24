#!/usr/bin/env python3
"""Fail closed unless the exact separately approved file is the sole push."""
import hashlib,json,os,re,subprocess,sys
from pathlib import Path
D=Path(__file__).resolve().parent
pin=json.loads((D/'asset-pins.json').read_text())
approved_path,out=map(Path,sys.argv[1:3])
raw=approved_path.read_bytes();a=json.loads(raw)
assert raw==(json.dumps(a,sort_keys=True,indent=2)+'\n').encode()
expect={'schema':'vc-r025-guarded-exact-public-raw-asset-approval-v1','publish_pages':False,'artifact_only':True,'source_commit':pin['source_commit'],'source_tree':pin['source_tree'],'artifact':pin['attestation'],'pack':pin['pack'],'archive':pin['archive'],'orphan':pin['expected_orphan'],'tag':pin['tag'],'base_commit':'0a44c6854dc87200a034402576428703d74bdb52','base_tree':'f07fb50a37620c7779e9aba219474aaa991751ea'}
assert set(a)==set(expect)|{'install_tree','actual_raw_browser_qualification'} and all(a[k]==v for k,v in expect.items()) and re.fullmatch('[0-9a-f]{40}',a['install_tree'])
# The sole explicit activation binds the actual browser receipt from
# the exact *raw CI pack*, not the distinct local e81 PCK or prior
# c676 build. The owner-reviewed receipt is held privately; the public
# pin stores only its SHA and minimal non-sensitive qualification facts.
q=a['actual_raw_browser_qualification']
assert set(q)=={'receipt_sha256','raw_pck_sha256','artifact_id','actual_scope_complete','actual_natural_resume_tick_progress','actual_save_and_cold_resume','actual_raw_world_action','actual_errors_count'}
assert re.fullmatch('[0-9a-f]{64}',q['receipt_sha256']) and q['raw_pck_sha256']==pin['pack']['sha256'] and q['artifact_id']==pin['attestation']['artifact_id']
assert q['actual_scope_complete'] is True and q['actual_natural_resume_tick_progress'] is True and q['actual_save_and_cold_resume'] is True and q['actual_raw_world_action'] is True and q['actual_errors_count']==0
assert os.environ['GITHUB_REPOSITORY']=='penny323mo/valley-crown' and os.environ['GITHUB_REF']=='refs/heads/main' and os.environ['GITHUB_EVENT_NAME']=='push'
sha=os.environ['GITHUB_SHA'];assert re.fullmatch('[0-9a-f]{40}',sha)
def api(path):
 return json.loads(subprocess.check_output(['gh','api','repos/penny323mo/valley-crown/'+path],text=True))
act=api('commits/'+sha);assert act['sha']==sha and len(act['parents'])==1
files=act['files'];path='.github/vc-artifact/r025-guarded-raw-asset/approved.json'
assert len(files)==1 and files[0]['filename']==path and files[0]['status']=='added'
assert files[0]['sha']==hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
parent=api('commits/'+act['parents'][0]['sha']);assert parent['commit']['tree']['sha']==a['install_tree'] and len(parent['parents'])==1 and parent['parents'][0]['sha']==a['base_commit']
# Exact additive install lease: parent changed ONLY the installed packet
# and workflow, never old runtime or any other branch/path.
install_files={'.github/vc-artifact/r025-guarded-raw-asset/'+k for k in ['asset-pins.json','prepare_asset.py','make_orphan.sh','verify_ci_artifact.py','readback_raw.py','publish_once.sh','verify_activation.py','SHA256SUMS']}|{'.github/workflows/reviewed-r025-guarded-public-raw-asset.yml'}
assert {r['filename'] for r in parent['files']}==install_files and all(r['status']=='added' for r in parent['files'])
# Ref must still point at this exact approved activation, not a newer
# runtime source commit. Never execute from another branch or amended lease.
ref=api('git/ref/heads/main');assert ref['object']['sha']==sha
assert not out.exists();out.write_text(json.dumps({'activation':sha,'activation_tree':act['commit']['tree']['sha'],'install':parent['sha'],'install_tree':a['install_tree'],'sole_path':path,'approved_sha256':hashlib.sha256(raw).hexdigest(),'no_pages':True},indent=2)+'\n')
