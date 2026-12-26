#!/usr/bin/env bash
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true && $# == 4 ]]
backend="$2";viewport="$3";mode="$4";[[ "$mode" == direct || "$mode" == paid ]];export VC_R206_MODE="$mode";[[ "$backend" == webgl2 ]];[[ "$viewport" == 568x320 || "$viewport" == 844x390 ]]
S="$(cd "$(dirname "$0")" && pwd -P)";OUT="$1";test ! -e "$OUT";mkdir -p "$OUT"
(cd "$S";sha256sum -c SHA256SUMS)
: "${GH_TOKEN:?ephemeral read-only Actions token required}"
test -s "$S/actual-catalog-admission.json" && test -s "$S/assembled-catalog.json"
read -r A R J B < <(python3 - "$S/actual-official-pin.json" <<'PY2'
import json,sys
p=json.load(open(sys.argv[1]));assert p['actualNativeGrandSlotWireVerified'] and p['actualNativeGrandSlotOptOutParityVerified'] and p['actualNativeGrandSlotAuditSha256']=='25268afbde549c47f98cc40d7a9485352181e16838e76f2378f62b00ac05af91' and p['actualNativeCurrentStockAuthorityVerified'] and p['actualNativeStockCacheCombinedChecks']==3744 and p['actualNativeScopedCacheChecks']==263 and p['actualNativeScopedCacheInitialGateVerified'] and p['pckSha256']=='2b5f12a314c2c086978906d7183bf3716d421a28a3fcf1c60b8e6b3612ae9b9f' and p['entryCount']==1749 and p['uidCount']==843 and not p['publish'] and not p['releaseReady'];print(p['artifactId'],p['runId'],p['jobId'],p['outerBytes'])
PY2
)
gh api "repos/penny323mo/valley-crown/actions/artifacts/$A" >"$OUT/artifact-meta.json"
gh api "repos/penny323mo/valley-crown/actions/runs/$R" >"$OUT/run-meta.json"
gh api "repos/penny323mo/valley-crown/actions/jobs/$J" >"$OUT/job-meta.json"
python3 - "$S" "$OUT" <<'PY'
import hashlib,json,sys
from pathlib import Path
s,o=map(Path,sys.argv[1:]);J=lambda p:json.loads(p.read_bytes());p=J(s/'actual-official-pin.json');a=J(o/'artifact-meta.json');r=J(o/'run-meta.json');j=J(o/'job-meta.json')
assert p['actualPrivateOfficialReferenceOnly'] and p['actualNativeGrandSlotWireVerified'] and p['actualNativeGrandSlotOptOutParityVerified'] and p['actualNativeGrandSlotAuditSha256']=='25268afbde549c47f98cc40d7a9485352181e16838e76f2378f62b00ac05af91' and p['actualNativeCurrentStockAuthorityVerified'] and p['actualNativeStockCacheCombinedChecks']==3744 and p['actualNativeScopedCacheChecks']==263 and p['actualNativeScopedCacheInitialGateVerified'] and p['pckSha256']=='2b5f12a314c2c086978906d7183bf3716d421a28a3fcf1c60b8e6b3612ae9b9f' and p['entryCount']==1749 and p['uidCount']==843 and not p['publish'] and not p['releaseReady']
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
python3 "$S/materialize_r193_normals.py" "$OUT/actual-assets"
bash "$S/materialize-barracks-hosted.sh" "$S" "$OUT"
bash "$S/bind-envelope-proof-hosted.sh" "$S" "$OUT"
bash "$S/materialize-portraits-hosted.sh" "$S" "$OUT"
export PLAYWRIGHT_BROWSERS_PATH="$OUT/browser-binaries" NODE_PATH="$PT/node_modules"
bash "$S/ensure_chromium_minimal.sh" "$PT" "$OUT/chromium-preflight"
CHROME="$(node -p 'require("playwright").chromium.executablePath()')";test -x "$CHROME"
set +e
timeout --kill-after=15 2400 node "$S/run-actual-combined.cjs" "$OUT/reference/site" "$OUT/actual-assets" "$PT/node_modules/three" "$CHROME" "$OUT/actual" "$backend" "$viewport" >"$OUT/actual.log" 2>&1
rc=$?;set -e;echo "$rc" >"$OUT/actual.exit";tail -45 "$OUT/actual.log"
test "$rc" = 0 && test -s "$OUT/actual/receipt.json"
python3 - "$OUT" "$backend" "$viewport" "$mode" <<'PY'
import hashlib,json,sys
from pathlib import Path
o=Path(sys.argv[1]);p=o/'actual/receipt.json';r=json.loads(p.read_bytes())
assert r['schema']=='vc-r209-actual-private-pasture-portrait-grand-wire-v1' and r['complete'] and r['actual_game_rendered'] and r['actual_combined_opening_verified'] and r['requested_backend']==r['actual_backend']==sys.argv[2] and r['private'] and not r['public'] and not r['full_game_release'] and not r['errors'] and all(x['ok'] for x in r['checks'])
assert r['viewport']==list(map(int,sys.argv[3].split('x'))) and r['arm']==sys.argv[4]
if r['arm']=='direct':assert r['actual_box_selection_verified'] and r['actual_opening_and_direct_move_verified'] and r['actual_camera_pan_zoom_verified'] and len(r['screenshots'])==6 and len(r['snapshots'])==4
else:assert r['actualPaidLifecycle']['actualGrandHouseRawArmCancel'] and r['actualPaidLifecycle']['actualPaidBarracks'] and r['actualPaidLifecycle']['actualCompletedBarracks'] and r['actualPaidLifecycle']['actualTraining'] and r['actualPaidLifecycle']['actualWarmSaveResume'] and r['actualPaidLifecycle']['actualColdDiscoveryOnly'] and not r['actualPaidLifecycle']['actualColdResume']
assert all(hashlib.sha256((o/'actual'/x['file']).read_bytes()).hexdigest()==x['sha256'] for x in r['screenshots']+r['anchors'])
(o/'actual-summary.json').write_text(json.dumps({'actual_backend':r['actual_backend'],'actual_arm':r['arm'],'actual_complete_scope':True,'public':False,'full_game':False,'physical_iphone_unverified':True,'scope':r['scope'],'receipt_sha256':hashlib.sha256(p.read_bytes()).hexdigest()},indent=2)+'\n')
PY
