import base64,concurrent.futures,hashlib,json,pathlib,re,sys,time,urllib.request,urllib.error
D=pathlib.Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(D.parent/'vc-source-pages-dry-run'))
import dry_run as d
H=lambda b:hashlib.sha256(b).hexdigest()
A=json.loads((D/'approved.json').read_bytes());assert H((D/'approved.json').read_bytes())=='ddd3e50e531411733bd6418c0203ec5686cc9519925f16094a0f5260cd70d4a0'
assert A['deploy'] and A['schema']=='vc-source-pages-r090-cumulative-public-append-v1' and A['previous_public_receipt_sha256']=='6e4404536bf5294ed27233bcfafcb5818854db7000a72f3daaefceca5729ee1a' and A['previous_public_live_sha256']=='223a2b5b77e588cd7c36703b543e6851f512f727d4e2e2ea726d20379a44c64f'
assert A['old_count']==381 and A['old_bytes']==990040834 and A['new_count']==382 and A['new_bytes']==990041650
for p,v in A['payload_files'].items():assert d.sha_file(D/p)==v
OLD=[{'path': 'preview/669ba7f4c0037a85b32c51639ec471c2a779a3c7/index.html', 'bytes': 795, 'sha256': 'ef1b1773de04699349547a37c6065ef7514dc96c621e620edf6f7426dc610e86'}, {'path': 'shared/5b91e4b08b1336e6.js', 'bytes': 8661, 'sha256': '5b91e4b08b1336e609775aa344f41d1eab9a665e7b4027ae2d99070a84e6b293'}, {'path': 'preview/740881de32acee74b4d9e98f2514c088076ff618/index.html', 'bytes': 796, 'sha256': '7c4043dffbc29a22a5a3524548ce4ac5b65959bac3039040c326972bef661bfc'}, {'path': 'shared/1e45cc7f27184cb5.js', 'bytes': 8716, 'sha256': '1e45cc7f27184cb5486fa16f697070b7ec1c5ee8d6972c0e2a4e9141be52342f'}, {'path': 'preview/bfc3539963b525844f967c8f91759b596e1f261a/index.html', 'bytes': 790, 'sha256': '2c799b7191e6d95fa8938031a99297775508447979d48af7b7e7725020b9e836'}, {'path': 'preview/bfc3539963b525844f967c8f91759b596e1f261a/index-outer.html', 'bytes': 799, 'sha256': 'dbdb6e97e93c26a74044911f01bb42aebdb9ec9d9d78fd9dbd07033d7ff782c9'}, {'path': 'preview/e9af61ec07346c7aee314f631d741af55e7c1eb9/index.html', 'bytes': 790, 'sha256': '10f936f7505e7bacdba634478b148a2781f8597df6e05c3ccf140556d616eeb7'}, {'path': 'preview/a64a9f786d311a67786d9902d0c2d7f1b04532e4/index-outer.html', 'bytes': 799, 'sha256': '21e37ed4758c42e0b134383bf4bd05a73c144cd8b597a2401fd699291c02092d'}, {'path': 'preview/728e740a5d74d5ce0c05b113aed11bc5eac42d52/index.html', 'bytes': 790, 'sha256': 'b5e1a261499bccf101857fea106fe1ea270abe789ff107206880ef93d47336d3'}, {'path': 'preview/bf74910dd2d521f19d05e86e43055ac3aa2efbea/index.html', 'bytes': 790, 'sha256': 'd9191af4d863b7f586704315fd368a745a5e17cfc5f76b10e66e4dced27f2365'}, {'path': 'shared/470543a6c67c85e7.js', 'bytes': 8132, 'sha256': '470543a6c67c85e7b2b98f8b15fa50a57285f70acbbe4c4015298af4bdf9dea2'}, {'path': 'preview/690febaf5085952d69cab6dd8f7ebbfd988c893f/index.html', 'bytes': 816, 'sha256': '620f813f46beb30c0503c926962adc7f35c683a4ab5d146514c306548df1710c'}, {'path': 'preview/13d5ec45f351d4106684cdc3dcff0022ce29f85a/index.html', 'bytes': 816, 'sha256': '2e1f7252bbb20f1a37e979a803c9fca2019f2a5e24c0db3c6aad85727d0068b9'}, {'path': 'preview/844fcca5b511b1b9dcf10400a10adbec5d55f275/index.html', 'bytes': 816, 'sha256': '7bd2ed50f68b32db5b7eb2fc0a53f90ad8716ba0543f321eb8999eff4109311d'}, {'path': 'preview/b1cec495856e8ac4c1205f19bbe435e5347734a1/index.html', 'bytes': 816, 'sha256': '279de7f8c7894cbd1ef35113da29d084cda302894d19e6bedba79702907e32f6'}, {'path': 'preview/53f01a4f3af25462ba9a71250da6536c43d77719/index.html', 'bytes': 816, 'sha256': 'd59ff7f546eb90eff704221db6678cce967f96716d25a18ba672722a3bcf4d71'}, {'path': 'preview/923eab473ffad6050e4c63c2767a02ba6af547ad/index.html', 'bytes': 816, 'sha256': 'fe09c491a0d8f2120d6fa9160f6b400506d9a11b86724c8d08810844a5e95e78'}, {'path': 'preview/625a8727ca801138be955a50c88616949c774460/index.html', 'bytes': 816, 'sha256': 'd8b69f9ce3998b35ba4c3152e1b76c2f161aeae62e9e63e45a12ba0ca44e9116'}, {'path': 'preview/7e59f5e4c81159238cef12f335dc4cf36aed1ec2/index.html', 'bytes': 816, 'sha256': '5cc2e4b6dd7a3d6511ba638843d5a807d7dba0b1a0e88d99b8b1352a747214d3'}]
NEW=[{'path': 'preview/b7d3f343daf38fdb08b2b4cdc055039080ecdded/index.html', 'bytes': 816, 'sha256': 'a7055acac7a080ca0151e788d2fbacbdc878896808ee80b7aa3112b48569daac'}]
assert A['active_entries']==OLD+NEW
PACK={'bytes': 56417588, 'sha256': '5aacd14205fbd7d9de3052f76049c9ed047c0b0b85ff5fea3c4f59e5e5872172'}
RAW='https://raw.githubusercontent.com/penny323mo/valley-crown/a1b45623f94a66e1d4e605e9d28c8fc9aadadb4e/release-artifacts/vc-5aacd14205fbd7d9/index.pck'
RAW_COMMIT='a1b45623f94a66e1d4e605e9d28c8fc9aadadb4e'
SOURCE='b7d3f343daf38fdb08b2b4cdc055039080ecdded'
TREE='daffb2d6dc7d6dabddb481328623d091231e9011'
meta=lambda x:{k:x[k] for k in ('bytes','sha256')}
def proof():
 for name in ('raw-receipt.json','independent-raw.json'):
  q=json.loads((D/name).read_bytes());assert q['url']==RAW and q['commit']==RAW_COMMIT and q['bytes']==PACK['bytes'] and q['sha256']==PACK['sha256'] and q['status']==200 and q['acao']=='*' and q['redirects']==0 and q['origin']==d.ORIGIN
  assert q['content_type'].split(';')[0] in ['application/octet-stream','application/x-godot-pack']
 raw=[json.loads((D/n).read_bytes()) for n in ('raw-receipt.json','independent-raw.json')]
 assert raw[0]['content_type']==raw[1]['content_type'] and raw[0]['scope']!=raw[1]['scope']
 q=json.loads((D/'actual-ci-audit.json').read_bytes());assert q['source_commit']==SOURCE and q['source_tree']==TREE and q['pack']==PACK and q['entry_count']==1493 and q['source_count']==1497 and q['uid_count']==715 and q['scene_count']==43 and q['exact_other_old_entries']==1488 and q['all_prior_scene_raw_exact'] and q['new_resource_raw_exact']
 assert q['old_shell_configs_preserved'] and q['old_uid_exact_plus1'] and q['credit_exact_external_and_pack'] and q['ordinary_primary_shell']=='index-regional-royal.html' and q['ordinary_primary_args']==[] and len(q['files'])==60 and q['shells']['index-regional-royal.html']['sha256']=='866c42816ee03ba3dd39dc773d021c3f8c8c7d69158eec20c54027fee86f0e2d' and q['native_and_headless_scope_proof_sha256']=='308974a2bf04a9c0a2dcc433eaa6078369467ab9f5829a9071fcaa63d6444a76'
 review=json.loads((D/'actual-local-scope.json').read_bytes());v=review['actual_r090_core'];assert H((D/'actual-local-scope.json').read_bytes())=='656e11905aa090540f1cf283e9c804a1f77e80f68deaabdcbe4d2f7056669890' and v['actual_receipt_sha256']=='b646d0e2297ab4aa9d4de05b2d9410b71a4142cee2393033e88397c7636aef10' and review['raw_pck_sha256']==PACK['sha256'] and review['artifact_id']==17845641872 and v['terminal_scope_complete'] and v['actual_standard_selected'] and v['fresh_actual_royal4'] and v['actual_group5'] and v['actual_wood_order'] and v['actual_unpaid_rejected_then_barracks_paid'] and v['actual_completed_barracks'] and v['actual_pause_resume'] and v['actual_age_ii_research_started'] and v['fresh_storage_empty'] and v['network_exact'] and not v['workshop_web_claim'] and v['optional_workshop_web_unobserved_HOLD'] and review['native_workshop_visual_distinct'] and review['ordinary_primary_user_args']==[] and not review['physical_iphone_claim'] and not review['public_network_claim'] and not review['r090_new_save_cold_claim']
 tag=json.loads((D/'independent-tag-proof.json').read_bytes());assert tag['status']=='ACTUAL_R090_RAW_AND_TAG_PASS' and tag['commit']==RAW_COMMIT and tag['tag']=='vc-web-'+PACK['sha256'][:16] and tag['leaf_count']==40 and tag['all_40_anonymous_http_exact'] and tag['leaf_rows_exact'] and tag['no_parents'] and len(tag['prior_24_tags_preserved'])==24 and tag['official_raw_receipt_sha256']==H((D/'raw-receipt.json').read_bytes()) and tag['raw_receipt_sha256']==H((D/'independent-raw.json').read_bytes())
 txt=(D/'regional.html').read_bytes();assert d.sha_file(D/'regional.html')==meta(NEW[0])
 cfg=re.findall(rb'<script id="release-pin" type="application/json">(\{[^<>]*\})</script>',txt);assert len(cfg)==1 and json.loads(cfg[0])=={'bytes':PACK['bytes'],'commit':RAW_COMMIT,'format':'vc-regional-primary-v1','mode':'regional-primary','sha256':PACK['sha256']}
 loader=OLD[10];sri='sha256-'+base64.b64encode(bytes.fromhex(loader['sha256'])).decode();assert ('src="/valley-crown/'+loader['path']+'" integrity="'+sri+'" crossorigin="anonymous"').encode() in txt
 assert d.sha_file(D.parent/'vc-source-pages-r056-cumulative/loader-v5.js')==meta(loader) and loader['sha256']=='470543a6c67c85e7b2b98f8b15fa50a57285f70acbbe4c4015298af4bdf9dea2'
def inventory(root):
 for path,pin,n in [('vc-source-pages-reviewed-append/approved.json', 'ff7d7f482299778e77aa38f1f67334018cbbe8f428272ba4f115600128be4ab6', 1), ('vc-source-pages-r034h-cumulative/approved.json', '86c99699ede0d4beb43e9a7c7d828cf008853c5b18d96e7203c62b20a9b34c23', 3), ('vc-source-pages-r046-cumulative/approved.json', '4acbc2faa839906ccd07d417fa86019117487a3b4feed82a6640d6de4c8a96ec', 6), ('vc-source-pages-r048-cumulative/approved.json', '35eb99be90e7c42a2b5d7e26f8b8b4963b5c9f63dff3ae2db84be531388ef1d0', 7), ('vc-source-pages-outer-guidance-cumulative/approved.json', '0f0cf39cedcc2e6dfcd4a9f798513cb36a77f4fff63542f882bf2d301500df08', 8), ('vc-source-pages-r049-cumulative/approved.json', '8b02e52f114a2849e06ff93a4a8eaa1b2e468855c91c265101be850ac090c133', 9), ('vc-source-pages-r050b-cumulative/approved.json', '3eaea360058549e90e53b979ca1537e52fbfe520bcb719292bfad3f4d1e9bf71', 10), ('vc-source-pages-r056-cumulative/approved.json', '9601db8d73d3a73e729e907662b5157b883f3d5f5610bdfab9efec9146ed0719', 12), ('vc-source-pages-r057-cumulative/approved.json', 'e2a0a92ad8a75e8c750633d17ed246e37ca3570cfbfa1bc6213e4a100ffc9d1a', 13), ('vc-source-pages-royal-v4-cumulative/approved.json', 'ba45a451e587d3be42cf6f87dff4f0283537ba4b09633cea9172af7bf25e20cc', 14), ('vc-source-pages-combined-r067-cumulative/approved.json', '56818352a4fa811aaad56b3afe6509d2a69498e07001ed12df1647b8723d5b03', 15), ('vc-source-pages-adaptive-cumulative/approved.json', '0f1ce5ef86e8148bf7989306a545e6288660a9c959a9e2b2d539e25ca8fff536', 16), ('vc-source-pages-r080-cumulative/approved.json', '9d72f0b236eb5233089e531ed1954862ddffaa5db32c615addb925ea0bd0a835', 17), ('vc-source-pages-high-marches-cumulative/approved.json', '82ddedcf17ebc9d19abe9cb6f3264e5330384a7d124a925d7c23a077a9cf7d7f', 18), ('vc-source-pages-r085-cumulative/approved.json', 'd8d62b7f2ee79ef86d4d72c6b4f9640eb3cad95339eb0c083f55e7195e534c23', 19)]:
  f=D.parent/path;assert H(f.read_bytes())==pin
  obj=json.loads(f.read_bytes());assert obj['deploy'] and obj['active_entries']==OLD[:n]
 base_bytes=(root/'release-history/PAGES_ARCHIVE_BASELINE.json').read_bytes();assert H(base_bytes)=='dcd2e91789668f20b451f27b202e31e1e817b0e2713fb8f8de75f2d5361079f3'
 base=json.loads(base_bytes)['files'];assert len(base)==362 and sum(v['bytes'] for v in base.values())==990002448
 prior=base.copy();prior_files=[]
 for e,rel in zip(OLD,['vc-source-pages-dry-run/stub.html', 'vc-source-pages-r034h-cumulative/loader.js', 'vc-source-pages-r034h-cumulative/stub.html', 'vc-source-pages-r046-cumulative/loader-v4.js', 'vc-source-pages-r046-cumulative/bounded.html', 'vc-source-pages-r046-cumulative/outer.html', 'vc-source-pages-r048-cumulative/bounded.html', 'vc-source-pages-outer-guidance-cumulative/outer.html', 'vc-source-pages-r049-cumulative/bounded.html', 'vc-source-pages-r050b-cumulative/bounded.html', 'vc-source-pages-r056-cumulative/loader-v5.js', 'vc-source-pages-r056-cumulative/regional.html', 'vc-source-pages-r057-cumulative/regional.html', 'vc-source-pages-royal-v4-cumulative/regional.html', 'vc-source-pages-combined-r067-cumulative/regional.html', 'vc-source-pages-adaptive-cumulative/regional.html', 'vc-source-pages-r080-cumulative/regional.html', 'vc-source-pages-high-marches-cumulative/regional.html', 'vc-source-pages-r085-cumulative/regional.html']):
  p=D.parent/rel;assert d.sha_file(p)==meta(e) and e['path'] not in prior
  prior[e['path']]=meta(e);prior_files.append((e,p))
 assert len(prior)==A['old_count']==381 and sum(v['bytes'] for v in prior.values())==A['old_bytes']==990040834
 expected=prior.copy()
 for e in NEW:
  assert e['path'] not in expected;expected[e['path']]=meta(e)
 assert len(expected)==A['new_count']==382 and sum(v['bytes'] for v in expected.values())==A['new_bytes']==990041650<995000000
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
 base,prior,expected,prior_files=inventory(root);newfiles=[D/'regional.html']
 if mode=='stage':
  site=root/'site';assert d.snapshot(site)==base
  for e,p in prior_files:
   target=site/e['path'];assert not target.exists();target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(p.read_bytes())
  assert d.snapshot(site)==prior;report=live(prior)
  for e in NEW:missing(d.BASE+e['path'])
  raw=exact_get(RAW,PACK,True)
  for e in (OLD[1],OLD[3],OLD[10]):exact_get(d.BASE+e['path'],meta(e))
  for e,p in zip(NEW,newfiles):
   target=site/e['path'];assert not target.exists();target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(p.read_bytes())
  assert d.snapshot(site)==expected
  summary={'public_deploy':False,'all_prior381_disk_live_exact':True,'staged_count':382,'staged_bytes':A['new_bytes'],'new_paths':NEW,'raw_actual':raw,'regional_public_browser_pending':True}
 elif mode=='published':
  for e in NEW:
   for attempt in range(24):
    try:exact_get(d.BASE+e['path'],meta(e));break
    except urllib.error.HTTPError as ex:
     if ex.code!=404:raise
     time.sleep(5)
   else:raise RuntimeError('New exact R090 Forge path never visible')
  report=live(expected)
  summary={'all_prior381_exact':True,'new_regional_stub_exact':True,'actual_count':382,'actual_bytes':A['new_bytes'],'new_paths':NEW,'regional_public_browser_pending':True}
 else:raise ValueError(mode)
 out.mkdir(parents=True,exist_ok=False)
 bb=(json.dumps(report,indent=2,sort_keys=True)+'\n').encode();(out/'actual-live-receipt.json').write_bytes(bb);summary['actual_live_receipt_sha256']=H(bb)
 (out/'receipt.json').write_text(json.dumps(summary,sort_keys=True,indent=2)+'\n');print(json.dumps(summary,indent=2))
if __name__=='__main__':main(sys.argv[1],pathlib.Path(sys.argv[2]),pathlib.Path(sys.argv[3]))
