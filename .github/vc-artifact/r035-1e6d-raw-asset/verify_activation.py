#!/usr/bin/env python3
"""Fail closed unless the exact separately approved file is the sole push."""
import hashlib,json,os,re,subprocess,sys
from pathlib import Path
D=Path(__file__).resolve().parent
pin=json.loads((D/'asset-pins.json').read_text())
approved_path,out=map(Path,sys.argv[1:3])
raw=approved_path.read_bytes();a=json.loads(raw)
assert raw==(json.dumps(a,sort_keys=True,indent=2)+'\n').encode()
expect={'schema':'vc-r035-1e6d-exact-public-raw-asset-approval-v1','publish_pages':False,'artifact_only':True,'source_commit':pin['source_commit'],'source_tree':pin['source_tree'],'artifact':pin['attestation'],'pack':pin['pack'],'archive':pin['archive'],'orphan':pin['expected_orphan'],'tag':pin['tag'],'base_commit':'9bde536d7a0c63755f53c24366cf3b2ac57ec591','base_tree':'a62d537876ba6da21ba5d103d7e1db89645cdaed'}
assert set(a)==set(expect)|{'install_tree','actual_raw_browser_qualification'} and all(a[k]==v for k,v in expect.items()) and re.fullmatch('[0-9a-f]{40}',a['install_tree'])
# The sole explicit activation binds the actual browser receipt from
# the exact *raw CI pack*, not the distinct local PCK or prior
# c676 build. The owner-reviewed receipt is held privately; the public
# pin stores only its SHA and minimal non-sensitive qualification facts.
q=a['actual_raw_browser_qualification']
assert set(q)=={'raw_pck_sha256','artifact_id','arms'} and q['raw_pck_sha256']==pin['pack']['sha256'] and q['artifact_id']==pin['attestation']['artifact_id']
assert set(q['arms'])=={'2'}
r=q['arms']['2']
assert set(r)=={'receipt_sha256','actual_scope_complete','actual_raw_worker','actual_unpaid_denial','actual_cancel','actual_paid_foundation','actual_save_and_cold_resume','actual_natural_resume_tick_progress','actual_errors_count','native_309_receipt_sha256','retained_transport_aborts','pristine_transport'}
assert re.fullmatch('[0-9a-f]{64}',r['receipt_sha256']) and r['native_309_receipt_sha256']=='1c91b659747d4ba29fd40b31f89ddbe3206c84b2c32fa6fc1bb989cbc9a23b87'
assert all(r[k] is True for k in ('actual_scope_complete','actual_raw_worker','actual_unpaid_denial','actual_cancel','actual_paid_foundation','actual_save_and_cold_resume','actual_natural_resume_tick_progress')) and r['actual_errors_count']==0
# Independent exact private proof retains both aborted network requests.
assert r['pristine_transport'] is False and len(r['retained_transport_aborts'])==2
assert hashlib.sha256((json.dumps(q,sort_keys=True,indent=2)+'\n').encode()).hexdigest()=='e3b963f3ffad2fed4c50627a0666853b2816335924eb015b8ee431a7df9f4c13'
assert [(x['stage'],x['file'],x['error']) for x in r['retained_transport_aborts']]==[('new-bounded-haul','index.pck','net::ERR_ABORTED'),('actual-cold','index.wasm','net::ERR_ABORTED')]
for x in r['retained_transport_aborts']:
 expected=pin['pack'] if x['file']=='index.pck' else pin['engine']['.wasm']
 assert x['exact_stream_bytes']==x['independent_browser_encoded_decoded_bytes']==expected['bytes'] and x['exact_stream_sha256']==expected['sha256']

assert os.environ['GITHUB_REPOSITORY']=='penny323mo/valley-crown' and os.environ['GITHUB_REF']=='refs/heads/main' and os.environ['GITHUB_EVENT_NAME']=='push'
sha=os.environ['GITHUB_SHA'];assert re.fullmatch('[0-9a-f]{40}',sha)
def api(path):
 return json.loads(subprocess.check_output(['gh','api','repos/penny323mo/valley-crown/'+path],text=True))
act=api('commits/'+sha);assert act['sha']==sha and len(act['parents'])==1
files=act['files'];path='.github/vc-artifact/r035-1e6d-raw-asset/approved.json'
assert len(files)==1 and files[0]['filename']==path and files[0]['status']=='added'
assert files[0]['sha']==hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
parent=api('commits/'+act['parents'][0]['sha']);assert parent['commit']['tree']['sha']==a['install_tree'] and len(parent['parents'])==1 and parent['parents'][0]['sha']==a['base_commit']
# Exact additive install lease: parent changed ONLY the installed packet
# and workflow, never old runtime or any other branch/path.

# Current Main has unrelated reviewed progress after the original dormant
# installation. This rebase modifies only verifier and its checksum list;
# verify original dormant install is an ancestor of immutable current base.
install_files={'.github/vc-artifact/r035-1e6d-raw-asset/'+k for k in ['verify_activation.py','SHA256SUMS']}
assert {r['filename'] for r in parent['files']}==install_files and all(r['status']=='modified' for r in parent['files'])
comp=api('compare/ba462c320e44c11fd76848b21ceba9ddad3ebf1d...'+a['base_commit'])
assert comp['base_commit']['sha']=='ba462c320e44c11fd76848b21ceba9ddad3ebf1d' and comp['base_commit']['commit']['tree']['sha']=='12059a817fc5717c3d74f182932ae0aea530e3b7'
assert comp['merge_base_commit']['sha']=='ba462c320e44c11fd76848b21ceba9ddad3ebf1d' and comp['behind_by']==0 and comp['status']=='ahead'
# Ref must still point at this exact approved activation, not a newer
# runtime source commit. Never execute from another branch or amended lease.
ref=api('git/ref/heads/main');assert ref['object']['sha']==sha
assert not out.exists();out.write_text(json.dumps({'activation':sha,'activation_tree':act['commit']['tree']['sha'],'install':parent['sha'],'install_tree':a['install_tree'],'sole_path':path,'approved_sha256':hashlib.sha256(raw).hexdigest(),'no_pages':True},indent=2)+'\n')
