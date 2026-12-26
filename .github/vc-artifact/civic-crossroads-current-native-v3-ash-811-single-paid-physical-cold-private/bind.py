from pathlib import Path
import json,sys,hashlib,zipfile,io,shutil
# PRIVATE exact source-only 800 -> 807 binder; never activated; no public/browser claim.
# Usage: bind.py base800 manifest800 overlay overlay-manifest source-dir native-dir detached-dir out
P,M,O,OM,S,N,F,Out=map(Path,sys.argv[1:]);assert not Out.exists()
H=lambda b:hashlib.sha256(b).hexdigest();R=lambda b:{'bytes':len(b),'sha256':H(b)};J=lambda p:json.loads(p.read_bytes());C=lambda v:(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
BASE='66093cd865173a8fd78374afb4ce5fceb783eea43a9f03a6c7302bec325efc7b';PCK='0185bfba02523538ef8a26d7c682bffba5dc43b62755b6456221e5b257994294'
old=J(M);assert H(M.read_bytes())==BASE and old['schema']=='vc-private-actual-native-v3-ash-800-static/1' and old['file_count']==800 and old['files']['index.pck']['sha256']==PCK and old['actual_native_construction_progress_art_opt_in'] and old['actual_ash_current_scope'] and not old['actual_complete_storehouse_gpu_qualified'] and not old['public'] and not old['publish']
paths=lambda d:{x.relative_to(d).as_posix()for x in d.rglob('*')if x.is_file()}
assert paths(P)==set(old['files']) and all(R((P/k).read_bytes())==v for k,v in old['files'].items())
def zp(b):
 z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()));return z
def exact_assert(b,sha,size=None):
 assert H(b)==sha and (size is None or len(b)==size);return b
def artifact(d,aid,rid,jid,size,sha,head,name,conclusion):
 m,k,w=[J(d/n)for n in ('meta.json','job.json','run.json')]
 assert m['id']==aid and m['name']==name and m['size_in_bytes']==size and m['digest']=='sha256:'+sha and m['workflow_run']['id']==w['id']==k['run_id']==rid and m['workflow_run']['head_sha']==w['head_sha']==head and k['id']==jid and not m['expired'] and w['status']==k['status']=='completed' and w['conclusion']==k['conclusion']==conclusion
 return zp(exact_assert((d/'outer.zip').read_bytes(),sha,size))
native=artifact(N,17927454861,51988739209,160741788613,12201830,'2d2c73bb882933b9b6086f78826750593db10198394e0a0a2c1c47f7e7c8ace6','ab4b8ee60a363a9db15915dd1dbac2bbcb79d4d5','civic-crossroads-actual-native-717-completed-storehouse-reusable-source-private-not-public','failure')
nr=exact_assert(native.read('native/receipt.json'),'e936db092462e6048e45df7141ae707c38f222ab0f2c30a2631ba32adeeb646c');ns=exact_assert(native.read('native/independent-native-scope.json'),'400945162203087dcef4d6764a3c77fd8244b04a83a3d4deee21984eb66d89f8')
r=json.loads(nr);s=json.loads(ns)
assert native.read('native/actual.exit')==b'0\n' and r['checks']==141 and not r['failures'] and r['native_only'] and not r['public'] and not r['actual_webgpu'] and r['actual_original_model_unmodified'] and r['actual_storage_unchanged'] and s['actual_complete'] and s['actual_engine_exit']==0 and not s['actual_strict_log_errors'] and s['actual_covered_combinations']==6
assert len(r['actual_completed_storehouse_exports'])==3
manifest=exact_assert((S/'storehouse-source-manifest.json').read_bytes(),'d3b582a69d489f29d6953fab6d5fccc22093f1b6f3a28b594819065e2866144c',2033);sm=json.loads(manifest)
assert sm['actual_native_source_qualified'] and sm['actual_native_asset_acquisition_artifact']=={'id':17927454861,'bytes':12201830,'sha256':'2d2c73bb882933b9b6086f78826750593db10198394e0a0a2c1c47f7e7c8ace6'} and sm['actual_native_receipt_sha256']==H(nr) and sm['actual_native_scope_sha256']==H(ns) and sm['original_hosted_dependency_hold_retained'] and not sm['public'] and not sm['actual_native_render_equivalence']
audit=exact_assert((S/'independent-storehouse-source-qualified.json').read_bytes(),sm['audit']['sha256'],sm['audit']['bytes']);au=json.loads(audit)
assert au['actual_source_qualified'] and au['actual_native_geometry_array_dedup_exact'] and not au['public'] and len(au['actual_rows'])==3
credits=exact_assert(native.read(sm['credits']['file']),sm['credits']['sha256'],sm['credits']['bytes'])
assets={'storehouse-source-manifest.json':manifest,'independent-storehouse-source.json':audit,sm['credits']['file']:credits}
assert {q['team']for q in sm['teams']}=={0,1}
for q in sm['teams']:
 b=exact_assert(native.read(q['source_member']),q['sha256'],q['bytes']);assert b[:4]==b'glTF' and int.from_bytes(b[8:12],'little')==len(b)
 assets[q['file']]=b
gpu=artifact(F,17928694254,51991271896,160749848299,2434811,'7b06c5563f76343b0d7940ba665c0dfcf0130a2471f65c05830c2bd8a0130913','077440af23cc003e7b5ea5e39a65950b0a01df04','civic-crossroads-actual-native-completed-storehouse-phase4-detached-webgpu-private-actual-webgpu-1168x540-warehouse-private-not-public','success')
raw=exact_assert(gpu.read('actual/receipt.json'),'a995953466d1d448fb5c282025538ecda5855a30de1cfcbe27b50a40d9e5accb',167672);d=json.loads(raw)
assert d['schema']=='vc-actual-native-completed-storehouse-phase4-detached-webgpu/1' and d['complete'] and d['actual_complete_storehouse_source_rendered'] and d['actual_full_scene_all_admitted'] and d['actual_detached_native_packet_only'] and d['actual_no_storage_mutation'] and d['actual_previous_missing_source_hold_retained'] and not d['actual_live_gameplay'] and not d['actual_native_engine_booted'] and not d['actual_material_render_equivalence'] and not d['public'] and not d['errors']
assert len(d['cases'])==1;case=next(iter(d['cases'].values()));assert case['kind']=='storehouse' and case['phase']==4 and case['tick']==853 and case['actual_complete_source_admitted'] and case['actual_full_scene_admitted']
e=case['candidate']['e'];assert e['status']=='PRIVATE_PLAYABLE_RENDERER_RESEARCH' and not e['missing'] and e['actual_backend']=='webgpu'
rows=[x for x in e['staticRows']if x['kind']=='actual-native-current-completed-storehouse'];assert {x['id']for x in rows}=={'site:4','site:5','site:6'} and len(rows)==3
for row in rows:assert row['actual_source_triangles']==2428 and row['actual_current_occupied_cells']==25 and row['actual_full_triangle_support'] and row['actual_source_geometry_preserved'] and not row['actual_model_mutation'] and row['actual_source_sha256']==next(x['sha256']for x in sm['teams']if x['team']==row['actual_source_team']) and row['actual_source_manifest_sha256']==H(manifest) and row['actual_independent_source_audit_sha256']==H(audit)
assert [x['actual_source_team']for x in sorted(rows,key=lambda x:x['id'])]==[0,0,1]
proof={'schema':'vc-actual-completed-storehouse-detached-webgpu-proof/1','actual_artifact_id':17928694254,'actual_artifact_sha256':'7b06c5563f76343b0d7940ba665c0dfcf0130a2471f65c05830c2bd8a0130913','actual_receipt_sha256':H(raw),'actual_native_asset_acquisition_artifact_id':17927454861,'actual_native_receipt_sha256':H(nr),'actual_native_source_scope_pass':True,'actual_original_hosted_dependency_hold_retained':True,'actual_detached_gpu_scope_pass':True,'actual_native_tick':853,'actual_completed_source_rows':[{k:x[k]for k in ('id','actual_source_team','actual_source_sha256','actual_source_triangles','actual_current_occupied_cells','actual_full_triangle_support')} for x in sorted(rows,key=lambda x:x['id'])],'actual_live_gameplay':False,'actual_800_integrated_browser_pending':True,'public':False}
assets['ACTUAL-DETACHED-COMPLETED-PROOF.json']=C(proof)
# exact reviewed runtime-only overlay; no generalized merge or overwrite of other source.
ov=J(OM);assert H(OM.read_bytes())=='a64d9c46dd71afd2d331ed15b247bf915c38d4bf05524d26d661e7775ff9798e';assert ov['schema']=='vc-private-v3-ash-800-completed-storehouse-overlay-source/1' and ov['actual_base_manifest_sha256']==BASE and ov['private'] and not ov['public'] and not ov['actual_live_browser']
required={'runtime/current-completed-storehouse.mjs','runtime/dynamic-battle-scene.mjs','runtime/hosted-integrate.mjs','vc-launch.js'}
assert set(ov['files'])==required and paths(O)==required
delta={}
for k,r in ov['files'].items():
 b=(O/k).read_bytes();assert R(b)==r['candidate'] and r['prior']==old['files'].get(k)
 delta[k]=b
assert H(delta['runtime/current-completed-storehouse.mjs'])=='c3bff211d12c9a5f88a5c09598190409312ffa4dea062f09da24ca39763247cb'
assert len(assets)==6
for k,b in assets.items():delta['assets/completed-storehouse/'+k]=b
v=J(P/'assets/verified-assets.json');assert not v['public'] and v['actual_native_construction_progress_v3_frozen_gpu_qualified']
v.update(actual_complete_storehouse_gpu_qualified=True,actual_complete_storehouse_native_source_qualified=True,actual_complete_storehouse_integrated_browser_pending=True,actual_complete_storehouse_source_manifest_sha256=H(manifest),actual_complete_storehouse_source_audit_sha256=H(audit),actual_complete_storehouse_detached_proof_sha256=H(assets['ACTUAL-DETACHED-COMPLETED-PROOF.json']),actual_complete_storehouse_detached_receipt_sha256=H(raw))
delta['assets/verified-assets.json']=C(v)
rawcfg=(P/'vc-static-config.js').read_text();lead='(()=>{const q=';end=rawcfg.index(';for(const p of Object.values(q.assets))');cfg=json.loads(rawcfg[len(lead):end]);assert cfg['public'] is False and cfg['backend']=='webgpu' and cfg['namespace']=='vc-three-v1' and cfg['pck_sha256']==PCK and cfg['private_actual_ash_live_opt_in'] and cfg['private_actual_native_construction_progress_art_opt_in'] and 'private_actual_completed_storehouse_opt_in' not in cfg
cfg['private_actual_completed_storehouse_opt_in']=True
for k,b in assets.items():assert 'completed-storehouse/'+k not in cfg['assets'];cfg['assets']['completed-storehouse/'+k]=R(b)
cfg['assets']['verified-assets.json']=R(delta['assets/verified-assets.json'])
delta['vc-static-config.js']=(lead+json.dumps(cfg,separators=(',',':'),ensure_ascii=False)+rawcfg[end:]).encode()
# 7 additions, 5 existing changes, nothing else; underlying 800 native source exact.
assert set(delta)-set(old['files'])=={'runtime/current-completed-storehouse.mjs'}|{'assets/completed-storehouse/'+k for k in assets}
assert set(delta)&set(old['files'])=={'runtime/dynamic-battle-scene.mjs','runtime/hosted-integrate.mjs','vc-launch.js','assets/verified-assets.json','vc-static-config.js'}
files=dict(old['files']);files.update({k:R(b)for k,b in delta.items()});assert len(files)==807 and files['index.pck']==old['files']['index.pck']
m=dict(old);m.update(schema='vc-private-actual-native-v3-ash-807-completed-storehouse-static/1',file_count=807,payload_bytes=sum(x['bytes']for x in files.values()),files=files,actual_prior_v3_ash_800_manifest_sha256=BASE,actual_completed_storehouse_overlay_sha256=H(OM.read_bytes()),actual_complete_storehouse_gpu_qualified=True,actual_complete_storehouse_native_source_qualified=True,actual_complete_storehouse_integrated_browser_pending=True,actual_complete_storehouse_detached_gpu_proof_sha256=H(assets['ACTUAL-DETACHED-COMPLETED-PROOF.json']),actual_complete_storehouse_detached_gpu_receipt_sha256=H(raw),actual_complete_storehouse_live_gameplay=False,public=False,publish=False)
Out.mkdir();(Out/'package').mkdir()
for k,r in files.items():
 f=Out/'package'/k;f.parent.mkdir(parents=True,exist_ok=True)
 if k in delta:f.write_bytes(delta[k])
 else:shutil.copyfile(P/k,f)
 assert R(f.read_bytes())==r,k
assert paths(Out/'package')==set(files);b=C(m);(Out/'actual-v3-ash-807-candidate-manifest.json').write_bytes(b);print(H(b),len(files),'private source-only completed storehouse actual live browser pending')
