"""Actual immutable R229 current private candidate transfer; replace ONLY exact diagnostic runner."""
import hashlib,json,zipfile,io,subprocess,sys,os
from pathlib import Path
D=Path(__file__).resolve().parent;out=Path(sys.argv[1]);assert os.environ.get('GITHUB_ACTIONS')=='true' and not out.exists()
H=lambda b:hashlib.sha256(b).hexdigest();R=lambda b:{'bytes':len(b),'sha256':H(b)};J=lambda p:json.loads(p.read_bytes())
p=J(D/'independent-actual-transfer.json');m=J(D/'actual-transfer-manifest.json');assert p['actual_transfer_manifest_sha256']==H((D/'actual-transfer-manifest.json').read_bytes()) and p['actual_artifact']==17901319267 and p['actual_new_candidate_pck_sha256']=='4e9669b461a022a056b667553fdfb7fb9a56c38a11e1c648e5a9d442f5e3a199'
gh=lambda k:subprocess.check_output(['gh','api','repos/penny323mo/valley-crown/'+k])
a=json.loads(gh('actions/artifacts/17901319267'));r=json.loads(gh('actions/runs/51921791086'));j=json.loads(gh('actions/jobs/160530527188'))
assert a['name']=='civic-crossroads-r229-pre-admission-exact-current-native-draw-direct-transfer-private' and a['workflow_run']['id']==r['id']==j['run_id']==p['actual_run_id'] and a['workflow_run']['head_sha']==r['head_sha']==p['actual_activation'] and j['id']==p['actual_job_id'] and j['status']=='completed' and j['conclusion']=='success' and not a['expired']
b=gh('actions/artifacts/17901319267/zip');assert R(b)=={'bytes':p['actual_outer_bytes'],'sha256':p['actual_outer_sha256']} and a['size_in_bytes']==len(b) and a['digest']=='sha256:'+H(b)
with zipfile.ZipFile(io.BytesIO(b)) as z:
 assert z.testzip() is None;n=[x.filename for x in z.infolist() if not x.is_dir()];assert len(n)==len(set(n)) and set(n)==set(m['files'])|{'transfer-manifest.json'} and all(not k.startswith('/') and chr(92) not in k and ':' not in k and '..' not in k.split('/') for k in n)
 assert z.read('transfer-manifest.json')==(D/'actual-transfer-manifest.json').read_bytes();files={k:z.read(k) for k in m['files']};assert {k:R(v) for k,v in files.items()}==m['files']
d=J(D/'source-delta.json');k='runtime/run-actual-combined.cjs';assert H(files[k])==d['old_runner_sha256'];new=(D/'run-actual-combined.STABLE-IDLE.CANDIDATE.cjs').read_bytes();assert H(new)==d['candidate_runner_sha256'];files[k]=new
out.mkdir()
for k,v in files.items():
 f=out/k;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(v)
q=m|{'schema':'vc-r229-current-stable-idle-private-transfer-v1','files':{k:R(v) for k,v in sorted(files.items())},'actual_prior_current_transfer_manifest_sha256':p['actual_transfer_manifest_sha256'],'actual_current_native_admission_pending':True}
(out/'transfer-manifest.json').write_text(json.dumps(q,sort_keys=True,indent=2)+'\n')
print('EXACT CURRENT STABLE IDLE TRANSFER',H((out/'transfer-manifest.json').read_bytes()))
