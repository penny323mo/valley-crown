#!/usr/bin/env python3
"""Exact actual prior R3 partial qualification and cache A/B; no fabricated prior paid success."""
import hashlib,json,subprocess,zipfile,io
H=lambda b:hashlib.sha256(b).hexdigest()
def gh(n):return subprocess.check_output(['gh','api','repos/penny323mo/valley-crown/'+n])
def exact_art(p):
 a=json.loads(gh('actions/artifacts/'+str(p['artifact'])));j=json.loads(gh('actions/jobs/'+str(p['job'])));r=json.loads(gh('actions/runs/'+str(p['run'])))
 assert a['id']==p['artifact'] and not a['expired'] and a['workflow_run']['id']==j['run_id']==p['run'] and a['workflow_run']['head_sha']==r['head_sha']==p['commit'] and j['id']==p['job'] and j['conclusion']==r['conclusion']==p['conclusion']
 b=gh('actions/artifacts/'+str(p['artifact'])+'/zip');assert len(b)==p['archive_bytes'] and H(b)==p['archive_sha256'] and a['digest']=='sha256:'+H(b);z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None
 return z
z=exact_art({'artifact':17951467203,'job':160931968578,'run':52047968106,'commit':'f49c2e5cd4feb2d38eb55b54450fe7c02e8ea768','archive_bytes':604600,'archive_sha256':'149ee4706b87534adb84a91f5eb4560e6c52ea8942dee1dd7a0489fd1d6be6fe','conclusion':'failure'})
r=z.read('actual/receipt.json');assert len(r)==2714586 and H(r)=='78f74ca7743ef5d45cad9f4ec93cd584e3e31a3804a2bc4a4d4239b9836c16a4' and z.read('actual.exit').strip()==b'1'
j=json.loads(r);assert not j['complete'] and not j['public'] and j['actual_new_game'] and not j['actualUnexpectedSafeHoldMarkers'] and j['manifest_sha256']=='e1fb6f9e7f50e649a74c162a8a606651f567675f55e38676e5e8ab69443a39a0' and j['pck_sha256']=='910c24722ce0fb20f65b5bce683b820192e600705584140d829745fae61185d8' and j['actualWorkerUiAtomicObservation'] and j['actualSelectedWorkerEmptyBeforeNextAction']
assert j['actualNativeHostProfiles']['cache'] is None and j['actualNativeHostProfiles']['cpu']=='vc-current-native-cpu-terrain-backing/1' and j['actual_selection_scope']['strictEndpoint'] and j['actual_selection_scope']['actual_native_accepted_exact_worker']
u=j['actual_premium_selected_worker'];assert u['tick']==113 and u['sequence']==u['shown']==u['evidenceSequence']==763 and u['selected']==u['displayed']==[6] and u['worker']['id']==6 and u['worker']['cargo_amount']==u['row']['cargo']==0 and u['worker']['cargo_material']==u['row']['material']==-1
assert not j.get('actualMixedPaid') and not j.get('actualFreshWarmPaidMixedComplete') and not j['actualIntegratedNativeControls']['archives']
p=j['actualIntegratedNativeControls']['controls'][-1];a=p['actual'];t=p['tentative'];ph=[e for e in a['events'] if e['type'] in ['pointerdown','pointerup']];c=[e for e in a['events'] if e['type']=='click']
assert p['domain']=='lifecycle' and p['action']=='pause' and p['mode']=='touch' and a['blocked'] and not a['requests'] and not a['replies'] and [e['type'] for e in ph]==['pointerdown','pointerup'] and [e['age'] for e in ph]==[10493,10505] and all(e['trusted'] and e['pointerType']=='touch' and e['primary'] and e['same'] and e['requestCount']==t['requestCount'] and not e['requestsBeforeEvent'] for e in ph) and ph[0]['pointerId']==ph[1]['pointerId']==c[0]['pointerId'] and len(c)==1 and c[0]['trusted'] and c[0]['pointerType']=='touch' and c[0]['age']==15780 and not c[0]['requestsBeforeEvent'] and a['native']['state']==a['shown']['state']=='battle'
assert any('!waitError&&!a.blocked' in e and 'actual-integrated-native-controls.cjs:44' in e for e in j['errors'])
z=exact_art({'artifact':17949413513,'job':160914579656,'run':52042596107,'commit':'6f32f140e6a6fbc0e25c5e9c645cdcef36c7c1a3','archive_bytes':2382976,'archive_sha256':'ecefec862d01716d69a914e54e17303e32bf049d56f1160913ab7efc96f4b180','conclusion':'success'})
rs=[n for n in z.namelist() if n.endswith('actual-cpu-backing-paired-profile.json')];assert len(rs)==1
b=z.read(rs[0]);assert H(b)=='ae230b22fe3bdac484e1563b286131a0b447e9f9162fa557710f67d72c632d6d'
q=json.loads(b);assert q['actualCpuBackingEnabledBothArms'] and q['actualPriorNativeReadPixelsRemainZeroBothArms'] and q['actualOutpostCacheRawMovingBufferCalls']['baseline']['calls']==459 and q['actualOutpostCacheRawMovingBufferCalls']['candidate']['calls']==0
print("EXACT R3 PARTIAL RAW+EMPTY CARGO AND STALE PAUSE ZERO NATIVE ACTION; PRIOR CACHE A/B PASS. New paid/cold untested.")
