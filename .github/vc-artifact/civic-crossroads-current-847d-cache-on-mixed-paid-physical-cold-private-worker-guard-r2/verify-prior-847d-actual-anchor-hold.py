#!/usr/bin/env python3
"""Exact prior cache-on opening and unknown raw worker anchor HOLD; never imply no prior physical attempt."""
import subprocess,hashlib,json,zipfile,io
H=lambda b:hashlib.sha256(b).hexdigest()
def gh(n):return subprocess.check_output(['gh','api','repos/penny323mo/valley-crown/'+n])
a=json.loads(gh('actions/artifacts/17952646519'));j=json.loads(gh('actions/jobs/160938945844'));r=json.loads(gh('actions/runs/52050127179'))
assert not a['expired'] and a['id']==17952646519 and a['workflow_run']['id']==j['run_id']==52050127179 and a['workflow_run']['head_sha']==r['head_sha']=='bc905995390b10936e849a7b916a09e5f6db3d3b' and j['conclusion']==r['conclusion']=='failure'
b=gh('actions/artifacts/17952646519/zip');assert len(b)==581403 and H(b)=='439b5130c6ddb4de6e33aa061312098598f5a56baf971c111e54a2963f8baf93' and a['digest']=='sha256:'+H(b)
with zipfile.ZipFile(io.BytesIO(b)) as z:
 assert z.testzip() is None and z.read('actual.exit').strip()==b'1'
 raw=z.read('actual/receipt.json');assert len(raw)==884496 and H(raw)=='8a003335a86104c82b4bf1a5606c4585d50d319697982cf20eeb7d23496f710f'
 assert H(z.read('coherent-847b/manifest.json'))=='8bf4bef094f5edae6df154e721d6c6d39fe5e42a0f016f10c95bc3ba7e933c04'
 assert H(z.read('actual/01-actual-static-new-three-opening.png'))=='5af85ad8af30ec209cfaeabfafe4b05c73c179d3f59c2a533ad146c0e2b1ebac'
 q=json.loads(raw);assert not q['complete'] and not q['public'] and q['actual_new_game'] and q['actual_opening'] and len(q['titleActions'])==5 and not q['actualUnexpectedSafeHoldMarkers'] and q['manifest_sha256']=='8bf4bef094f5edae6df154e721d6c6d39fe5e42a0f016f10c95bc3ba7e933c04' and q['pck_sha256']=='910c24722ce0fb20f65b5bce683b820192e600705584140d829745fae61185d8'
 assert q['actualNativeHostProfiles']=={'cpu':'vc-current-native-cpu-terrain-backing/1','cache':'vc-current-native-outpost-support-cpu-cache/1','armour':'vc-current-donor-polearm-source-v1','mounted':'vc-current-native-mounted-procedural-pose-v1'}
 assert q['actualFirstRendererReadiness']['observed']['evidence']['backend']=='webgpu' and not q['actualFirstRendererReadiness']['observed']['evidence']['missing'] and q['actualOwnWardenV2Warm']
 p=q['actualIntegratedWorkerQueuedAnchors'][-1];o=p['originalPlan'];assert o['id']==3 and o['tick']==103 and o['sequence']==682 and o['css']==[418,278] and o['priorCount']==2 and o['passiveCount']==0 and p['refreshed'] is None and p['actual_error'] is None
 assert not q.get('actual_raw_worker_selection_attempt') and not q.get('actual_practical_raw_selection') and not q.get('actualMixedPaid') and not q.get('actualMixedCombat') and not q.get('actualSameProfileCold')
 assert not q['actualIntegratedNativeControls']['archives'] and not q['actualIntegratedNativeControls']['controls']
 assert any('HOLD same-CDP actor anchor not valid, raw possibly dispatched once; no repeat' in e for e in q['errors'])
print("Exact prior actual cache-on opening and unknown physical selection anchor HOLD; no paid or cold qualification.")
