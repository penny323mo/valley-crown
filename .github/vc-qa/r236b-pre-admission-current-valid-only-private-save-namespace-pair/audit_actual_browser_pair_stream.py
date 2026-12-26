"""Independent actual browser receipt + exact ZIP + real original screenshots. No engine."""
from pathlib import Path
import hashlib,json,sys,zipfile,io,subprocess,shutil
from PIL import Image
D=Path(__file__).resolve().parent;O=Path(sys.argv[1]);config=json.loads(Path(sys.argv[2]).read_bytes())
H=lambda b:hashlib.sha256(b).hexdigest();J=lambda p:json.loads(p.read_bytes())
meta=J(O/'artifact-meta.json');run=J(O/'run-meta.json');job=J(O/'job-meta.json')
assert meta['workflow_run']['head_sha']==sys.argv[3] and meta['workflow_run']['id']==run['id']==job['run_id'] and run['status']==job['status']=='completed' and meta['name']=='r236b-pre-admission-current-valid-only-private-same-origin-save-namespace-actual-not-public'
raw=sys.stdin.buffer.read(meta['size_in_bytes']+1);assert len(raw)==meta['size_in_bytes'] and H(raw)==meta['digest'][7:]
with zipfile.ZipFile(io.BytesIO(raw)) as z:
 assert z.testzip() is None and len(set(z.namelist()))==len(z.namelist()) and all(not n.startswith('/') and '..'not in n.split('/') for n in z.namelist())
 files=z.namelist()
 def get(n):
  m=[x for x in files if x==n or x.endswith('/'+n)];assert len(m)==1,(n,m);return z.read(m[0])
 out={'schema':'vc-r236-pre-admission-independent-actual-current-valid-browser-namespace-pair-v1','actual_artifact_id':meta['id'],'actual_job_id':job['id'],'actual_run_id':run['id'],'actual_activation':meta['workflow_run']['head_sha'],'actual_artifact_sha256':H(raw),'actual_artifact_bytes':len(raw),'actual_job_conclusion':job['conclusion'],'actual_original_crc_exact':True,'actual_browser_namespace_verified':False,'actual_invalid_visual_review_pending':True,'public':False}
 if any(x.endswith('evidence/receipt.json') for x in files):
  rb=get('evidence/receipt.json');r=json.loads(rb);assert r['actualPins']=={'old':config['oldPin'],'new':config['newPin']} and r['mode']=='r236-pre-admission-actual-current-same-origin-valid-save-namespace' and r['count']==4
  out['actual_receipt_sha256']=H(rb);out['actual_errors']=r.get('errors',[]);out['actual_failure']=r.get('failure')
  shots={}
  for s in r['shots']:
   b=get('evidence/'+s['file']);assert H(b)==s['sha256'];im=Image.open(io.BytesIO(b));im.load();assert im.size==(844,390)
   shots[s['file']]=s
  anchors=J(D/'anchors.json');ids={a['id']:a for a in anchors}
  for a in r['actions']:
   s=shots[a['currentActualScreenshot']];ref=ids[a['id']]
   assert a['captureId']==s['captureId'] and a['currentActualSha256']==s['sha256'] and a['referenceScreenshotSha256']==ref['sourceSha256'] and a['point']==ref['point'] and a['rect']==ref['buttonRect'] and s['anchorId']==a['id'] and all(x['pass'] for x in s['measurements']) and 0<=a['tappedAtMs']-s['capturedAtMs']<=10000
   l,t,rr,b=a['rect'];assert rr-l>=44 and b-t>=44 and l<=a['point'][0]<rr and t<=a['point'][1]<b
  out['actual_raw_actions']=len(r['actions']);out['actual_screenshots']={k:v['sha256'] for k,v in shots.items()}
  old=config['genuineNativeOldV1']['4']['sha256'];other=config['genuineBrowserPriorSaves']['4'];legacy={1:old,2:other[0]['sha256'],3:other[1]['sha256']}
  for s in r['storage']:
   assert s['allLegacyExact'] and s['sessionEmpty'] and s['indexedDBEmpty'] and all(s['versions'][str(v)]['storageSha256']==sha for v,sha in legacy.items())
  out['actual_storage_observations']=len(r['storage']);out['all_observed_legacy_slots_exact']=bool(r['storage'])
  c=r.get('genuineNamespaceConfirmed')
  if c:
   b=get('evidence/'+c['file']);assert H(b)==c['sha256'] and len(b)==c['bytes']
   script="let b=require('fs').readFileSync(0,'utf8');let m=require("+json.dumps(str(D/'crossroads-slot-inspect.cjs'))+");for(let v of [1,2]){let x=false;try{m.inspectVersion(b,4,v)}catch(e){x=true}if(!x)throw Error('wrong wire accepted')}console.log(JSON.stringify(m.inspectVersion(b,4,3)))"
   typed=json.loads(subprocess.check_output(['node','-e',script],input=b));assert typed==c['typed'] and typed['storageSha256']==c['sha256'] and typed['storageSha256']!=legacy[3] and typed['ticks']>0
   assert all(s['newTyped'] is None or s['newTyped']==typed for s in r['storage']);out['actual_new_typed_sha256']=H(b)
  if job['conclusion']=='success':
   assert r['coreComplete'] and r['actualSameOriginOldNewOldExact'] and r['actualCoreNamespaceCold'] and r['actualCurrentMalformedNamespaceNotTested'] and r['actualNativeModelColdAdmissionPending'] and not r.get('invalidHalfAttemptExactStorage') and not r['errors']
   assert c and all(s['newTyped']==typed for s in r['storage'] if s['label'] in ['actual new namespace cold chosen exact','actual new namespace resume no rewrite'])
   modes=[x['routeMode'] for x in r['activeArtifacts']];assert modes==['legacy','legacy','new','new','legacy','optout']
   assert [x['routeMode'] for x in r['coldClosures']]==modes
   labels=['exact prior genuine old V1 V2 V3 and Civic','actual-original-legacy-v3 before cold','actual-original-legacy-v3 exact legacy selected paused','actual-original-legacy-v3 no rewrite','new namespace initially absent despite legacy slots','new namespace Cancel changes no old or new','actual namespaced confirmed typed V3','new namespace cold before Continue','actual new namespace cold chosen exact','actual new namespace resume no rewrite','actual-original-legacy-after-new before cold','actual-original-legacy-after-new exact legacy selected paused','actual-original-legacy-after-new no rewrite','actual-candidate-optout-after-new before cold','actual-candidate-optout-after-new exact legacy selected paused','actual-candidate-optout-after-new no rewrite']
   assert [x['label'] for x in r['storage']]==labels and all(x['newTyped'] is None for x in r['storage'][:6]) and all(x['newTyped']==typed for x in r['storage'][6:])
   desc={'value':'vc-three-v1','writable':False,'configurable':False}
   for m in r['namespaceModes']:
    expected=desc if m['routeMode']=='new' else None
    assert m['observed']=={'global':expected,'host':expected,'explicitDisabledBridge':True}
   ids=[x['id'] for x in r['actions']];assert ids.count('confirm4')==1 and ids.count('cancel4')==1 and ids.count('continueThree4')==3 and ids.count('continue4')==1
   assert [m['routeMode'] for m in r['namespaceModes']]==modes[1:] and all(m['observed']['explicitDisabledBridge'] is True for m in r['namespaceModes'])
   for g,a in enumerate(r['activeArtifacts'],1):
    assert a['generation']==g
    if g==1:assert a['fixtureAdmissionOnly'] and a['noGameplayLoad'];continue
    pin=config['oldPin'] if a['routeMode']=='legacy' else config['newPin']
    assert a['pckSha256']==pin['pckSha256'] and any(x['generation']==g and x['file']=='index.pck' and x['sha256']==pin['pckSha256'] and x['bytes']==pin['pckBytes'] and x['complete'] for x in r['streams'])
   out['actual_browser_namespace_verified']=True;out['actual_current_pck_valid_namespace_cold_verified']=True;out['actual_native_headless_model_cold_admission_pending']=True;out['actual_current_malformed_not_tested']=True;out['root_visual_review_pending']=True
  (O/'actual-receipt.json').write_bytes(rb)
  for n,s in shots.items():
   if any(x in n for x in ('actual-original-legacy-v3-actual-resumed','actual-new-namespace-resumed','actual-original-legacy-after-new-actual-resumed','actual-candidate-optout-after-new-actual-resumed','invalid-namespace-save-result','new-namespace-no-old-continue')):
    b=get('evidence/'+n)
    if shutil.disk_usage(O).free-len(b)>1395864371:(O/n).write_bytes(b)
 (O/'independent-browser-namespace-pair.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
 print(H((O/'independent-browser-namespace-pair.json').read_bytes()),out['actual_browser_namespace_verified'])
