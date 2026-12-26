#!/usr/bin/env bash
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true && $# == 1 ]]
S="$(cd "$(dirname "$0")" && pwd -P)";OUT="$1";test ! -e "$OUT";mkdir -p "$OUT/actual"
(cd "$S";sha256sum -c SHA256SUMS)
# Exact stock browser environment; only actually absent required dependencies.
: >"$OUT/actual/device-nodes.txt";ls -l /dev/dri >>"$OUT/actual/device-nodes.txt" 2>&1||true
missing=();for p in mesa-vulkan-drivers vulkan-tools xvfb xauth libgl1-mesa-dri;do if ! dpkg-query -W -f='${Status}' "$p" 2>/dev/null|grep -qx 'install ok installed';then missing+=("$p");fi;done
printf '%s\n' "${missing[@]}" >"$OUT/actual/required-missing-packages.txt"
if (( "${#missing[@]}" ));then sudo apt-get install -y --no-install-recommends --no-upgrade "${missing[@]}" 2>&1 |tee "$OUT/actual/install-missing.log";fi
dpkg-query -W mesa-vulkan-drivers vulkan-tools xvfb xauth libgl1-mesa-dri >"$OUT/actual/actual-package-versions.txt"
dpkg-query -L mesa-vulkan-drivers >"$OUT/actual/mesa-file-list.txt"
mapfile -t LVP < <(grep -E '^/usr/share/vulkan/icd.d/lvp_icd(\.x86_64)?\.json$' "$OUT/actual/mesa-file-list.txt")
[[ "${#LVP[@]}" == 1 ]];ICD="${LVP[0]}";test -f "$ICD";sha256sum "$ICD" >"$OUT/actual/mesa-icd.sha256"
VK_DRIVER_FILES="$ICD" VK_ICD_FILENAMES="$ICD" vulkaninfo --summary >"$OUT/actual/mesa-vulkaninfo.txt" 2>&1
grep -E 'deviceName.*(llvmpipe|lavapipe)' "$OUT/actual/mesa-vulkaninfo.txt"
PT="$OUT/browser-tools";mkdir "$PT";cp "$S/package.json" "$PT/";(cd "$PT";npm install --ignore-scripts --no-audit --no-fund)
python3 - "$S/npm-integrity-pins.json" "$PT/package-lock.json" <<'PY'
import json,sys
p,q=(json.load(open(x))for x in sys.argv[1:])
for k,v in p.items():a=q['packages']['node_modules/'+k];assert a['version']==v['version']and a['integrity']==v['integrity']
PY
export PLAYWRIGHT_BROWSERS_PATH="$OUT/browser-binaries" NODE_PATH="$PT/node_modules"
"$PT/node_modules/.bin/playwright" install chromium --no-shell
CHROME="$(node -p 'require("playwright").chromium.executablePath()')";test -x "$CHROME"
echo "481fea1516a1f2b76454664272f12cd9dd1f20117b21e1f1498e08bc7f872c00  $CHROME"|sha256sum -c
ldd "$CHROME" >"$OUT/actual/chromium-ldd.txt";! grep -q '=> not found' "$OUT/actual/chromium-ldd.txt"
for arm in headless-explicit-swiftshader headless-software-compositor headed-angle-gles-dawn-gles headed-angle-gl-mesa-vulkan headed-angle-vulkan-surface;do
 set +e
 if [[ "$arm" == headed-* ]];then
  timeout --kill-after=10 100 xvfb-run -a -s '-screen 0 1024x768x24' node "$S/probe-dual-backend.cjs" "$CHROME" "$PT/node_modules/three" "$OUT/actual/$arm" "$arm" "$ICD" >"$OUT/actual/$arm.log" 2>&1
 else
  timeout --kill-after=10 100 node "$S/probe-dual-backend.cjs" "$CHROME" "$PT/node_modules/three" "$OUT/actual/$arm" "$arm" "$ICD" >"$OUT/actual/$arm.log" 2>&1
 fi
 rc=$?;set -e;echo "$rc" >"$OUT/actual/$arm.exit";tail -30 "$OUT/actual/$arm.log"
done
python3 - "$OUT/actual" <<'PY'
from pathlib import Path
import json,hashlib,sys
p=Path(sys.argv[1]);runs=[]
arms=['headless-explicit-swiftshader','headless-software-compositor','headed-angle-gles-dawn-gles','headed-angle-gl-mesa-vulkan','headed-angle-vulkan-surface']
for name in arms:
 f=p/name/'receipt.json';rc=int((p/(name+'.exit')).read_text())
 if f.exists():
  r=json.loads(f.read_bytes());assert r['arm']==name and not r['public']and not r['gameplay']and not r['physical_iphone_verified']and not r['physical_hardware_claim']
  for im in r['screenshots']:assert hashlib.sha256((p/name/im['file']).read_bytes()).hexdigest()==im['sha256']
  runs.append({'arm':name,'exit':rc,'receipt_sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'actual_dual_compositor_pass':r.get('actual_dual_compositor_pass',False),'actual_three_webgpu_compositor_pass':r.get('actual_three_webgpu_compositor_pass',False),'actual_same_tab_backend_admission':rc==0 and r.get('actual_same_tab_backend_admission',False)})
 else:runs.append({'arm':name,'exit':rc,'receipt_missing':True,'actual_same_tab_backend_admission':False})
q={'schema':'vc-r208-actual-dual-backend-software-diagnostic-summary-v1','public':False,'gameplay':False,'physical_iphone_verified':False,'arms':runs,'actual_same_tab_admitted_arms':[r['arm']for r in runs if r['actual_same_tab_backend_admission']]}
(p/'summary.json').write_text(json.dumps(q,indent=2,sort_keys=True)+'\n');print(json.dumps(q,indent=2));assert q['actual_same_tab_admitted_arms'],'No actual dual API and Three visible compositor admission; preserve all real failures'
PY
