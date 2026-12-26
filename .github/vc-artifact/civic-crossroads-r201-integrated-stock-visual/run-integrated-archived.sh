#!/usr/bin/env bash
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true && $# == 3 ]]
Q="$(cd "$(dirname "$0")" && pwd -P)";OLD="$1";BASE="$2";OUT="$3"
test ! -e "$OUT";mkdir -p "$OUT"
(cd "$Q";sha256sum -c SHA256SUMS)
python3 "$Q/assemble_runtime.py" "$Q" "$OLD" "$BASE" "$OUT/assembled"
S="$OUT/assembled/base-runtime"
: "${GH_TOKEN:?ephemeral read-only Actions token required}"
test -s "$S/actual-catalog-admission.json" && test -s "$S/assembled-catalog.json"
read -r A R J B < <(python3 - "$S/actual-official-pin.json" <<'PY2'
import json,sys
p=json.load(open(sys.argv[1]));assert p['actualNativeCurrentStockAuthorityVerified'] and p['entryCount']==1749 and p['uidCount']==843 and not p['publish'] and not p['releaseReady'];print(p['artifactId'],p['runId'],p['jobId'],p['outerBytes'])
PY2
)
gh api "repos/penny323mo/valley-crown/actions/artifacts/$A" >"$OUT/artifact-meta.json"
gh api "repos/penny323mo/valley-crown/actions/runs/$R" >"$OUT/run-meta.json"
gh api "repos/penny323mo/valley-crown/actions/jobs/$J" >"$OUT/job-meta.json"
python3 - "$S" "$OUT" <<'PY'
import hashlib,json,sys
from pathlib import Path
s,o=map(Path,sys.argv[1:]);J=lambda p:json.loads(p.read_bytes());p=J(s/'actual-official-pin.json');a=J(o/'artifact-meta.json');r=J(o/'run-meta.json');j=J(o/'job-meta.json')
assert p['actualPrivateOfficialReferenceOnly'] and p['actualNativeCurrentStockAuthorityVerified'] and p['entryCount']==1749 and p['uidCount']==843 and not p['publish'] and not p['releaseReady']
assert a['id']==p['artifactId'] and a['name']==p['artifactName'] and a['size_in_bytes']==p['outerBytes'] and a['digest']=='sha256:'+p['outerSha256'] and not a['expired']
assert a['workflow_run']['id']==r['id']==j['run_id']==p['runId'] and j['id']==p['jobId'] and r['status']==j['status']=='completed' and r['conclusion']==j['conclusion']=='success'
assert a['workflow_run']['head_sha']==r['head_sha']==p['activation']
assert hashlib.sha256((s/'independent-actual-audit.json').read_bytes()).hexdigest()==p['independentActualAuditSha256']
PY
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 180 --max-filesize "$B" -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/$A/zip" -o "$OUT/official.zip"
python3 "$S/unpack_actual_reference.py" "$OUT/official.zip" "$S/independent-actual-audit.json" "$S/actual-official-pin.json" "$OUT/reference"
python3 "$S/fetch_actual_assets.py" "$OUT/asset-inputs"
python3 "$S/materialize_actual_catalog.py" "$OUT/asset-inputs" "$OUT/actual-assets"
PT="$OUT/browser-tools";mkdir "$PT";cp "$S/package.json" "$PT/"
(cd "$PT";npm install --ignore-scripts --no-audit --no-fund)
python3 - "$S/npm-integrity-pins.json" "$PT/package-lock.json" <<'PY'
import json,sys
p,q=(json.load(open(x)) for x in sys.argv[1:])
for k,v in p.items():
 a=q['packages']['node_modules/'+k];assert a['version']==v['version'] and a['integrity']==v['integrity']
PY
python3 "$S/materialize_new_art.py" "$OUT/actual-assets" "$PT/node_modules/three"
python3 "$S/materialize_woods.py" "$OUT/actual-assets" "$PT/node_modules/three"
python3 "$Q/materialize_r193_normals.py" "$OUT/actual-assets"
export PLAYWRIGHT_BROWSERS_PATH="$OUT/browser-binaries" NODE_PATH="$PT/node_modules"
"$PT/node_modules/.bin/playwright" install --with-deps chromium
CHROME="$(node -p 'require("playwright").chromium.executablePath()')";test -x "$CHROME"


# Exact previously captured native stock packet and both actual renderer
# originals. No native simulation, no packet reconstruction.
gh api repos/penny323mo/valley-crown/actions/artifacts/17893647464 >"$OUT/r197-artifact-meta.json"
gh api repos/penny323mo/valley-crown/actions/runs/51900977448 >"$OUT/r197-run-meta.json"
gh api repos/penny323mo/valley-crown/actions/jobs/160464126652 >"$OUT/r197-job-meta.json"
python3 - "$OUT" <<'PY2'
from pathlib import Path
import json,sys
o=Path(sys.argv[1]);j=lambda f:json.loads((o/f).read_bytes());a,r,k=map(j,['r197-artifact-meta.json','r197-run-meta.json','r197-job-meta.json'])
assert a['id']==17893647464 and a['size_in_bytes']==1042010 and a['digest']=='sha256:ae1dafff5f1a3a04b6b0b69386eea6ed35a28e328302b6f33151b4fd065a5178' and not a['expired']
assert a['workflow_run']['id']==r['id']==k['run_id']==51900977448 and k['id']==160464126652 and a['workflow_run']['head_sha']==r['head_sha']=='0a9b3d420e756f0f8229bd8a0ce908c75f748004' and k['conclusion']==r['conclusion']=='success'
PY2
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 120 --max-filesize 1042010 -H "Authorization: Bearer $GH_TOKEN" https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/17893647464/zip -o "$OUT/r197-actual.zip"
python3 "$Q/unpack_archived_r197.py" "$OUT/r197-actual.zip" "$OUT/archived"
cp "$OUT/reference/site/index.icon.png" "$OUT/assembled/combined/actual-r191-icon.png"
set +e
timeout --kill-after=15 420 node "$Q/render_integrated_archived.cjs" "$OUT/assembled/combined" "$OUT/actual-assets" "$PT/node_modules/three" "$OUT/archived/native/actual-native-packet.json" "$OUT/archived/native/actual-native-same-state.png" "$OUT/archived/native/receipt.json" "$CHROME" "$OUT/combined" combined >"$OUT/combined.log" 2>&1
rc=$?;set -e;echo "$rc" >"$OUT/combined.exit";tail -50 "$OUT/combined.log";test "$rc" = 0
node "$Q/compare_actual.cjs" "$OUT"
