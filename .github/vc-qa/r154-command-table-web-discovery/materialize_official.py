"""Ephemeral CI only. Read actual artifact exact metadata and bytes, materialize only reviewed site."""
import sys, json, hashlib, io, zipfile, subprocess, os
from pathlib import Path
sha=lambda b:hashlib.sha256(b).hexdigest()
row=lambda b:{'bytes':len(b),'sha256':sha(b)}
pins=json.load(open(sys.argv[1]));dest=Path(sys.argv[2]);dest.mkdir(exist_ok=False)
assert pins['mode']=='command-table-discovery-and-continue' and pins['publish'] is False and pins['releaseReady'] is False
assert pins['newPin']['sourceCommit']=='d90ef7f46d98d9d497ec11cff293962f77b11280' and pins['newPin']['sourceTree']=='df909599979c9aa1ee352739ac68141a961350bf'
assert pins['newPin']['artifactId']==17879642878 and pins['newPin']['runId']==51865727659 and pins['newPin']['jobId']==160350895335 and pins['newPin']['activation']=='290522a4ad9632de85d96efdc354068fb05c4b14' and pins['newPin']['pckSha256']=='4f4d867d8a50aececdccdaba0bdc33306dec03d6421b82ffa3e2064f98e35d63'
assert pins['oldPin']['artifactId']==17876708892 and pins['oldPin']['pckSha256']=='bb0909263f1fe497677a009c4fdffa18100b2394e73e6d7f9375c87ffc8ac814'
assert sys.argv[3] in ('old','new')
arms=[(sys.argv[3],pins[sys.argv[3]+'Pin'])]
def gh(path):return subprocess.check_output(['gh','api',path])
for name,p in arms:
 assert p['pckSha256'] and p['referenceAuditSha256'] and p['packAuditSha256'] and p['cacheAuditSha256']
 repo='repos/penny323mo/valley-crown'
 metadata=json.loads(gh(repo+'/actions/artifacts/'+str(p['artifactId'])))
 run=json.loads(gh(repo+'/actions/runs/'+str(p['runId'])))
 job=json.loads(gh(repo+'/actions/jobs/'+str(p['jobId'])))
 assert metadata['id']==p['artifactId'] and metadata['name']==p['artifactName'] and not metadata['expired'] and metadata['size_in_bytes']==p['outerBytes'] and metadata['digest']=='sha256:'+p['outerSha256']
 assert metadata['workflow_run']['id']==run['id']==job['run_id']==p['runId'] and job['id']==p['jobId'] and metadata['workflow_run']['head_sha']==run['head_sha']==p['activation'] and job.get('head_sha') in (None,p['activation'])
 assert run['status']==job['status']=='completed' and run['conclusion']==job['conclusion']=='success'
 outer=gh(repo+'/actions/artifacts/'+str(p['artifactId'])+'/zip')
 assert row(outer)=={'bytes':p['outerBytes'],'sha256':p['outerSha256']}
 with zipfile.ZipFile(io.BytesIO(outer)) as z:
  assert z.testzip() is None and sorted(z.namelist())==['cache-application.json','pack-audit.json','reference/reference-audit.json','reference/reference.zip']
  bc=z.read('cache-application.json');bp=z.read('pack-audit.json');ba=z.read('reference/reference-audit.json');inner=z.read('reference/reference.zip')
 assert sha(bc)==p['cacheAuditSha256'] and sha(bp)==p['packAuditSha256'] and sha(ba)==p['referenceAuditSha256']
 a=json.loads(ba);assert a['source_commit']==p['sourceCommit'] and a['source_tree']==p['sourceTree'] and a['source_count']==p['sourceCount'] and a['entry_count']==p['entryCount'] and a['uid_count']==p['uidCount'] and a['scene_count']==p['sceneCount'] and not a['publish'] and not a['release_ready']
 assert a['pack']=={'bytes':p['pckBytes'],'sha256':p['pckSha256']} and a['archive']=={'bytes':p['innerBytes'],'sha256':p['innerSha256']} and a['archive']==row(inner)
 assert a['ordinary_primary_shell']=='index-regional-royal.html' and a['ordinary_primary_args']==[] and len(a['shells'])==p['shellCount'] and len(a['files'])==p['fileCount']
 root=dest/name;site=root/'site';site.mkdir(parents=True)
 with zipfile.ZipFile(io.BytesIO(inner)) as z:
  assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))==p['fileCount'] and set(z.namelist())==set(a['files'])
  for k in z.namelist():
   q=Path(k);assert not q.is_absolute() and '..' not in q.parts and not k.endswith('/')
   b=z.read(k);assert row(b)==a['files'][k],k
   f=site/k;f.parent.mkdir(exist_ok=True,parents=True);f.write_bytes(b)
 assert row((site/'index.pck').read_bytes())==a['pack']
 assert sha((site/'index.wasm').read_bytes())=='26b61ce95247012ab3dca3ff51e96d1cdbff44ee91a8c20a83e150afca83f1b6'
 for k,v in a['shells'].items():
  import re
  m=re.findall(r'const GODOT_CONFIG = (\{[^\r\n]*\});',(site/k).read_text());assert len(m)==1
  cfg=json.loads(m[0]);assert cfg['args']==v['args'] and cfg['persistentPaths']==[] and cfg['fileSizes']==v['fileSizes']
 (root/'reference-audit.json').write_bytes(ba)
 print('EXACT actual official arm',name,p['pckSha256'],p['artifactId'])
