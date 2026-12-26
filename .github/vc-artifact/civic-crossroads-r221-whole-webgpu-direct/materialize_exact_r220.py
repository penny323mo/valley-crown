"""Hosted only: exact actual R220 official site, no old game substitution."""
from pathlib import Path
import hashlib,json,io,zipfile,subprocess,sys,os
D=Path(__file__).resolve().parent;out=Path(sys.argv[1]);assert os.environ.get('GITHUB_ACTIONS')=='true' and not out.exists()
H=lambda b:hashlib.sha256(b).hexdigest();row=lambda b:{'bytes':len(b),'sha256':H(b)};J=lambda p:json.loads(p.read_bytes())
p=J(D/'actual-official-pin.json');a=J(D/'independent-actual-audit.json')
assert H((D/'actual-official-pin.json').read_bytes())=='d1becc3953a38b592519812aaa8ac999a913ab8b2aabdcaa13010d5ae856eb68' and H((D/'independent-actual-audit.json').read_bytes())==p['independentActualAuditSha256']
assert p['pckSha256']=='6d491d5b2422890645323725954c2ab9085f8ec10892bcd2cdca4267d84a8a79' and p['entryCount']==1751 and p['uidCount']==844 and p['actualNativeNonwoodAuthorityVerified'] and not p['publish'] and not p['actualNativeNewEngineSaveNamespaceVerified']
def gh(path):return subprocess.check_output(['gh','api','repos/penny323mo/valley-crown/'+path])
meta=json.loads(gh('actions/artifacts/'+str(p['artifactId'])));run=json.loads(gh('actions/runs/'+str(p['runId'])));job=json.loads(gh('actions/jobs/'+str(p['jobId'])))
assert meta['id']==p['artifactId'] and meta['name']==p['artifactName'] and not meta['expired'] and meta['size_in_bytes']==p['outerBytes'] and meta['digest']=='sha256:'+p['outerSha256']
assert meta['workflow_run']['id']==run['id']==job['run_id']==p['runId'] and job['id']==p['jobId'] and meta['workflow_run']['head_sha']==run['head_sha']==p['activation'] and job.get('head_sha') in (None,p['activation']) and run['status']==job['status']=='completed' and run['conclusion']==job['conclusion']=='success'
outer=gh('actions/artifacts/'+str(p['artifactId'])+'/zip');assert row(outer)==a['outer']
with zipfile.ZipFile(io.BytesIO(outer)) as z:
 assert z.testzip() is None and sorted(z.namelist())==['cache-application.json','pack-audit.json','reference/reference-audit.json','reference/reference.zip']
 b=z.read('reference/reference-audit.json');inner=z.read('reference/reference.zip');assert H(b)==p['referenceAuditSha256'] and row(inner)==a['inner'] and H(z.read('pack-audit.json'))==p['packAuditSha256'] and H(z.read('cache-application.json'))==p['cacheAuditSha256']
m=json.loads(b);assert m['source_overlay_binding']==p['sourceOverlayBinding'] and m['files']==a['files'] and m['pack']==a['pack'] and m['source_count']==1758 and m['ordinary_primary_shell']=='index-regional-royal.html' and m['ordinary_primary_args']==[] and not m['publish']
out.mkdir()
with zipfile.ZipFile(io.BytesIO(inner)) as z:
 assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))==60 and set(z.namelist())==set(m['files'])
 for n in z.namelist():
  q=Path(n);assert not q.is_absolute() and '..'not in q.parts;data=z.read(n);assert row(data)==m['files'][n];f=out/q;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(data)
assert row((out/'index.pck').read_bytes())==m['pack'];print('EXACT ACTUAL R220 site',p['pckSha256'])
