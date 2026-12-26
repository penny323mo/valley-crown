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
# Exact actual completed local asset from immutable successful hosted source.
gh api repos/penny323mo/valley-crown/actions/artifacts/17893696698 >"$OUT/barracks-artifact-meta.json"
gh api repos/penny323mo/valley-crown/actions/runs/51900491177 >"$OUT/barracks-run-meta.json"
gh api repos/penny323mo/valley-crown/actions/jobs/160462565652 >"$OUT/barracks-job-meta.json"
python3 - "$Q" "$OUT" <<'PYX'
from pathlib import Path
import json,sys
q,o=map(Path,sys.argv[1:]);J=lambda p:json.loads(p.read_bytes());p=J(q/'actual-barracks-artifact-pins.json');a=J(o/'barracks-artifact-meta.json');r=J(o/'barracks-run-meta.json');j=J(o/'barracks-job-meta.json')
assert a['id']==p['official_source_artifact']==17893696698 and a['size_in_bytes']==p['outer_bytes'] and a['digest']=='sha256:'+p['outer_sha256'] and not a['expired']
assert a['workflow_run']['id']==r['id']==j['run_id']==p['run'] and j['id']==p['job'] and r['head_sha']==p['head'] and r['status']==j['status']=='completed' and r['conclusion']==j['conclusion']=='success'
PYX
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 180 --max-filesize 4392144 -H "Authorization: Bearer $GH_TOKEN" https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/17893696698/zip -o "$OUT/barracks.zip"
python3 "$Q/materialize_exact_barracks.py" "$Q/actual-barracks-artifact-pins.json" "$OUT/barracks.zip" "$OUT/barracks-source" "$OUT/actual-assets"
python3 "$Q/audit_actual_barracks_source.py" "$OUT/barracks-source" --credit-pins-json "$OUT/barracks-source/credit-pins.json" --paid-proof-json "$OUT/barracks-source/paid-proof.json" --output "$OUT/barracks-source/audit-recheck.json"
cmp "$OUT/barracks-source/audit-recheck.json" "$OUT/barracks-source/independent-barracks-source-audit.json"
export PLAYWRIGHT_BROWSERS_PATH="$OUT/browser-binaries" NODE_PATH="$PT/node_modules"
"$PT/node_modules/.bin/playwright" install --with-deps chromium
CHROME="$(node -p 'require("playwright").chromium.executablePath()')";test -x "$CHROME"

# Frozen exact actual R196d paid packet, never regenerate or stitch.
gh api repos/penny323mo/valley-crown/actions/artifacts/17893474488 >"$OUT/r196d-artifact-meta.json"
gh api repos/penny323mo/valley-crown/actions/runs/51901236811 >"$OUT/r196d-run-meta.json"
gh api repos/penny323mo/valley-crown/actions/jobs/160464954781 >"$OUT/r196d-job-meta.json"
python3 - "$Q" "$OUT" <<'PY2'
import json,sys
from pathlib import Path
q,o=map(Path,sys.argv[1:]);J=lambda p:json.loads(p.read_bytes());p=J(q/'archived-r196d-packet-pins.json');a=J(o/'r196d-artifact-meta.json');r=J(o/'r196d-run-meta.json');j=J(o/'r196d-job-meta.json')
assert a['id']==p['artifact_id'] and a['size_in_bytes']==p['outer_bytes'] and a['digest']=='sha256:'+p['outer_sha256'] and not a['expired']
assert a['workflow_run']['id']==r['id']==j['run_id']==p['run'] and j['id']==p['job'] and a['workflow_run']['head_sha']==r['head_sha']==p['head'] and r['status']==j['status']=='completed' and r['conclusion']==j['conclusion']=='success'
PY2
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 120 --max-filesize 756089 -H "Authorization: Bearer $GH_TOKEN" https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/17893474488/zip -o "$OUT/r196d.zip"
python3 "$Q/unpack_archived_r196d.py" "$Q/archived-r196d-packet-pins.json" "$OUT/r196d.zip" "$OUT/archived"
mkdir "$OUT/renderer-source"
for f in bridge-client.mjs tevy-pilot.mjs tevy-catalog-loader.mjs current-terrain-pbr.mjs live-directed-daylight.mjs;do cp "$S/$f" "$OUT/renderer-source/$f";done
for f in complete-barracks-loader.mjs current-barracks-pilot.mjs;do cp "$Q/$f" "$OUT/renderer-source/$f";done
cp "$Q/dynamic-battle-scene-r196e.mjs" "$OUT/renderer-source/dynamic-battle-scene.mjs"
cp "$OUT/reference/site/index.icon.png" "$OUT/renderer-source/actual-r191-icon.png"
python3 - "$OUT" <<'PY2'
import json,hashlib,sys
from pathlib import Path
o=Path(sys.argv[1]);p=json.loads((o/'archived/actual/receipt.json').read_bytes());pins={r['name'][6:]:r for r in p['served'] if r['name'].startswith('__new/')}
for f in ['bridge-client.mjs','tevy-pilot.mjs','tevy-catalog-loader.mjs','current-terrain-pbr.mjs','live-directed-daylight.mjs']:
 b=(o/'renderer-source'/f).read_bytes();assert len(b)==pins[f]['bytes'] and hashlib.sha256(b).hexdigest()==pins[f]['sha256'],f
PY2
result=0
for arm in baseline enlarged;do
 set +e
 timeout --kill-after=15 420 node "$Q/render_actual_envelope.cjs" "$OUT/renderer-source" "$OUT/actual-assets" "$PT/node_modules/three" "$OUT/archived/native/actual-native-packet.json" "$OUT/archived/native/actual-native-same-state.png" "$OUT/archived/native/receipt.json" "$CHROME" "$OUT/$arm" "$arm" >"$OUT/$arm.log" 2>&1
 rc=$?;set -e;echo "$rc" >"$OUT/$arm.exit";tail -35 "$OUT/$arm.log";if [[ "$rc" != 0 ]];then result=1;fi
done
node "$Q/compare_envelope.cjs" "$OUT" || result=1
exit "$result"
