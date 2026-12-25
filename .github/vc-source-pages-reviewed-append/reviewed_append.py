# Source Pages first reviewed append. Preflight and post-public checks only.
import concurrent.futures,hashlib,json,pathlib,sys,time,urllib.request,urllib.error
D=pathlib.Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(D.parent/'vc-source-pages-dry-run'))
import dry_run as d
H=lambda b:hashlib.sha256(b).hexdigest()
A=json.loads((D/'approved.json').read_text())
assert H((D/'approved.json').read_bytes())=='ff7d7f482299778e77aa38f1f67334018cbbe8f428272ba4f115600128be4ab6'
assert A['deploy'] is True and len(A['active_entries'])==1
E=A['active_entries'][0]; path=E['path']
def geturl(url,expect,missing=False):
 q=urllib.request.Request(url,headers={'Cache-Control':'no-cache','Accept-Encoding':'identity','User-Agent':'Valley Crown reviewed source Pages append'})
 try:
  with urllib.request.urlopen(q,timeout=30) as r:
   assert not missing and r.status==200 and r.geturl()==url and r.headers.get('Content-Encoding','identity')=='identity'
   b=r.read(expect['bytes']+1); assert len(b)==expect['bytes'] and H(b)==expect['sha256']
 except urllib.error.HTTPError as ex:
  if not missing or ex.code!=404 or ex.geturl()!=url:raise
def main():
 mode=sys.argv[1]; root=pathlib.Path(sys.argv[2]); out=pathlib.Path(sys.argv[3])
 d.source_check(root)
 baseline=json.loads((root/'release-history/PAGES_ARCHIVE_BASELINE.json').read_bytes())['files']
 assert len(baseline)==362 and sum(x['bytes'] for x in baseline.values())==990002448 and path not in baseline
 stubmeta={k:E[k] for k in ('bytes','sha256')}
 target=d.BASE+path
 expected=baseline|{path:stubmeta}
 assert sum(x['bytes'] for x in expected.values())==990003243<995000000
 if mode=='stage':
  geturl(d.P['public_stub_already_verified'],stubmeta)
  geturl(target,stubmeta,missing=True)
  d.main(root,out)
  assert d.snapshot(root/'site')==expected
  print('Reviewed append stage exact; no public deployment has occurred')
 elif mode=='published':
  out.mkdir(parents=True,exist_ok=False)
  for count in range(24):
   try:geturl(target,stubmeta); break
   except urllib.error.HTTPError as e:
    if e.code!=404:raise
    time.sleep(5)
  else:raise RuntimeError('New exact public stub not visible')
  actual={}
  with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
   for f in concurrent.futures.as_completed([ex.submit(d.live_one,k,v) for k,v in expected.items()]):
    k,v=f.result();actual[k]=v
  assert set(actual)==set(expected) and all({x:v[x] for x in ('bytes','sha256')}==expected[k] for k,v in actual.items())
  b=(json.dumps(actual,indent=2,sort_keys=True)+'\n').encode(); (out/'published-live-receipt.json').write_bytes(b)
  r={'all_362_historical_exact':True,'new_public_stub_exact':True,'actual_count':len(actual),'actual_bytes':sum(v['bytes'] for v in actual.values()),'live_receipt_sha256':H(b),'source_pin':d.P['source_commit'],'stub_path':path,'stub_sha256':E['sha256'],'prior_play_and_landing_unchanged':True,'same_origin_cold_save_browser_pending':True}
  (out/'published-append-receipt.json').write_text(json.dumps(r,indent=2,sort_keys=True)+'\n');print(json.dumps(r,indent=2))
 else:raise ValueError(mode)
if __name__=='__main__':main()
