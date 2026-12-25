"""Read-only independent actual public 4P smoke artifact audit; human screenshot review still required."""
from pathlib import Path
import base64,hashlib,io,json,math,sys,zipfile
from PIL import Image
assert len(sys.argv)==8,'actual-deployment-pin.json run-meta.json job-meta.json artifact-meta.json actual.zip expected-smoke-activation expected-smoke-run'
pinp,runp,jobp,metap,zp=map(Path,sys.argv[1:6]);activation=sys.argv[6];runid=int(sys.argv[7])
H=lambda b:hashlib.sha256(b).hexdigest();J=lambda p:json.loads(p.read_bytes());D=Path(__file__).resolve().parent
pin,r,j,m=map(J,[pinp,runp,jobp,metap]);exp=J(D/'expected.json');assert all(pin[k]==v for k,v in exp.items())
assert pin['actual_publication_verified'] and pin['exact_prior387_preserved'] and not pin['browser_verified']
assert r['id']==j['run_id']==m['workflow_run']['id']==runid and r['head_sha']==m['workflow_run']['head_sha']==activation and r['head_branch']==m['workflow_run']['head_branch']=='main' and r['event']=='push' and r['status']=='completed' and r['conclusion']=='success' and j['status']=='completed' and j['conclusion']=='success'
assert j['name']=='actual-web' and any(x['name']=='Actual anonymous public HTTPS route and 4P raw New Pause Resume' and x['conclusion']=='success' for x in j['steps'])
assert m['name']=='civic-r137-public-fresh-4p-actual-smoke' and not m['expired']
raw=zp.read_bytes();assert len(raw)==m['size_in_bytes'] and H(raw)==m['digest'].removeprefix('sha256:')
with zipfile.ZipFile(io.BytesIO(raw)) as z:
 assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
 assert all(not Path(k).is_absolute() and '..' not in Path(k).parts and not any(x in k.lower() for x in ('profile','leveldb','.pck','.wasm')) for k in z.namelist())
 assert sum(x.file_size for x in z.infolist())<25*1024*1024
 files={k:z.read(k) for k in z.namelist() if not k.endswith('/')}
def look(name):
 values=[v for k,v in files.items() if k==name or k.endswith('/'+name)];assert len(values)==1,name;return values[0]
rb=look('receipt.json');v=json.loads(rb)
assert v['scope']=='R137 actual public immutable fresh 4P Crossroads New/Pause/Resume raw smoke, no save/cold/paid/physical claim' and v['profileMode']=='fresh-disposable-no-seed'
assert v['sourceCommit']==pin['source_commit'] and v['sourceTree']==pin['source_tree'] and v['route']==pin['public_url'] and v['pack']==pin['pack'] and v['tag']==pin['tag'] and v['actualDeploymentPinSha256']==H(pinp.read_bytes())
assert v['networkVerified'] and v['openingPauseVerified'] and v['resumeVerified'] and v['coreComplete'] and v['actualPublicBrowserVerified'] and not v['errors'] and not v.get('failure')
assert not v['publicSaveClaim'] and not v['paidUIClaim'] and not v['physicalIphoneClaim']
assert v['environment']['viewport']==[844,390] and v['environment']['dpr']==3 and v['environment']['chromiumBinarySha256']=='051958040909e20447c5eecd2309516b6004ff2581da5827a8d5d0024f26ce1a' and v['environment']['node']=='v24.24.0'
assert look('node.txt').strip().decode()==v['environment']['node'] and 'not found' not in look('vc-browser-ldd.txt').decode()
engine={pin['origin']+pin['engine_base']+k:x for k,x in pin['engine'].items()};wasm=pin['origin']+pin['engine_base']+'.wasm'
expected={pin['public_url']:{'bytes':pin['launcher_bytes'],'sha256':pin['launcher_sha256']},pin['loader_url']:{'bytes':pin['loader_bytes'],'sha256':pin['loader_sha256']},pin['raw_url']:pin['pack'],pin['manifest']['url']:pin['manifest'],**engine}
large={pin['raw_url'],wasm};cors={pin['raw_url'],pin['manifest']['url']}
for k,x in expected.items():
 rows=[y for y in v['responses'] if y['url']==k];assert rows
 assert all(y['status']==200 and not y['fromServiceWorker'] and y['method']=='GET' and not y.get('verificationError') for y in rows)
 if k in large:assert all(y['originalMetadataVerified'] for y in rows)
 else:assert all(y['verified'] and y['bytes']==x['bytes'] and y['sha256']==x['sha256'] for y in rows)
 if k in cors:assert all(y['anonymousCors'] and y['headers']['access-control-allow-origin']=='*' for y in rows)
for y in v['requests']:assert y['url'] in expected or y['url'].startswith(('blob:','data:')) or y['url']==pin['origin']+'/favicon.ico'
for y in v['expectedAbortReports']:assert y['url'] in large and y['error']=='net::ERR_ABORTED'
read={x['url']:x for x in v['browserNativeReadback']};assert len(read)==3 and set(read)==large|{pin['manifest']['url']}
for k,x in read.items():assert x['secure'] and x['status']==200 and x['bytes']==expected[k]['bytes'] and x['sha256']==expected[k]['sha256'] and x['type']==('cors' if k in cors else 'basic')
ap=D/'fresh-anchors.json';assert H(ap.read_bytes())==v['anchorsSha256']=='11187709bed3f6d8c4cf39d1ef82997124bac367f45683c5e9ab51644386b3e4';anchors={x['id']:x for x in J(ap)['anchors']}
def measure(im,crop):
 cb=base64.b64decode(crop['pngBase64']);assert H(cb)==crop['sha256'];ref=Image.open(io.BytesIO(cb)).convert('RGB');a=im.crop(tuple(crop['rect'])).convert('RGB');assert a.size==ref.size
 d=[sum(abs(x-y) for x,y in zip(u,v)) for u,v in zip(a.getdata(),ref.getdata())];return sum(d)/(3*len(d)),sum(x>66 for x in d)/len(d)
rows=v['shots'];assert [x['id'] for x in rows]==['primary','civic','crossroads','new4','pause','resume','pause']
assert [x['label'] for x in rows]==['primary','civic','crossroads','new4','fresh-opening-pause','actual-paused-menu','actual-resumed-field']
assert set(x.rsplit('/',1)[-1] for x in files if x.endswith('.png'))=={x['file'] for x in rows}
caps={}
for x in v['captureAttempts']:
 arr=caps.setdefault(x['captureId'],[]);assert x['attempt']==len(arr)+1<=3 and 1000<=x['timeoutMs']<=45000 and x['endedMs']>=x['beganMs']
 if arr:assert arr[-1]['status']=='timeout' and x['beganMs']>=arr[-1]['endedMs'] and x['id']==arr[-1]['id']
 if x['status']=='timeout':assert 'TimeoutError: page.screenshot' in x['error']
 else:assert x['status']=='captured'
 arr.append(x)
assert all(x[-1]['status']=='captured' for x in caps.values())
by={}
for i,x in enumerate(rows,1):
 fn=x['file'];assert fn==f'{i:02d}-{x["label"]}.png'
 b=look(fn);assert H(b)==x['sha256'];im=Image.open(io.BytesIO(b));assert im.format=='PNG' and im.size==(844,390);im.load();a=anchors[x['id']]
 cap=caps[x['captureId']][-1];assert cap['id']==x['id'] and cap['sha256']==x['sha256'] and cap['endedMs']==x['capturedAtMs']
 assert len(x['measurements'])==len(a['crops'])
 for mm,cc in zip(x['measurements'],a['crops']):
  mean,frac=measure(im,cc);assert mm['rect']==cc['rect'] and math.isclose(mean,mm['meanAbs'],abs_tol=1e-9) and math.isclose(frac,mm['fractionOver22'],abs_tol=1e-9) and mm['pass'] and mean<=6 and frac<=.08
 s=x['state'];assert s['viewport']==[844,390] and s['canvas']==[2532,1170] and s['rect']==[0,0,844,390] and s['dpr']==3 and s['secure'] and s['visible']=='visible' and not s['hidden']
 assert all(s[k]==[] for k in ('local','session','idb','observers'))
 by[fn]=x
assert len(set(x['captureId'] for x in rows))==7
assert [x['id'] for x in v['actions']]==['primary','civic','crossroads','new4','pause','resume']
assert [x['file'] for x in v['actions']]==[x['file'] for x in rows[:6]]
for act in v['actions']:
 x=by[act['file']];a=anchors[act['id']]
 assert act['id']==x['id'] and act['sha256']==x['sha256'] and act['captureId']==x['captureId'] and act['capturedAtMs']==x['capturedAtMs'] and 0<=act['tappedAtMs']-x['capturedAtMs']<=10000
 assert act['point']==a['point'] and act['rect']==a['buttonRect'] and act['referenceScreenshotSha256']==a['sourceSha256']
 l,t,rr,bb=act['rect'];xx,yy=act['point'];assert rr-l>=44 and bb-t>=44 and l<=xx<rr and t<=yy<bb
assert [x['label'] for x in v['storage']]==['initial fresh empty storage']+[x['label'] for x in rows]+['actual final fresh no-save storage'] and all(all(x[k]==[] for k in ('local','session','indexedDB','observers')) for x in v['storage'])
print(json.dumps({'actualHostedPublicRawCorePass':True,'rootVisualReviewPending':True,'scope':'4P Crossroads actual public default ordinary 844x390 DPR3, fresh no save, New/Pause/Resume only','sourceCommit':pin['source_commit'],'rawPack':pin['pack'],'tag':pin['tag'],'publicRoute':pin['public_url'],'actualPagesRun':pin['pages_run'],'actualBrowserRun':runid,'actualBrowserJob':j['id'],'actualBrowserArtifact':m['id'],'actualBrowserArtifactSHA256':H(raw),'actualReceiptSHA256':H(rb),'actualDeploymentPinSHA256':H(pinp.read_bytes()),'actualRawActions':len(v['actions']),'actualFreshStorageChecks':len(v['storage']),'screenshots':[{'file':x['file'],'sha256':x['sha256'],'label':x['label']} for x in rows],'paidClaim':False,'coldSaveClaim':False,'physicalIphoneClaim':False},indent=2))
