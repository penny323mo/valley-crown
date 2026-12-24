"""Fail-closed actual same-repository GitHub metadata for exact retained artifacts."""
import json,sys
from pathlib import Path
R=Path(sys.argv[1])
J=lambda n:json.loads((R/n).read_text())
run=J('run.json')
assert int(run['id'])==51681968615 and run['head_sha']=='e5ff0546326f77f6af71e20c048fbff20f252897' and run['head_branch']=='main' and run['event']=='push' and run['status']=='completed' and run['conclusion']=='failure'
assert run['repository']['full_name']=='penny323mo/valley-crown'
job=J('job.json')
assert int(job['id'])==159759346093 and int(job['run_id'])==51681968615 and job['status']=='completed' and job['conclusion']=='failure'
steps={s['number']:s for s in job['steps']}
assert steps[4]['conclusion']=='failure' and steps[5]['conclusion']=='skipped' and all(steps[k]['conclusion']=='success' for k in (1,2,3,6,7,8))
want={17807830252:('FAILED-r014e-deterministic-second-export-do-not-publish',51418420,'7a9883c4fb2d5109cfb54614c21814d477664b9cc2f84f4b3534453b1264d33e'),17806867240:('actual-r014e-deterministic-build-logs',300989,'8ee4a076269061d6546065409cbb120e8ca992b401ddc40d0d300c1b7c0290e6'),17805854398:('actual-r014e-pristine-first-export-unqualified',51431534,'69a561f3d5f20179a21b0dbd6f9687dd408fbba48b3e9698bdc16354e0fb1fea')}
for i,(name,size,digest) in want.items():
 a=J(str(i)+'.json');assert a['id']==i and a['name']==name and a['size_in_bytes']==size and a['digest']=='sha256:'+digest and a['expired'] is False
 assert a['workflow_run']['id']==51681968615 and a['workflow_run']['head_sha']==run['head_sha'] and a['workflow_run']['head_branch']=='main'
print('EXACT_ACTUAL_FAILED_RUN_AND_ARTIFACT_ORIGIN',run['id'],job['id'],sorted(want))
