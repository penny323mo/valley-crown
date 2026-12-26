#!/usr/bin/env bash
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true && $# == 1 ]]
Q="$(cd "$(dirname "$0")" && pwd -P)";S="$(cd "$Q/../civic-crossroads-r187-tevy-current-game" && pwd -P)";OUT="$1";test ! -e "$OUT";mkdir -p "$OUT"
(cd "$Q";sha256sum -c SHA256SUMS)
echo "aea0e4e2b02e511fd6a2c2983a0e43f6a2f56a44567016c332e3195641d7d7d9  $S/SHA256SUMS"|sha256sum -c
(cd "$S";sha256sum -c SHA256SUMS)
: "${GH_TOKEN:?ephemeral read-only Actions token required}"
test -s "$S/actual-catalog-admission.json" && test -s "$S/assembled-catalog.json"
read -r A R J B < <(python3 - "$S/actual-official-pin.json" <<'PY2'
import json,sys
p=json.load(open(sys.argv[1]));assert p['actualNativeLifecycleBridgeVerified'] and p['actualNativeCurrentTevyAuthorityVerified'] and not p['publish'] and not p['releaseReady'];print(p['artifactId'],p['runId'],p['jobId'],p['outerBytes'])
PY2
)
gh api "repos/penny323mo/valley-crown/actions/artifacts/$A" >"$OUT/artifact-meta.json"
gh api "repos/penny323mo/valley-crown/actions/runs/$R" >"$OUT/run-meta.json"
gh api "repos/penny323mo/valley-crown/actions/jobs/$J" >"$OUT/job-meta.json"
python3 - "$S" "$OUT" <<'PY'
import hashlib,json,sys
from pathlib import Path
s,o=map(Path,sys.argv[1:]);J=lambda p:json.loads(p.read_bytes());p=J(s/'actual-official-pin.json');a=J(o/'artifact-meta.json');r=J(o/'run-meta.json');j=J(o/'job-meta.json')
assert p['actualPrivateOfficialReferenceOnly'] and p['actualNativeLifecycleBridgeVerified'] and p['actualNativeCurrentTevyAuthorityVerified'] and not p['publish'] and not p['releaseReady']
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
export PLAYWRIGHT_BROWSERS_PATH="$OUT/browser-binaries" NODE_PATH="$PT/node_modules"
"$PT/node_modules/.bin/playwright" install --with-deps chromium
CHROME="$(node -p 'require("playwright").chromium.executablePath()')";test -x "$CHROME"

# Exact prior real R191 native packet, never regenerate.
gh api repos/penny323mo/valley-crown/actions/artifacts/17892476017 >"$OUT/r191-artifact-meta.json"
gh api repos/penny323mo/valley-crown/actions/runs/51897441583 >"$OUT/r191-run-meta.json"
gh api repos/penny323mo/valley-crown/actions/jobs/160452801142 >"$OUT/r191-job-meta.json"
python3 - "$OUT" <<'PY2'
import json,sys
from pathlib import Path
o=Path(sys.argv[1]);J=lambda f:json.loads((o/f).read_bytes());a,r,j=map(J,['r191-artifact-meta.json','r191-run-meta.json','r191-job-meta.json'])
assert a['id']==17892476017 and a['size_in_bytes']==723678 and a['digest']=='sha256:5846fff526cd29ef20b9ecaf4f85960c9cec97b54d531bdd6d491a201ff3ca1e' and not a['expired']
assert a['workflow_run']['id']==r['id']==j['run_id']==51897441583 and j['id']==160452801142 and a['workflow_run']['head_sha']==r['head_sha']=='9129f1e4b8564974316a47bd54687aaa7bab3a47' and r['conclusion']==j['conclusion']=='success'
PY2
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 120 --max-filesize 723678 -H "Authorization: Bearer $GH_TOKEN" https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/17892476017/zip -o "$OUT/r191-actual.zip"
python3 "$Q/unpack_archived_r191.py" "$OUT/r191-actual.zip" "$OUT/archived"
python3 "$Q/materialize_r193_normals.py" "$OUT/actual-assets"
for arm in baseline layered; do
  mkdir "$OUT/source-$arm"
  for f in dynamic-battle-scene.mjs bridge-client.mjs tevy-pilot.mjs tevy-catalog-loader.mjs current-terrain-pbr.mjs live-directed-daylight.mjs;do cp "$S/$f" "$OUT/source-$arm/$f";done
  cp "$OUT/reference/site/index.icon.png" "$OUT/source-$arm/actual-r191-icon.png"
done
python3 - "$OUT" <<'PY2'
import sys,json,hashlib
from pathlib import Path
o=Path(sys.argv[1]);p=json.loads((o/'archived/actual/receipt.json').read_bytes());pins={r['name'][6:]:r for r in p['served'] if r['name'].startswith('__new/')}
assert len(pins)==6
for arm in ['baseline','layered']:
 for f,r in pins.items():
  b=(o/('source-'+arm)/f).read_bytes();assert len(b)==r['bytes'] and hashlib.sha256(b).hexdigest()==r['sha256'],f
PY2
cp "$Q/dynamic-battle-scene-r193.mjs" "$OUT/source-layered/dynamic-battle-scene.mjs"
for f in current-terrain-pbr-r193.mjs current-fog-veil.mjs current-terrain-tufts.mjs;do cp "$Q/$f" "$OUT/source-layered/$f";done
result=0
for arm in baseline layered;do
 set +e
 timeout --kill-after=15 420 node "$Q/render_archived_actual.cjs" "$OUT/source-$arm" "$OUT/actual-assets" "$PT/node_modules/three" "$OUT/archived/native/actual-native-packet.json" "$OUT/archived/native/actual-native-same-state.png" "$OUT/archived/native/receipt.json" "$CHROME" "$OUT/$arm" "$arm" >"$OUT/$arm.log" 2>&1
 rc=$?;set -e;echo "$rc" >"$OUT/$arm.exit";tail -45 "$OUT/$arm.log";if [[ "$rc" != 0 ]];then result=1;fi
done
node "$Q/compare_actual.cjs" "$OUT" || result=1
exit "$result"
