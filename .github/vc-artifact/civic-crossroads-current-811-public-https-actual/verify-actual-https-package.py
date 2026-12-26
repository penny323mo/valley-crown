#!/usr/bin/env python3
"""Verify source-only exact hosted HTTPS fixture after actual Pages deployment, no remote mutations."""
from pathlib import Path
import sys,hashlib,json,zipfile
D,O=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest();R=lambda b:{'bytes':len(b),'sha256':H(b)}
a=json.loads((D/'approved.json').read_bytes());assert a['schema']=='vc-actual-811-public-https-physical-warm-cold-private-qualification/1' and a['actual_pages_deploy_observed'] is True and a['private_test'] is True and a['public_deployment_new_write'] is False
p=a['actual_destination_pages'];r=json.loads((O/'pages-run.json').read_bytes());j=json.loads((O/'pages-job.json').read_bytes())
assert p['repo']=='penny323mo/valley-crown-webgpu' and r['id']==j['run_id']==p['run_id'] and j['id']==p['job_id'] and r['head_sha']==p['source_commit'] and r['status']==j['status']=='completed' and r['conclusion']==j['conclusion']=='success'
assert p['actual_page_url']=='https://penny323mo.github.io/valley-crown-webgpu/'
meta=json.loads((O/'public-preflight-meta.json').read_bytes());b=(O/'public-preflight.zip').read_bytes()
assert meta['id']==17936301062 and meta['workflow_run']['id']==52004882987 and meta['workflow_run']['head_sha']=='36b48034a423ac61144a375ce41a5225c18dfdac' and not meta['expired'] and meta['digest']=='sha256:1cd2716411cbc4b19fd3407852d07cdd385e46c6993266f0ae3ec01e6866ed26' and len(b)==4303980 and H(b)==meta['digest'][7:]
z=zipfile.ZipFile(O/'public-preflight.zip');assert z.testzip() is None
for n,f,h in [('public-mode-811/prospective-public-route-manifest.json','preflight-manifest.json','b6a916426316195a52abf369fbe81d8180c00257ba46d86c12fa608115414447'),('actual-final-811/actual-v3-ash-811-candidate-manifest.json','private-manifest.json','74855b8599d49c28931d5240d4a18914ffed17c3792897760b5955e8ca77b873')]:
 b=z.read(n);assert H(b)==h;(O/f).write_bytes(b)
assert H(z.read('actual/receipt.json'))=='71d6323f073a1b4f88d91cd1d1caff2ff0974350970a399edb23bd1b18a1addc'
m=json.loads((O/'preflight-manifest.json').read_bytes());rows=m['files'];assert len(rows)==811 and sum(x['bytes']for x in rows)==160031632
r=json.loads((O/'source-release.json').read_bytes());assert r['id']==498871504 and not r['draft'] and r['target_commitish']=='36b48034a423ac61144a375ce41a5225c18dfdac' and len(r['assets'])==1
x=r['assets'][0];b=(O/'public-release.zip').read_bytes();assert x['id']==948683902 and x['size']==len(b)==109823677 and x['digest']=='sha256:2c0c914191f8e3fb43fa88a62294c19e98aa4cf254eaf8fd3ac122b50313c42d' and H(b)==x['digest'][7:]
with zipfile.ZipFile(O/'public-release.zip') as q:
 assert q.testzip() is None and q.namelist()==[x['path']for x in rows]
 out=O/'package';assert not out.exists();out.mkdir()
 for x in rows:
  n=x['path'];assert Path(n).as_posix()==n and not n.startswith('/') and '..' not in Path(n).parts
  t=q.read(n);assert R(t)=={'bytes':x['bytes'],'sha256':x['sha256']}
  f=out/n;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(t)
print('Actual exact published ZIP and private preflight closure, independently checked actual Pages terminal metadata')
