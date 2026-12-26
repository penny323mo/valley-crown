set -euo pipefail
D=.github/vc-artifact/civic-crossroads-current-integrated-706-three-paid-cold-private
B=.github/vc-artifact/civic-crossroads-safe-verified-art-selected-static-direct-endpoint-private
[[ "$(sha256sum "$B/SHA256SUMS" | cut -d' ' -f1)" == "60ab8841b3ee9e7f5d56bf4a4328107b9b07f98b751fb648f124a3692ba0d3d7" ]]
(cd "$B";sha256sum -c SHA256SUMS)
G=.github/vc-artifact/civic-crossroads-r272-premium-current-iron-gather-private
[[ "$(sha256sum "$G/SHA256SUMS" | cut -d' ' -f1)" == "fb97ec0ab797fd8c1c5ede3d20ed9241d48874f84aaab2ec8fa3bc077d60edff" ]]
(cd "$G";sha256sum -c SHA256SUMS)
O="$RUNNER_TEMP/integrated-727-source-art-single-windows";mkdir -p "$O"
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
