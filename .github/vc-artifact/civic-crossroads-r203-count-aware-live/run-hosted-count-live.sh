#!/usr/bin/env bash
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true && $# == 2 ]]
Q="$(cd "$(dirname "$0")" && pwd -P)";S="$(cd "$Q/../civic-crossroads-r187-tevy-current-game" && pwd -P)";OUT="$1";count="$2";[[ "$count" == 2 || "$count" == 6 ]];test ! -e "$OUT";mkdir -p "$OUT"
(cd "$Q";sha256sum -c SHA256SUMS)
echo "aea0e4e2b02e511fd6a2c2983a0e43f6a2f56a44567016c332e3195641d7d7d9  $S/SHA256SUMS"|sha256sum -c
(cd "$S";sha256sum -c SHA256SUMS)
: "${GH_TOKEN:?ephemeral read-only Actions token required}"
test -s "$S/actual-catalog-admission.json" && test -s "$S/assembled-catalog.json"
read -r A R J B < <(python3 - "$Q/actual-official-pin.json" <<'PY2'
import json,sys
p=json.load(open(sys.argv[1]));assert p['actualNativeLifecycleBridgeVerified'] and p['actualNativeCurrentTevyAuthorityVerified'] and p['actualNativeCountAware2P6PVerified'] and p['actualNativeCountAware2PChecks']==153 and p['actualNativeCountAware6PChecks']==171 and not p['publish'] and not p['releaseReady'];print(p['artifactId'],p['runId'],p['jobId'],p['outerBytes'])
PY2
)
gh api "repos/penny323mo/valley-crown/actions/artifacts/$A" >"$OUT/artifact-meta.json"
gh api "repos/penny323mo/valley-crown/actions/runs/$R" >"$OUT/run-meta.json"
gh api "repos/penny323mo/valley-crown/actions/jobs/$J" >"$OUT/job-meta.json"
python3 - "$Q" "$OUT" <<'PY'
import hashlib,json,sys
from pathlib import Path
s,o=map(Path,sys.argv[1:]);J=lambda p:json.loads(p.read_bytes());p=J(s/'actual-official-pin.json');a=J(o/'artifact-meta.json');r=J(o/'run-meta.json');j=J(o/'job-meta.json')
assert p['actualPrivateOfficialReferenceOnly'] and p['actualNativeLifecycleBridgeVerified'] and p['actualNativeCurrentTevyAuthorityVerified'] and p['actualNativeCountAware2P6PVerified'] and p['actualNativeCountAware2PChecks']==153 and p['actualNativeCountAware6PChecks']==171 and not p['publish'] and not p['releaseReady']
assert a['id']==p['artifactId'] and a['name']==p['artifactName'] and a['size_in_bytes']==p['outerBytes'] and a['digest']=='sha256:'+p['outerSha256'] and not a['expired']
assert a['workflow_run']['id']==r['id']==j['run_id']==p['runId'] and j['id']==p['jobId'] and r['status']==j['status']=='completed' and r['conclusion']==j['conclusion']=='success'
assert a['workflow_run']['head_sha']==r['head_sha']==p['activation']
assert hashlib.sha256((s/'independent-actual-audit.json').read_bytes()).hexdigest()==p['independentActualAuditSha256']
PY
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 180 --max-filesize "$B" -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/$A/zip" -o "$OUT/official.zip"
python3 "$Q/unpack_actual_reference.py" "$OUT/official.zip" "$Q/independent-actual-audit.json" "$Q/actual-official-pin.json" "$OUT/reference"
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

# Every locally served module/CSS exact pin and full static/dynamic closure.
python3 "$Q/check_live_module_closure.py" "$Q" "$OUT/local-import-closure.json" "$Q/run-actual-count-live.cjs"
set +e
VC_R203_ARM_CANCEL=1 timeout --kill-after=15 1500 node "$Q/run-actual-count-live.cjs" "$OUT/reference/site" "$OUT/actual-assets" "$PT/node_modules/three" "$CHROME" "$OUT/actual" webgl2 844x390 "$count" >"$OUT/actual.log" 2>&1
rc=$?;set -e;echo "$rc">"$OUT/actual.exit";tail -50 "$OUT/actual.log"
test "$rc" = 0 && test -s "$OUT/actual/receipt.json"
python3 - "$OUT" "$count" <<'PY2'
from pathlib import Path
import json,hashlib,sys
o=Path(sys.argv[1]);p=o/'actual/receipt.json';r=json.loads(p.read_bytes());n=int(sys.argv[2]);H=lambda b:hashlib.sha256(b).hexdigest()
assert r['schema']=='vc-r203-actual-private-count-live-v1' and r['map_count']==n and r['complete'] and r['actual_game_rendered'] and r['actual_combined_opening_verified'] and r['actual_opening_and_direct_move_verified'] and r['actual_box_selection_verified'] and r['actual_camera_pan_zoom_verified'] and r['actual_backend']=='webgl2' and not r['public'] and not r['full_game_release'] and not r['actual_live_paid_build_complete'] and not r['actual_cold_continue_complete'] and not r['errors'] and all(x['ok'] for x in r['checks'])
assert len(r['actualOriginalTitleRaw'])==5 and r['actualNativeMapAuthority']['count']==n and r['actualNativeMapAuthority']['terrain']['hex']==(n==6)
assert r['actualArmCancel']['actualRaw'] and not r['actualArmCancel']['actualPaid'] and r['actualArmCancel']['depositAdjustedDebit']==[0,0,0]
assert r['actualSaveCycle']['confirmed'] and r['actualSaveCycle']['cancelNoWrite'] and r['actualSaveCycle']['unsavedResumeNoRewrite']
for x in r['screenshots']+r['actualNativeTitleScreens']+r['actualRawScreenEvidence']:assert H((o/'actual'/x['file']).read_bytes())==x['sha256']
(o/'actual-live-count-summary.json').write_text(json.dumps({'actual_live_count_scope':True,'count':n,'actual_backend':'webgl2','actual_raw_open_move_box_pinch':True,'actual_arm_cancel_no_charge_and_typed_save':True,'actual_live_paid_build_complete':False,'actual_cold_continue_complete':False,'public':False,'physical_iphone_unverified':True,'receipt_sha256':H(p.read_bytes())},indent=2)+'\n')
PY2
