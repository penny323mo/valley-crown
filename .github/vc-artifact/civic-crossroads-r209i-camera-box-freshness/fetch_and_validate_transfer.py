"""Exact prior actual transfer metadata and stage success. No remote writes."""
from pathlib import Path
import hashlib,json,sys
p,a,r,j=map(Path,sys.argv[1:]);J=lambda p:json.loads(p.read_bytes());q,m,x,y=map(J,(p,a,r,j))
assert q['schema']=='vc-r209h-exact-prior-actual-hosted-transfer-v1' and not q['public'] and not q['gameplay']
assert m['id']==q['actual_artifact'] and m['name']==q['actual_name'] and m['size_in_bytes']==q['actual_outer_bytes'] and m['digest']=='sha256:'+q['actual_outer_sha256'] and not m['expired']
assert m['workflow_run']['id']==x['id']==y['run_id']==q['actual_run'] and y['id']==q['actual_stage_job'] and m['workflow_run']['head_sha']==x['head_sha']==q['actual_activation'] and y['status']=='completed' and y['conclusion']=='success'
# Parent run failed later on real movement fixture, not the actual validated materialization.
assert x['status']=='completed' and x['conclusion']=='failure'
print('EXACT PRIOR ACTUAL STAGE INDEPENDENT')
