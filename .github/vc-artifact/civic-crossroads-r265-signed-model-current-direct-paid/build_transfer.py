"""Exact immutable actual R229b transfer + actual current dual site bytes. Private only."""
import hashlib,json,zipfile,io,subprocess,sys,os
from pathlib import Path
D=Path(__file__).resolve().parent;out=Path(sys.argv[1]);assert os.environ.get('GITHUB_ACTIONS')=='true' and not out.exists()
H=lambda b:hashlib.sha256(b).hexdigest();R=lambda b:{'bytes':len(b),'sha256':H(b)};J=lambda p:json.loads(p.read_bytes())
p=J(D/'actual-prior-transfer-audit.json');m=J(D/'actual-prior-transfer-manifest.json');a=J(D/'actual-private-candidate-pin.json');n=J(D/'independent-actual-candidate-byte-audit.json');q=J(D/'actual-native-whole-art-pre-admission.json');c=J(D/'runtime-overlay.json')
assert H((D/'actual-prior-transfer-manifest.json').read_bytes())==p['actual_transfer_manifest_sha256']=='a8e941ab8d3239f782adbf2a5474ca656ca48076f55b2cf3fec0f632af4edc47' and p['actual_artifact']==17902303058 and p['actual_outer_sha256']=='1d74c61bf3c49c067a867f0368880b2b9e5e535cbbd36bb4e1618f7c6265e901'
assert n['actual_independent_candidate_byte_proof_pass'] and n['actual_before_camera_candidate_only'] and not n['actual_official_or_release_admitted'] and n['pack']['sha256']==a['pckSha256']==q['pck_sha256'] and not n['publish'] and not a['publish']
gh=lambda k:subprocess.check_output(['gh','api','repos/penny323mo/valley-crown/'+k])
def archive(id,run,job,act,name,outer):
 meta=json.loads(gh(f'actions/artifacts/{id}'));r=json.loads(gh(f'actions/runs/{run}'));j=json.loads(gh(f'actions/jobs/{job}'))
 assert meta['id']==id and meta['name']==name and meta['workflow_run']['id']==r['id']==j['run_id']==run and meta['workflow_run']['head_sha']==r['head_sha']==act and j['id']==job and j['status']=='completed' and j['conclusion']=='success' and not meta['expired']
 b=gh(f'actions/artifacts/{id}/zip');assert R(b)==outer and meta['size_in_bytes']==len(b) and meta['digest']=='sha256:'+H(b)
 return b
b=archive(p['actual_artifact'],p['actual_run_id'],p['actual_job_id'],p['actual_activation'],'civic-crossroads-r229b-current-stable-idle-exact-transfer-transfer-private',{'bytes':p['actual_outer_bytes'],'sha256':p['actual_outer_sha256']})
with zipfile.ZipFile(io.BytesIO(b)) as z:
 assert z.testzip() is None;names=[x.filename for x in z.infolist() if not x.is_dir()];assert len(names)==len(set(names)) and set(names)==set(m['files'])|{'transfer-manifest.json'} and all(not k.startswith('/') and chr(92) not in k and ':' not in k and '..' not in k.split('/') for k in names)
 assert z.read('transfer-manifest.json')==(D/'actual-prior-transfer-manifest.json').read_bytes();files={k:z.read(k) for k in m['files']};assert {k:R(v) for k,v in files.items()}==m['files']
del b
b=archive(n['artifact_id'],n['run_id'],n['job_id'],n['activation_commit'],a['artifactName'],n['outer'])
with zipfile.ZipFile(io.BytesIO(b)) as z:
 assert z.testzip() is None and sorted(z.namelist())==['cache-application.json','pack-audit.json','reference/reference-audit.json','reference/reference.zip']
 inner=z.read('reference/reference.zip');assert R(inner)==n['inner'] and H(z.read('reference/reference-audit.json'))==n['official_audit_sha256'] and H(z.read('pack-audit.json'))==n['pack_audit_sha256'] and H(z.read('cache-application.json'))==n['cache_application_sha256']
with zipfile.ZipFile(io.BytesIO(inner)) as z:
 assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))==60;site={'site/'+k:z.read(k) for k in z.namelist()}
assert {k.removeprefix('site/'):R(v) for k,v in site.items()}==n['files'] and H(site['site/index.pck'])==a['pckSha256'] and set(site)=={k for k in files if k.startswith('site/')}
changed_site={k for k,v in site.items() if v!=files[k]};assert changed_site=={'site/index.pck'}|{k for k in site if k.endswith('.html')}
files.update(site);del b,inner,site
for k,row in c['direct'].items():
 assert k.startswith('runtime/') and R(files[k])==row['prior'];v=(D/row['source']).read_bytes();assert R(v)==row['candidate'];files[k]=v
for k,row in c['shared_runtime_pins'].items():
 assert k.startswith('runtime/');v=(D/row['source']).read_bytes();assert R(v)==row['candidate'];files[k]=v
runtime={k.removeprefix('runtime/'):v for k,v in files.items() if k.startswith('runtime/')}
for k,v in runtime.items():files['runtime-paid/'+k]=v
for k,row in c['paid'].items():
 assert k.startswith('runtime-paid/');v=(D/row['source']).read_bytes();assert R(v)==row['candidate']
 if row['prior'] is not None:assert R(files[k])==row['prior']
 else:assert k not in files
 files[k]=v
assert all(R(files[k])==v for k,v in m['files'].items() if k.startswith('assets/'))
out.mkdir()
for k,v in files.items():f=out/k;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(v)
receipt={'schema':'vc-r265-signed-model-current-actual-private-direct-paid-transfer-v1','actual_prior_transfer_manifest_sha256':p['actual_transfer_manifest_sha256'],'actual_candidate_pin_sha256':H((D/'actual-private-candidate-pin.json').read_bytes()),'actual_candidate_byte_audit_sha256':H((D/'independent-actual-candidate-byte-audit.json').read_bytes()),'actual_pck_sha256':a['pckSha256'],'actual_current_namespace_browser_pending':True,'actual_before_camera_browser_pending':True,'actual_current_native_parity_pending':True,'actual_site_changed_paths':sorted(changed_site),'actual_all_prior_asset_bytes_exact':True,'actual_direct_paid_runtime_separate':True,'files':{k:R(v)for k,v in sorted(files.items())},'public':False,'gameplay':False}
(out/'transfer-manifest.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n');print(H((out/'transfer-manifest.json').read_bytes()))
