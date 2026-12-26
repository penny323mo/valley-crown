#!/usr/bin/env bash
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true && $# == 2 ]]
N="$(cd "$(dirname "$0")" && pwd -P)";Q="$GITHUB_WORKSPACE/.github/vc-artifact/civic-crossroads-r212-paid-village-matched-three";S="$1";OUT="$2";test ! -e "$OUT";mkdir -p "$OUT"
(cd "$N";sha256sum -c SHA256SUMS)
(cd "$Q";sha256sum -c SHA256SUMS)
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
export PLAYWRIGHT_BROWSERS_PATH="$OUT/browser-binaries" NODE_PATH="$PT/node_modules"
bash "$S/ensure_chromium_minimal.sh" "$PT" "$OUT/chromium-preflight"
CHROME="$(node -p 'require("playwright").chromium.executablePath()')";test -x "$CHROME"
# Explicit single material-only delta already independently actual tested R208.
test "$(sha256sum "$Q/current-terrain-pbr-r193.mjs" | cut -d' ' -f1)" = 80320143418d296be4c05d1f5a31685bd30a958d161e58a8513fd4bb87f7bd8c
test "$(sha256sum "$S/current-terrain-pbr-r193.mjs" | cut -d' ' -f1)" = 0e6ad6d6f2b74b1ee23f5787cdc9bc4ba480a63a19ae696f03b05e60ecc45973
cp "$Q/current-terrain-pbr-r193.mjs" "$S/current-terrain-pbr-r193.mjs"
# Exact native source packet from the actual prior paid village native
# capture, not regenerated or stitched. The immutable R206 source only
# supplies renderer and licensed asset materializers, not simulation.
python3 "$Q/fetch_native_actual.py" "$Q/actual-native-paid-pin.json" "$OUT/native"
cp "$OUT/reference/site/index.icon.png" "$S/actual-r191-icon.png"

python3 "$N/assemble_paid_mass_overlay.py" "$S" "$N" >"$OUT/actual-paid-mass-source-binding.json"
gh api repos/penny323mo/valley-crown/actions/artifacts/17895469628 > "$OUT/r212-artifact-meta.json"
gh api repos/penny323mo/valley-crown/actions/runs/51907100551 > "$OUT/r212-run-meta.json"
gh api repos/penny323mo/valley-crown/actions/jobs/160483601734 > "$OUT/r212-job-meta.json"
python3 - "$OUT" <<'PY2'
from pathlib import Path
import json,sys
p=Path(sys.argv[1]);a,r,j=[json.loads((p/x).read_bytes())for x in ['r212-artifact-meta.json','r212-run-meta.json','r212-job-meta.json']];assert a['id']==17895469628 and a['digest']=='sha256:64d615dba77b0f8c3a76b9c5bb32bac34761d0c31e6e57f00e25676d292bfea8' and a['size_in_bytes']==1658514 and not a['expired'] and a['workflow_run']['head_sha']==r['head_sha']=='53b7b3dec4a64d36cb7010f2fa963dc298c4fefe' and a['workflow_run']['id']==r['id']==j['run_id']==51907100551 and j['id']==160483601734 and r['conclusion']==j['conclusion']=='success'
PY2
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 120 --max-filesize 1658514 -H "Authorization: Bearer $GH_TOKEN" https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/17895469628/zip -o "$OUT/r212.zip"
python3 - "$OUT" <<'PY2'
from pathlib import Path
import hashlib,zipfile,sys
p=Path(sys.argv[1]);b=(p/'r212.zip').read_bytes();H=lambda b:hashlib.sha256(b).hexdigest();assert len(b)==1658514 and H(b)=='64d615dba77b0f8c3a76b9c5bb32bac34761d0c31e6e57f00e25676d292bfea8';z=zipfile.ZipFile(p/'r212.zip');assert z.testzip() is None;q=z.read('actual/actual-paid-village-three-same-state.png');assert H(q)=='6535c8badbdbb39cb7052253cdcaf4c94a11e82cbadb10ae6fb784791de12808';(p/'actual-r212-old-original.png').write_bytes(q)
PY2
for arm in old new;do
 set +e
 timeout --kill-after=15 420 node "$N/render_paid_mass_archived.cjs" "$S" "$OUT/actual-assets" "$PT/node_modules/three" "$OUT/native/actual-native-packet.json" "$OUT/native/actual-native-same-state.png" "$OUT/native/receipt.json" "$CHROME" "$OUT/$arm" "$arm" >"$OUT/$arm.log" 2>&1
 rc=$?;set -e;echo "$rc" >"$OUT/$arm.exit";tail -40 "$OUT/$arm.log";test "$rc" = 0
done
node "$N/compare_paid_mass_actual.cjs" "$OUT" "$N/actual-paid-cpu-mass-proof.json"
