from pathlib import Path
import subprocess,zipfile,io,json,hashlib,re,sys
O=Path(sys.argv[1]);H=lambda b:hashlib.sha256(b).hexdigest()
def gh(n):return subprocess.check_output(['gh','api','repos/penny323mo/valley-crown/'+n])
def actual(tag,aid,jid,run,commit,asize,ah,rsize,rh,lh,conclusion,exitcode):
 a=json.loads(gh(f'actions/artifacts/{aid}'));j=json.loads(gh(f'actions/jobs/{jid}'));assert not a['expired'] and a['id']==aid and a['workflow_run']['head_sha']==commit and a['workflow_run']['id']==j['run_id']==run and j['id']==jid and j['conclusion']==conclusion
 b=gh(f'actions/artifacts/{aid}/zip');assert len(b)==asize and H(b)==ah and a['digest']=='sha256:'+ah
 with zipfile.ZipFile(io.BytesIO(b)) as z:
  assert z.testzip() is None and z.read('pack.exit').strip()==b'0' and z.read('actual.exit').strip()==str(exitcode).encode()
  r=z.read('receipt.json');log=z.read('actual.log');assert len(r)==rsize and H(r)==rh and H(log)==lh and b'llvmpipe' in log and not any(re.search(r'(^|\s)(ERROR:|SCRIPT ERROR|SHADER ERROR|Parse Error)',l) for l in log.decode().splitlines())
 for n,v in [(tag+'-meta.json',a),(tag+'-job.json',j)]:(O/n).write_bytes((json.dumps(v,sort_keys=True)+'\n').encode())
 return json.loads(r)
a=actual('actual-paid',17944294002,160884378094,52033211985,'20d2d1d7f9fb80b032d25dcd78927276bfb734f3',26625,'df82a8ae3af5e02ae32e032ac707e211f90b4a946265e21def80a526215775b4',10408,'245aa0c36e7b04ab69b3531fa38611cba71b5a4e6125a162366958e2fae23d01','2594c48abd976a83a9c7723c2a615d63fc15f5aca30903f2e822eae712655c84','failure',1)
b=actual('actual-scout',17945038733,160889356282,52034741293,'c01833c959aafaba8bb39cdbc905db4df2899ffd',8501,'93d742ed898e5b711ddea034954f31a2b2688c1c656ba6308a7dbd47f259ce82',14884,'e82661546f58b201bab47ffa8a5df97d2169214efc4e01a77da84dc6de24a6ab','8c392042ac6c62826e880eacdee08a0cd086f6757c096343c1372b2cd7f7319b','success',0)
assert a['checks']==46 and a['failures']==['actual apron revision changed at one measured current crop'] and a['actual_paid'] and a['result']['actual_completed_paid_tick']==200
assert b['checks']==30 and not b['failures'] and not b['actual_paid'] and b['result']['actual_scout_changed_apron']['revealed_revision']==2 and b['result']['actual_scout_changed_apron']['new_current_gate_cell']==[-1,-70]
for x in [a,b]:
 for q in x['result']['actual_cpu_comparisons']:
  assert q['all_eight_exact'] and q['current_crop_exact'] and q['actual_model_unchanged'] and q['gpu_crop_sha256']==q['cpu_crop_sha256'] and len(q['arrays'])==8 and all(v['exact'] and v['gpu_sha256']==v['cpu_sha256'] for v in q['arrays'])

c=actual('actual-outpost-cache',17946884326,160902479702,52038813638,'f1228a0236a6873950fe24f735f9d84a026ef9aa',157738,'1cd49f9e3ee27aa3c3d6c05e7ed39ba93875cf116b863936e9f9344362e332ff',44641,'ae300cc53c95719e78a3e7e254ac3e86255f91af8ca7bff610fd21cc10c0b602','ef457312f1f870fa7eaf8b99addbd32f31c2922409756a9a096bfe598bc15258','success',0)
assert c['checks']==134 and not c['failures'] and c['result']['actual_outpost_all_role_current_authority'] and c['result']['actual_local_clone_adversarial']['valid']
assert c['result']['actual_cache_final_reset']['hits']==91 and c['result']['actual_cache_final_reset']['misses']==5 and c['result']['actual_cache_final_reset']['mesh_count']==0
assert all(q['actual_cache_authority_exact'] and q['actual_bridge_default_off_on_off_exact'] for q in c['result']['actual_stock43_samples'])
a=json.loads(gh('actions/artifacts/17945354603'));j=json.loads(gh('actions/jobs/160892292415'))
assert not a['expired'] and a['workflow_run']['id']==j['run_id']==52035643059 and a['workflow_run']['head_sha']=='db37be1abe401a28d770a38067809531acb5d534' and j['conclusion']=='success'
bb=gh('actions/artifacts/17945354603/zip');assert len(bb)==67486072 and H(bb)=='b0d53eb8de22b2a0b9436346936308dcd6885538cfc83cdc1e18576d819dcd45'
with zipfile.ZipFile(io.BytesIO(bb)) as z:
 assert z.testzip() is None
 raw=z.read('reference/reference-audit.json'); assert H(raw)=='b5770bdb86bf538bd6e25ce3d8294d0173ff8180ce1f503c80fb2753d773f92d'
 rr=json.loads(raw);assert rr['source_manifest_sha256']=='956adda488b97b93437a9f2c48ab66df06ea1b9d6653c3dfa89f4d93b8d7956d' and rr['pack']['sha256']=='0227d2ced4f2ab70d8b9a8f3d9a4f37d37372efeda0ccf6796fd0f0e6bad9583'
 (O/'actual-cpu-prior-reference.json').write_bytes(raw)
for n,v in [('actual-cpu-prior-meta.json',a),('actual-cpu-prior-job.json',j)]:(O/n).write_bytes((json.dumps(v,sort_keys=True)+'\n').encode())

# Actual prior separate official cold source, then real signed seeded continuation.
a=json.loads(gh('actions/artifacts/17946629505'));j=json.loads(gh('actions/jobs/160898754288'))
assert not a['expired'] and a['workflow_run']['id']==j['run_id']==52037649365 and a['workflow_run']['head_sha']=='99ca2a0db8879fd36d6217ef1d0e07aa6921cbc5' and j['conclusion']=='success'
bb=gh('actions/artifacts/17946629505/zip');assert len(bb)==67484413 and H(bb)=='55a405f527843e9dfa27b7a2e49af7246e57c316e798ae2595880fde10fc225e'
with zipfile.ZipFile(io.BytesIO(bb)) as z:
 assert z.testzip() is None
 raw=z.read('reference/reference-audit.json');assert H(raw)=='c7996019f1f13745abd631bbe578387c833a40958fa38231bd41bb0741182ebb'
 rr=json.loads(raw);assert rr['source_manifest_sha256']=='240365441317ca81b2b3cbce926b176679775f46be553d74e7a7884e084e67b6' and rr['pack']['sha256']=='b1ce164dbc5a5e663c3208198994bd54cac12729c57f7a1ba281dc2e7e776db0'
 (O/'actual-cold-prior-reference.json').write_bytes(raw)
for n,v in [('actual-cold-prior-meta.json',a),('actual-cold-prior-job.json',j)]:(O/n).write_bytes((json.dumps(v,sort_keys=True)+'\n').encode())
a=json.loads(gh('actions/artifacts/17947003068'));j=json.loads(gh('actions/jobs/160902140656'))
assert not a['expired'] and a['workflow_run']['id']==j['run_id']==52038707558 and j['conclusion']=='success'
bb=gh('actions/artifacts/17947003068/zip');assert len(bb)==1089772 and H(bb)=='968ba5a3dffe3df83ad84531272fa2d60e53fa9b2cb9b5cd913864105cf1da9b'
with zipfile.ZipFile(io.BytesIO(bb)) as z:
 assert z.testzip() is None and z.read('integrated-727-source-art-single-windows/actual.exit').strip()==b'0'
 raw=z.read('integrated-727-source-art-single-windows/actual/receipt.json');assert H(raw)=='9307b506ab574ecfb702f56072703b460b9d06a7b2b45d377bf2b60165361612'
 rr=json.loads(raw);cc=rr['actualCold'];assert rr['complete'] and not rr['errors'] and not rr['actualUnexpectedSafeHoldMarkers'] and rr['actual_seeded_disposable_cold'] and not rr['actual_same_session_warm_cold_claim'] and rr['pck_sha256']=='b1ce164dbc5a5e663c3208198994bd54cac12729c57f7a1ba281dc2e7e776db0'
 assert cc['actual_cold_continue'] and cc['actual_cold_resume'] and cc['actual_no_storage_rewrite'] and cc['actual_reopened_raw_sha256']=='b648216dfc6d5844850dc2582af94eb4b529b644d354577d7dc856f6af97eaf6' and cc['actualNativeFirstRestoredRidgeWire']['eligible']
for n,v in [('actual-cold-browser-meta.json',a),('actual-cold-browser-job.json',j)]:(O/n).write_bytes((json.dumps(v,sort_keys=True)+'\n').encode())
a=json.loads(gh('actions/artifacts/17947526739'));j=json.loads(gh('actions/jobs/160895978872'))
assert not a['expired'] and a['workflow_run']['id']==j['run_id']==52036780977 and a['workflow_run']['head_sha']=='ed21d9103f1b8544eee68e45be4ee1f36ddba1ba' and j['conclusion']=='success'
bb=gh('actions/artifacts/17947526739/zip');assert len(bb)==7569568 and H(bb)=='b650de0b67ce9facc3e0f092fc360d2f0d725994067e0d1135202b742630cf2c'
with zipfile.ZipFile(io.BytesIO(bb)) as z:
 assert z.testzip() is None
 raw=z.read('integrated-727-source-art-single-windows/actual-native-cpu-backing-pair/actual-cpu-backing-paired-profile.json');assert H(raw)=='dc8d05c801499b013810e707a6e7aa21aca8740fa35aa6f63a82529b484179f2'
 rr=json.loads(raw);assert rr['actualSameOfficialPck']['sha256']=='0227d2ced4f2ab70d8b9a8f3d9a4f37d37372efeda0ccf6796fd0f0e6bad9583' and rr['actualSameCameraViewportRawMoveOriginAndDestination'] and rr['actualNoIPhoneOrGPUFrameTimeClaim']
 assert rr['baseline']['stable']['actualGLMethods']['readPixels']['calls']==64 and rr['baseline']['moving']['actualGLMethods']['readPixels']['calls']==128 and all('readPixels' not in rr['candidate'][phase]['actualGLMethods'] for phase in ['stable','moving'])
for n,v in [('actual-cpu-browser-meta.json',a),('actual-cpu-browser-job.json',j)]:(O/n).write_bytes((json.dumps(v,sort_keys=True)+'\n').encode())
