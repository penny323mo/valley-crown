#!/usr/bin/env bash
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true && "$RUNNER_OS" == Windows && $# == 1 ]]
S="$(cd "$(dirname "$0")" && pwd -P)"; BASE="$(cd "$S/../civic-crossroads-r252s-v4-safe-paused-browser" && pwd -P)"; OUT="$1"; test ! -e "$OUT"
(cd "$S";sha256sum -c SHA256SUMS)
bash "$BASE/run-hosted.sh" "$OUT"
: "${GH_TOKEN:?read-only actual artifact token required}"
id=17918063143;gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/$id" >"$OUT/$id-meta.json"
python - "$OUT/$id-meta.json" <<'PY'
import json,sys
m=json.load(open(sys.argv[1]));assert m['id']==17918063143 and m['size_in_bytes']==354782 and m['digest']=='sha256:944f98e061793b9b26ad51dce0a7dfa92138a966c2fe55799b390c9b527e0ee3' and m['workflow_run']['id']==51965021944 and m['workflow_run']['head_sha']=='33ec1e8f58bb386c762b15d30e2bcd2b04e3efe0' and not m['expired']
PY
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 60 --max-filesize 354782 -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/$GITHUB_REPOSITORY/actions/artifacts/$id/zip" -o "$OUT/$id.zip"
python "$S/materialize-replay-pair.py" "$S" "$OUT/materialized" "$OUT/$id.zip"
