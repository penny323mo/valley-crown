#!/usr/bin/env bash
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true && "$RUNNER_OS" == Windows && $# == 1 ]]
S="$(cd "$(dirname "$0")" && pwd -P)"; BASE="$(cd "$S/../civic-crossroads-v4-mature-house-webgpu-replay-r2" && pwd -P)"; OUT="$1"; test ! -e "$OUT"
(cd "$S";sha256sum -c SHA256SUMS)
(cd "$BASE";sha256sum -c SHA256SUMS)
bash "$BASE/run-hosted.sh" "$OUT"
id=17913189964;gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/$id" >"$OUT/$id-meta.json"
python - "$OUT/$id-meta.json" <<'PY'
import json,sys
a=json.load(open(sys.argv[1]));assert a['id']==17913189964 and a['size_in_bytes']==1239992 and a['digest']=='sha256:111cf344692e8a5a0fdf98d7602504fc4f9c6d5f6abf20e49bd689c0fb64d3bd' and a['workflow_run']['id']==51952845334 and a['workflow_run']['head_sha']=='896d1083489d58bd0db66797882e03ea9830b9a3' and not a['expired']
PY
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 60 --max-filesize 1239992 -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/$GITHUB_REPOSITORY/actions/artifacts/$id/zip" -o "$OUT/$id.zip"
python "$S/materialize-weathered.py" "$S" "$OUT/materialized" "$OUT/$id.zip"
