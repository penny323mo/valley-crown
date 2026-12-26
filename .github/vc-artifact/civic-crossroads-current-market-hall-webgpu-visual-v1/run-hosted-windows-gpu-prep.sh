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
# Exact genuine actual native paid AgeII market packet, no stitching.
gh api repos/penny323mo/valley-crown/actions/artifacts/17898174688 >"$OUT/market-native-meta.json"
gh api repos/penny323mo/valley-crown/actions/runs/51914084801/jobs >"$OUT/market-native-jobs.json"
python - "$OUT" <<'PY2'
from pathlib import Path
import json,sys
p=Path(sys.argv[1]);a=json.loads((p/'market-native-meta.json').read_bytes());j=json.loads((p/'market-native-jobs.json').read_bytes());k=next(x for x in j['jobs']if x['id']==160505831098);assert a['id']==17898174688 and a['size_in_bytes']==815615 and a['digest']=='sha256:e6553bd33349804e455f8cd67a9984f8b9506e1d2561cc9369878abda9d00b76' and a['workflow_run']['head_sha']=='ff6d3f37bb4cafdb439cf7c635cc077d9d49f94e' and a['workflow_run']['id']==51914084801 and not a['expired'] and k['status']=='completed' and k['conclusion']=='success'
PY2
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 120 --max-filesize 815615 -H "Authorization: Bearer $GH_TOKEN" https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/17898174688/zip -o "$OUT/market-native.zip"
python "$Q/extract_exact_market_native.py" "$Q" "$OUT/market-native.zip" "$OUT/native" >"$OUT/actual-native-input-binding.json"
python "$Q/audit_materialized_whole_art.py" "$T/assets" >"$OUT/actual-asset-binding.json"
mkdir "$OUT/market-pair"
