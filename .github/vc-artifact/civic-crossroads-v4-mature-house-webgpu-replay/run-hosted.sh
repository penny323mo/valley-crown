#!/usr/bin/env bash
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true && "$RUNNER_OS" == Windows && $# == 1 ]]
S="$(cd "$(dirname "$0")" && pwd -P)"; BASE="$(cd "$S/../civic-crossroads-r252s-v4-safe-paused-browser" && pwd -P)"; OUT="$1"; test ! -e "$OUT"
(cd "$S";sha256sum -c SHA256SUMS)
bash "$BASE/run-hosted.sh" "$OUT"
: "${GH_TOKEN:?read-only actual artifact token required}"
id=17913156399;gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/$id" >"$OUT/$id-meta.json"
python - "$OUT/$id-meta.json" <<'PY'
import json,sys
m=json.load(open(sys.argv[1]));assert m['id']==17913156399 and m['size_in_bytes']==410772 and m['digest']=='sha256:f05f6017805881093c42616f0f524b86d4dda0e103c4072e795af001292d9210' and m['workflow_run']['id']==51950457461 and not m['expired']
PY
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 60 --max-filesize 410772 -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/$GITHUB_REPOSITORY/actions/artifacts/$id/zip" -o "$OUT/$id.zip"
python "$S/materialize-replay-pair.py" "$S" "$OUT/materialized" "$OUT/$id.zip"
