import base64,concurrent.futures,hashlib,json,pathlib,re,sys,time,urllib.request,urllib.error
D=pathlib.Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(D.parent/'vc-source-pages-dry-run'))
import dry_run as d
H=lambda b:hashlib.sha256(b).hexdigest()
A=json.loads((D/'approved.json').read_bytes());assert H((D/'approved.json').read_bytes())=='bb93c2910340a0faaa34575643b00cb27a2c1bc5e3bb35ffdaa4d25aae431bc3'
assert A['deploy'] and A['schema']=='vc-source-pages-r048-cumulative-public-append-v1'
assert A['previous_public_receipt_sha256']=='07062e832a2b016857319ede7c44af585aa3e7c919665504b98a44f9981996f6' and A['previous_public_live_sha256']=='f5b75c861611e9cd253c101f340ad7bca1d54b802a3eddaea5598083263fe938'
for p,v in A['payload_files'].items():assert d.sha_file(D/p)==v
OLD_R028,OLD_V3,OLD_STD6,V4,BOUND,OUTER,NEW=A['active_entries'];meta=lambda x:{k:x[k] for k in ('bytes','sha256')}
assert OLD_R028=={'path':d.P['stub_path'],'bytes':795,'sha256':d.P['stub_sha256']}
assert OLD_V3=={'path':'shared/5b91e4b08b1336e6.js','bytes':8661,'sha256':'5b91e4b08b1336e609775aa344f41d1eab9a665e7b4027ae2d99070a84e6b293'}
assert OLD_STD6=={'path':'preview/740881de32acee74b4d9e98f2514c088076ff618/index.html','bytes':796,'sha256':'7c4043dffbc29a22a5a3524548ce4ac5b65959bac3039040c326972bef661bfc'}
assert V4=={'path': 'shared/1e45cc7f27184cb5.js', 'bytes': 8716, 'sha256': '1e45cc7f27184cb5486fa16f697070b7ec1c5ee8d6972c0e2a4e9141be52342f'} and BOUND=={'path': 'preview/bfc3539963b525844f967c8f91759b596e1f261a/index.html', 'bytes': 790, 'sha256': '2c799b7191e6d95fa8938031a99297775508447979d48af7b7e7725020b9e836'} and OUTER=={'path': 'preview/bfc3539963b525844f967c8f91759b596e1f261a/index-outer.html', 'bytes': 799, 'sha256': 'dbdb6e97e93c26a74044911f01bb42aebdb9ec9d9d78fd9dbd07033d7ff782c9'}
PACK={'bytes': 53970532, 'sha256': 'e84a4392ac2b6593754b660997f275466b72cbd1eeeca8b10821d2a7e26cf408'}
RAW='https://raw.githubusercontent.com/penny323mo/valley-crown/074d61a13552768fd4af667bb723a85d6fd13e80/release-artifacts/vc-e84a4392ac2b6593/index.pck'
def proof():
 for name in ('raw-receipt.json','independent-raw.json'):
  q=json.loads((D/name).read_bytes());assert q['url']==RAW and q['bytes']==PACK['bytes'] and q['sha256']==PACK['sha256'] and q['status']==200 and q['acao']=='*' and q['redirects']==0 and q['commit']==RAW.split('/')[5]
 q=json.loads((D/'actual-local-scope.json').read_bytes());assert q['raw_pck_sha256']==PACK['sha256'] and q['artifact_id']==17825211637 and q['native_actual_paid_art']['total']==577 and not q['paid_art_web_claim']
 for k in ('fresh4','fresh6'):
  a=q['arms'][k];assert a['terminal_opening_scope_complete'] and a['raw_new'] and a['actual_group_selected']>0 and a['raw_one_finger_box'] and a['raw_two_finger_pan'] and a['raw_two_finger_pinch'] and a['errors_count']==0 and not a['paid_art_web_claim'] and not a['raw_direct_actor_pick_web_claim']
 a=q['arms']['prior_cold2'];assert a['terminal_scope_complete'] and a['old_slot_bytes_exact'] and a['actual_raw_resume'] and a['actual_R047_city_no_gain_and_return'] and a['actual_continue_tick']==1117 and not a['storage_writes']
 assert not q['retained_first6_hold']['terminal_scope_complete']
 audit=json.loads((D/'actual-ci-audit.json').read_bytes());assert audit['source_commit']=='e9af61ec07346c7aee314f631d741af55e7c1eb9' and audit['source_tree']=='fdf8171633dd084ef694856b96580c548eb56d26' and audit['pack']==PACK and audit['entry_count']==1169 and audit['uid_count']==558
 assert NEW=={'path': 'preview/e9af61ec07346c7aee314f631d741af55e7c1eb9/index.html', 'bytes': 790, 'sha256': '10f936f7505e7bacdba634478b148a2781f8597df6e05c3ccf140556d616eeb7'}
 txt=(D/'bounded.html').read_bytes();assert d.sha_file(D/'bounded.html')==meta(NEW)
 cfg=re.findall(rb'<script id="release-pin" type="application/json">(\{[^<>]*\})</script>',txt);assert len(cfg)==1 and json.loads(cfg[0])=={'bytes':PACK['bytes'],'commit':RAW.split('/')[5],'format':'vc-v1','mode':'bounded','sha256':PACK['sha256']}
 sri='sha256-'+base64.b64encode(bytes.fromhex(OLD_V3['sha256'])).decode()
 assert ('src="/valley-crown/'+OLD_V3['path']+'" integrity="'+sri+'" crossorigin="anonymous"').encode() in txt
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
 third=D.parent/'vc-source-pages-r046-cumulative/approved.json'
 assert H(third.read_bytes())=='4acbc2faa839906ccd07d417fa86019117487a3b4feed82a6640d6de4c8a96ec' and json.loads(third.read_bytes())['active_entries']==[OLD_R028,OLD_V3,OLD_STD6,V4,BOUND,OUTER]
 prior_files=[(OLD_R028,D.parent/'vc-source-pages-dry-run/stub.html'),(OLD_V3,D.parent/'vc-source-pages-r034h-cumulative/loader.js'),(OLD_STD6,D.parent/'vc-source-pages-r034h-cumulative/stub.html'),(V4,D.parent/'vc-source-pages-r046-cumulative/loader-v4.js'),(BOUND,D.parent/'vc-source-pages-r046-cumulative/bounded.html'),(OUTER,D.parent/'vc-source-pages-r046-cumulative/outer.html')]
 for e,p in prior_files:assert d.sha_file(p)==meta(e)
 base=json.loads((root/'release-history/PAGES_ARCHIVE_BASELINE.json').read_bytes())['files']
 assert len(base)==362 and sum(v['bytes'] for v in base.values())==990002448
 prior=base.copy()
 for e,p in prior_files:assert e['path'] not in prior;prior[e['path']]=meta(e)
 assert len(prior)==A['old_count']==368 and sum(v['bytes'] for v in prior.values())==A['old_bytes']==990012700
 newfiles=[(NEW,D/'bounded.html')];expected=prior.copy()
 for e,p in newfiles:assert e['path'] not in expected;expected[e['path']]=meta(e)
 assert len(expected)==A['new_count']==369 and sum(v['bytes'] for v in expected.values())==A['new_bytes']<995000000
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
  summary={'public_deploy':False,'all_prior368_disk_live_exact':True,'staged_count':369,'staged_bytes':A['new_bytes'],'new_paths':[NEW],'raw_actual':raw,'bounded_public_browser_pending':True}
 elif mode=='published':
  for attempt in range(24):
   try:
    for e,p in newfiles:exact_get(d.BASE+e['path'],meta(e))
    break
   except urllib.error.HTTPError as e:
    if e.code!=404:raise
    time.sleep(5)
  else:raise RuntimeError('New exact R048 path never all visible')
  report=live(expected)
  summary={'all_prior368_exact':True,'new_bounded_stub_exact':True,'actual_count':369,'actual_bytes':A['new_bytes'],'new_paths':[NEW],'bounded_public_browser_pending':True}
 else:raise ValueError(mode)
 out.mkdir(parents=True,exist_ok=False)
 bb=(json.dumps(report,indent=2,sort_keys=True)+'\n').encode();(out/'actual-live-receipt.json').write_bytes(bb);summary['actual_live_receipt_sha256']=H(bb)
 (out/'receipt.json').write_text(json.dumps(summary,sort_keys=True,indent=2)+'\n');print(json.dumps(summary,indent=2))
if __name__=='__main__':main(sys.argv[1],pathlib.Path(sys.argv[2]),pathlib.Path(sys.argv[3]))
