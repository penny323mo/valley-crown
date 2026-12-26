set -euo pipefail
D=.github/vc-artifact/civic-crossroads-current-integrated-706-three-paid-cold-private
X=.github/vc-artifact/civic-crossroads-current-integrated-706-three-paid-cold-r2-private
Q=.github/vc-artifact/civic-crossroads-current-native-stage-actual-live-717-r4-utf8-private
F=.github/vc-artifact/civic-crossroads-current-six-flag-actual-live-724-private
M=.github/vc-artifact/civic-crossroads-current-native-five-stage-road-flag-727-single-paid-private
Z=.github/vc-artifact/civic-crossroads-r727-current-2-6-opening-private
N=.github/vc-artifact/civic-crossroads-r727-current-2-6-opening-marker-retry-private
P=.github/vc-artifact/civic-crossroads-r727-current-2-6-five-canopy-frozen-pair-private
B=.github/vc-artifact/civic-crossroads-safe-verified-art-selected-static-direct-endpoint-private
G=.github/vc-artifact/civic-crossroads-r272-premium-current-iron-gather-private
O="$RUNNER_TEMP/integrated-727-source-art-single-windows";mkdir -p "$O"
case "${VC_MATRIX_COUNT}" in
  2) uiid=17928837414; uijob=160748506202; uisize=6665755; woods=17929737399; wjob=160753771003; roads=17930745701; rjob=160761214720 ;;
  6) uiid=17928933906; uijob=160748506308; uisize=5706802; woods=17928444309; wjob=160753771392; roads=17930091759; rjob=160761214299 ;;
  *) exit 1 ;;
esac
for tuple in "ui:$uiid:$uijob" "woods:$woods:$wjob" "road:$roads:$rjob";do
  IFS=: read -r label aid jid <<<"$tuple"
  gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/$aid" >"$O/prior-combined-$label-meta.json"
  gh api "repos/$GITHUB_REPOSITORY/actions/jobs/$jid" >"$O/prior-combined-$label-job.json"
done
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 120 --max-filesize "$uisize" -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/$GITHUB_REPOSITORY/actions/artifacts/$uiid/zip" -o "$O/prior-combined-ui.zip"
python - "$O" "${VC_MATRIX_COUNT}" <<'PYCOMBINEDPRIOR'
from pathlib import Path
import sys,json,hashlib,zipfile
p=Path(sys.argv[1]);n=int(sys.argv[2]);H=lambda b:hashlib.sha256(b).hexdigest()
pins={2:[(17928837414,160748506202,6665755,'5341fa37c20f70860a2d3657be43732f58894d037613e6c834dbc30cfc72e784'),(17929737399,160753771003,3193175,'a097a93124e10d5572b78727861e393d3a0240cae739ce5db0c748870fd17814'),(17930745701,160761214720,1259494,'f17eecf825bc23438101917f6c8c3187c9954df7410ff25745c623de013582aa')],6:[(17928933906,160748506308,5706802,'2189efafd16a29b97779dd7d40b8cae7a5dfa19c953f84b56afae667b8d3c9ed'),(17928444309,160753771392,2930405,'0d30a4b6a7f0d6209fdb1ecd378b3f8df8a25f7d47685164fd142d89f5857841'),(17930091759,160761214299,1059146,'67396a73ab3816873944bd956c420220ec195bff81f1c2355a73cbec824b3150')]}
runs=[(51990857617,'ffbcf51e0f2126ad01bb37a69cbd67c3e6f6ef9d'),(51992501943,'853ec4a917dd91ffa5bf1205beeb7e7949687481'),(51994849695,'3d2d3682df2df9ed7b4e9b87bf26073366fb875d')]
for label,(aid,jid,size,outer),(run,head) in zip(('ui','woods','road'),pins[n],runs):
 a=json.loads((p/f'prior-combined-{label}-meta.json').read_bytes());j=json.loads((p/f'prior-combined-{label}-job.json').read_bytes());assert a['id']==aid and j['id']==jid and a['size_in_bytes']==size and a['digest']=='sha256:'+outer and not a['expired'] and a['workflow_run']['id']==j['run_id']==run and a['workflow_run']['head_sha']==head and j['status']=='completed' and j['conclusion']=='success'
raw=(p/'prior-combined-ui.zip').read_bytes();assert len(raw)==pins[n][0][2] and H(raw)==pins[n][0][3]
with zipfile.ZipFile(p/'prior-combined-ui.zip') as z:
 assert z.testzip() is None and z.read('actual.exit').strip()==b'0';rb=z.read('actual/receipt.json')
assert H(rb)=={2:'c2cf7ca25c87a99bc72abd7dee18caeb12cf63b700d64a2d937455a59e72baea',6:'725360082cfaf4331cbaa744209f0a2b5993c9644c8842810f2a69c4441282ac'}[n];a=json.loads(rb)
assert a['viewport']=='844x390' and a['count']==n and a['complete'] and not a['errors'] and a['actual_saves_unmodified'] and len(a['checks'])==31 and all(x['ok']for x in a['checks']) and a['actualSelectedContext']['layout']['allVisibleReconciled'] and a['actualSelectedContext']['layout']['deck'] and a['actualSelectedCompact']['portrait']['loaded']
(p/'prior-combined-ui-receipt.json').write_bytes(rb)
PYCOMBINEDPRIOR
count=${VC_MATRIX_COUNT}
case "$count" in
  2) aid=17928112288; jid=160740164874; bound=3101753 ;;
  6) aid=17928385411; jid=160740164568; bound=2825151 ;;
  *) exit 1 ;;
esac
gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/$aid" >"$O/actual-prior-frozen-count-meta.json"
gh api "repos/$GITHUB_REPOSITORY/actions/jobs/$jid" >"$O/actual-prior-frozen-count-job.json"
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 120 --max-filesize "$bound" -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/$GITHUB_REPOSITORY/actions/artifacts/$aid/zip" -o "$O/actual-prior-frozen-count.zip"
python - "$O" "$count" "$aid" "$jid" <<'PYACTUALFROZEN'
import hashlib,json,sys,zipfile
from pathlib import Path
from collections import Counter
o=Path(sys.argv[1]);count,aid,jid=map(int,sys.argv[2:]);h=lambda b:hashlib.sha256(b).hexdigest()
pins={2:[17928112288,160740164874,3101753,'57eb2fc30e1d958478c6969a78c8bb935350dfbcb77b87c867abd460914e0a9b',818838,'26d8daf51a00b68d07d2a304739fba83de195231ba65cb3c5958d2a80de025f3',99959,'bf8530d7c75245627468714ca502f636febfc97367e99d1c04075522e37d21e4',0,2],6:[17928385411,160740164568,2825151,'e1ab9394480f601432af3125b7e52c7e32fba1fb855311155fdfb0df5b054538',1638132,'0faed0c10520fa89c3c779c4741057c61410cdac5e1b9328dd3e42ebca67c891',108810,'256e7e65293d1613fa8d75d43f5423e90d8889cb76ba4100706b75814fce72db',1,3]}
i,j,n,outer,bn,bh,rn,rh,tick,seq=pins[count];a=json.loads((o/'actual-prior-frozen-count-meta.json').read_bytes());q=json.loads((o/'actual-prior-frozen-count-job.json').read_bytes());zraw=(o/'actual-prior-frozen-count.zip').read_bytes()
assert aid==i==a['id'] and jid==j==q['id'] and len(zraw)==n==a['size_in_bytes'] and h(zraw)==outer and a['digest']=='sha256:'+outer and not a['expired'] and a['workflow_run']['id']==q['run_id']==51988224508 and a['workflow_run']['head_sha']=='3966b5cd7a5befb1a317288058d77faacdabf766' and q['status']=='completed' and q['conclusion']=='success'
assert a['name']==f'vc-r727-actual-count-{count}p-webgpu-opening-marker-retry-private-not-public'
with zipfile.ZipFile(o/'actual-prior-frozen-count.zip') as z:
 assert len(z.namelist())==42 and len(set(z.namelist()))==42 and z.testzip() is None and z.read('actual.exit').strip()==b'0'
 b=z.read('actual/actual-native-snapshot.json');r=z.read('actual/receipt.json')
assert len(b)==bn and h(b)==bh and len(r)==rn and h(r)==rh
a=json.loads(r);s=json.loads(b)
assert a['count']==count and a['complete'] and a['actual_three_renderer'] and a['actual_native_opening'] and a['actual_opening_render_and_raw_resume'] and a['actual_saves_unmodified'] and not a['public'] and not a['playable'] and not a['errors']
assert a['snapshot']['sha256']==bh and a['snapshot']['bytes']==bn and a['snapshot']['tick']==s['tick']==tick and a['snapshot']['sequence']==s['sequence']==seq and a['snapshot']['session']==s['session']==1 and s['terrain_art_current']['actual_map_count']==count and s['active'] and s['seat']==0 and s['lineage']==3
(o/'actual-frozen-count-packet.json').write_bytes(b)
(o/'actual-prior-frozen-count-receipt.json').write_bytes(r)
PYACTUALFROZEN
for id in 17927741822 17926304355;do
  gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/$id" > "$O/prior-count-$id-meta.json"
  curl -fsSL --proto '=https' --proto-redir '=https' --max-time 120 --max-filesize 2000000 -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/$GITHUB_REPOSITORY/actions/artifacts/$id/zip" -o "$O/prior-count-$id.zip"
done
python - "$N" "$O" <<'PY_ACTUAL_COUNT_HOLD'
import hashlib,json,sys,zipfile
from pathlib import Path
n,o=map(Path,sys.argv[1:]);h=lambda b:hashlib.sha256(b).hexdigest();r=json.loads((n/'prior-actual-count-timing-hold.json').read_bytes())
for x in r['arms']:
 i=x['artifact_id'];m=json.loads((o/f'prior-count-{i}-meta.json').read_bytes());p=o/f'prior-count-{i}.zip'
 assert m['id']==i and m['size_in_bytes']==p.stat().st_size==x['outer_bytes'] and m['digest']=='sha256:'+x['outer_sha256']=='sha256:'+h(p.read_bytes()) and not m['expired'] and m['workflow_run']['head_sha']==r['actual_activation'] and m['workflow_run']['id']==x['run']
 with zipfile.ZipFile(p) as z:
  assert z.testzip() is None;rb=z.read('actual/receipt.json');sb=z.read('actual/actual-native-snapshot.json');a=json.loads(rb);s=json.loads(sb)
  assert h(rb)==x['receipt_sha256'] and h(sb)==x['snapshot_sha256'] and a['count']==x['count'] and a['pck_sha256']==r['actual_pck_sha256'] and a['actual_native_opening'] and a['actual_saves_unmodified'] and not a['actual_three_renderer'] and not a['actual_webgpu_game'] and not a['complete'] and not a['public']
  assert len(a['errors'])==1 and a['checks'][-1]=={'name':'actual native count safe pre-world viewport lease and exact signed model, no late cull','ok':False} and all(q['ok'] for q in a['checks'][:-1])
  k=a['markers'][0];v=json.loads(k['raw'].removeprefix('VC_VIEWPORT_3D_PROBE '));assert len(a['markers'])==1 and k['stage']=='first-active-snapshot' and k['raw']==x['native_marker'] and v['stage']=='before_native_world_rebuild' and v['native_tick']==0 and v['actual_disable_3d'] and not v['saved_disable_3d'] and str(v['model_id'])==s['native_viewport_recovery']['actual_model_identity']==x['actual_model_identity']
  assert s['native_viewport_recovery']==x['native_recovery'] and a['authority']==x['actual_authority'] and a['nonwood']==x['actual_nonwood']
PY_ACTUAL_COUNT_HOLD
gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/$TRANSFER_ID" >"$O/transfer-meta.json"
python - "$O/transfer-meta.json" <<'PY'
import os,json,sys
p=json.load(open(sys.argv[1]));assert p['id']==int(os.environ['TRANSFER_ID']) and p['digest']=='sha256:'+os.environ['TRANSFER_SHA'] and p['name']=='civic-crossroads-r268c-actual-safe-device-recovery-exact-transfer-private' and p['workflow_run']['id']==51939379343 and p['workflow_run']['head_sha']=='931fd700c56384b311d9bab3784dcde6e34197ad' and not p['expired']
PY
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 300 -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/$GITHUB_REPOSITORY/actions/artifacts/$TRANSFER_ID/zip" -o "$O/transfer.zip"
python "$B/verify-transfer.py" "$O/transfer.zip" "$O/transfer" "$TRANSFER_SHA" "$MANIFEST_SHA"
rm "$O/transfer.zip"
gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/17913940895" >"$O/actual-telemetry-meta.json"
python - "$O/actual-telemetry-meta.json" <<'PY2'
import json,sys
a=json.load(open(sys.argv[1]));assert a['id']==17913940895 and a['name']=='civic-crossroads-r272-live-price-logistics-official-exact-reference-NOT-PUBLIC' and a['size_in_bytes']==67454207 and a['digest']=='sha256:511020a8bd6fca42be847d88eaaafd6b17ff0cae3a3fe9e55c6c0cf9cabe3435' and a['workflow_run']['id']==51951549940 and a['workflow_run']['head_sha']=='0b923e384f5130fd5641a204d49d025c453b8d8d' and not a['expired']
PY2
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 300 -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/$GITHUB_REPOSITORY/actions/artifacts/17913940895/zip" -o "$O/actual-telemetry.zip"
(cd "$O/transfer";npm ci --ignore-scripts --no-audit --no-fund)
python - "$O/transfer" <<'PY'
import sys,json
from pathlib import Path
p=Path(sys.argv[1]);a=json.loads((p/'runtime/npm-integrity-pins.json').read_bytes());q=json.loads((p/'package-lock.json').read_bytes())
for k,v in a.items():
 x=q['packages']['node_modules/'+k];assert x['version']==v['version'] and x['integrity']==v['integrity']
PY
bash "$D/download-exact-source-assets.sh" "$D" "$O"
gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/17922069555" >"$O/actual-stage-texture-meta.json"
gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/17922932720" >"$O/actual-stage-official-meta.json"
gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/17923647513" >"$O/actual-stage-frozen-meta.json"
gh api "repos/$GITHUB_REPOSITORY/actions/jobs/160708067095" >"$O/actual-stage-frozen-job.json"
python - "$O" <<'PYR4ASSETS'
from pathlib import Path
import json,sys
o=Path(sys.argv[1]);t,a,f,j=[json.loads((o/n).read_bytes()) for n in ('actual-stage-texture-meta.json','actual-stage-official-meta.json','actual-stage-frozen-meta.json','actual-stage-frozen-job.json')]
assert t['id']==17922069555 and t['digest']=='sha256:5a1da45fd0546e71de72847ac845e64bfbec4feab0cbef23bf7a0cefdf46f7d9' and t['size_in_bytes']==1147205 and not t['expired']
assert a['id']==17922932720 and a['digest']=='sha256:3cf162d3022ba93388b3678d25a7476c02bf78550a0cefd90998d5ef9f87e5e0' and a['size_in_bytes']==67458543 and a['workflow_run']['id']==51976130654 and a['workflow_run']['head_sha']=='ea3567918c49fc71fdaf6c914d96cf9b43cbedcb' and not a['expired']
assert f['id']==17923647513 and f['digest']=='sha256:0e52b286714d0c1252f7cfd38b2986822f7d532fe6a339a1e222d5399452de62' and f['size_in_bytes']==948745 and f['workflow_run']['id']==j['run_id']==51978113676 and f['workflow_run']['head_sha']=='4f5b9eb46f39ab18c888d252530253a5c216bce6' and j['id']==160708067095 and j['conclusion']=='success' and j['status']=='completed' and not f['expired']
PYR4ASSETS
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 180 --max-filesize 1147205 -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/$GITHUB_REPOSITORY/actions/artifacts/17922069555/zip" -o "$O/actual-stage-textures.zip"
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 300 --max-filesize 67458543 -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/$GITHUB_REPOSITORY/actions/artifacts/17922932720/zip" -o "$O/actual-stage-official.zip"
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 120 --max-filesize 948745 -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/$GITHUB_REPOSITORY/actions/artifacts/17923647513/zip" -o "$O/actual-stage-frozen.zip"
gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/17896132360" >"$O/actual-six-flags-meta.json"
python - "$O/actual-six-flags-meta.json" <<'PYFLAGMETA'
import json,sys
x=json.load(open(sys.argv[1]))
assert x['id']==17896132360 and x['name']=='civic-crossroads-r213-actual-six-authored-flag-prototypes-private-not-public' and x['digest']=='sha256:855689d15ccb4d7994d1574e6288ea84d3940c365e253b46ac5fc44403456263' and x['size_in_bytes']==66502 and x['workflow_run']['id']==51907405870 and x['workflow_run']['head_sha']=='8998b09f935ccf63ebaed499d3dbc960a07c75f7' and not x['expired']
PYFLAGMETA
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 120 --max-filesize 66502 -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/$GITHUB_REPOSITORY/actions/artifacts/17896132360/zip" -o "$O/actual-six-flags.zip"
gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/17927136705" >"$O/actual-two-source-meta.json"
gh api "repos/$GITHUB_REPOSITORY/actions/jobs/160731052044" >"$O/actual-two-source-job.json"
python - "$O" <<'PY727META'
from pathlib import Path
import json,sys
p=Path(sys.argv[1]);m=json.loads((p/'actual-two-source-meta.json').read_bytes());j=json.loads((p/'actual-two-source-job.json').read_bytes())
assert m['id']==17927136705 and m['name']=='civic-crossroads-current-native-count-five-stage-private-official-exact-reference-NOT-PUBLIC' and m['size_in_bytes']==67464154 and m['digest']=='sha256:f7625ea19bfc9b2b0eaec5b517b8adf3375e7e12cf301465958859790b637a25' and m['workflow_run']['id']==j['run_id']==51985357437 and m['workflow_run']['head_sha']=='520cd0e1424a8e688546f204d9b72961d71e915d' and j['id']==160731052044 and j['status']=='completed' and j['conclusion']=='success' and not m['expired']
PY727META
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 300 --max-filesize 67464154 -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/$GITHUB_REPOSITORY/actions/artifacts/17927136705/zip" -o "$O/actual-two-source-official.zip"
