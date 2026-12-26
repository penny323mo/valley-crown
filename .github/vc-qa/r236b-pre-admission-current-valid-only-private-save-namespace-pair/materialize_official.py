"""Ephemeral CI only. Read actual artifact exact metadata and bytes, materialize only reviewed site."""
import sys, json, hashlib, io, zipfile, subprocess, os
from pathlib import Path
sha=lambda b:hashlib.sha256(b).hexdigest()
row=lambda b:{'bytes':len(b),'sha256':sha(b)}
pins=json.load(open(sys.argv[1]));dest=Path(sys.argv[2]);dest.mkdir(exist_ok=False)
assert pins['mode']=='r236-pre-admission-actual-current-same-origin-valid-save-namespace' and not pins['publish'] and not pins['releaseReady']
assert pins['oldPin']['pckSha256']=='2b5f12a314c2c086978906d7183bf3716d421a28a3fcf1c60b8e6b3612ae9b9f'
assert pins['newPin']['sourceOverlayBinding']['overlay_rows']['frontier_realm_save_slot.gd']['new_sha256']=='da132b6f3917a1201a1cc94616b3cf2ae7284535ca302eee8edce7b7f94f5ef9' and pins['newPin']['actualPrivatePreAdmissionExportCandidateOnly'] and not pins['newPin']['actualNativeExternalDrawHeadlessModelColdParityVerified'] and pins['actual_native_headless_cold_pending'] and pins['newPin']['entryCount']==1753 and pins['newPin']['uidCount']==845 and not pins['newPin']['actualCurrentNewEngineBrowserNamespaceVerified']
arms=[('legacy',pins['oldPin']),('candidate',pins['newPin'])]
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
 a=json.loads(ba);assert a['source_commit']==p['sourceCommit'] and a['source_tree']==p['sourceTree'] and a['source_count']==(1756 if name=='legacy' else 1760) and a['entry_count']==p['entryCount'] and a['uid_count']==p['uidCount'] and a['scene_count']==p['sceneCount'] and not a['publish'] and not a['release_ready']
 if name=='candidate':assert a['source_overlay_binding']==p['sourceOverlayBinding']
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
