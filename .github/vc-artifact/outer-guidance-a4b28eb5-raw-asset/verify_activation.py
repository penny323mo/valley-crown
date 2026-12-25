#!/usr/bin/env python3
"""Fail closed unless the exact separately approved file is the sole push."""
import hashlib,json,os,re,subprocess,sys
from pathlib import Path
D=Path(__file__).resolve().parent
pin=json.loads((D/'asset-pins.json').read_text())
approved_path,out=map(Path,sys.argv[1:3])
raw=approved_path.read_bytes();a=json.loads(raw)
assert raw==(json.dumps(a,sort_keys=True,indent=2)+'\n').encode()
expect={'schema':'vc-outer-guidance-a4b28eb5-exact-public-raw-asset-approval-v1','publish_pages':False,'artifact_only':True,'source_commit':pin['source_commit'],'source_tree':pin['source_tree'],'artifact':pin['attestation'],'pack':pin['pack'],'archive':pin['archive'],'orphan':pin['expected_orphan'],'tag':pin['tag'],'base_commit':'24726d339da232e06cb050df21e03ffd19e7fc69','base_tree':'22fcc966f218fae63de7bae45307438eb9ff614c'}
assert set(a)==set(expect)|{'install_tree','actual_raw_browser_qualification'} and all(a[k]==v for k,v in expect.items()) and re.fullmatch('[0-9a-f]{40}',a['install_tree'])
# The sole explicit activation binds the actual browser receipt from
# the exact *raw CI pack*, not the distinct local PCK or prior
# R046 build. The owner-reviewed receipt is held privately; the public
# pin stores only its SHA and minimal non-sensitive qualification facts.
q=a['actual_raw_browser_qualification']
# Exact reviewed scoped local browser opening and cold Resume.
# Prior AgeII actual step2 then hostile defeat remains HOLD; no paid Web
# or natural AI claim. Actual native paid guidance proof separate.
expected_local_browser = {'actual_bank_after': [283, 238, 144], 'actual_bank_before': [163, 134, 56], 'actual_both_full_transports_independently_verified': True, 'actual_browser_errors_count': 0, 'actual_cold_resume_and_overwrite': True, 'actual_fresh_opening_receipt_sha256': '0a1348baca933c28d2a1d2075f628a99bee84b8b46168caaa499ab8d3713e982', 'actual_fresh_opening_scoped_pass': True, 'actual_native_paid_568_sha256': '8584716df6ec777467b43d0317a1bab047a2962eb9a8db5fda4c1d0ec90bced0', 'actual_native_paid_844_sha256': '71d3d70a80f8834519daf29e3dfda02e659c04932a9a721e1e982e67d9fc4fe2', 'actual_native_paid_checks': 175, 'actual_paid_web_complete': False, 'actual_pck_abort_events_retained_count': 2, 'actual_prior_age2_HOLD_receipt_sha256': 'd840bb44e2c3b5e8d4e12a694e4812c62a9eaf4b9dc3811d7ac34ae0fe4ec173', 'actual_raw_world_move': True, 'actual_rebased_headless_sha256': 'e7ffaeb525d5561e67dd596a0592632f3ba348c93abd41068fcf2a67d2aa9eb9', 'actual_ticks': [180, 638], 'artifact_id': 17824559940, 'natural_ai_adoption_claim': False, 'prior_age2_step2_observed_then_actual_match_loss_HOLD': True, 'raw_pck_sha256': 'a4b28eb59aa07cc0a6079af0f14661290e03226f9ff9652b27e0694a52dbea74'}
assert q==expected_local_browser and q['raw_pck_sha256']==pin['pack']['sha256'] and q['artifact_id']==pin['attestation']['artifact_id']
assert hashlib.sha256((json.dumps(q,sort_keys=True,indent=2)+'\n').encode()).hexdigest()=='d82f38a12b131cb39323ca84a8dd1f4763bbfa4edd1ab5c0595133c654b5b859'
assert os.environ['GITHUB_REPOSITORY']=='penny323mo/valley-crown' and os.environ['GITHUB_REF']=='refs/heads/main' and os.environ['GITHUB_EVENT_NAME']=='push'
sha=os.environ['GITHUB_SHA'];assert re.fullmatch('[0-9a-f]{40}',sha)
def api(path):
 return json.loads(subprocess.check_output(['gh','api','repos/penny323mo/valley-crown/'+path],text=True))
act=api('commits/'+sha);assert act['sha']==sha and len(act['parents'])==1
files=act['files'];path='.github/vc-artifact/outer-guidance-a4b28eb5-raw-asset/approved.json'
assert len(files)==1 and files[0]['filename']==path and files[0]['status']=='added'
assert files[0]['sha']==hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
parent=api('commits/'+act['parents'][0]['sha']);assert parent['commit']['tree']['sha']==a['install_tree'] and len(parent['parents'])==1 and parent['parents'][0]['sha']==a['base_commit']
# Only two review files differ from the exact fresh dormant Main;
# all other original runtime, old/public and independent paths preserved.
install_files={'.github/vc-artifact/outer-guidance-a4b28eb5-raw-asset/'+k for k in ['verify_activation.py','SHA256SUMS']}
assert {r['filename'] for r in parent['files']}==install_files and all(r['status']=='modified' for r in parent['files'])
assert parent['parents'][0]['sha']=='24726d339da232e06cb050df21e03ffd19e7fc69'
# Ref must still point at this exact approved activation, not a newer
# runtime source commit. Never execute from another branch or amended lease.
ref=api('git/ref/heads/main');assert ref['object']['sha']==sha
assert not out.exists();out.write_text(json.dumps({'activation':sha,'activation_tree':act['commit']['tree']['sha'],'install':parent['sha'],'install_tree':a['install_tree'],'sole_path':path,'approved_sha256':hashlib.sha256(raw).hexdigest(),'no_pages':True},indent=2)+'\n')
