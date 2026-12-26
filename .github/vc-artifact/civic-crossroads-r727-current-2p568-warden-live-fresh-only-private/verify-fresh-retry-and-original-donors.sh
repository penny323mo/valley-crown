set -euo pipefail
N=.github/vc-artifact/civic-crossroads-r727-current-2p568-warden-live-fresh-only-private
[[ "$(gh api "repos/$GITHUB_REPOSITORY/commits/$GITHUB_SHA" --jq '.files[].filename')" == "$N/approved.json" ]]
(cd "$N";sha256sum -c SHA256SUMS)
python - "$N" <<'PYMARK'
from pathlib import Path
import hashlib,json,sys
p=Path(sys.argv[1]);a=json.loads((p/'approved.json').read_bytes());H=lambda b:hashlib.sha256(b).hexdigest()
assert a['schema']=='vc-r727-count-warden-2p568-fresh-only-private/1' and a['private'] and not a['public'] and not a['publish'] and not a['playable'] and a['fixture_only'] and a['actual_three_other_arms_unchanged']
assert a['checksum_manifest_sha256']==H((p/'SHA256SUMS').read_bytes()) and a['retry_driver_sha256']=='8ca049b3bd0b64f52a73a52c8a1c939e23dac6ee8eb99e7eb10e201707a9c6ae'
PYMARK
O="$RUNNER_TEMP/integrated-727-source-art-single-windows";mkdir -p "$O"
for id in 17934520005 17934095921;do
 gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/$id" > "$O/warden-fresh-$id-meta.json"
 curl -fsSL --proto '=https' --proto-redir '=https' --max-time 120 --max-filesize 8000000 -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/$GITHUB_REPOSITORY/actions/artifacts/$id/zip" -o "$O/warden-fresh-$id.zip"
done
python - "$O" <<'PYPRIOR'
from pathlib import Path
import hashlib,json,zipfile,sys
o=Path(sys.argv[1]);H=lambda b:hashlib.sha256(b).hexdigest()
arms=[(17934520005,52003233905,'5721ea406e13d6decacfe27d2ca028eccd3d8ab5',3712386,'6f6f1ed689679a3be9c5f46f9017d44b03392a1b95cf77d88d4419fe424d4dde','efa3333433ce561836aa31197c11f47eb020bba4d6c12489db854f2df0ed066a',False),(17934095921,52002296376,'fad7a0c2a892b2685de5aec9e0b10fd4a8888da1',7005314,'6111d880c56ed98ad5771b8821a0860e0053dbd063184c5351cd728482097190','e7676eb1aecfd4a95500012203f9c80cc538fdfbcb8247719400270ec7537502',True)]
for i,run,head,nb,sha,receipt,passed in arms:
 m=json.loads((o/f'warden-fresh-{i}-meta.json').read_bytes());z=o/f'warden-fresh-{i}.zip';assert m['id']==i and m['size_in_bytes']==nb==z.stat().st_size and m['digest']=='sha256:'+sha=='sha256:'+H(z.read_bytes()) and not m['expired'] and m['workflow_run']['id']==run and m['workflow_run']['head_sha']==head
 with zipfile.ZipFile(z) as f:
  assert f.testzip() is None;bb=f.read('actual/receipt.json');r=json.loads(bb);assert H(bb)==receipt and r['count']==2 and r['complete']==passed and not r['public'] and r['actual_saves_unmodified'] and len(r['checks'])==(34 if passed else 30) and all(q['ok'] for q in r['checks'])
  if passed:
   assert int(f.read('actual.exit').decode().strip())==0 and not r['errors'] and r['viewport']=='844x390'
   d=r['actual568ContextDiagnostic'];x=d['terminal']['sample'];assert len(x['requests'])==3 and [a.get('action',a['type']) for a in x['requests']]==['resume','tap','deck_open'] and len(x['replies'])==3 and all(a['accepted'] for a in x['replies']) and d['rawOnce']['startedAtMs']>=d['rawOnce']['authorizedAtMs']
   assert H(f.read('run-combined-2p844-context-save-fresh.cjs'))=='3d5bbdf7040635f1f76b817d89b0f1e4b4df3c7cbf43113092d1d88dd142f7ea'
  else:
   assert int(f.read('actual.exit').decode().strip())==1 and r['viewport']=='568x320' and r['stage']=='current_compact_selected_unit' and len(r['errors'])==1 and 'A(Date.now()-dAt<=10000)' in r['errors'][0] and 'actual568ContextDiagnostic' not in r and not any(q['file']=='actual-context-open-witness.png' for q in r['screenshots']) and r['actualSelectedCompact']['target']['id']==9
   for v in [r['actualThreeFirst'],r['actualThreeLive']]:
    e=v['evidence'];a=next(q for q in e['tevy']['rendered'] if q['id']=='keep:0');assert a['triangles']==8292 and a['actual_current_occupied_cells']==81 and a['actual_full_triangle_sat'] and a['actual_count2_exact_ward_batch']['actualAfterMeshes']==9 and e['draws']==194 and e['lighting']['within_target_texel'] and e['lighting']['shadow_world_units_per_texel']<=.04 and v['gpu']['actual_gpu_queue_completed'] and not v['gpu']['device_lost'] and not v['gpu']['uncaptured_errors']
   assert H(f.read('combined-count-warden-private/combined-count-overlay-receipt.json'))=='4aae8ee35f4964e56a4beb599594325a9196efce518ece426e3377b930a9180e' and H(f.read('combined-count-warden-private/combined-compact-ui-receipt.json'))=='3fd6fd462a01fa8720ecca3fe57e14f07b82542932c9a97bbf0aadca26075075' and H(f.read('combined-count-warden-private/run-warden-combined-context.cjs'))=='7cc3b3d58d593f6052cacf1689f13d996bf16340bd0cd592bf7e320cf18cda3e'
  for a in r['screenshots']:
   bb2=f.read('actual/'+a['file']);assert a['unmodified'] and H(bb2)==a['sha256'] and len(bb2)==a['bytes']
  (o/f'warden-fresh-{i}-receipt.json').write_bytes(bb)
PYPRIOR
set -euo pipefail
NEW=.github/vc-artifact/civic-crossroads-r727-current-2-6-warden-live-private
(cd "$NEW";sha256sum -c SHA256SUMS)
python - "$NEW" <<'PYWARDENMARK'
from pathlib import Path
import hashlib,json,sys
p=Path(sys.argv[1]);a=json.loads((p/'approved.json').read_bytes());H=lambda b:hashlib.sha256(b).hexdigest()
assert a['schema']=='vc-r727-count-warden-live-opt-in-private/1' and a['private'] and not a['public'] and not a['publish'] and not a['playable'] and a['default_off'] and a['actual_frozen_donor_only'] and a['actual_live_open_resume_selection_context_pending']
assert a['checksum_manifest_sha256']==H((p/'SHA256SUMS').read_bytes())
assert a['runtime_host_sha256']=='1c5c8cc901b1a89f8169c18169def6da4015416434d8bae09765c28b9f03e5cd' and a['runtime_overlay_sha256']=='3fd6fd462a01fa8720ecca3fe57e14f07b82542932c9a97bbf0aadca26075075' and a['driver_sha256']=='7cc3b3d58d593f6052cacf1689f13d996bf16340bd0cd592bf7e320cf18cda3e'
PYWARDENMARK
O="$RUNNER_TEMP/integrated-727-source-art-single-windows";mkdir -p "$O"
for id in 17932008938 17931979469;do
 gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/$id" > "$O/warden-frozen-$id-meta.json"
 curl -fsSL --proto '=https' --proto-redir '=https' --max-time 120 --max-filesize 3000000 -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/$GITHUB_REPOSITORY/actions/artifacts/$id/zip" -o "$O/warden-frozen-$id.zip"
done
python - "$O" <<'PYWARDENFROZEN'
from pathlib import Path
import hashlib,json,zipfile,sys
o=Path(sys.argv[1]);H=lambda b:hashlib.sha256(b).hexdigest()
arms=[(2,17932008938,52001937709,'c61556285565b7915ef09ee8ac7b82fbf8b24b70',1740671,'e7a7c48a1a66ef2397e829c0239be06ac91c96dec03d71702075d4eef52a38e1','36199c1a7f5bd6e072107005172452c1c9c2ccb57beb29eca4c1c344c12338f3','26d8daf51a00b68d07d2a304739fba83de195231ba65cb3c5958d2a80de025f3',195,8292,81),(6,17931979469,52000111275,'29fe7454243879095d75c877eaa8ae1c433dc5b8',1372848,'5464bb0ad226a844948d2e6c64800f4a7e12ef4384092e00a5c14b2a2dfd0e0b','29770054d8f375a0ce8e5ebe1a920f62390075f10548cc283327dce2e9326b3a','0faed0c10520fa89c3c779c4741057c61410cdac5e1b9328dd3e42ebca67c891',171,5036,60)]
for c,i,run,head,nb,sha,receipt,pkt,draws,tris,cells in arms:
 m=json.loads((o/f'warden-frozen-{i}-meta.json').read_bytes());z=o/f'warden-frozen-{i}.zip'
 assert m['id']==i and m['size_in_bytes']==nb==z.stat().st_size and m['digest']=='sha256:'+sha=='sha256:'+H(z.read_bytes()) and not m['expired'] and m['workflow_run']['id']==run and m['workflow_run']['head_sha']==head
 with zipfile.ZipFile(z) as f:
  assert f.testzip() is None and int(f.read('actual.exit').decode().strip())==0
  b=f.read('actual/receipt.json');r=json.loads(b)
  assert H(b)==receipt and r['complete'] and not r['public'] and not r['live'] and not r['playable'] and not r['errors'] and r['count']==c and r['actualDetachedPriorNativePacket'] and not r['actualNativeEngineBooted'] and r['packet_sha256']==pkt==H(f.read('actual-frozen-count-packet.json'))
  g=r['geometry'];assert g['newDraws']==draws and g['newKeepTriangles']==tris and g['actualNativeCurrentMask']==cells and g['sameNativeCurrentAuthority']
  for a in r['arms']:
   gpu=a['gpu'];assert gpu['actual_backend']=='webgpu' and gpu['actual_gpu_queue_completed'] and not gpu['device_lost'] and not gpu['uncaptured_errors'] and not a['health']['lost'] and not a['health']['uncaptured'] and a['actualStorage']=={'local':0,'session':0,'noNativeBridge':True}
   im=a['png'];p=f.read('actual/'+im['file']);assert H(p)==im['sha256'] and len(p)==im['bytes']
  own=next(q for q in r['arms'][-1]['evidence']['tevy']['rendered'] if q['id']=='keep:0');assert own['triangles']==tris and own['actual_current_occupied_cells']==cells and own['actual_full_triangle_sat']
  if c==2:
   assert g['actualOriginalStrictDrawCap']==196 and r['pixel']['actualBatchVsUnbatched']['meanAbs']==0 and own['actual_count2_exact_ward_batch']['actualAfterMeshes']==9
  else: assert own['actual_count_specific_original_warden']['actualOriginalAxialGateHall']
  (o/f'warden-frozen-{i}-receipt.json').write_bytes(b)
PYWARDENFROZEN
set -euo pipefail
K=.github/vc-artifact/civic-crossroads-r727-current-2-6-combined-canopy-road-fixed-console-private
U=.github/vc-artifact/civic-crossroads-r727-current-2-6-combined-canopy-road-compact844-private
FIX=.github/vc-artifact/civic-crossroads-r727-current-count-compact-console-private-568-presentation-fix
O="$RUNNER_TEMP/integrated-727-source-art-single-windows";mkdir -p "$O"
(cd "$K";sha256sum -c SHA256SUMS)
(cd "$FIX";sha256sum -c SHA256SUMS)
python - "$K" "$U" "$FIX" <<'PYFIXCOMB'
from pathlib import Path
import hashlib,json,sys
k,u,f=map(Path,sys.argv[1:]);h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();a=json.loads((k/'approved.json').read_bytes());p=json.loads((k/'prior-actual-combined-hold-and-fixed-ui.json').read_bytes())
assert a['schema']=='vc-r727-combined-canopy-road-fixed-console-private/1' and a['private'] and not a['public'] and not a['publish'] and not a['playable'] and a['actual_combined_fixed_context_pending'] and a['actual_844_568_count_2_6'] and a['actual_world_18_source_files_unchanged'] and a['actual_only_one_ui_module_changed'] and a['no_paid_save_cold_claim']
assert h(k/'SHA256SUMS')==a['checksum_manifest_sha256']=='fb2bff8030932cd708cac570a445b85e9307602f008d913710dd1d3d73840cba' and h(k/'prior-actual-combined-hold-and-fixed-ui.json')==a['prior_actual_proof_sha256']=='3831a8e77c86957689b9db87f1f421aae150d2b22d2214f6711cb6d0b193156d'
assert h(u/'SHA256SUMS')==a['prior_combined_source_manifest_sha256']=='0054d0569ef93f86cac6438982a906168c6c012491b1101f28138188fb739070' and h(u/'approved.json')==a['prior_combined_source_marker_sha256']=='19be03044c979f15e1be526a3a74196e30e29c45dbdb1cf9edca4162fab1c15d'
assert h(f/'SHA256SUMS')==a['prior_fixed_ui_manifest_sha256']=='9caa2b45a19837090e77d1e70b9b7980f23f558d8ca88d3b084ef4da99fc4535' and h(f/'approved.json')==a['prior_fixed_ui_marker_sha256']=='4f27de6a32b6032be03aa71863cf05e89494be0eb30ed7ac520dfb375c0e7df6'
assert a['fixed_combined_world_sha256']==p['actual_unchanged_world_sha256']=='4aae8ee35f4964e56a4beb599594325a9196efce518ece426e3377b930a9180e' and a['fixed_combined_ui_sha256']==p['actual_fixed_ui_sha256']=='43ff3244e10306667a58af9ab8859f2334b638dd394980834ea181bd315ab512' and a['fixed_combined_runner_sha256']=='89ced00db40099ec4955e9182c1080ba00802b269694cb7253c9839e45335470'
assert p['prior_combined_hold_run']==51995946658 and p['actual_independent_fixed_ui_run']==51997238415 and h(f/'delta/runtime/battle-console-count-v2.mjs')==p['actual_fixed_module_sha256']=='e3088166f43dac13776773f54d89e644e35cdc293b2cb82359edaa069a791c8f' and not p['public']
PYFIXCOMB
for id in 17931515058 17931735932 17931072850 17932180606;do
  gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/$id" > "$O/combined-fix-prior-$id-meta.json"
  curl -fsSL --proto '=https' --proto-redir '=https' --max-time 120 --max-filesize 7000000 -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/$GITHUB_REPOSITORY/actions/artifacts/$id/zip" -o "$O/combined-fix-prior-$id.zip"
done
python - "$K" "$O" <<'PYFIXPRIORS'
from pathlib import Path
import json,hashlib,zipfile,sys
k,o=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest();p=json.loads((k/'prior-actual-combined-hold-and-fixed-ui.json').read_bytes())
for key,run,head,complete in [('combined_844_hold',p['prior_combined_hold_run'],p['prior_combined_hold_activation'],False),('independent_fixed_568_pass',p['actual_independent_fixed_ui_run'],p['actual_independent_fixed_ui_activation'],True)]:
 assert sorted(a['count']for a in p[key])==[2,6]
 for a in p[key]:
  i=a['artifact_id'];m=json.loads((o/f'combined-fix-prior-{i}-meta.json').read_bytes());z=o/f'combined-fix-prior-{i}.zip';assert m['id']==i and m['size_in_bytes']==a['bytes']==z.stat().st_size and m['digest']=='sha256:'+a['archive_sha256']=='sha256:'+H(z.read_bytes()) and not m['expired'] and m['workflow_run']['id']==run and m['workflow_run']['head_sha']==head
  with zipfile.ZipFile(z) as f:
   assert f.testzip() is None;b=f.read('actual/receipt.json');r=json.loads(b);assert H(b)==a['receipt_sha256'] and r['count']==a['count'] and r['complete']==complete and not r['public'] and all(x['ok']for x in r['checks']) and r['screenshots']==a['actual_screenshots']
   if complete:
    assert r['viewport']=='568x320' and len(r['checks'])==31 and not r['errors'] and r['actual_saves_unmodified'] and r['actualSelectedContext']['layout']['allVisibleReconciled'] and [x['action']for x in r['actual568ContextDiagnostic']['terminal']['sample']['requests'] if x['type']!='tap']==['resume','deck_open'] and len(r['actual568ContextDiagnostic']['terminal']['sample']['requests'])==3
   else:
    assert r['viewport']=='844x390' and len(r['checks'])==30 and r['errors']==a['actual_errors'] and H(f.read('combined-count-private/combined-count-overlay-receipt.json'))==p['actual_unchanged_world_sha256'] and H(f.read('combined-count-private/combined-compact-ui-receipt.json'))==p['actual_old_ui_sha256']
   for shot in r['screenshots']:
    b=f.read('actual/'+shot['file']);assert shot['unmodified'] and H(b)==shot['sha256'] and len(b)==shot['bytes']
PYFIXPRIORS
