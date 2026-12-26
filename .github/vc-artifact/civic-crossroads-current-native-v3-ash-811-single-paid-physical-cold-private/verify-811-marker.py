from pathlib import Path
import hashlib,json,sys,zipfile,io
D=Path(sys.argv[1]);H=lambda b:hashlib.sha256(b).hexdigest()
a=json.loads((D/'approved.json').read_bytes())
assert a['schema']=='vc-private-actual-v3-ash-811-single-paid-physical-cold-activation/1' and a['private'] is True and a['public'] is False and not a['publish'] and a['actual_811_live_pending'] and not a['actual_warehouse_live_claim'] and a['actual_same_profile_physical_cold_pending']
assert a['actual_807_manifest_sha256']=='e566acfee9c220ff3b7e70ae452afedd92d7c0751e8bb1582e4e165eb500d9ce'
assert a['actual_native_pck_sha256']=='0185bfba02523538ef8a26d7c682bffba5dc43b62755b6456221e5b257994294'
assert a['checksum_manifest_sha256']==H((D/'SHA256SUMS').read_bytes())
assert H((D/'bind.py').read_bytes())=='a4616ba00650125b9e7a7cae37337d9839da45bd7df6c8d7bbfd6d7f08d71901'
assert H((D/'generate-runtime.py').read_bytes())=='bcd3fdf2894e62bf92e68251b7914f50388579fa0deb2a4dad593fe9eee3a675'
assert H((D/'overlay-pins.json').read_bytes())=='a64d9c46dd71afd2d331ed15b247bf915c38d4bf05524d26d661e7775ff9798e'
assert H((D/'actual-v3-ash-807-candidate-manifest.json').read_bytes())==a['actual_807_manifest_sha256']
assert H((D/'actual-v3-ash-810-candidate-manifest.json').read_bytes())=='d0319615057c3ede7d9f014fb522b3ed349216ed9f0a914ec93997f0714b537a'
assert H((D/'actual-v3-ash-811-candidate-manifest.json').read_bytes())==a['actual_811_manifest_sha256']=='74855b8599d49c28931d5240d4a18914ffed17c3792897760b5955e8ca77b873'
assert H((D/'bind-warden.py').read_bytes())=='25e94ccbe1bff52d569c9152ccc346ec0b011d75edc9cddf08ca027d28d09b77' and H((D/'bind-811.py').read_bytes())=='775acf84f4e2a4214ef6ddf97a3caccb2141f30c60770392c695e5789ca37b1e'
assert H((D/'actual-three-build.cjs').read_bytes())==a['actual_helper_sha256']=='f44b8012f3e6f77cd13702ca6629677c6bbb0f49f2fb210ca8a206b0a66f27a9' and H((D/'run-static-actual-three-build-cold.cjs').read_bytes())==a['actual_driver_sha256']=='253a089e5d3811c83a3ce88a8d9b6d9d61ee778c12e59219ed64014a63d1bb5b'
p=(D/'actual-prior-800-four-phase-terminal-warm-proof.json').read_bytes();assert H(p)==a['actual_prior_800_scoped_proof_sha256']=='c68b8ccc8b66ac74f24271615703172d41ee68a9255a514a2d96d289f45560e0'
q=json.loads(p);assert q['actual_original_aggregate_hold'] and q['actual_artifact_id']==17931621124 and q['actual_outer_sha256']=='b6fe6f4f1b7778cd417f56ee2b97d61ca61e835664ceaf5e77d805ca4989cb42' and q['actual_receipt_sha256']=='5fd05b5b454f557825a01e864f9a890e34df98f9cddcf17ef5640c30e9eabf00'
assert [x['phase'] for x in q['actual_four_native_displayed_three_phases']]==[0,1,2,3] and [x['triangles'] for x in q['actual_four_native_displayed_three_phases']]==[444,1368,2236,2992] and q['actual_all_four_original_same_phase_brackets'] and q['actual_healthy_terminal_mature_tick']==419 and q['actual_terminal_mature_triangles']==2402 and q['actual_terminal_mature_current21'] and q['actual_exact_accrued_debit']==[0,70,0] and q['actual_completed_typed_save_tick']==428 and not q['actual_cold_claim'] and not q['public']
if len(sys.argv)>2:
 O=Path(sys.argv[2]);m=json.loads((O/'meta.json').read_bytes());j=json.loads((O/'job.json').read_bytes());r=json.loads((O/'run.json').read_bytes())
 assert m['id']==17931621124 and m['name']=='civic-crossroads-current-native-v3-ash-800-single-paid-private-title-refresh-retry-actual-webgpu-844x390-private-not-public' and m['size_in_bytes']==3388460 and m['digest']=='sha256:'+q['actual_outer_sha256'] and not m['expired']
 assert m['workflow_run']['id']==r['id']==j['run_id']==51993313703 and j['id']==160756365311 and r['status']==j['status']=='completed' and r['conclusion']==j['conclusion']=='failure'
 assert m['workflow_run']['head_sha']==r['head_sha']=='7f49239e4606bc2269255033bb713bbad5344e18'
 b=(O/'outer.zip').read_bytes();assert len(b)==3388460 and H(b)==q['actual_outer_sha256'];z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
 raw=z.read('actual/receipt.json');assert H(raw)==q['actual_receipt_sha256'];d=json.loads(raw)
 assert d['actual_new_game'] and d['actual_raw_selection'] and not d['complete'] and not d['public'] and d['errors']==q['actual_original_error'] and d['manifest_sha256']=='66093cd865173a8fd78374afb4ce5fceb783eea43a9f03a6c7302bec325efc7b'
 pr=d['actualThreeBuild']['placed'];assert len(pr)==1 and pr[0]['id']==3 and len(pr[0]['mask'])==21
 t=pr[0]['actualProgress'];assert t['actualTerminalReason']=='actual_paid_progress_wall_bound' and t['actualNoResumeOrFallbackRestore']
 for x,f in zip(t['actualV3PhaseWitnesses'],q['actual_four_native_displayed_three_phases']):
  v=x['witness'];assert x['phase']==f['phase'] and v['native']['tick']==v['shown']['tick']==v['evidence']['tick']==f['tick'] and v['native']['sequence']==v['shown']['sequence']==v['evidence']['sequence']==f['sequence'] and v['evidence']['backend']=='webgpu' and not v['evidence']['missing']
  rr=next(a for a in v['evidence']['staticRows']if a['id']=='site:3');assert rr['actual_total_stage_triangles']==f['triangles']
 assert len(t['actualV3PhaseScreenAttempts'])==4 and all(s['actual_same_phase_bracket'] for s in t['actualV3PhaseScreenAttempts'])
 v=t['terminalObservation'];assert v['native']['tick']==v['shown']['tick']==v['evidence']['tick']==419 and v['native']['sequence']==v['shown']['sequence']==v['evidence']['sequence']==1174 and v['native']['site']['done'] and v['shown']['site']['done'] and not v['evidence']['missing'] and not v['fatal'] and not v['actualNativeFallback'] and not v['errors']
 assert t['actualTypedPartialArchive']['sha256']==q['actual_completed_typed_save_sha256']==H(z.read('actual/'+t['actualTypedPartialArchive']['file']))
 for x in q['actual_original_pngs']:assert H(z.read('actual/'+x['file']))==x['sha256']
print('Actual prior 800 scoped phases/terminal/typed warm exact; original aggregate HOLD retained; not public')
