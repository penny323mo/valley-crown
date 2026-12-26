set -euo pipefail
N=.github/vc-artifact/civic-crossroads-current-native-v3-ash-838-count-warden-static-opening-private
[[ "$(gh api "repos/$GITHUB_REPOSITORY/commits/$GITHUB_SHA" --jq '.files[].filename')" == "$N/approved.json" ]]
(cd "$N";sha256sum -c SHA256SUMS)
python - "$N" <<'PYMARK'
from pathlib import Path
import json,hashlib,sys
p=Path(sys.argv[1]);H=lambda b:hashlib.sha256(b).hexdigest()
a=json.loads((p/'approved.json').read_bytes())
assert a['schema']=='vc-838-count-warden-private-static-opening-activation/1' and a['private'] and not a['public'] and not a['publish'] and a['actual_live_pending'] and a['actual_832_and_727_four_each_pass'] and a['no_paid_cold_claim']
assert a['actual_manifest_sha256']==H((p/'manifest.json').read_bytes())=='f136c14d9ffba5740f273501f5437d7293aeb412fba0a2c99a13976b0698c38c' and a['actual_runner_sha256']==H((p/'run-static-count-838.cjs').read_bytes())=='3aa4142199c34ff369d0c0fad1845ae1ae8bbe75ef86f3ed4ba84abea3aca1ce' and a['actual_prior_proof_sha256']==H((p/'prior-eight-proofs.json').read_bytes()) and a['checksum_manifest_sha256']==H((p/'SHA256SUMS').read_bytes())
PYMARK
O="$RUNNER_TEMP/integrated-727-source-art-single-windows";mkdir -p "$O/warden-838-prior"
for id in 17935434410 17935854007 17935888501 17934538763 17934559443 17934336624 17933654683 17933782707;do
 gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/$id" > "$O/warden-838-prior/$id-meta.json"
 curl -fsSL --proto '=https' --proto-redir '=https' --max-time 120 --max-filesize 8000000 -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/$GITHUB_REPOSITORY/actions/artifacts/$id/zip" -o "$O/warden-838-prior/$id.zip"
done
for job in 160806816415 160806816348 160806816034 160796556845 160795241248 160788172039 160788171842 160788172128;do
 gh api "repos/$GITHUB_REPOSITORY/actions/jobs/$job" > "$O/warden-838-prior/$job-job.json"
done
python - "$N" "$O/warden-838-prior" <<'PYEIGHT'
from pathlib import Path
import hashlib,json,zipfile,sys
p,o=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest()
a=json.loads((p/'prior-eight-proofs.json').read_bytes());assert a['schema']=='vc-838-prior-832-and-727-eight-actual-opening-proofs/1' and not a['public'] and not a['paid'] and not a['cold']
assert sorted((x['scope'],x['count'],tuple(x['viewport'])) for x in a['arms'])==sorted((s,c,v) for s in ('832','727') for c in (2,6) for v in ((568,320),(844,390)))
for d in a['arms']:
 i,j=d['artifact'],d['job'];c=d['count'];v=d['viewport'];m=json.loads((o/f'{i}-meta.json').read_bytes());job=json.loads((o/f'{j}-job.json').read_bytes());z=o/f'{i}.zip'
 assert job['id']==j and job['run_id']==d['run'] and job['status']=='completed' and job['conclusion']=='success'
 assert m['id']==i and m['size_in_bytes']==d['bytes']==z.stat().st_size and m['digest']=='sha256:'+d['sha256']=='sha256:'+H(z.read_bytes()) and not m['expired'] and m['workflow_run']['id']==d['run'] and m['workflow_run']['head_sha']==d['head']
 with zipfile.ZipFile(z) as f:
  assert f.testzip() is None and int(f.read('actual.exit').decode().strip())==0
  bb=f.read('actual/receipt.json');r=json.loads(bb);assert H(bb)==d['receipt'] and r['count']==c and r['complete'] and not r['public'] and not r['errors'] and all(q['ok'] for q in r['checks'])
  if d['scope']=='832':
   assert r['viewport']==v and len(r['checks'])==16 and r['actualNoInjectedProductHost'] and r['actualNoArgs'] and not r['paid'] and not r['cold'] and not r['fullRelease']
   assert H(f.read('count-product-832/manifest.json'))=='2f8a69e8e9fcfcf6cd3b39bae538d3d0d5d4ad19511119e75c32a59c4fd08ae8'
   q=r['opening']['owned'];assert q['pa']['session']==q['fr']['session']==q['re']['session'] and q['pa']['tick']==q['fr']['tick'] and q['fr']['actual_gpu_queue_completed'] and q['intent']['actual_title_intent']['kind']=='new' and q['intent']['actual_title_intent']['count']==c and q['intent']['actual_title_intent']['accepted'] and q['intent']['actual_title_intent']['consumed']
   assert len(r['titleActions'])==5 and all(x['actual']['reply']['accepted'] for x in r['titleActions'])
   rr=r['selected']['requests'];assert len(rr)==2 and rr[0]['type']=='tap' and rr[1]['action']=='deck_open' and all(any(x['request_id']==y['request_id'] and x['accepted'] for x in r['selected']['replies']) for y in rr)
   for e in (r['opening']['actualArt'],r['selected']['evidence']):
    assert e['explicitMapCount']==c and e['actualCandidateMatureCountCanopy'] and e['actualNewOrganicRoadCountArt'] and len(e['currentWoodsArt']['rendered'])==6 and e['currentTerrainArt']['roadContinuity']['actual_admitted_native_road_cells']==(258 if c==2 else 101)
   shots=r['screens']
  else:
   assert r['viewport']=='x'.join(map(str,v)) and len(r['checks'])==34 and r['actual_count_warden_live_authority_pass'] and r['actual_saves_unmodified'] and not r['actual_webgpu_game']
   assert H(f.read('combined-count-warden-private/combined-count-overlay-receipt.json'))=='4aae8ee35f4964e56a4beb599594325a9196efce518ece426e3377b930a9180e' and H(f.read('combined-count-warden-private/combined-compact-ui-receipt.json'))=='3fd6fd462a01fa8720ecca3fe57e14f07b82542932c9a97bbf0aadca26075075'
   rr=r['actualSelectedContext']['actual'];assert len(rr['requests'])==3 and [x.get('action',x['type']) for x in rr['requests']]==['resume','tap','deck_open'] and all(any(x['request_id']==y['request_id'] and x['accepted'] for x in rr['replies'])for y in rr['requests'])
   for k in ('actualThreeFirst','actualThreeLive','actualCombinedSelectedContextArt'):
    x=r[k];e=x['evidence'];u=next(t for t in e['tevy']['rendered']if t['id']=='keep:0');assert u['triangles']==(8292 if c==2 else 5036) and u['actual_current_occupied_cells']==(81 if c==2 else 60) and u['actual_full_triangle_sat'] and 0<e['draws']<=(196 if c==2 else 175) and e['lighting']['within_target_texel'] and e['lighting']['shadow_world_units_per_texel']<=.04 and x['gpu']['actual_gpu_queue_completed'] and not x['gpu']['device_lost'] and not x['gpu']['uncaptured_errors']
   shots=r['screenshots']
  for sh in shots:
   b=f.read('actual/'+sh['file']);assert sh['unmodified'] and H(b)==sh['sha256'] and len(b)==sh['bytes']
  (o/f'{i}-receipt.json').write_bytes(bb)
PYEIGHT
