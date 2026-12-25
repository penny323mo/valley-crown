import base64,concurrent.futures,hashlib,json,pathlib,re,sys,time,urllib.request,urllib.error
D=pathlib.Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(D.parent/'vc-source-pages-dry-run'))
import dry_run as d
H=lambda b:hashlib.sha256(b).hexdigest()
A=json.loads((D/'approved.json').read_bytes());assert H((D/'approved.json').read_bytes())=='3eaea360058549e90e53b979ca1537e52fbfe520bcb719292bfad3f4d1e9bf71'
assert A['deploy'] and A['schema']=='vc-source-pages-r050b-cumulative-public-append-v1' and A['previous_public_receipt_sha256']=='80e9161c2079f8463125deed2677d27403a367e0668a07661a2e0964e2b9e7b8' and A['previous_public_live_sha256']=='be77bd590f59f96d4858b6ac66b16d3d23dd884d103c6a0de3ddbdb7aae5384f'
assert A['old_count']==371 and A['old_bytes']==990025384 and A['new_count']==372 and A['new_bytes']==990026174
for p,v in A['payload_files'].items():assert d.sha_file(D/p)==v
OLD=[{'path': 'preview/669ba7f4c0037a85b32c51639ec471c2a779a3c7/index.html', 'bytes': 795, 'sha256': 'ef1b1773de04699349547a37c6065ef7514dc96c621e620edf6f7426dc610e86'}, {'path': 'shared/5b91e4b08b1336e6.js', 'bytes': 8661, 'sha256': '5b91e4b08b1336e609775aa344f41d1eab9a665e7b4027ae2d99070a84e6b293'}, {'path': 'preview/740881de32acee74b4d9e98f2514c088076ff618/index.html', 'bytes': 796, 'sha256': '7c4043dffbc29a22a5a3524548ce4ac5b65959bac3039040c326972bef661bfc'}, {'path': 'shared/1e45cc7f27184cb5.js', 'bytes': 8716, 'sha256': '1e45cc7f27184cb5486fa16f697070b7ec1c5ee8d6972c0e2a4e9141be52342f'}, {'path': 'preview/bfc3539963b525844f967c8f91759b596e1f261a/index.html', 'bytes': 790, 'sha256': '2c799b7191e6d95fa8938031a99297775508447979d48af7b7e7725020b9e836'}, {'path': 'preview/bfc3539963b525844f967c8f91759b596e1f261a/index-outer.html', 'bytes': 799, 'sha256': 'dbdb6e97e93c26a74044911f01bb42aebdb9ec9d9d78fd9dbd07033d7ff782c9'}, {'path': 'preview/e9af61ec07346c7aee314f631d741af55e7c1eb9/index.html', 'bytes': 790, 'sha256': '10f936f7505e7bacdba634478b148a2781f8597df6e05c3ccf140556d616eeb7'}, {'path': 'preview/a64a9f786d311a67786d9902d0c2d7f1b04532e4/index-outer.html', 'bytes': 799, 'sha256': '21e37ed4758c42e0b134383bf4bd05a73c144cd8b597a2401fd699291c02092d'}, {'path': 'preview/728e740a5d74d5ce0c05b113aed11bc5eac42d52/index.html', 'bytes': 790, 'sha256': 'b5e1a261499bccf101857fea106fe1ea270abe789ff107206880ef93d47336d3'}]
NEW={'path': 'preview/bf74910dd2d521f19d05e86e43055ac3aa2efbea/index.html', 'bytes': 790, 'sha256': 'd9191af4d863b7f586704315fd368a745a5e17cfc5f76b10e66e4dced27f2365'}
assert A['active_entries']==OLD+[NEW]
PACK={'bytes': 53996072, 'sha256': '06c74f4ef3d18f553798f39b0315c7a98c4ac0fb6c8a4d3524f1e788f337cc79'}
RAW='https://raw.githubusercontent.com/penny323mo/valley-crown/2a395126ce7aef3327c86ff5fd54d709e99a15a5/release-artifacts/vc-06c74f4ef3d18f55/index.pck'
RAW_COMMIT='2a395126ce7aef3327c86ff5fd54d709e99a15a5'
SOURCE='bf74910dd2d521f19d05e86e43055ac3aa2efbea'
TREE='cdcab9fd3733479eb9ebcf8e826b56a728265d35'
meta=lambda x:{k:x[k] for k in ('bytes','sha256')}
def proof():
 for name in ('raw-receipt.json','independent-raw.json'):
  q=json.loads((D/name).read_bytes());assert q['url']==RAW and q['commit']==RAW_COMMIT and q['bytes']==PACK['bytes'] and q['sha256']==PACK['sha256'] and q['status']==200 and q['acao']=='*' and q['redirects']==0
 q=json.loads((D/'actual-ci-audit.json').read_bytes());assert q['source_commit']==SOURCE and q['source_tree']==TREE and q['pack']==PACK and q['entry_count']==1175 and q['uid_count']==561 and q['artifact_id']==17827423427
 q=json.loads((D/'actual-local-scope.json').read_bytes());assert q['raw_pck_sha256']==PACK['sha256'] and q['artifact_id']==17827423427 and q['source_commit']==SOURCE
 assert not q['all_one_run'] and not q['exact_web_paid_fee_claim'] and not q['full_natural_match'] and not q['physical_iphone_claim'] and not q['pristine_transport'] and not q['web6_full_pages_claim'] and not q['web_attack_claim'] and q['one_existing_key_only']
 assert q['native_actual']['combined_cold']==22 and q['native_actual']['combined_geometry']==528 and q['native_actual']['combined_six_raw_pan']==7 and q['native_actual']['matched_checks']=={'2/568':[420,443],'4/844':[452,536],'6/568_prior_scope':[422,445]}
 a=q['arms'];m=a['four_complete'];c=a['prior2_cold'];h=a['six_casualty_hold'];z=a['attack4_optional_hold']
 assert m['actual_arm_cancel_unpaid'] and m['actual_group_selection']==2 and m['actual_pan_pinch'] and m['actual_whole_card_paging'] and m['storage_unchanged'] and m['terminal_scope_complete'] and m['sha256']=='a47e985a364649af31413338f55daf027c816fdbb7b2421b9cce46db61740ff2'
 assert c['natural_progress'] and c['storage_unchanged'] and c['terminal_scope_complete'] and c['saved_tick']==1117 and c['saved_bank']==[427,139,240] and c['live_bank']==[451,147,256] and c['sha256']=='dae14e347603f0f20c63746838f6f0cef211a046469d696a088e2d005ba939fe'
 assert h['actual_opening_role_and_page1'] and h['sha256']=='5fc323ef397f2a411615d380e1ea91765819e628f66a8b7887114e812a2b547f'
 assert z['actual_bow66_selected'] and z['actual_camera_pans']==3 and z['actual_visible_ground_moves']==3 and not z['actual_web_damage_proof'] and not z['visible_hostile_tap'] and z['sha256']=='ea9bc27758e4b496335159085e2d647e0fc5f38364719e51c298de352d7a9b36'
 assert a['initial4_hold']['sha256']=='75aa4c901fd224b22a50cca1fb63d4ad8e30d479fefc050b01d37f0b08c2009f'
 txt=(D/'bounded.html').read_bytes();assert d.sha_file(D/'bounded.html')==meta(NEW)
 cfg=re.findall(rb'<script id="release-pin" type="application/json">(\{[^<>]*\})</script>',txt);assert len(cfg)==1 and json.loads(cfg[0])=={'bytes':PACK['bytes'],'commit':RAW_COMMIT,'format':'vc-v1','mode':'bounded','sha256':PACK['sha256']}
 v4=OLD[1];sri='sha256-'+base64.b64encode(bytes.fromhex(v4['sha256'])).decode();assert ('src="/valley-crown/'+v4['path']+'" integrity="'+sri+'" crossorigin="anonymous"').encode() in txt
def inventory(root):
 for path,pin,n in [('vc-source-pages-reviewed-append/approved.json', 'ff7d7f482299778e77aa38f1f67334018cbbe8f428272ba4f115600128be4ab6', 1), ('vc-source-pages-r034h-cumulative/approved.json', '86c99699ede0d4beb43e9a7c7d828cf008853c5b18d96e7203c62b20a9b34c23', 3), ('vc-source-pages-r046-cumulative/approved.json', '4acbc2faa839906ccd07d417fa86019117487a3b4feed82a6640d6de4c8a96ec', 6), ('vc-source-pages-r048-cumulative/approved.json', '35eb99be90e7c42a2b5d7e26f8b8b4963b5c9f63dff3ae2db84be531388ef1d0', 7), ('vc-source-pages-outer-guidance-cumulative/approved.json', '0f0cf39cedcc2e6dfcd4a9f798513cb36a77f4fff63542f882bf2d301500df08', 8), ('vc-source-pages-r049-cumulative/approved.json', '8b02e52f114a2849e06ff93a4a8eaa1b2e468855c91c265101be850ac090c133', 9)]:
  f=D.parent/path;assert H(f.read_bytes())==pin
  obj=json.loads(f.read_bytes());assert obj['deploy'] and obj['active_entries']==OLD[:n]
 base_bytes=(root/'release-history/PAGES_ARCHIVE_BASELINE.json').read_bytes();assert H(base_bytes)=='dcd2e91789668f20b451f27b202e31e1e817b0e2713fb8f8de75f2d5361079f3'
 base=json.loads(base_bytes)['files'];assert len(base)==362 and sum(v['bytes'] for v in base.values())==990002448
 prior=base.copy();prior_files=[]
 for e,rel in zip(OLD,['vc-source-pages-dry-run/stub.html', 'vc-source-pages-r034h-cumulative/loader.js', 'vc-source-pages-r034h-cumulative/stub.html', 'vc-source-pages-r046-cumulative/loader-v4.js', 'vc-source-pages-r046-cumulative/bounded.html', 'vc-source-pages-r046-cumulative/outer.html', 'vc-source-pages-r048-cumulative/bounded.html', 'vc-source-pages-outer-guidance-cumulative/outer.html', 'vc-source-pages-r049-cumulative/bounded.html']):
  p=D.parent/rel;assert d.sha_file(p)==meta(e) and e['path'] not in prior
  prior[e['path']]=meta(e);prior_files.append((e,p))
 assert len(prior)==A['old_count']==371 and sum(v['bytes'] for v in prior.values())==A['old_bytes']==990025384
 expected=prior.copy();assert NEW['path'] not in expected;expected[NEW['path']]=meta(NEW)
 assert len(expected)==A['new_count']==372 and sum(v['bytes'] for v in expected.values())==A['new_bytes']==990026174<995000000
 return base,prior,expected,prior_files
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
 base,prior,expected,prior_files=inventory(root);newfile=D/'bounded.html'
 if mode=='stage':
  site=root/'site';assert d.snapshot(site)==base
  for e,p in prior_files:
   target=site/e['path'];assert not target.exists();target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(p.read_bytes())
  assert d.snapshot(site)==prior;report=live(prior)
  missing(d.BASE+NEW['path'])
  raw=exact_get(RAW,PACK,True)
  exact_get(d.BASE+OLD[1]['path'],meta(OLD[1]))
  target=site/NEW['path'];assert not target.exists();target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(newfile.read_bytes())
  assert d.snapshot(site)==expected
  summary={'public_deploy':False,'all_prior371_disk_live_exact':True,'staged_count':372,'staged_bytes':A['new_bytes'],'new_paths':[NEW],'raw_actual':raw,'bounded_public_browser_pending':True}
 elif mode=='published':
  for attempt in range(24):
   try:exact_get(d.BASE+NEW['path'],meta(NEW));break
   except urllib.error.HTTPError as e:
    if e.code!=404:raise
    time.sleep(5)
  else:raise RuntimeError('New exact R050b path never visible')
  report=live(expected)
  summary={'all_prior371_exact':True,'new_bounded_stub_exact':True,'actual_count':372,'actual_bytes':A['new_bytes'],'new_paths':[NEW],'bounded_public_browser_pending':True}
 else:raise ValueError(mode)
 out.mkdir(parents=True,exist_ok=False)
 bb=(json.dumps(report,indent=2,sort_keys=True)+'\n').encode();(out/'actual-live-receipt.json').write_bytes(bb);summary['actual_live_receipt_sha256']=H(bb)
 (out/'receipt.json').write_text(json.dumps(summary,sort_keys=True,indent=2)+'\n');print(json.dumps(summary,indent=2))
if __name__=='__main__':main(sys.argv[1],pathlib.Path(sys.argv[2]),pathlib.Path(sys.argv[3]))
