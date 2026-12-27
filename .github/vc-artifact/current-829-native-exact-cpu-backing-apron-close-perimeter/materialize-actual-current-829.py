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
# Exact prior R2 scoped paid/dynamic texture proof; only aggregate apron-revision HOLD.
ap=json.loads(gh('actions/artifacts/17944294002'));aj=json.loads(gh('actions/jobs/160884378094'))
assert ap['workflow_run']['id']==52033211985 and ap['workflow_run']['head_sha']=='20d2d1d7f9fb80b032d25dcd78927276bfb734f3' and aj['run_id']==52033211985 and aj['conclusion']=='failure'
b=gh('actions/artifacts/17944294002/zip');assert len(b)==26625 and H(b)=='df82a8ae3af5e02ae32e032ac707e211f90b4a946265e21def80a526215775b4'
with zipfile.ZipFile(io.BytesIO(b)) as z:
 assert z.testzip() is None and z.read('actual.exit').strip()==b'1' and H(z.read('actual.log'))=='2594c48abd976a83a9c7723c2a615d63fc15f5aca30903f2e822eae712655c84'
 receipt=z.read('receipt.json');assert len(receipt)==10408 and H(receipt)=='245aa0c36e7b04ab69b3531fa38611cba71b5a4e6125a162366958e2fae23d01'
 q=json.loads(receipt);assert q['checks']==46 and q['failures']==['actual apron revision changed at one measured current crop'] and q['actual_paid'] and q['result']['fee']==[0,70,0] and q['result']['actual_completed_paid_tick']==200
 rows=q['result']['actual_cpu_comparisons'];assert [x['tick'] for x in rows]==[1,1,200] and [x['apron_uploads'] for x in rows]==[1,1,1] and [x['paid_uploads'] for x in rows]==[1,1,2]
 assert all(x['all_eight_exact'] and x['current_crop_exact'] and x['actual_model_unchanged'] and x['gpu_crop_sha256']==x['cpu_crop_sha256'] and len(x['arrays'])==8 and all(a['exact'] and a['gpu_sha256']==a['cpu_sha256'] for a in x['arrays']) for x in rows)
# Exact distant-sector scout actual HOLD, not proof of apron change or arrival.
sa=json.loads(gh('actions/artifacts/17945271929'));sj=json.loads(gh('actions/jobs/160886351654'))
assert sa['workflow_run']['id']==52033817345 and sa['workflow_run']['head_sha']=='c169680b732ad3df7e2db29b859c0f974a5e817b' and sj['run_id']==52033817345 and sj['conclusion']=='failure'
old=gh('actions/artifacts/17945271929/zip');assert len(old)==5871 and H(old)=='b0fd9c17049bfac8b9805c17431883036d2340ddde953b9a9129b91fa675c213'
with zipfile.ZipFile(io.BytesIO(old)) as z:
 assert z.testzip() is None and H(z.read('actual.log'))=='e4c08025cbd1fd81016dc3d0d9b04fdd63b28868ed6e58fe23f6839615372182'
 q=z.read('receipt.json');assert len(q)==2711 and H(q)=='54ca7fe86ca147d6a0fb72c83fb8d79b10e33cd3c6007ba2f1895087982b5fe1'
 a=json.loads(q);assert a['checks']==24 and a['failures']==['actual newly current gate cell and genuinely changed original apron texture revision'] and a['result']['actual_cpu_comparisons'][0]['all_eight_exact'] and a['result']['actual_cpu_comparisons'][0]['current_crop_exact']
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
names=['frontier_spacious_civic_atlas.gdc','frontier_spacious_civic_atlas.gd.remap','frontier_v22_current_terrain_authority.gdc','frontier_v22_current_terrain_authority.gd.remap','frontier_v21_crossroads_webgpu_bridge.gdc','frontier_v21_crossroads_webgpu_bridge.gd.remap','frontier_v15_civic_crossroads_product_district_contact.gdc','frontier_v19_timber_gate_forecourt.gdc']
pins={k:q['entries'][k]['sha256'] for k in names}
for name,data in [('actual-donor-artifact-meta.json',a),('actual-donor-job-meta.json',j),('actual-donor-packed-path-pins.json',pins)]:
 (O/name).write_bytes((json.dumps(data,sort_keys=True,indent=2)+'\n').encode())
print('EXACT CURRENT 829 ACTUAL PRIVATE PCK',target)
