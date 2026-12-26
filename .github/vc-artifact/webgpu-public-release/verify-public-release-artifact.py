#!/usr/bin/env python3
from pathlib import Path
import json,hashlib,sys,zipfile,io
D,T=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest();R=lambda b:{'bytes':len(b),'sha256':H(b)}
a=json.loads((D/'approved-release.json').read_bytes());meta=json.loads((T/'actual-release-meta.json').read_bytes())
assert meta['id']==a['private_preflight_artifact_id'] and meta['size_in_bytes']==a['private_preflight_outer_bytes'] and meta['digest']=='sha256:'+a['private_preflight_outer_sha256'] and not meta['expired']
assert meta['workflow_run']['id']==a['private_preflight_run_id'] and meta['workflow_run']['head_sha']==a['private_preflight_activation_commit']
r=json.loads((T/'actual-release-run.json').read_bytes());j=json.loads((T/'actual-release-job.json').read_bytes())
assert r['id']==j['run_id']==a['private_preflight_run_id'] and j['id']==a['private_preflight_job_id'] and r['status']==j['status']=='completed' and r['conclusion']==j['conclusion']=='success'
assert r['head_sha']==a['private_preflight_activation_commit'] and meta['name']=='civic-crossroads-actual-qualified-811-public-mode-exact-release-bundle-private-not-published'
assert a['private_bundle_independent_audit_sha256']==H((D/'actual-private-bundle-independent-audit.json').read_bytes())
q=json.loads((D/'actual-private-bundle-independent-audit.json').read_bytes());assert q['schema']=='vc-actual-independent-811-public-bundle-private/1' and q['actual_exact_inner_release_zip'] is True and q['actual_bundle_archive']['artifact_id']==meta['id'] and q['actual_bundle_archive']['run_id']==r['id'] and q['actual_bundle_archive']['job_id']==j['id'] and q['actual_bundle_archive']['sha256']==a['private_preflight_outer_sha256']
# Exact terminal artifact independently checked; no synthetic release.
b=(T/'actual-release.zip').read_bytes();assert R(b)=={'bytes':a['private_preflight_outer_bytes'],'sha256':a['private_preflight_outer_sha256']}
z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None and sorted(z.namelist())==sorted(['public-route-manifest.json','actual-admission.json',a['source_asset_name']])
assert z.read('public-route-manifest.json')==(D/'public-route-manifest.json').read_bytes() and z.read('actual-admission.json')==(D/'actual-admission.json').read_bytes()
asset=z.read(a['source_asset_name']);assert R(asset)=={'bytes':a['archive_bytes'],'sha256':a['archive_sha256']}
m=json.loads(z.read('public-route-manifest.json'));az=zipfile.ZipFile(io.BytesIO(asset));assert az.testzip() is None and az.namelist()==[r['path']for r in m['files']] and all(R(az.read(r['path']))=={k:r[k]for k in ('bytes','sha256')}for r in m['files'])
(T/a['source_asset_name']).write_bytes(asset)
