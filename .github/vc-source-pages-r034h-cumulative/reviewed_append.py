import base64,concurrent.futures,hashlib,json,pathlib,re,sys,time,urllib.request,urllib.error,urllib.parse
D=pathlib.Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(D.parent/'vc-source-pages-dry-run'))
import dry_run as d
H=lambda b:hashlib.sha256(b).hexdigest()
A=json.loads((D/'approved.json').read_bytes())
assert H((D/'approved.json').read_bytes())=='86c99699ede0d4beb43e9a7c7d828cf008853c5b18d96e7203c62b20a9b34c23'
assert A['deploy'] and A['schema']=='vc-source-pages-r034h-cumulative-public-append-v1'
assert A['previous_public_receipt_sha256']=='4c3b6754fdc974c2a84baed947596d103038d9e919849dab83e123f98b137829'
assert A['previous_public_live_sha256']=='908c5d8891c17d1646c3c7d3c0ffa169931d77f50b255ced6f51da9c993b2f55'
for p,v in A['payload_files'].items():assert d.sha_file(D/p)==v
OLD,LOADER,STUB=A['active_entries']; meta=lambda x:{k:x[k] for k in ('bytes','sha256')}
assert OLD=={'path':d.P['stub_path'],'bytes':795,'sha256':d.P['stub_sha256']}
assert LOADER=={'path':'shared/5b91e4b08b1336e6.js','bytes':8661,'sha256':'5b91e4b08b1336e609775aa344f41d1eab9a665e7b4027ae2d99070a84e6b293'}
assert STUB=={'path':'preview/740881de32acee74b4d9e98f2514c088076ff618/index.html','bytes':796,'sha256':'7c4043dffbc29a22a5a3524548ce4ac5b65959bac3039040c326972bef661bfc'}
PACK={'bytes':51642776,'sha256':'d5dc61d20c460563fe61163b91988a918960a7e3f46ecdb87e56031b35ca7ec1'}
RAW='https://raw.githubusercontent.com/penny323mo/valley-crown/043ed37f0646c3baea5f7885be597df6a592cf3b/release-artifacts/vc-d5dc61d20c460563/index.pck'
def proof():
 raw=json.loads((D/'raw-receipt.json').read_bytes());ind=json.loads((D/'independent-raw.json').read_bytes())
 for q in (raw,ind):assert q['url']==RAW and q['bytes']==PACK['bytes'] and q['sha256']==PACK['sha256'] and q.get('status',q.get('http_code'))==200
 assert raw['acao']=='*' and raw['redirects']==0
 local=json.loads((D/'actual-local6.json').read_bytes());assert local['raw_pck_sha256']==PACK['sha256'] and local['arms']['6']['actual_scope_complete'] and local['arms']['6']['actual_all_sibling_slots_unchanged'] and local['arms']['6']['actual_save_and_cold_resume'] and local['arms']['6']['actual_errors_count']==0
 cross=json.loads((D/'actual-crosspath-safe-summary.json').read_bytes());assert cross['actual_receipt_sha256']=='7cfc86267409911950dff103e547c26d9819593c1d11ff670ba6472d9c6113fc' and cross['old_route_restored_exact'] and cross['actual_untouched_sibling_slots']==2 and cross['actual_network_cycles']==2 and cross['errors']==0
 contract=json.loads((D/'loader-contract.json').read_bytes());assert contract['all_pass'] and contract['v2_source_unchanged'] and contract['source_only_change']=='opening-ready allowlist' and len(contract['rows'])==2 and all(r['checks']==73 and r['storageCalls']==0 for r in contract['rows']) and contract['rows'][1]['loader_sha256']==LOADER['sha256']
 # VM evidence is source-only, explicitly not a public browser claim.
 txt=(D/'stub.html').read_bytes();assert d.sha_file(D/'stub.html')==meta(STUB) and d.sha_file(D/'loader.js')==meta(LOADER)
 cfg=re.findall(rb'<script id="release-pin" type="application/json">({[^<>]*})</script>',txt);assert len(cfg)==1 and json.loads(cfg[0])=={'bytes':PACK['bytes'],'commit':'043ed37f0646c3baea5f7885be597df6a592cf3b','format':'vc-v1','mode':'opening-ready','sha256':PACK['sha256']}
 sri='sha256-'+base64.b64encode(bytes.fromhex(LOADER['sha256'])).decode()
 assert ('src="/valley-crown/'+LOADER['path']+'" integrity="'+sri+'" crossorigin="anonymous"').encode() in txt
def exact_get(url,m,raw=False):
 h=hashlib.sha256();n=0
 with urllib.request.urlopen(urllib.request.Request(url,headers={'Cache-Control':'no-cache','Accept-Encoding':'identity',**({'Origin':d.ORIGIN} if raw else {})}),timeout=90) as r:
  assert r.status==200 and r.geturl()==url and r.headers.get('Content-Encoding','identity')=='identity'
  if raw:assert r.headers['Access-Control-Allow-Origin']=='*'
  for b in iter(lambda:r.read(1024*1024),b''):n+=len(b);assert n<=m['bytes'];h.update(b)
 assert {'bytes':n,'sha256':h.hexdigest()}==m
 return {'status':200,'url':url,**m}
def missing(url):
 try:
  with urllib.request.urlopen(urllib.request.Request(url,headers={'Cache-Control':'no-cache'}),timeout=30) as r:raise AssertionError('Already exists '+r.geturl())
 except urllib.error.HTTPError as e:assert e.code==404 and e.geturl()==url
def live(expected):
 out={}
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
  for f in concurrent.futures.as_completed([ex.submit(d.live_one,k,v) for k,v in expected.items()]):
   k,v=f.result();out[k]=v
 assert set(out)==set(expected) and all(meta(v)==expected[k] for k,v in out.items());return out
def main(mode,root,out):
 d.source_check(root);proof()
 oldreg=D.parent/'vc-source-pages-reviewed-append/approved.json';assert H(oldreg.read_bytes())=='ff7d7f482299778e77aa38f1f67334018cbbe8f428272ba4f115600128be4ab6'
 oldstub=D.parent/'vc-source-pages-dry-run/stub.html';assert d.sha_file(oldstub)==meta(OLD)
 base=json.loads((root/'release-history/PAGES_ARCHIVE_BASELINE.json').read_bytes())['files']
 assert len(base)==362 and sum(v['bytes'] for v in base.values())==990002448 and OLD['path'] not in base
 prior=base|{OLD['path']:meta(OLD)};assert len(prior)==A['old_count']==363 and sum(v['bytes'] for v in prior.values())==A['old_bytes']==990003243
 assert LOADER['path'] not in prior and STUB['path'] not in prior and LOADER['path']!=STUB['path']
 expected=prior|{LOADER['path']:meta(LOADER),STUB['path']:meta(STUB)}
 assert len(expected)==A['new_count']==365 and sum(v['bytes'] for v in expected.values())==A['new_bytes']<995000000
 if mode=='stage':
  site=root/'site';assert d.snapshot(site)==base
  first=site/OLD['path'];first.parent.mkdir(parents=True,exist_ok=False);first.write_bytes(oldstub.read_bytes());assert d.snapshot(site)==prior
  report=live(prior)
  for e in (LOADER,STUB):missing(d.BASE+e['path'])
  raw=exact_get(RAW,PACK,True)
  exact_get(d.P['public_stub_already_verified'],meta(OLD))
  exact_get(d.ORIGIN+'/valley-crown-play/shared/fead2d412ac9088e.js',{'bytes':10207,'sha256':'fead2d412ac9088e0d79a5c73ff78ce3a36619afd77ce919af184a35ce162cee'})
  exact_get(d.ORIGIN+'/valley-crown-play/shared/f08dbf3a7e6a26ab.js',{'bytes':8612,'sha256':'f08dbf3a7e6a26ab2e11045da729805211410136526f5b5f70f7f207f561d407'})
  for e,p in [(LOADER,D/'loader.js'),(STUB,D/'stub.html')]:
   target=site/e['path'];assert not target.exists();target.parent.mkdir(parents=True,exist_ok=False);target.write_bytes(p.read_bytes())
  assert d.snapshot(site)==expected
  summary={'public_deploy':False,'all_prior363_disk_live_exact':True,'staged_count':365,'staged_bytes':A['new_bytes'],'new_paths':[LOADER,STUB],'raw_actual':raw,'browser_pending':True}
 elif mode=='published':
  for attempt in range(24):
   try:exact_get(d.BASE+STUB['path'],meta(STUB));exact_get(d.BASE+LOADER['path'],meta(LOADER));break
   except urllib.error.HTTPError as e:
    if e.code!=404:raise
    time.sleep(5)
  else:raise RuntimeError('New exact stub/loader never became visible')
  report=live(expected)
  summary={'all_prior363_exact':True,'new_source_stub_loader_exact':True,'actual_count':365,'actual_bytes':A['new_bytes'],'new_paths':[LOADER,STUB],'same_origin_public_standard6_browser_pending':True}
 else:raise ValueError(mode)
 out.mkdir(parents=True,exist_ok=False)
 bb=(json.dumps(report,indent=2,sort_keys=True)+'\n').encode()
 (out/'actual-live-receipt.json').write_bytes(bb);summary['actual_live_receipt_sha256']=H(bb)
 (out/'receipt.json').write_text(json.dumps(summary,sort_keys=True,indent=2)+'\n');print(json.dumps(summary,indent=2))
if __name__=='__main__':main(sys.argv[1],pathlib.Path(sys.argv[2]),pathlib.Path(sys.argv[3]))
