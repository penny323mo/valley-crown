"""Artifact-only source Pages reconstruction proof. Never deploy, never write remotely."""
import concurrent.futures,hashlib,json,pathlib,re,subprocess,sys,time,urllib.parse,urllib.request
D=pathlib.Path(__file__).resolve().parent
P=json.loads((D/'pins.json').read_bytes());H=lambda b:hashlib.sha256(b).hexdigest()
assert P['schema']=='vc-source-pages-archive-dry-run-v1' and not P['deploy'] and not P['published']
ORIGIN='https://penny323mo.github.io';BASE=ORIGIN+'/valley-crown/'
def sha_file(f):
 h=hashlib.sha256();n=0
 with f.open('rb') as z:
  for b in iter(lambda:z.read(1024*1024),b''):h.update(b);n+=len(b)
 return {'bytes':n,'sha256':h.hexdigest()}
def safe(name):
 p=pathlib.PurePosixPath(name);assert name and not p.is_absolute() and '..' not in p.parts and p.as_posix()==name and '\\' not in name
 return name
def snapshot(site):
 assert site.is_dir() and not site.is_symlink()
 rows={}
 for f in site.rglob('*'):
  assert not f.is_symlink(),str(f)
  if f.is_file():rows[safe(f.relative_to(site).as_posix())]=sha_file(f)
 return rows
def git(root,*args):return subprocess.check_output(['git','-C',str(root),*args]).decode().strip()
def source_check(root):
 assert git(root,'rev-parse','HEAD')==P['source_commit'] and git(root,'rev-parse','HEAD^{tree}')==P['source_tree']
 for key,path in [('historical_workflow_sha256','.github/workflows/pages.yml'),('historical_restore_sha256','scripts/web_release_archive.py'),('historical_catalog_sha256','release-history/WEB_ARCHIVE_CATALOG.json'),('historical_baseline_sha256','release-history/PAGES_ARCHIVE_BASELINE.json')]:
  assert sha_file(root/path)['sha256']==P[key],path
def live_one(k,p):
 url=BASE+urllib.parse.quote(safe(k),safe='/')
 for retry in range(3):
  try:
   req=urllib.request.Request(url,headers={'User-Agent':'Valley Crown historical Pages byte audit','Cache-Control':'no-cache','Accept-Encoding':'identity'})
   h=hashlib.sha256();n=0
   with urllib.request.urlopen(req,timeout=90) as r:
    assert r.status==200 and r.geturl()==url and r.headers.get('Content-Encoding','identity')=='identity',(k,r.status,r.geturl())
    for b in iter(lambda:r.read(1024*1024),b''):
     n+=len(b);assert n<=p['bytes'],(k,n,p['bytes'])
     h.update(b)
   actual={'bytes':n,'sha256':h.hexdigest()};assert actual==p,(k,actual,p)
   return k,actual|{'status':200,'url':url,'attempt':retry+1}
  except (OSError,TimeoutError):
   if retry==2:raise
   time.sleep(1+retry*2)
def main(root,out):
 root=root.resolve();site=root/'site';source_check(root);assert not out.exists();out.mkdir()
 baseline=json.loads((root/'release-history/PAGES_ARCHIVE_BASELINE.json').read_bytes());expected=baseline['files']
 assert len(expected)==baseline['file_count']==P['old_count']==362 and sum(v['bytes'] for v in expected.values())==baseline['site_bytes']==P['old_bytes']==990002448
 for k,v in expected.items():safe(k);assert set(v)=={'bytes','sha256'} and v['bytes']>=0 and re.fullmatch('[a-f0-9]{64}',v['sha256'])
 before=snapshot(site);assert before==expected,{'missing':sorted(set(expected)-set(before)),'extra':sorted(set(before)-set(expected)),'changed':[k for k in expected if k in before and expected[k]!=before[k]]}
 actual={}
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
  fs={ex.submit(live_one,k,v):k for k,v in expected.items()}
  for f in concurrent.futures.as_completed(fs):
   k,row=f.result();actual[k]=row
   if len(actual)%30==0:print('LIVE_OLD_PATHS_EXACT',len(actual),flush=True)
 assert set(actual)==set(expected) and all({x:v[x] for x in ('bytes','sha256')}==expected[k] for k,v in actual.items())
 (out/'live-historical-receipt.json').write_text(json.dumps(actual,indent=2,sort_keys=True)+'\n')
 stub=(D/'stub.html').read_bytes();assert len(stub)==P['stub_bytes']==795 and H(stub)==P['stub_sha256']
 cfg=re.findall(rb'<script id="release-pin" type="application/json">(\{[^<>]*\})</script>',stub);assert len(cfg)==1 and json.loads(cfg[0])=={'bytes':51478100,'commit':'9bf9deff7566ff9dca95a2e78685de260e23d0d5','format':'vc-v1','mode':'guarded','sha256':'a66429cf01d25bbf3f12be7042549d907aa870a74a6e5564aa1f62ccda1532f4'}
 assert b'/valley-crown-play/shared/fead2d412ac9088e.js' in stub and b'sha256-/q0tQSrJCI4NeaXHP/eM46NmGa/XfOkZrxhKNc4WLO4=' in stub
 target=site/safe(P['stub_path']);assert P['stub_path'] not in before and not target.exists()
 total=P['old_bytes']+len(stub);assert total<P['cap']==995000000
 target.parent.mkdir(parents=True,exist_ok=False);target.write_bytes(stub)
 after=snapshot(site);assert set(after)==set(before)|{P['stub_path']} and all(after[k]==v for k,v in before.items()) and after[P['stub_path']]=={'bytes':len(stub),'sha256':H(stub)}
 assert len(after)==363 and sum(v['bytes'] for v in after.values())==total
 receipt={'scope':'artifact-only dry-run historical restore plus independent all362 public streamed checks and one local-only exact R028 stub addition. No deploy/new public page, no Pages permissions.','source_commit':P['source_commit'],'source_tree':P['source_tree'],'old_count':362,'old_bytes':P['old_bytes'],'all_previous_files_exact_on_disk_and_live':True,'all_live_receipt_sha256':sha_file(out/'live-historical-receipt.json')['sha256'],'new_count':363,'new_bytes':total,'new_stub_path':P['stub_path'],'new_stub_sha256':H(stub),'remaining_to_995MB':P['cap']-total,'same_origin_save_browser_pending':True,'public_deploy':False}
 (out/'dry-run-receipt.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
 print(json.dumps(receipt,indent=2),flush=True)
if __name__=='__main__':
 root=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2])
 if len(sys.argv)==4 and sys.argv[3]=='source-check':source_check(root)
 else:main(root,out)
