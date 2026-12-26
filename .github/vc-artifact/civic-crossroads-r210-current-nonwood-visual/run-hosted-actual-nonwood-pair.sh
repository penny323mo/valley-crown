#!/usr/bin/env bash
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true && $# == 1 ]]
N="$(cd "$(dirname "$0")" && pwd -P)";Q="$(cd "$N/../civic-crossroads-r199-matched-count-landscape" && pwd -P)";S="$(cd "$Q/../civic-crossroads-r187-tevy-current-game" && pwd -P)";OUT="$1";test ! -e "$OUT";mkdir -p "$OUT"
(cd "$N";sha256sum -c SHA256SUMS)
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


python3 "$N/materialize_apple_source.py" "$OUT/actual-assets"
python3 "$N/assemble_exact_nonwood_renderer.py" "$GITHUB_WORKSPACE" "$N" "$OUT/source"
for k in 2 4;do cp "$OUT/reference/site/index.icon.png" "$OUT/source/$k/actual-r191-icon.png";done
read -r NATIVE RUN NJOB SIZE < <(python3 - "$N/native-artifact-pins.json" <<'PY2'
import json,sys
p=json.load(open(sys.argv[1]));assert p['actual_terminal_native_success'] and p['actual_native_scope']=='2/4/6 food and iron current true masks';print(p['artifact_id'],p['run_id'],p['job_id'],p['outer_bytes'])
PY2
)
gh api "repos/penny323mo/valley-crown/actions/artifacts/$NATIVE" >"$OUT/nonwood-artifact-meta.json"
gh api "repos/penny323mo/valley-crown/actions/runs/$RUN" >"$OUT/nonwood-run-meta.json"
gh api "repos/penny323mo/valley-crown/actions/jobs/$NJOB" >"$OUT/nonwood-job-meta.json"
python3 - "$N/native-artifact-pins.json" "$OUT" <<'PY2'
from pathlib import Path
import json,sys
p=json.loads(Path(sys.argv[1]).read_bytes());q=Path(sys.argv[2]);a,r,j=[json.loads((q/x).read_bytes())for x in ['nonwood-artifact-meta.json','nonwood-run-meta.json','nonwood-job-meta.json']];assert a['id']==p['artifact_id'] and a['size_in_bytes']==p['outer_bytes'] and a['digest']=='sha256:'+p['artifact_sha256'] and not a['expired'] and a['workflow_run']['head_sha']==r['head_sha']==p['activation'] and a['workflow_run']['id']==r['id']==j['run_id']==p['run_id'] and j['id']==p['job_id'] and r['conclusion']==j['conclusion']=='success'
PY2
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 120 --max-filesize "$SIZE" -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/$NATIVE/zip" -o "$OUT/r211-actual.zip"
python3 "$N/unpack_exact_r211.py" "$N/native-artifact-pins.json" "$OUT/r211-actual.zip" "$OUT/actual-native"
result=0
for n in 2 4 6;do
 k=2;[[ "$n" != 4 ]]||k=4;mkdir "$OUT/${n}p"
 for arm in old new;do
  set +e
  timeout --kill-after=15 420 node "$N/render_actual_nonwood_pair.cjs" "$OUT/source/$k" "$OUT/actual-assets" "$PT/node_modules/three" "$OUT/actual-native/${n}p-packet.json" "$OUT/actual-native/${n}p-receipt.json" "$N/native-artifact-pins.json" "$OUT/source/$k/manifest.json" "$CHROME" "$OUT/${n}p/$arm" "$n" "$arm" >"$OUT/${n}p/$arm.log" 2>&1
  rc=$?;set -e;echo "$rc" >"$OUT/${n}p/$arm.exit";tail -30 "$OUT/${n}p/$arm.log";if [[ "$rc" != 0 ]];then result=1;fi
 done
 if [[ $(cat "$OUT/${n}p/old.exit") == 0 && $(cat "$OUT/${n}p/new.exit") == 0 ]];then node "$N/compare_actual_nonwood_pair.cjs" "$OUT/actual-native/${n}p-packet.json" "$OUT/${n}p" || result=1;fi
done
exit "$result"
