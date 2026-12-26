#!/usr/bin/env bash
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true && "$RUNNER_OS" == Windows && $# == 1 ]]
Q="$(cd "$(dirname "$0")" && pwd -P)"; OUT="$1";test ! -e "$OUT";mkdir -p "$OUT"
(cd "$Q";sha256sum -c SHA256SUMS)
: "${GH_TOKEN:?authorized private immutable artifact read token}"
for row in '17925271266 51981007009 160717223107 9935684 aeb4269e88ecc2f02993db3d7d18e6daeae7939c4f0badd578eadb2bc2881e70 9f091e7bf86e75290732085d096a3445ee61fef6 seat2' '17925365657 51981007009 160717223370 9957080 11b0d075ca0e079d8d41ab1f3aaf2b03c176494a6e2067161783465fc57b0d82 9f091e7bf86e75290732085d096a3445ee61fef6 seat3' '17895812825 51906796453 160482636452 87800093 d92bce79e81340867744a1bceeaa51a7f909fd42726d13912e55f9b95b983f38 4fe301b7b20b2bdf6cf76cae9d6bbfbadaca6ccb transfer';do
 read -r aid rid jid size sha head label <<<"$row"
 gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/$aid" >"$OUT/$label-artifact-meta.json"
 gh api "repos/$GITHUB_REPOSITORY/actions/runs/$rid/jobs" >"$OUT/$label-job-meta.json"
 python - "$OUT" "$aid" "$rid" "$jid" "$size" "$sha" "$head" "$label" <<'PY'
import sys,json
from pathlib import Path
p=Path(sys.argv[1]);aid,rid,jid,size=map(int,sys.argv[2:6]);sha,head,label=sys.argv[6:]
a=json.loads((p/(label+'-artifact-meta.json')).read_bytes());js=json.loads((p/(label+'-job-meta.json')).read_bytes());j=next(x for x in js['jobs']if x['id']==jid)
assert a['id']==aid and a['size_in_bytes']==size and a['digest']=='sha256:'+sha and a['workflow_run']['head_sha']==head and a['workflow_run']['id']==rid and not a['expired'] and j['status']=='completed' and j['conclusion']=='success'
PY
 curl -fsSL --proto '=https' --proto-redir '=https' --max-time 300 --max-filesize "$size" -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/$GITHUB_REPOSITORY/actions/artifacts/$aid/zip" -o "$OUT/$label.zip"
 printf '%s  %s\n' "$sha" "$OUT/$label.zip"|sha256sum -c -
done
python "$Q/materialize-ash-source.py" "$OUT/seat2.zip" "$OUT/seat3.zip" "$OUT/ash-source" |tee "$OUT/materialize-ash.log"
python "$Q/verify-prior-transfer.py" "$OUT/transfer.zip" "$OUT/transfer"|tee "$OUT/transfer-materialize.log"
T="$OUT/transfer"
(cd "$T";npm ci --ignore-scripts --no-audit --no-fund)
python - "$T" <<'PY'
from pathlib import Path
import json,sys,hashlib
p=Path(sys.argv[1]);a=json.loads((p/'runtime/npm-integrity-pins.json').read_bytes());q=json.loads((p/'package-lock.json').read_bytes());assert all(q['packages']['node_modules/'+k]['version']==v['version'] and q['packages']['node_modules/'+k]['integrity']==v['integrity'] for k,v in a.items())
assert json.loads((p/'node_modules/three/package.json').read_bytes())['version']=='0.188.0'
for n in ['assembled-catalog.json','terrain-pbr/meadow_photo.jpg','terrain-pbr/track_photo.jpg','terrain-pbr/court_diff.png','terrain-pbr/court_normal.png','terrain-pbr/court_arm.png','terrain-pbr/stone-keep-compound_grass_normal.jpg','terrain-pbr/stone-keep-compound_earth_normal.jpg']:assert (p/'assets'/n).is_file(),n
PY

read -r aid rid jid size sha head < <(python - "$Q/actual-native-v25-close-pin.json" <<'PY'
import sys,json
p=json.load(open(sys.argv[1]));assert p['schema']=='vc-private-actual-native-v25-close-pin/1' and p['private'] and not p['public'] and p['actual_native_close'] is True and p['actual_native_wire_pass'] is True
print(p['artifact_id'],p['workflow_run_id'],p['job_id'],p['artifact_bytes'],p['artifact_sha256'],p['head_sha'])
PY
)
gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/$aid" >"$OUT/native-v25-close-artifact-meta.json"
gh api "repos/$GITHUB_REPOSITORY/actions/runs/$rid/jobs" >"$OUT/native-v25-close-job-meta.json"
python - "$Q/actual-native-v25-close-pin.json" "$OUT" <<'PY'
from pathlib import Path
import json,sys
p=json.load(open(sys.argv[1]));o=Path(sys.argv[2]);a=json.loads((o/'native-v25-close-artifact-meta.json').read_bytes());j=next(x for x in json.loads((o/'native-v25-close-job-meta.json').read_bytes())['jobs'] if x['id']==p['job_id'])
assert a['id']==p['artifact_id'] and a['size_in_bytes']==p['artifact_bytes'] and a['digest']=='sha256:'+p['artifact_sha256'] and a['workflow_run']['head_sha']==p['head_sha'] and a['workflow_run']['id']==p['workflow_run_id'] and not a['expired'] and j['status']=='completed' and j['conclusion']=='success'
PY
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 180 --max-filesize "$size" -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/$GITHUB_REPOSITORY/actions/artifacts/$aid/zip" -o "$OUT/native-v25-close.zip"
printf '%s  %s\n' "$sha" "$OUT/native-v25-close.zip"|sha256sum -c -
python "$Q/materialize-close-witness.py" "$OUT/native-v25-close.zip" "$Q/actual-native-v25-close-pin.json" "$OUT/ash-close-witness" |tee "$OUT/materialize-close-witness.log"
