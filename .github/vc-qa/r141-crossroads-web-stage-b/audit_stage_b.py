"""Independently audit actual Stage B two-official-artifact compatibility + untouched raw V2 identity.
No raw saved data exported, no public or physical claim."""
import json,hashlib,zipfile,sys,subprocess
from pathlib import Path
D=Path(__file__).resolve().parent
assert len(sys.argv)==7,'actual artifact zip, run-meta, job-meta, artifact-meta, exact activation, output proof'
zpath,runpath,jobpath,metapath=map(Path,sys.argv[1:5]);activation=sys.argv[5];out=Path(sys.argv[6]);assert not out.exists()
H=lambda b:hashlib.sha256(b).hexdigest();J=lambda p:json.loads(p.read_bytes())
cfg=J(D/'actual-admission-config.json');run=J(runpath);job=J(jobpath);m=J(metapath)
assert run['id']==job['run_id']==m['workflow_run']['id'] and run.get('head_sha',activation)==m['workflow_run']['head_sha']==activation and run['status']==job['status']=='completed' and run['conclusion']==job['conclusion']=='success' and m['name']=='civic-r141-private-warden-stage-b-2p-actual-NOT-PUBLIC' and not m['expired']
outer=zpath.read_bytes();assert len(outer)==m['size_in_bytes'] and H(outer)==m['digest'][7:]
cap=json.loads(subprocess.check_output([sys.executable,str(D/'audit_actual_capture.py'),str(zpath),H(outer),'2']))
with zipfile.ZipFile(zpath) as z:
 rb=z.read('evidence/receipt.json');r=json.loads(rb)
 assert not any(any(x in k.lower() for x in ('leveldb','profile','.pck','.wasm','raw-save')) for k in z.namelist())
 assert z.read('docker-process.exit').strip()==b'0'
 assert cap['actual_receipt_sha256']==H(rb) and cap['browser_core_claim_from_receipt'] and not cap['browser_errors'] and not cap['failure'] and cap['strict_anchor_shots']==cap['shot_count']
 assert r['mode']=='same-v2-compatibility' and r['count']==2 and r['coreComplete'] and not r['errors'] and not r.get('failure') and r['genuineR139RawSavePreserved'] and r['sameDisposableOriginProfile'] and not r['rawSaveExported'] and not r['publication'] and not r['releaseReady']
 assert r['actualPins']=={'old':cfg['oldPin'],'new':cfg['newPin']}
 sequence=[(1,'r139'),(2,'r139'),(3,'r141')];assert [(x['generation'],x['arm']) for x in r['activeArtifacts']]==sequence and [(x['generation'],x['arm']) for x in r['coldClosures']]==sequence
 refdir={'r139':D.parent/'recovery-r139-crossroads-official-ci-actual-stream','r141':D.parent/'recovery-r141-crossroads-official-ci-actual-stream'}
 official={}
 for arm,d in refdir.items():
  pin=cfg['oldPin'] if arm=='r139' else cfg['newPin'];b=(d/'reference-audit.json').read_bytes();assert H(b)==pin['referenceAuditSha256'];official[arm]=json.loads(b)
 for x in r['activeArtifacts']:
  p=cfg['oldPin'] if x['arm']=='r139' else cfg['newPin'];assert x['version']==2 and x['sourceCommit']==p['sourceCommit'] and x['pckSha256']==p['pckSha256']
  for name in ('index.pck','index.wasm','index.js','index-regional-royal.html'):
   pkey='pckSha256' if name=='index.pck' else None
   rows=[q for q in r['streams'] if q['generation']==x['generation'] and q['file']==name and q['complete']]
   expected_file=official[x['arm']]['files'][name];assert rows and all(q['bytes']==expected_file['bytes'] and q['sha256']==expected_file['sha256'] for q in rows)
   if pkey:assert any(q['sha256']==p[pkey] and q['bytes']==p['pckBytes'] for q in rows)
   assert any(q['generation']==x['generation'] and q['url']=='http://127.0.0.1:46327/'+name and q['status']==200 for q in r['network'])
 assert all(x['error']=='net::ERR_ABORTED' and x['url'] in ('http://127.0.0.1:46327/index.wasm','http://127.0.0.1:46327/index.pck') for x in r['expectedAbortReports'])
 g=r['genuineR139Save'];typed=g['typed'];assert g['source']==cfg['oldPin']['sourceCommit'] and g['pckSha256']==cfg['oldPin']['pckSha256'] and g['generation']==1 and g['rawStoredInMemoryOnly'] and g['fromActualRawConfirm'] and g['storageBytes']==typed['storageBytes'] and g['storageSha256']==typed['storageSha256'] and typed['version']==2 and typed['count']==2 and typed['ticks']>0
 labels=['before actual version 2 New','actual Cancel v2 preserved all prior keys','first actual v2 confirmed save','cold R139 before Continue bytes exact','cold R139 Continue paused bytes exact','R139 resumed without Save bytes exact','cold R141 before Continue same genuine R139 bytes','cold R141 Continue paused bytes exact','R141 resumed without Save bytes exact']
 assert [x['label'] for x in r['storage']]==labels
 for i,s in enumerate(r['storage']):
  assert s['oldCivicSha256']=='06ef361d633faccac5a66fab11906dec2471b450dd8be3b9232c0f9c57b027b5' and s['sessionEmpty'] and s['indexedDBEmpty'] and s['otherKeys']==[]
  assert s['versions']==({} if i<2 else {'2':typed})
 assert [x['label'] for x in r['rawReadbacks']]==labels[3:] and [x['generation'] for x in r['rawReadbacks']]==[2,2,2,3,3,3]
 for x in r['rawReadbacks']:
  assert x['rawByteIdentity'] and x['typedIdentity'] and x['storageBytes']==typed['storageBytes'] and x['storageSha256']==typed['storageSha256'] and all(x[k]==typed[k] for k in ('focus','zoom','modelIdentity','mapIdentity','ticks'))
 expected=['primary','civic','crossroads','new2','pause','saveFresh','cancel','saveFresh','confirm','primary','civic','crossroads','continue2','resume','primary','civic','crossroads','continue2','resume']
 assert [a['id'] for a in r['actions']]==expected and sum(a['id']=='confirm' for a in r['actions'])==1
 assert [x['label'] for x in r['fieldCaptures']]==['fresh-v2-opening-pause','R139 actual resumed field baseline','R141 actual resumed field candidate'] and [x['generation'] for x in r['fieldCaptures']]==[1,2,3]
 by={s['file']:s for s in r['shots']}
 for f in r['fieldCaptures']:assert H(z.read('evidence/'+f['file']))==f['sha256']==by[f['file']]['sha256']
 result={'status':'ACTUAL_PRIVATE_R141_STAGE_B_SAME_R139_V2_ACCEPTANCE_CORE_PASS','actual_run':run['id'],'actual_job':job['id'],'actual_artifact':m['id'],'actual_artifact_sha256':H(outer),'actual_receipt_sha256':H(rb),'capture_audit':cap,'genuineR139TypedSave':typed,'allSixActualRawByteIdentity':True,'noCandidateSave':True,'sameDisposableProfile':True,'fieldCaptures':r['fieldCaptures'],'rootMatchedVisualReviewPending':True,'publicQualification':False,'physicalIphoneClaim':False,'allPlayerMatrixQualified':False}
 out.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
print(H(out.read_bytes()))
