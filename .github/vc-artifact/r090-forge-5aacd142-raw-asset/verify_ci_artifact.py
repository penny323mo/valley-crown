#!/usr/bin/env python3
"""Verify actual authenticated Actions metadata and exact downloaded outer zip."""
from pathlib import Path
import json,hashlib,stat,sys,zipfile
D=Path(__file__).resolve().parent
pin=json.loads((D/'asset-pins.json').read_text());a=pin['attestation']
run_path,job_path,artifact_path,outer,out=map(Path,sys.argv[1:6])
def row(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
run,job,artifact=[json.loads(p.read_text()) for p in (run_path,job_path,artifact_path)]
assert run['id']==a['run_id'] and run['head_sha']==a['activation_commit'] and run['head_branch']=='main' and run['status']=='completed' and run['conclusion']=='success'
assert run['repository']['full_name']=='penny323mo/valley-crown'
assert job['id']==a['job_id'] and job['run_id']==a['run_id'] and job['status']=='completed' and job['conclusion']=='success'
assert artifact['id']==a['artifact_id'] and artifact['name']==pin['artifact_name'] and artifact['workflow_run']['id']==a['run_id'] and artifact['workflow_run']['head_sha']==a['activation_commit']
assert artifact['expired'] is False and artifact['size_in_bytes']==a['outer']['bytes'] and artifact['digest']=='sha256:'+a['outer']['sha256']
assert row(outer.read_bytes())==a['outer']
assert not out.exists();out.mkdir()
with zipfile.ZipFile(outer) as z:
 assert len(z.infolist())==4 and set(z.namelist())=={'reference/reference.zip','reference/reference-audit.json','cache-application.json','pack-audit.json'} and z.testzip() is None
 for name,expected in [('reference/reference.zip',pin['archive']),('reference/reference-audit.json',a['candidate_audit']),('cache-application.json',a['cache_application']),('pack-audit.json',a['pack_audit'])]:
  data=z.read(name);assert row(data)==expected,name;(out/Path(name).name).write_bytes(data)
print(json.dumps({'scope':'actual successful pinned attested Actions input verified, still no upload','run':a['run_id'],'job':a['job_id'],'artifact':a['artifact_id'],'outer':a['outer'],'inner':pin['archive'],'audit':a['candidate_audit']},indent=2))
