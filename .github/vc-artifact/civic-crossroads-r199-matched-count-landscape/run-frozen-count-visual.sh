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
python3 "$Q/materialize_woods.py" "$OUT/actual-assets" "$PT/node_modules/three"
python3 "$Q/materialize_r193_normals.py" "$OUT/actual-assets"
export PLAYWRIGHT_BROWSERS_PATH="$OUT/browser-binaries" NODE_PATH="$PT/node_modules"
"$PT/node_modules/.bin/playwright" install --with-deps chromium
CHROME="$(node -p 'require("playwright").chromium.executablePath()')";test -x "$CHROME"

# Actual R190 native 2P/6P opening and paid-completed packets, exact source and archive.
gh api repos/penny323mo/valley-crown/actions/artifacts/17892985945 >"$OUT/r190-artifact-meta.json"
gh api repos/penny323mo/valley-crown/actions/runs/51898200034 >"$OUT/r190-run-meta.json"
gh api repos/penny323mo/valley-crown/actions/jobs/160455211897 >"$OUT/r190-job-meta.json"
python3 - "$OUT" <<'PY2'
import json,sys
from pathlib import Path
o=Path(sys.argv[1]);J=lambda f:json.loads((o/f).read_bytes());a,r,j=map(J,['r190-artifact-meta.json','r190-run-meta.json','r190-job-meta.json'])
assert a['id']==17892985945 and a['size_in_bytes']==92325 and a['digest']=='sha256:5e9dfc30244e88a8aa4009ac280d609647a00e092560b6a72d19689b81b9a1e2' and not a['expired']
assert a['workflow_run']['id']==r['id']==j['run_id']==51898200034 and j['id']==160455211897 and a['workflow_run']['head_sha']==r['head_sha']=='c23067c985f0dd869eec62d85de1767adf3c5d07' and r['status']==j['status']=='completed' and r['conclusion']==j['conclusion']=='success'
PY2
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 120 --max-filesize 92325 -H "Authorization: Bearer $GH_TOKEN" https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/17892985945/zip -o "$OUT/r190-actual.zip"
python3 "$Q/unpack_exact_r190.py" "$OUT/r190-actual.zip" "$OUT/archived"
# Same exact original R194c actual WebGL2 browser screenshots and receipts,
# obtained from the immutable authenticated archive rather than regenerated.
gh api repos/penny323mo/valley-crown/actions/artifacts/17893138135 >"$OUT/r194c-artifact-meta.json"
gh api repos/penny323mo/valley-crown/actions/runs/51900174420 >"$OUT/r194c-run-meta.json"
gh api repos/penny323mo/valley-crown/actions/jobs/160461549037 >"$OUT/r194c-job-meta.json"
python3 - "$Q" "$OUT" <<'PY2'
import json,sys
from pathlib import Path
q,o=map(Path,sys.argv[1:]);J=lambda p:json.loads(p.read_bytes());a=J(o/'r194c-artifact-meta.json');r=J(o/'r194c-run-meta.json');j=J(o/'r194c-job-meta.json');p=J(q/'prior-r194c-artifact-meta.json')
assert a['id']==p['id']==17893138135 and a['name']==p['name'] and a['size_in_bytes']==p['size_in_bytes']==1420949 and a['digest']==p['digest']=='sha256:8bd675b47cd68f58d073e78fe130252f4da569bf7198b93ee4dcc34bbd916626' and not a['expired']
assert a['workflow_run']['head_sha']==r['head_sha']=='acc7fbb4a04545a460e0066286bfbdc12f6e8926' and a['workflow_run']['id']==r['id']==j['run_id']==51900174420 and j['id']==160461549037 and r['status']==j['status']=='completed' and r['conclusion']==j['conclusion']=='success'
PY2
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 120 --max-filesize 1420949 -H "Authorization: Bearer $GH_TOKEN" https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/17893138135/zip -o "$OUT/r194c-actual.zip"
python3 "$Q/unpack_exact_r194c_before.py" "$OUT/r194c-actual.zip" "$OUT/before"
mkdir "$OUT/source"
for f in tevy-pilot.mjs tevy-catalog-loader.mjs live-directed-daylight.mjs;do cp "$S/$f" "$OUT/source/$f";done
for f in dynamic-battle-scene.mjs bridge-client.mjs current-terrain-pbr.mjs current-woods-pilot.mjs tevy-pilot-count.mjs current-woods-pilot-count.mjs keep-envelope-candidate.mjs opening-composition.mjs actual-topology.mjs actual-footprint-fit.mjs count-aware-scene-authority.mjs current-terrain-authority.mjs current-terrain-pbr-r199.mjs current-fog-physical.mjs physical-fog-distance.mjs same-cell-detail.mjs;do cp "$Q/$f" "$OUT/source/$f";done
cp "$OUT/reference/site/index.icon.png" "$OUT/source/actual-r191-icon.png"
python3 "$Q/check_local_import_closure.py" "$OUT/source" "$OUT/local-import-closure.json" "$Q/render-actual-count.cjs"
# Four independent real contexts. A failed arm cannot erase another genuine render.
result=0
for n in 2 6;do for tick in 1 601;do
 arm="${n}p-tick-${tick}"
 set +e
 timeout --kill-after=15 420 node "$Q/render-actual-count.cjs" "$OUT/source" "$OUT/actual-assets" "$PT/node_modules/three" "$OUT/archived/actual-${arm}.json" "$OUT/archived/manifest.json" "$CHROME" "$OUT/$arm" "$n" "$tick" >"$OUT/$arm.log" 2>&1
 rc=$?;set -e;echo "$rc" >"$OUT/$arm.exit";tail -30 "$OUT/$arm.log";if [[ "$rc" != 0 ]];then result=1;fi
done;done
node "$Q/compare_actual_count.cjs" "$OUT" || result=1
exit "$result"
