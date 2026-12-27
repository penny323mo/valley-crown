from pathlib import Path
import json,hashlib,subprocess,sys,zipfile,io
D=Path(__file__).resolve().parent;R=Path(sys.argv[1]);H=lambda b:hashlib.sha256(b).hexdigest()
a=json.loads((D/'actual-cold-gate-local-admission.json').read_bytes())
for mode in ['new','cold']:
 p=(D/('actual-local-'+mode+'-receipt.json')).read_bytes();x=json.loads(p);assert H(p)==a['actual_local_candidate_native'][mode]['receipt_sha256'] and not x['failures'] and x['native_only'] and x['actual_private_native_latch_id']==0 and x['actual_first_ridge_eligible'] and x['actual_second_ridge_eligible']
 if mode=='cold':assert x['actual_pure_ready_before_mount'] is False and x['actual_pure_ready_at_mount'] is False and x['actual_pure_publish_ready_after_mount'] is True and x['actual_seed_sha256']=='b648216dfc6d5844850dc2582af94eb4b529b644d354577d7dc856f6af97eaf6'
 else:assert x['actual_pure_publish_ready_after_mount'] is False
def gh(p):return subprocess.check_output(['gh','api','repos/penny323mo/valley-crown/'+p])
m=json.loads(gh('actions/artifacts/17946173744'));j=json.loads(gh('actions/jobs/160895049476'));assert m['id']==17946173744 and m['size_in_bytes']==677768 and m['digest']=='sha256:5be664da8cc76530d14289aad80b47eb2e5b30399fce0cbcdff5803eef1e27d1' and not m['expired'] and m['workflow_run']['head_sha']=='c899e36852d43b5bc07e259bc15e40a01674a885' and m['workflow_run']['id']==j['run_id']==52036492168 and j['id']==160895049476 and j['conclusion']=='failure'
b=gh('actions/artifacts/17946173744/zip');assert len(b)==677768 and H(b)==m['digest'][7:]
with zipfile.ZipFile(io.BytesIO(b))as z:
 assert z.testzip() is None
 r=z.read('integrated-727-source-art-single-windows/actual/receipt.json')
assert H(r)=='3f79f8e8eb9d08a8176d24cb49e2911ee2e37e602ac7dfc17ff4854843a8edd0'
x=json.loads(r);w=[json.loads(v.split('exact current native ridge envelope ',1)[1])['actualRawNativeRidgeDiagnostic']for v in x['actualCold']['actual_terminal_fault']['status']['errors']]
assert w==a['prior_actual_web_observer']['raw_failed_wires']
(R/'actual-prior-ridge-observer-meta.json').write_text(json.dumps(m,sort_keys=True)+'\n');(R/'actual-prior-ridge-observer-job.json').write_text(json.dumps(j,sort_keys=True)+'\n')
