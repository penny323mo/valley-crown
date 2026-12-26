from pathlib import Path
import hashlib,json,sys,zipfile,io,shutil
P,M,S,W,C,F,O=map(Path,sys.argv[1:]);assert not O.exists()
H=lambda b:hashlib.sha256(b).hexdigest();R=lambda b:{'bytes':len(b),'sha256':H(b)};J=lambda p:json.loads(p.read_bytes()); B=lambda x:(json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
base=J(M); assert H(M.read_bytes())=='d0319615057c3ede7d9f014fb522b3ed349216ed9f0a914ec93997f0714b537a' and base['file_count']==810 and not base['public'] and not base['publish'] and base['actual_original_warden_hall_live_pending']
paths=lambda p:{x.relative_to(p).as_posix() for x in p.rglob('*') if x.is_file()}
assert paths(P)==set(base['files']) and all(R((P/k).read_bytes())==v for k,v in base['files'].items())
z=zipfile.ZipFile(io.BytesIO(W.read_bytes()));assert H(W.read_bytes())=='5d4381b56cc88a04c4aabb3d6797545d6874ae31868e1e505deb3f3f177de828' and z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
raw=z.read('actual/receipt.json');assert H(raw)=='ab421ab043964ef2b7b4157a8de6dfc0a8bc84595be1cce7190431d7c20526a1';r=json.loads(raw);q=r['actualVisualProof'];assert r['complete'] and r['actual_frozen_pair_verified'] and r['actual_native_authority_camera_fog_unchanged'] and not r['actual_visual_admission'] and not r['public'] and not r['errors'] and not r['actual_native_engine_booted'] and q['actualPriorRealNativePacketExact'] and q['baselineReplayVsPriorActualOriginal']['changedOver12']==0 and q['baselineTriangles']==7222 and q['candidateTriangles']==8292 and q['actualCandidateDraws']==q['actualBaselineDraws']==73
for a in r['actualArtPair']:
 for k in ['original','crop']:
  v=a[k];assert R(z.read('actual/'+v['file']))=={m:v[m]for m in ['bytes','sha256']}
assert H(C.read_bytes())=='70a96e202d4961a4ec559b4318827d4677f75fc20a394695a278d77c99ceb981'
# Genuine private seeded-cold test receipt, not physical same-profile claim.
assert H(F.read_bytes())=='bafa48521b69dfe98c9547e9f41551ce010d780600b0578458e0fc515eeeb0d2';cold=J(F);assert cold['complete'] and not cold['public'] and not cold['errors'] and cold['actual_seeded_disposable_cold'] and not cold['actual_same_session_warm_cold_claim'] and cold['actualCold']['actual_cold_continue'] and cold['actualCold']['actual_cold_resume'] and cold['actualCold']['actual_no_storage_rewrite']
D={};src=lambda k:(P/k).read_text()
def rep(s,a,b):assert s.count(a)==1,a;return s.replace(a,b,1)
def put(k,s):D[k]=s.encode()
for n in ['original-warden-great-hall.mjs','original-warden-great-hall-geometry.mjs']:
 data=(S/('v2-'+n)).read_bytes();assert H(data)==r['candidatePins'][n];D['runtime/'+n]=data
k='runtime/mature-fortress-court.mjs';s=src(k);s=rep(s,'changed?7222:','changed?8292:');put(k,s)
k='runtime/tevy-pilot.mjs';s=src(k);s=rep(s,'o.court.actual_original_warden_hall?7222:','o.court.actual_original_warden_hall?8292:');put(k,s)
for n in ['mature-fortress-court.mjs','tevy-pilot.mjs']:assert H((S/('v2-'+n)).read_bytes())==r['candidatePins'][n]
proof={'schema':'vc-original-warden-hall-v2-frozen-actual-source-gate/1','private':True,'public':False,'actual_same_native_packet_frozen_webgpu_pair':True,'actual_prior_v1_pixel_exact':True,'actual_market_quality_admitted':False,'actual_live_integrated_pending':True,'actual_artifact_id':17931189197,'actual_outer_sha256':H(W.read_bytes()),'actual_receipt_sha256':H(raw),'actual_native_packet_sha256':r['actual_prior_native_packet_sha256'],'actual_original_source_pins':r['candidatePins'],'actual_baseline_triangles':7222,'actual_candidate_triangles':8292,'actual_baseline_draws':73,'actual_candidate_draws':73,'actual_new_main_changed_pixels':q['newMain']['changedOver12'],'actual_new_roof_changed_pixels':q['newRoof']['changedOver12']}
D['assets/warden/ACTUAL-DETACHED-WARDEN-V2-PROOF.json']=B(proof)
k='vc-launch.js';s=src(k);assert R(s.encode())==base['files'][k];pairs=J(C);assert len(pairs)==8
for a,b in pairs:s=rep(s,a,b)
assert len(s.encode())==64590 and H(s.encode())=='0c76baecf62d6253e7466bd6d0c9f248fafef7dfaf9b2e71d06119a96fbaa3ec';needle='throw Error("HOLD exact original Warden current art proof");}';s=rep(s,needle,'throw Error("HOLD exact original Warden current art proof");const v2=await exactJSON("warden/ACTUAL-DETACHED-WARDEN-V2-PROOF.json");if(v2.sha256!=="'+H(D['assets/warden/ACTUAL-DETACHED-WARDEN-V2-PROOF.json'])+'"||v2.json.actual_same_native_packet_frozen_webgpu_pair!==true||v2.json.actual_prior_v1_pixel_exact!==true||v2.json.public!==false||v2.json.actual_candidate_triangles!==8292)throw Error("HOLD exact original Warden V2 art proof");}');put(k,s)
k='assets/verified-assets.json';v=J(P/k);v.update(actual_original_warden_hall_v2_frozen_pair_qualified=True,actual_original_warden_hall_v2_live_pending=True,actual_original_warden_hall_v2_detached_proof_sha256=H(D['assets/warden/ACTUAL-DETACHED-WARDEN-V2-PROOF.json']),actual_cold_startup_seeded_repair_qualified=True,actual_cold_startup_seeded_receipt_sha256=H(F.read_bytes()),actual_same_profile_cold_persistence_pending=True);D[k]=B(v)
k='vc-static-config.js';s=src(k);lead='(()=>{const q=';end=s.index(';for(const p of Object.values(q.assets))');cfg=json.loads(s[len(lead):end]);assert not cfg['public'] and cfg['private_actual_original_warden_hall_opt_in'];cfg['assets']['warden/ACTUAL-DETACHED-WARDEN-V2-PROOF.json']=R(D['assets/warden/ACTUAL-DETACHED-WARDEN-V2-PROOF.json']);cfg['assets']['verified-assets.json']=R(D['assets/verified-assets.json']);put(k,lead+json.dumps(cfg,separators=(',',':'),ensure_ascii=False)+s[end:])
files=dict(base['files']);files.update({k:R(b)for k,b in D.items()});assert len(files)==811 and set(files)-set(base['files'])=={'assets/warden/ACTUAL-DETACHED-WARDEN-V2-PROOF.json'} and files['index.pck']==base['files']['index.pck']
O.mkdir();(O/'package').mkdir()
for k,v in files.items():
 p=O/'package'/k;p.parent.mkdir(parents=True,exist_ok=True)
 if k in D:p.write_bytes(D[k])
 else:shutil.copyfile(P/k,p)
 assert R(p.read_bytes())==v
assert paths(O/'package')==set(files);m=dict(base);m.update(schema='vc-private-actual-native-v3-ash-811-storehouse-warden-v2-cold-static/1',file_count=811,payload_bytes=sum(x['bytes']for x in files.values()),files=files,actual_prior_810_manifest_sha256=H(M.read_bytes()),actual_original_warden_hall_v2_frozen_pair_qualified=True,actual_original_warden_hall_v2_live_pending=True,actual_original_warden_hall_v2_detached_proof_sha256=H(D['assets/warden/ACTUAL-DETACHED-WARDEN-V2-PROOF.json']),actual_cold_startup_seeded_repair_qualified=True,actual_cold_startup_seeded_receipt_sha256=H(F.read_bytes()),actual_same_profile_cold_persistence_pending=True,public=False,publish=False)
f=O/'actual-v3-ash-811-candidate-manifest.json';f.write_bytes(B(m));print(H(f.read_bytes()),len(files),'private source-only actual V2 + proven seed lifecycle, merged live full pending')
