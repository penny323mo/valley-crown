from pathlib import Path
import hashlib,subprocess,zipfile,io,json,sys
O=Path(sys.argv[1]);O.mkdir(parents=True,exist_ok=True)
H=lambda b:hashlib.sha256(b).hexdigest()
def gh(path):return subprocess.check_output(['gh','api','repos/penny323mo/valley-crown/'+path])
# Exact actual prior R1 failure: native X11 GL was real, source parse stopped before QA.
prior=json.loads(gh('actions/artifacts/17943729709'));priorjob=json.loads(gh('actions/jobs/160882309288'))
assert prior['workflow_run']['id']==52032570623 and prior['workflow_run']['head_sha']=='fa80776bc95096dcc51e1a67af0713033710478a' and priorjob['conclusion']=='failure' and priorjob['run_id']==52032570623
old=gh('actions/artifacts/17943729709/zip');assert len(old)==3701 and H(old)=='4ff902b085692419a645f57ecbd968685a42c8792f22adf3eaee8162fd488d8b'
with zipfile.ZipFile(io.BytesIO(old)) as oldzip:
 assert oldzip.read('pack.exit')==b'0\n' and oldzip.read('actual.exit')==b'7\n'
 log=oldzip.read('actual.log')
 assert H(log)=='edbd180a771734158449858b2e122ff8f89f5e5f2091aa8b7f6ae88be25eb1d5' and b'Used space character for indentation instead of tab' in log and b'frontier_v21_crossroads_webgpu_bridge.gd:363' in log
# Exact actual causal outpost observer, not a performance result for this candidate.
obs=json.loads(gh('actions/artifacts/17946419432')); oj=json.loads(gh('actions/jobs/160895507208'))
assert obs['workflow_run']['id']==52036631691 and oj['run_id']==52036631691 and oj['conclusion']=='success'
ob=gh('actions/artifacts/17946419432/zip');assert len(ob)==1653034 and H(ob)=='4726e7f6e600bfe3e7db4a1c4a3e21675dffb195627ca856ec7e602b5ee4fc11'
with zipfile.ZipFile(io.BytesIO(ob)) as oz:
 items=[x for x in oz.namelist() if x.endswith('/actual/receipt.json')]
 assert len(items)==1
 assert H(oz.read(items[0]))=='8c736e797e5b9e9dda4f37383b188e7d4a5097e746ee74990f6b9ef6b641ffd3'
 items=[x for x in oz.namelist() if x.endswith('/actual/actual-profile-stage-analysis.json')]
 assert len(items)==1
 assert H(oz.read(items[0]))=='40ec9a49eee317182bc0516d243847cead7ee51c8b9401b24351229532fcc4c0'
A=17934212451;RUN=52005127563;JOB=160794200038;COMMIT='2d2be618d5ff107406390b9fa4d1071a0fe7e1a4'
a=json.loads(gh(f'actions/artifacts/{A}'));r=json.loads(gh(f'actions/runs/{RUN}'));j=json.loads(gh(f'actions/jobs/{JOB}'))
assert a['id']==A and a['name']=='civic-crossroads-current-native-v281-ridge-classifier-private-official-notice-retry-exact-reference-NOT-PUBLIC' and not a['expired'] and a['workflow_run']['id']==RUN and a['workflow_run']['head_sha']==COMMIT and r['head_sha']==COMMIT and r['conclusion']=='success' and j['run_id']==RUN and j['conclusion']=='success'
b=gh(f'actions/artifacts/{A}/zip');assert len(b)==67483077 and H(b)=='9c451855c8952b8f23cc9d0206b36954bb0c5bc0d85b7a338ce666adbd7f2397' and a['digest']=='sha256:'+H(b)
with zipfile.ZipFile(io.BytesIO(b)) as z:
 assert z.testzip() is None and sorted(z.namelist())==['cache-application.json','pack-audit.json','reference/reference-audit.json','reference/reference.zip']
 pa=z.read('pack-audit.json');ra=z.read('reference/reference-audit.json');ca=z.read('cache-application.json');inner=z.read('reference/reference.zip')
assert H(pa)=='181ca45841403c471fcd4ba49b7a1ef6493e9106c482dd1cfb0ca2e2ca521240' and H(ra)=='fc2e6f418376b698fb4f47135c246adf94ec4d35ed959a6066e078be49a3c1b8' and H(ca)=='da90a2331eebfc19ce1c7c9db30d61c04968359f168d56ac919ae7de3300e64d' and len(inner)==66750477 and H(inner)=='bc62ab7ed17add32b82a925c86f59368f5df9bf50d04f2e1a200a9bcc36f9146'
q=json.loads(pa);ref=json.loads(ra);target={'bytes':57964884,'sha256':'391e98def1b00b24b50e896b5ded461d1e1a13d81460683f1869fe6739c2d4b0'}
assert q['entry_count']==1761 and q['uid_count']==849 and q['pack']==ref['pack']==target and not ref['publish'] and not ref['release_ready'] and ref['source_manifest_sha256']=='2ba573cb0000c82e26172d32925345020d429489c9f41107d70082f356696944'
with zipfile.ZipFile(io.BytesIO(inner)) as z:
 assert z.testzip() is None and len(z.namelist())==len(set(z.namelist())) and set(z.namelist())==set(ref['files'])
 for k in z.namelist():
  v=z.read(k);assert {'bytes':len(v),'sha256':H(v)}==ref['files'][k],k
 pck=z.read('index.pck');assert {'bytes':len(pck),'sha256':H(pck)}==target
 (O/'donor.pck').write_bytes(pck)
names=['frontier_spacious_civic_atlas.gdc','frontier_spacious_civic_atlas.gd.remap','frontier_v22_current_terrain_authority.gdc','frontier_v22_current_terrain_authority.gd.remap','frontier_v21_crossroads_webgpu_bridge.gdc','frontier_v21_crossroads_webgpu_bridge.gd.remap','frontier_v15_civic_crossroads_product_district_contact.gdc','frontier_v19_timber_gate_forecourt.gdc','frontier_v26_current_outpost_stock_presentation.gdc','frontier_v26_current_outpost_stock_presentation.gd.remap']
pins={k:q['entries'][k]['sha256'] for k in names}
for name,data in [('actual-donor-artifact-meta.json',a),('actual-donor-job-meta.json',j),('actual-donor-packed-path-pins.json',pins)]:
 (O/name).write_bytes((json.dumps(data,sort_keys=True,indent=2)+'\n').encode())
print('EXACT CURRENT 829 ACTUAL PRIVATE PCK',target)
