"""Independent read-only verification of actual R4 hybrid capture screenshot provenance.
Usage: audit_actual_capture.py artifact.zip expected_outer_sha256 count [receipt output JSON]
Requires Pillow. Does not qualify gameplay independently; reports screenshot and tap evidence."""
import sys,hashlib,json,zipfile,io,base64
from pathlib import Path
from PIL import Image
H=lambda b:hashlib.sha256(b).hexdigest()
f=Path(sys.argv[1]);outer=sys.argv[2];n=int(sys.argv[3]);assert n==6
assert H(f.read_bytes())==outer
anchors={a['id']:a for a in json.loads((Path(__file__).parent/'anchors.json').read_text())}
with zipfile.ZipFile(f) as z:
 assert z.testzip() is None and len(set(z.namelist()))==len(z.namelist())
 raw=z.read('evidence/receipt.json');r=json.loads(raw);assert r['count']==n and r['mode']=='single' and r['actualPins']['new']['pckSha256']=='1ea09ecef0fbd397298a4b0e0ed08d7b6d86567c0bf24cb64d576555014377af'
 shots={x['file']:x for x in r['shots']};assert len(shots)==len(r['shots'])
 attempts={(x['generation'],x['captureId']):x for x in r['captureAttempts'] if x['status']=='captured'}
 qualified=[]
 # Preserve/audit original actual CDP bytes from failed unexpected geometry too.
 G={'viewport':[844,390],'dpr':3,'canvas':[2532,1170],'rect':[0,0,844,390],'visible':'visible'}
 for e in r['captureAttempts']:
  if e['status']=='captured':
   assert e['geometryBefore']==G and e['geometryAfter']==G
   assert e['beganMs']<=e['geometryBeforeBeganMs']<=e['geometryBeforeEndedMs']<=e['capturedAtMs']<=e['geometryAfterBeganMs']<=e['geometryAfterEndedMs']<=e['endedMs']
   if e['backend']=='CDP.Page.captureScreenshot-persistent-no-clip':
    assert e['attempt']==2 and (e.get('geometryAfterSessionAttach') or e.get('geometryExistingSession'))==G
    prior=next(x for x in r['captureAttempts'] if x['generation']==e['generation'] and x['captureId']==e['captureId'] and x['attempt']==1)
    assert prior['status']=='timeout' and prior['backend']=='Playwright.page.screenshot'
  if e['status'] in ('error','timeout') and e.get('rawFile'):
   b=z.read('evidence/'+e['rawFile']);im=Image.open(io.BytesIO(b));assert H(b)==e['rawSha256'] and len(b)==e['rawBytes'] and list(im.size)==e['rawDimensions'] and e['notUsedForTouch'] is True
 for s in shots.values():
  p=z.read('evidence/'+s['file']);assert H(p)==s['sha256'];css=Image.open(io.BytesIO(p)).convert('RGBA');assert css.size==(844,390)
  a=attempts[(s['generation'],s['captureId'])]
  assert a['backend']==s['backend'] and a['geometryBefore']==a['geometryAfter']==G
  assert s['geometrySource']=='same-capture-exact-post-RPC' and s['geometry']==a['geometryAfter'] and s['geometryAfterBeganMs']==a['geometryAfterBeganMs'] and s['geometryAfterEndedMs']==a['geometryAfterEndedMs'] and s['captureEndedMs']==a['endedMs']<=s['shotPreparedAtMs']
  if a['backend']=='Playwright.page.screenshot':assert a['parameters']=={'scale':'css','animations':'allow','timeout':a['timeoutMs']} and a['conversion']=='Playwright-actual-css-identity' and a['attempt']==1
  else:assert a['backend']=='CDP.Page.captureScreenshot-persistent-no-clip' and a['parameters']=={'format':'png','fromSurface':True,'captureBeyondViewport':False,'optimizeForSpeed':True} and a['attempt']==2
  assert a['rawSha256']==s['rawSha256'] and a['rawDimensions']==s['rawDimensions'] and a['conversion']==s['conversion'] and a['sha256']==s['sha256']
  if a['conversion'] in ('CDP-direct-css-identity','Playwright-actual-css-identity'):assert a['rawSha256']==s['sha256'] and a['rawFile']==s['rawFile']==None and a['rawDimensions']==[844,390] and a['rawBytes']==len(p)
  else:
   assert a['conversion']=='CDP-backing-3x3-box-average-round-nearest' and a['rawFile']==s['rawFile'] and a['rawDimensions']==[2532,1170]
   b=z.read('evidence/'+a['rawFile']);assert H(b)==a['rawSha256'] and len(b)==a['rawBytes'];im=Image.open(io.BytesIO(b)).convert('RGBA');assert im.size==(2532,1170)
   data=im.load();pix=css.load()
   for y in range(390):
    for x in range(844):
     got=tuple((sum(data[x*3+u,y*3+v][k] for u in range(3) for v in range(3))+4)//9 for k in range(4))
     assert pix[x,y]==got
  g=s['geometry'];assert g=={'viewport':[844,390],'dpr':3,'canvas':[2532,1170],'rect':[0,0,844,390],'visible':'visible'}
  if not s['anchorId']:assert not s['measurements'];continue
  ar=anchors[s['anchorId']];passes=[]
  assert len(s['measurements'])==len(ar['crops'])
  for c,claim in zip(ar['crops'],s['measurements']):
   b=base64.b64decode(c['pngBase64']);assert H(b)==c['sha256'];ref=Image.open(io.BytesIO(b)).convert('RGB');l,t,ri,bt=c['rect'];assert ref.size==(ri-l,bt-t) and claim['rect']==c['rect']; actual=css.crop((l,t,ri,bt)).convert('RGB')
   ds=[sum(abs(u-v) for u,v in zip(aa,bb)) for aa,bb in zip(actual.getdata(),ref.getdata())];M=sum(ds)/(3*len(ds));F=sum(d>66 for d in ds)/len(ds);passed=M<=(6 if ar['kind']=='web' else 12) and F<=(.08 if ar['kind']=='web' else .18)
   assert abs(M-claim['meanAbs'])<1e-10 and abs(F-claim['fractionOver22'])<1e-10 and passed==claim['pass'];passes.append(passed)
  if all(passes):qualified.append(s['file'])
 for action in r['actions']:
  s=shots[action['currentActualScreenshot']];ar=anchors[action['id']];assert s['file'] in qualified and s['anchorId']==action['id'] and s['sha256']==action['currentActualSha256'] and action['point']==ar['point'] and action['rect']==ar['buttonRect']
  assert 0<=action['tappedAtMs']-s['capturedAtMs']<=10000 and action['captureId']==s['captureId']
  assert s['shotPreparedAtMs']<=action['tappedAtMs']<=action['rawTouchReturnedAtMs']
 spent=set();last_by={}
 for row in r.get('staleCaptureSuperseded',[]):
  assert row['staleNeverTapped'] and row['observedAgeMs']>10000 and 1<=row['ordinal']<=2
  stale=shots[row['staleFile']];replacement=shots.get(row.get('replacementFile'))
  assert stale['sha256']==row['staleSha256'] and stale['captureId']==row['staleCaptureId'] and stale['generation']==row['generation'] and stale['anchorId']==row['id'] and row['staleFile'] in qualified
  assert row['staleFile'] not in {x['currentActualScreenshot'] for x in r['actions']} and row['staleFile'] not in spent;spent.add(row['staleFile'])
  if replacement:
   assert replacement['anchorId']==stale['anchorId'] and replacement['generation']==stale['generation'] and replacement['sha256']==row['replacementSha256'] and replacement['captureId']==row['replacementCaptureId']>stale['captureId'] and replacement['capturedAtMs']==row['replacementCapturedAtMs']>stale['capturedAtMs'] and row['replacementFile'] in qualified
  else:assert not r['coreComplete']
  if row['ordinal']==2:assert last_by.get((row['id'],row['generation']))==row['staleFile']
  last_by[(row['id'],row['generation'])]=row.get('replacementFile')
 result={'scope':'independent genuine Playwright/CDP persistent no-clip screenshot source, deterministic CSS conversion, exact anchor and raw tap linkage only; not gameplay or release qualification','count':n,'outer_sha256':outer,'actual_receipt_sha256':H(raw),'shot_count':len(shots),'strict_anchor_shots':len(qualified),'raw_actions':len(r['actions']),'playwright_captures':sum(e['status']=='captured' and e['backend']=='Playwright.page.screenshot' for e in r['captureAttempts']),'direct_persistent_captures':sum(e['status']=='captured' and e['backend']=='CDP.Page.captureScreenshot-persistent-no-clip' for e in r['captureAttempts']),'browser_core_claim_from_receipt':r['coreComplete'],'browser_errors':r['errors'],'failure':r.get('failure')}
 out=json.dumps(result,indent=2)+'\n';print(out,end='')
 if len(sys.argv)>4:Path(sys.argv[4]).write_text(out)
