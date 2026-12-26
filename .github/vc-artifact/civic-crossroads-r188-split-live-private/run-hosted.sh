#!/usr/bin/env bash
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true && $# == 3 ]]
backend="$2";viewport="$3";[[ "$backend" == webgpu ]];[[ "$viewport" == 568x320 || "$viewport" == 844x390 ]]
S="$(cd "$(dirname "$0")" && pwd -P)";OUT="$1";test ! -e "$OUT";mkdir -p "$OUT"
(cd "$S";sha256sum -c SHA256SUMS)
# Exact actual R166h direct GPU readback succeeded using these documented
# new-headless Vulkan flags and installed lavapipe ICD; adapter still
# reported Google SwiftShader. This is software only, no display claim.
sudo apt-get update
sudo apt-get install --yes --no-install-recommends mesa-vulkan-drivers vulkan-tools
dpkg-query -W mesa-vulkan-drivers vulkan-tools > "$OUT/mesa-package-versions.txt"
dpkg-query -L mesa-vulkan-drivers > "$OUT/installed-mesa-file-list.txt"
mapfile -t LVP < <(grep -E '^/usr/share/vulkan/icd.d/lvp_icd(\.x86_64)?\.json$' "$OUT/installed-mesa-file-list.txt")
[[ "${#LVP[@]}" == 1 ]]
ICD="${LVP[0]}";test -f "$ICD"
python3 - "$ICD" <<'PYV'
import json,sys
from pathlib import Path
p=Path(sys.argv[1]);d=json.loads(p.read_text());assert p.name in ('lvp_icd.json','lvp_icd.x86_64.json') and 'libvulkan_lvp' in d['ICD']['library_path']
PYV
sha256sum "$ICD" > "$OUT/actual-vulkan-icd-sha256.txt"
cp "$ICD" "$OUT/actual-vulkan-icd.json"
export VK_DRIVER_FILES="$ICD" VK_ICD_FILENAMES="$ICD" VC_R187_VULKAN_DEVICE_PROFILE=actual-r166h-working-vulkan
vulkaninfo --summary > "$OUT/actual-vulkan-summary.log" 2>&1
grep -E 'deviceName.*(llvmpipe|lavapipe)' "$OUT/actual-vulkan-summary.log"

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
set +e
timeout --kill-after=15 1200 node "$S/run-actual-playable.cjs" "$OUT/reference/site" "$OUT/actual-assets" "$PT/node_modules/three" "$CHROME" "$OUT/actual" "$backend" "$viewport" >"$OUT/actual.log" 2>&1
rc=$?;set -e;echo "$rc" >"$OUT/actual.exit";tail -45 "$OUT/actual.log"
test "$rc" = 0 && test -s "$OUT/actual/receipt.json"
python3 - "$OUT" "$backend" "$viewport" <<'PY'
import hashlib,json,sys
from pathlib import Path
o=Path(sys.argv[1]);p=o/'actual/receipt.json';r=json.loads(p.read_bytes())
assert r['schema']=='vc-r185-actual-private-three-game-first-v1' and r['actual_dual_process_private'] and r['same_browser_product_qualified'] is False and r['complete'] and r['actual_game_rendered'] and r['actual_opening_and_direct_move_verified'] and r['requested_backend']==r['actual_backend']==sys.argv[2] and r['private'] and not r['public'] and not r['full_game_release'] and not r['errors'] and all(x['ok'] for x in r['checks'])
assert len(r['anchors'])==5 and len(r['screenshots'])==5 and len(r['snapshots'])==4 and r['viewport']==list(map(int,sys.argv[3].split('x')))
assert all(hashlib.sha256((o/'actual'/x['file']).read_bytes()).hexdigest()==x['sha256'] for x in r['screenshots']+r['anchors'])
(o/'actual-first-open-direct-move-summary.json').write_text(json.dumps({'actual_private_opening_direct_move':True,'actual_dual_process_private':True,'same_browser_product_qualified':False,'actual_backend':r['actual_backend'],'real_webgpu':r['actual_backend']=='webgpu','public':False,'full_game':False,'physical_iphone_unverified':True,'scope':r['scope'],'receipt_sha256':hashlib.sha256(p.read_bytes()).hexdigest()},indent=2)+'\n')
PY
