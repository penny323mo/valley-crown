#!/usr/bin/env python3
"""Fail closed unless the exact separately approved file is the sole push."""
import hashlib,json,os,re,subprocess,sys
from pathlib import Path
D=Path(__file__).resolve().parent
pin=json.loads((D/'asset-pins.json').read_text())
approved_path,out=map(Path,sys.argv[1:3])
raw=approved_path.read_bytes();a=json.loads(raw)
assert raw==(json.dumps(a,sort_keys=True,indent=2)+'\n').encode()
expect={'schema':'vc-hud-177e-exact-public-raw-asset-approval-v1','publish_pages':False,'artifact_only':True,'source_commit':pin['source_commit'],'source_tree':pin['source_tree'],'artifact':pin['attestation'],'pack':pin['pack'],'archive':pin['archive'],'orphan':pin['expected_orphan'],'tag':pin['tag'],'base_commit':'84f46d0acae00c527e283f80621d19f38c932c52','base_tree':'dce73ac9845927e38cb5ef608f75f27d8ac95493'}
assert set(a)==set(expect)|{'install_tree','combined_scoped_artifact_qualification'} and all(a[k]==v for k,v in expect.items()) and re.fullmatch('[0-9a-f]{40}',a['install_tree'])
# Two preserved partial observations, NOT a clean browser acceptance.
# Actual HTTP arm had zero errors but bank-change heuristic HOLD.
# Private exact mapped arm had only two explicit AudioWorklet transport
# AbortErrors from dead proxy; decoded natural clock resave proves +180.
# This allows only artifact-only immutable raw bytes for later clean
# real-public-network browser qualification. No Pages or game release.
q=a['combined_scoped_artifact_qualification']
assert set(q)=={'raw_pck_sha256','artifact_id','scope','http_partial','private_clock_partial','public_network_clean_browser_required','pages_authorized'}
assert q['raw_pck_sha256']==pin['pack']['sha256'] and q['artifact_id']==pin['attestation']['artifact_id']
assert q['scope']=='partial actual raw HTTP and private mapped clock evidence; artifact-only, not clean browser or public game qualification'
assert q['public_network_clean_browser_required'] is True and q['pages_authorized'] is False
h=q['http_partial'];v=q['private_clock_partial']
assert set(h)=={'receipt_sha256','requested_scope_complete','actual_errors_count','actual_direct_order','actual_cancel_exact','actual_save_ticks_before','actual_save_ticks_after','actual_cold_restored','failure'}
assert re.fullmatch('[0-9a-f]{64}',h['receipt_sha256']) and h['requested_scope_complete'] is False and h['actual_errors_count']==0 and h['actual_direct_order'] is True and h['actual_cancel_exact'] is True and h['actual_cold_restored'] is True
assert h['actual_save_ticks_before']==921 and h['actual_save_ticks_after']==1428 and h['failure']=='AssertionError [ERR_ASSERTION]: actual new resource bank differs post-resume'
assert set(v)=={'receipt_sha256','requested_scope_complete','actual_errors','mapping_exact','prior_save_link_exact','actual_cancel_exact','actual_sibling_keys_exact','actual_save_ticks_before','actual_save_ticks_after','actual_bank_unchanged'}
assert re.fullmatch('[0-9a-f]{64}',v['receipt_sha256']) and v['requested_scope_complete'] is False
assert v['actual_errors']==[{'type':'pageerror','text':'AbortError: Failed to load worklet module script: http://127.0.0.1:46327/index.audio.position.worklet.js (Network error)'},{'type':'pageerror','text':'AbortError: Failed to load worklet module script: http://127.0.0.1:46327/index.audio.worklet.js (Network error)'}]
assert v['mapping_exact'] is True and v['prior_save_link_exact'] is True and v['actual_cancel_exact'] is True and v['actual_sibling_keys_exact'] is True and v['actual_bank_unchanged'] is True
assert v['actual_save_ticks_before']==1428 and v['actual_save_ticks_after']==1608
assert os.environ['GITHUB_REPOSITORY']=='penny323mo/valley-crown' and os.environ['GITHUB_REF']=='refs/heads/main' and os.environ['GITHUB_EVENT_NAME']=='push'
sha=os.environ['GITHUB_SHA'];assert re.fullmatch('[0-9a-f]{40}',sha)
def api(path):
 return json.loads(subprocess.check_output(['gh','api','repos/penny323mo/valley-crown/'+path],text=True))
act=api('commits/'+sha);assert act['sha']==sha and len(act['parents'])==1
files=act['files'];path='.github/vc-artifact/hud-177e-raw-asset/approved.json'
assert len(files)==1 and files[0]['filename']==path and files[0]['status']=='added'
assert files[0]['sha']==hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
parent=api('commits/'+act['parents'][0]['sha']);assert parent['commit']['tree']['sha']==a['install_tree'] and len(parent['parents'])==1 and parent['parents'][0]['sha']==a['base_commit']
# The actual dormant source install was preserved exactly through legitimate
# gameplay Main advancement. This reviewed rebase changes only the lease
# checker and checksum; the actual activation is still sole approved.json.
assert {r['filename'] for r in parent['files']}=={'.github/vc-artifact/hud-177e-raw-asset/verify_activation.py','.github/vc-artifact/hud-177e-raw-asset/SHA256SUMS'} and all(r['status']=='modified' for r in parent['files'])
base=api('commits/'+a['base_commit']);assert base['sha']==a['base_commit'] and base['commit']['tree']['sha']==a['base_tree']
original=api('commits/05a1af69884ee43d7370d6d91b44beeeeed2016f')
assert original['sha']=='05a1af69884ee43d7370d6d91b44beeeeed2016f' and original['commit']['tree']['sha']=='3615e3f62d492e0538f44a10eee648834978a5fe' and len(original['parents'])==1 and original['parents'][0]['sha']=='fd2b8bcb5d4d475274564373be15b42b08619a3b'
install_files={'.github/vc-artifact/hud-177e-raw-asset/'+k for k in ['asset-pins.json','prepare_asset.py','make_orphan.sh','verify_ci_artifact.py','readback_raw.py','publish_once.sh','verify_activation.py','SHA256SUMS']}|{'.github/workflows/reviewed-hud-177e-public-raw-asset.yml'}
assert {r['filename'] for r in original['files']}==install_files and all(r['status']=='added' for r in original['files'])
cmp=api('compare/05a1af69884ee43d7370d6d91b44beeeeed2016f...'+a['base_commit'])
assert cmp['base_commit']['sha']==original['sha'] and cmp['merge_base_commit']['sha']==original['sha'] and cmp['status']=='ahead' and cmp['behind_by']==0
# Ref must still point at this exact approved activation, not a newer
# runtime source commit. Never execute from another branch or amended lease.
ref=api('git/ref/heads/main');assert ref['object']['sha']==sha
assert not out.exists();out.write_text(json.dumps({'activation':sha,'activation_tree':act['commit']['tree']['sha'],'install':parent['sha'],'install_tree':a['install_tree'],'sole_path':path,'approved_sha256':hashlib.sha256(raw).hexdigest(),'no_pages':True},indent=2)+'\n')
