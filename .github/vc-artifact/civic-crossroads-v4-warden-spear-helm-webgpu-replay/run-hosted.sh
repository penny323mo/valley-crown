#!/usr/bin/env bash
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true && "$RUNNER_OS" == Windows && $# == 1 ]]
S="$(cd "$(dirname "$0")" && pwd -P)"; BASE="$(cd "$S/../civic-crossroads-r252s-v4-safe-paused-browser" && pwd -P)"; OUT="$1"; test ! -e "$OUT"
(cd "$S";sha256sum -c SHA256SUMS)
bash "$BASE/run-hosted.sh" "$OUT"
: "${GH_TOKEN:?read-only actual artifact token required}"
id=17916151853;gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/$id" >"$OUT/$id-meta.json"
python - "$OUT/$id-meta.json" <<'PY'
import json,sys
m=json.load(open(sys.argv[1]));assert m['id']==17916151853 and m['size_in_bytes']==424802 and m['digest']=='sha256:8df53ab22619c41eab7e99de8ed91908340c8439cfe52c4c4dcaca2bbbd5296e' and m['workflow_run']['id']==51958052034 and m['workflow_run']['head_sha']=='35fd406a282db768a89f3f25f535eaea4255286f' and not m['expired']
PY
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 60 --max-filesize 424802 -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/$GITHUB_REPOSITORY/actions/artifacts/$id/zip" -o "$OUT/$id.zip"
python "$S/materialize-replay-pair.py" "$S" "$OUT/materialized" "$OUT/$id.zip"
