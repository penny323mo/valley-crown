#!/usr/bin/env bash
set -euo pipefail
S="$(cd "$(dirname "$0")/.." && pwd)"; OUT="$1"; test ! -e "$OUT";mkdir -p "$OUT"/actual
(cd "$S";sha256sum -c SHA256SUMS)
sudo apt-get update
sudo apt-get install --yes --no-install-recommends mesa-vulkan-drivers vulkan-tools
dpkg-query -W mesa-vulkan-drivers vulkan-tools > "$OUT/actual/mesa-package-versions.txt"
ICD=/usr/share/vulkan/icd.d/lvp_icd.x86_64.json; test -f "$ICD";sha256sum "$ICD" > "$OUT/actual/icd-sha256.txt"
cp "$ICD" "$OUT/actual/lavapipe-icd.json"
VK_DRIVER_FILES="$ICD" VK_ICD_FILENAMES="$ICD" vulkaninfo --summary > "$OUT/actual/actual-vulkan-summary.log" 2>&1
grep -E 'deviceName.*(llvmpipe|lavapipe)' "$OUT/actual/actual-vulkan-summary.log"
export HOME="${RUNNER_TEMP}/r166g-vulkan-home";mkdir -p "$HOME"
PT="$OUT/browser-tools";mkdir "$PT";printf '{"private":true,"dependencies":{"playwright":"1.58.0"}}\n' > "$PT/package.json"
(cd "$PT";npm install --ignore-scripts --no-audit --no-fund)
python3 - "$S/ci/browser-tool-pins.json" "$PT/package-lock.json" <<'PY'
import json,sys
p,q=(json.load(open(x)) for x in sys.argv[1:])
for k,v in p.items():
 a=q['packages']['node_modules/'+k];assert a['version']==v['version'] and a['integrity']==v['integrity']
PY
export PLAYWRIGHT_BROWSERS_PATH="$OUT/browser-binaries"
"$PT/node_modules/.bin/playwright" install --with-deps chromium
set +e
timeout --kill-after=10 150 node "$S/ci/probe-vulkan.mjs" "$OUT/actual" "$PT" "$ICD" > "$OUT/actual/probe.log" 2>&1
code=$?;set -e;printf '%s\n' "$code" > "$OUT/actual/probe.exit";cat "$OUT/actual/probe.log";exit "$code"
