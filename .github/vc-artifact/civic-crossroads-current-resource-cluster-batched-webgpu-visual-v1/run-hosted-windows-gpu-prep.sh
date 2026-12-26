#!/usr/bin/env bash
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true && "$RUNNER_OS" == Windows && $# == 1 ]]
Q="$(cd "$(dirname "$0")" && pwd -P)";OUT="$1";test ! -e "$OUT";mkdir -p "$OUT"
(cd "$Q";sha256sum -c SHA256SUMS)
: "${GH_TOKEN:?read-only native artifact token required}"
# Same previously authenticated materialize job; later R209g live HOLD is not
# claimed as full gameplay, but asset-transfer job actually completed success.
gh api repos/penny323mo/valley-crown/actions/artifacts/17895812825 >"$OUT/transfer-meta.json"
gh api repos/penny323mo/valley-crown/actions/runs/51906796453/jobs >"$OUT/transfer-jobs.json"
python - "$OUT" <<'PY'
from pathlib import Path
import json,sys
p=Path(sys.argv[1]);a=json.loads((p/'transfer-meta.json').read_bytes());j=json.loads((p/'transfer-jobs.json').read_bytes());k=next(x for x in j['jobs']if x['id']==160482636452);assert a['id']==17895812825 and a['name']=='civic-crossroads-r209g-exact-actual-live-transfer-private' and a['size_in_bytes']==87800093 and a['digest']=='sha256:d92bce79e81340867744a1bceeaa51a7f909fd42726d13912e55f9b95b983f38' and a['workflow_run']['head_sha']=='4fe301b7b20b2bdf6cf76cae9d6bbfbadaca6ccb' and a['workflow_run']['id']==51906796453 and not a['expired'] and k['status']=='completed' and k['conclusion']=='success'
PY
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 240 --max-filesize 87800093 -H "Authorization: Bearer $GH_TOKEN" https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/17895812825/zip -o "$OUT/transfer.zip"
python "$Q/verify_exact_prior_gpu_transfer.py" "$OUT/transfer.zip" "$OUT/transfer"
T="$OUT/transfer";(cd "$T";npm ci --ignore-scripts --no-audit --no-fund)
python - "$T" <<'PY'
from pathlib import Path
import json,sys
p=Path(sys.argv[1]);a=json.loads((p/'runtime/npm-integrity-pins.json').read_bytes());q=json.loads((p/'package-lock.json').read_bytes());assert all(q['packages']['node_modules/'+k]['version']==v['version'] and q['packages']['node_modules/'+k]['integrity']==v['integrity'] for k,v in a.items())
PY
python "$Q/materialize_apple_source.py" "$T/assets"
python "$Q/assemble_actual_gpu_overlay.py" "$T" "$Q" "$OUT/source" > "$OUT/actual-gpu-source-binding.json"
# Exact R224 genuine actual original baseline and native current packet.
gh api repos/penny323mo/valley-crown/actions/artifacts/17898366335 >"$OUT/r224-meta.json"
gh api repos/penny323mo/valley-crown/actions/runs/51912256974/jobs >"$OUT/r224-jobs.json"
python - "$OUT" <<'PY2'
from pathlib import Path
import json,sys
p=Path(sys.argv[1]);a=json.loads((p/'r224-meta.json').read_bytes());j=json.loads((p/'r224-jobs.json').read_bytes());k=next(x for x in j['jobs']if x['id']==160500022390);assert a['id']==17898366335 and a['size_in_bytes']==1276696 and a['digest']=='sha256:d13f828273b85a833cdf6668e5703c222054b72ab0c81fca66e5c7ae733017e9' and a['workflow_run']['head_sha']=='a307c03171582282254eb7429157d0f8a2740deb' and a['workflow_run']['id']==51912256974 and not a['expired'] and k['status']=='completed' and k['conclusion']=='success'
PY2
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 120 --max-filesize 1276696 -H "Authorization: Bearer $GH_TOKEN" https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/17898366335/zip -o "$OUT/r224.zip"
python "$Q/extract_exact_resource_baseline.py" "$Q" "$OUT/r224.zip" "$OUT/native" >"$OUT/actual-native-input-binding.json"
python "$Q/audit_materialized_whole_art.py" "$T/assets" >"$OUT/actual-asset-binding.json"
mkdir "$OUT/resource-cluster-pair"
gh api repos/penny323mo/valley-crown/actions/artifacts/17899561853 >"$OUT/prior-cluster-meta.json"
gh api repos/penny323mo/valley-crown/actions/runs/51915428348/jobs >"$OUT/prior-cluster-jobs.json"
python - "$OUT" <<'PY'
from pathlib import Path
import json,sys
p=Path(sys.argv[1]);a=json.loads((p/'prior-cluster-meta.json').read_bytes());j=json.loads((p/'prior-cluster-jobs.json').read_bytes());k=next(x for x in j['jobs']if x['id']==160510104987);assert a['id']==17899561853 and a['size_in_bytes']==1279301 and a['digest']=='sha256:83f8d9dec6604674bd61d4d84dd072c6dad09c8d9eb1896d7c60aee38b25619d' and a['workflow_run']['head_sha']=='603c2a2ce105add670ddc73f6a3741690b5a586f' and a['workflow_run']['id']==51915428348 and not a['expired'] and k['status']=='completed' and k['conclusion']=='failure'
PY
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 120 --max-filesize 1279301 -H "Authorization: Bearer $GH_TOKEN" https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/17899561853/zip -o "$OUT/prior-cluster.zip"
python "$Q/extract_exact_prior_cluster_hold.py" "$Q" "$OUT/prior-cluster.zip" "$OUT/native" >"$OUT/actual-prior-cluster-binding.json"
