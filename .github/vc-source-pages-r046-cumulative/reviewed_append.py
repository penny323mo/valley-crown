import base64,concurrent.futures,hashlib,json,pathlib,re,sys,time,urllib.request,urllib.error
D=pathlib.Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(D.parent/'vc-source-pages-dry-run'))
import dry_run as d
H=lambda b:hashlib.sha256(b).hexdigest()
A=json.loads((D/'approved.json').read_bytes());assert H((D/'approved.json').read_bytes())=='4acbc2faa839906ccd07d417fa86019117487a3b4feed82a6640d6de4c8a96ec'
assert A['deploy'] and A['schema']=='vc-source-pages-r046-cumulative-public-append-v1'
assert A['previous_public_receipt_sha256']=='8b79e251dcc74912365831b2bfb20aca69956472c90e211796048e096e88385d' and A['previous_public_live_sha256']=='cc62d4c06b8b68c65a7b191cc78ea44faf8d64c0e88bf00729b5a46c5a8c1a41'
for p,v in A['payload_files'].items():assert d.sha_file(D/p)==v
OLD_R028,OLD_V3,OLD_STD6,V4,BOUND,OUTER=A['active_entries'];meta=lambda x:{k:x[k] for k in ('bytes','sha256')}
assert OLD_R028=={'path':d.P['stub_path'],'bytes':795,'sha256':d.P['stub_sha256']}
assert OLD_V3=={'path':'shared/5b91e4b08b1336e6.js','bytes':8661,'sha256':'5b91e4b08b1336e609775aa344f41d1eab9a665e7b4027ae2d99070a84e6b293'}
assert OLD_STD6=={'path':'preview/740881de32acee74b4d9e98f2514c088076ff618/index.html','bytes':796,'sha256':'7c4043dffbc29a22a5a3524548ce4ac5b65959bac3039040c326972bef661bfc'}
assert V4=={'path': 'shared/1e45cc7f27184cb5.js', 'bytes': 8716, 'sha256': '1e45cc7f27184cb5486fa16f697070b7ec1c5ee8d6972c0e2a4e9141be52342f'} and BOUND=={'path': 'preview/bfc3539963b525844f967c8f91759b596e1f261a/index.html', 'bytes': 790, 'sha256': '2c799b7191e6d95fa8938031a99297775508447979d48af7b7e7725020b9e836'} and OUTER=={'path': 'preview/bfc3539963b525844f967c8f91759b596e1f261a/index-outer.html', 'bytes': 799, 'sha256': 'dbdb6e97e93c26a74044911f01bb42aebdb9ec9d9d78fd9dbd07033d7ff782c9'}
PACK={'bytes':51781464,'sha256':'06ba2cbddc0184fb5eac5ae346a9dfac68fc023c91dd8edc417cd181eabc14ec'}
RAW='https://raw.githubusercontent.com/penny323mo/valley-crown/aef97e7404e2b4069e603496a92758059e77edfb/release-artifacts/vc-06ba2cbddc0184fb/index.pck'
def proof():
 for name in ('raw-receipt.json','independent-raw.json'):
  q=json.loads((D/name).read_bytes());assert q['url']==RAW and q['bytes']==PACK['bytes'] and q['sha256']==PACK['sha256'] and q['status']==200 and q['acao']=='*' and q['redirects']==0
 q=json.loads((D/'actual-combined-scope.json').read_bytes())
 assert q['source_commit']=='bfc3539963b525844f967c8f91759b596e1f261a' and q['source_tree']=='c1d5e78137a00ccf51ad0df559cc3c706cc0c583' and q['pack']==PACK and q['combined_scoped_local_mode_acceptance']
 assert q['independent_ci_audit_sha256']=='bc54ee247fb7cb1b6a4891c985035da4d688961ee35aac5417aa2bb36b88291a'
 o=q['outer_scope'];b=q['bounded_role_partial_scope'];s=q['bounded_save_cold_scope']
 assert o['actual_receipt_sha256']=='ee5286cf7d69bce732c22360ccb138cde20259a01fdd57dc15aae445cccd9820' and o['actual_save_cold_scope_complete'] and not o['full_paid_web'] and o['fresh_origin_no_prior_sibling_canary'] and o['first']['ticks']==126 and o['later']['ticks']==230
 assert b['actual_receipt_sha256']=='3e9c43caf50b8c5ff55ed80b51b25073ea0de699e967407be4d722db29eef997' and b['role_sequence']==[6,5,2] and b['actual_direct_military_move'] and b['all_six_old_slots_exact'] and b['moving_worker_raw_scope']=='HOLD' and not b['terminal_full_scope_complete']
 assert s['actual_receipt_sha256']=='080ca4265ac6aef1b4f9f9d737067738986a6a3b2a5009cad06d4e3b172d69bf' and s['actual_explicit_save_and_cold_resume'] and s['actual_cancel_preserved'] and s['five_other_old_slots_exact'] and s['actual_save']['ticks']==201
 c=json.loads((D/'loader-contract.json').read_bytes());assert c['all_pass'] and c['v3_source_unchanged'] and c['source_only_change']=='outer-settlement allowlist' and len(c['rows'])==2 and all(x['checks']==78 and x['storageCalls']==0 for x in c['rows']) and c['rows'][1]['loader_sha256']==V4['sha256']
 assert d.sha_file(D/'loader-v4.js')==meta(V4)
 for e,mode,loader,name in [(BOUND,'bounded',OLD_V3,'bounded.html'),(OUTER,'outer-settlement',V4,'outer.html')]:
  p=D/name;txt=p.read_bytes();assert d.sha_file(p)==meta(e)
  cfg=re.findall(rb'<script id="release-pin" type="application/json">(\{[^<>]*\})</script>',txt);assert len(cfg)==1 and json.loads(cfg[0])=={'bytes':PACK['bytes'],'commit':'aef97e7404e2b4069e603496a92758059e77edfb','format':'vc-v1','mode':mode,'sha256':PACK['sha256']}
  sri='sha256-'+base64.b64encode(bytes.fromhex(loader['sha256'])).decode()
  assert ('src="/valley-crown/'+loader['path']+'" integrity="'+sri+'" crossorigin="anonymous"').encode() in txt
def exact_get(url,m,raw=False):
 h=hashlib.sha256();n=0
 with urllib.request.urlopen(urllib.request.Request(url,headers={'Cache-Control':'no-cache','Accept-Encoding':'identity',**({'Origin':d.ORIGIN} if raw else {})}),timeout=90) as r:
  assert r.status==200 and r.geturl()==url and r.headers.get('Content-Encoding','identity')=='identity'
  if raw:assert r.headers['Access-Control-Allow-Origin']=='*'
  for b in iter(lambda:r.read(1024*1024),b''):n+=len(b);assert n<=m['bytes'];h.update(b)
 assert {'bytes':n,'sha256':h.hexdigest()}==m;return {'status':200,'url':url,**m}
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
 first=D.parent/'vc-source-pages-reviewed-append/approved.json';second=D.parent/'vc-source-pages-r034h-cumulative/approved.json'
 assert H(first.read_bytes())=='ff7d7f482299778e77aa38f1f67334018cbbe8f428272ba4f115600128be4ab6' and H(second.read_bytes())=='86c99699ede0d4beb43e9a7c7d828cf008853c5b18d96e7203c62b20a9b34c23'
 assert json.loads(first.read_bytes())['active_entries']==[OLD_R028] and json.loads(second.read_bytes())['active_entries']==[OLD_R028,OLD_V3,OLD_STD6]
 prior_files=[(OLD_R028,D.parent/'vc-source-pages-dry-run/stub.html'),(OLD_V3,D.parent/'vc-source-pages-r034h-cumulative/loader.js'),(OLD_STD6,D.parent/'vc-source-pages-r034h-cumulative/stub.html')]
 for e,p in prior_files:assert d.sha_file(p)==meta(e)
 base=json.loads((root/'release-history/PAGES_ARCHIVE_BASELINE.json').read_bytes())['files']
 assert len(base)==362 and sum(v['bytes'] for v in base.values())==990002448
 prior=base.copy()
 for e,p in prior_files:assert e['path'] not in prior;prior[e['path']]=meta(e)
 assert len(prior)==A['old_count']==365 and sum(v['bytes'] for v in prior.values())==A['old_bytes']==990012700
 newfiles=[(V4,D/'loader-v4.js'),(BOUND,D/'bounded.html'),(OUTER,D/'outer.html')];expected=prior.copy()
 for e,p in newfiles:assert e['path'] not in expected;expected[e['path']]=meta(e)
 assert len(expected)==A['new_count']==368 and sum(v['bytes'] for v in expected.values())==A['new_bytes']<995000000
 if mode=='stage':
  site=root/'site';assert d.snapshot(site)==base
  for e,p in prior_files:
   target=site/e['path'];assert not target.exists();target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(p.read_bytes())
  assert d.snapshot(site)==prior;report=live(prior)
  for e,p in newfiles:missing(d.BASE+e['path'])
  raw=exact_get(RAW,PACK,True)
  exact_get(d.P['public_stub_already_verified'],meta(OLD_R028))
  exact_get(d.ORIGIN+'/valley-crown-play/shared/fead2d412ac9088e.js',{'bytes':10207,'sha256':'fead2d412ac9088e0d79a5c73ff78ce3a36619afd77ce919af184a35ce162cee'})
  exact_get(d.ORIGIN+'/valley-crown-play/shared/f08dbf3a7e6a26ab.js',{'bytes':8612,'sha256':'f08dbf3a7e6a26ab2e11045da729805211410136526f5b5f70f7f207f561d407'})
  for e,p in newfiles:
   target=site/e['path'];assert not target.exists();target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(p.read_bytes())
  assert d.snapshot(site)==expected
  summary={'public_deploy':False,'all_prior365_disk_live_exact':True,'staged_count':368,'staged_bytes':A['new_bytes'],'new_paths':[V4,BOUND,OUTER],'raw_actual':raw,'both_route_public_browser_pending':True}
 elif mode=='published':
  for attempt in range(24):
   try:
    for e,p in newfiles:exact_get(d.BASE+e['path'],meta(e))
    break
   except urllib.error.HTTPError as e:
    if e.code!=404:raise
    time.sleep(5)
  else:raise RuntimeError('New exact R046 paths never all visible')
  report=live(expected)
  summary={'all_prior365_exact':True,'new_source_v4_and_both_stubs_exact':True,'actual_count':368,'actual_bytes':A['new_bytes'],'new_paths':[V4,BOUND,OUTER],'both_route_public_browser_pending':True}
 else:raise ValueError(mode)
 out.mkdir(parents=True,exist_ok=False)
 bb=(json.dumps(report,indent=2,sort_keys=True)+'\n').encode();(out/'actual-live-receipt.json').write_bytes(bb);summary['actual_live_receipt_sha256']=H(bb)
 (out/'receipt.json').write_text(json.dumps(summary,sort_keys=True,indent=2)+'\n');print(json.dumps(summary,indent=2))
if __name__=='__main__':main(sys.argv[1],pathlib.Path(sys.argv[2]),pathlib.Path(sys.argv[3]))
