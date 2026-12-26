#!/usr/bin/env bash
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true && "$RUNNER_OS" == Windows && $# == 1 ]]
Q="$(cd "$(dirname "$0")" && pwd -P)"; OUT="$1"; test ! -e "$OUT"; mkdir -p "$OUT"
(cd "$Q"; sha256sum -c SHA256SUMS)
: "${GH_TOKEN:?read-only actual artifact token required}"
fetch(){ local id="$1" size="$2" digest="$3" run="$4"; local file="$OUT/$id.zip";gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/$id" >"$OUT/$id-meta.json"
 python - "$OUT/$id-meta.json" "$id" "$size" "$digest" "$run" <<'PY'
import json,sys
m=json.load(open(sys.argv[1]));assert m['id']==int(sys.argv[2]) and m['size_in_bytes']==int(sys.argv[3]) and m['digest']=='sha256:'+sys.argv[4] and m['workflow_run']['id']==int(sys.argv[5]) and not m['expired']
PY
 curl -fsSL --proto '=https' --proto-redir '=https' --max-time 300 --max-filesize "$size" -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/$GITHUB_REPOSITORY/actions/artifacts/$id/zip" -o "$file"
 [[ "$(sha256sum "$file" | cut -d' ' -f1)" == "$digest" ]]
}
fetch 17902303058 88303086 1d74c61bf3c49c067a867f0368880b2b9e5e535cbbd36bb4e1618f7c6265e901 51923479641
fetch 17903577327 67500709 90abc7ee0f4561dbdf6e3d5a57430a1229dd241d0fb7b728e02f31c7af5da7c4 51925891389
fetch 17903256689 1258183 ca2910bcfadc2ca94af1cdb45d5d72b8711e7f33ede6a4fb8f58e068cee38ee9 51925429701
# Exact six flag artifact metadata run id independently bound by raw ZIP audit.
gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/17896132360" > "$OUT/17896132360-meta.json"
r="$(python - "$OUT/17896132360-meta.json" <<'PY'
import json,sys
m=json.load(open(sys.argv[1]));assert m['id']==17896132360 and m['size_in_bytes']==66502 and m['digest']=='sha256:855689d15ccb4d7994d1574e6288ea84d3940c365e253b46ac5fc44403456263';print(m['workflow_run']['id'])
PY
)"
fetch 17896132360 66502 855689d15ccb4d7994d1574e6288ea84d3940c365e253b46ac5fc44403456263 "$r"
python "$Q/materialize.py" "$OUT/17902303058.zip" "$OUT/17903577327.zip" "$OUT/17903256689.zip" "$OUT/17896132360.zip" "$OUT/materialized" >"$OUT/actual-materialization.json"
(cd "$OUT/materialized/transfer"; npm ci --ignore-scripts --no-audit --no-fund)
