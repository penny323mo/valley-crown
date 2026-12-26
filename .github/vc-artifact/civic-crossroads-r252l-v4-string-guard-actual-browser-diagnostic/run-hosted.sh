#!/usr/bin/env bash
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true && "$RUNNER_OS" == Windows && $# == 1 ]]
NEW="$(cd "$(dirname "$0")" && pwd -P)"; Q="$(cd "$NEW/../civic-crossroads-r252e-v4-private-live-cold" && pwd -P)"; OUT="$1"; test ! -e "$OUT"; mkdir -p "$OUT"
(cd "$NEW"; sha256sum -c SHA256SUMS)
[[ "$(sha256sum < "$Q/SHA256SUMS" | cut -d' ' -f1)" == a9c7f4e8fb627c8dd3bc4074bbbe9d5f2a55276666f0a4a3bb5d83f779790dc1 ]]
(cd "$Q"; sha256sum -c SHA256SUMS)
: "${GH_TOKEN:?read-only actual artifact token required}"
fetch(){ local id="$1" size="$2" digest="$3" run="$4"; local file="$OUT/$id.zip";printf 'verifying exact artifact %s metadata\n' "$id";gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/$id" >"$OUT/$id-meta.json"
 python - "$OUT/$id-meta.json" "$id" "$size" "$digest" "$run" <<'PY'
import json,sys
m=json.load(open(sys.argv[1]));assert m['id']==int(sys.argv[2]) and m['size_in_bytes']==int(sys.argv[3]) and m['digest']=='sha256:'+sys.argv[4] and m['workflow_run']['id']==int(sys.argv[5]) and not m['expired']
PY
 printf 'downloading exact artifact %s (%s bytes)\n' "$id" "$size"
 curl -fsSL --proto '=https' --proto-redir '=https' --max-time 300 --max-filesize "$size" -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/$GITHUB_REPOSITORY/actions/artifacts/$id/zip" -o "$file"
 python - "$file" "$id" "$size" "$digest" <<'PY'
from pathlib import Path
import hashlib,sys
p=Path(sys.argv[1]);n=int(sys.argv[3]);h=sys.argv[4];b=p.read_bytes();a=hashlib.sha256(b).hexdigest()
print("actual artifact",sys.argv[2],"bytes",len(b),"sha256",a,flush=True)
assert len(b)==n and a==h,("exact artifact mismatch",sys.argv[2],len(b),a)
PY
}
fetch 17902303058 88303086 1d74c61bf3c49c067a867f0368880b2b9e5e535cbbd36bb4e1618f7c6265e901 51923479641
fetch 17907345957 67500422 236d26427cdf7ebc00c53b6e6062cece8990e02fa516015e23c208ba60311829 51934833019
fetch 17903256689 1258183 ca2910bcfadc2ca94af1cdb45d5d72b8711e7f33ede6a4fb8f58e068cee38ee9 51925429701
# Exact six flag artifact metadata run id independently bound by raw ZIP audit.
gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/17896132360" > "$OUT/17896132360-meta.json"
r="$(python - "$OUT/17896132360-meta.json" <<'PY'
import json,sys
m=json.load(open(sys.argv[1]));assert m['id']==17896132360 and m['size_in_bytes']==66502 and m['digest']=='sha256:855689d15ccb4d7994d1574e6288ea84d3940c365e253b46ac5fc44403456263';print(m['workflow_run']['id'])
PY
)"
fetch 17896132360 66502 855689d15ccb4d7994d1574e6288ea84d3940c365e253b46ac5fc44403456263 "$r"
printf 'all four exact downloadable artifacts verified; materializing immutable prior source\n'
python "$NEW/materialize-new-v4.py" "$OUT/17902303058.zip" "$OUT/17907345957.zip" "$OUT/17903256689.zip" "$OUT/17896132360.zip" "$OUT/materialized" >"$OUT/actual-materialization.json"
(cd "$OUT/materialized/transfer"; npm ci --ignore-scripts --no-audit --no-fund)
