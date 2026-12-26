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

# Actual official pack native renderer on disposable Xvfb, never user saves.
P="$OUT/reference/site/index.pck";echo "5877bfcb08ceed611503c436b6d6ae747f47c01edde2e2e5411d21ec262d9676  $P"|sha256sum -c
mkdir -p "$OUT/native" "$OUT/native-xdg/data" "$OUT/native-xdg/config" "$OUT/native-xdg/cache" "$OUT/native-tools"
curl -fsSL --proto '=https' --retry 2 --max-time 240 --max-filesize 200000000 https://github.com/godotengine/godot-builds/releases/download/4.6.3-stable/Godot_v4.6.3-stable_linux.x86_64.zip -o "$OUT/native-tools/godot.zip"
echo "d0bc2113065e481c9c2c2b2c37daa4e8be3fe9e27f0ab9ab0b6096e9a37907f3  $OUT/native-tools/godot.zip"|sha256sum -c
G="$OUT/native-tools/Godot_v4.6.3-stable_linux.x86_64";unzip -p "$OUT/native-tools/godot.zip" Godot_v4.6.3-stable_linux.x86_64 >"$G";chmod +x "$G"
echo "f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3  $G"|sha256sum -c
command -v xvfb-run >/dev/null
set +e
env HOME="$OUT/native-xdg" XDG_DATA_HOME="$OUT/native-xdg/data" XDG_CONFIG_HOME="$OUT/native-xdg/config" XDG_CACHE_HOME="$OUT/native-xdg/cache" LP_NUM_THREADS=2 GODOT_SILENCE_ROOT_WARNING=1 VC_R185_LINEAGE=3 VC_R185_RECEIPT="$OUT/native/receipt.json" VC_R191_ACTUAL_SNAPSHOT="$OUT/native/actual-native-packet.json" VC_R191_ACTUAL_NATIVE_PNG="$OUT/native/actual-native-same-state.png" VC_R191_SOURCE_PINS="$Q/native-packet-source-pins.json" VC_R191_QA_SCRIPT="$Q/qa_native_snapshot.gd" timeout --kill-after=20 360 xvfb-run -a -s "-screen 0 1280x720x24 -nolisten tcp" "$G" --main-pack "$P" --rendering-method gl_compatibility --rendering-driver opengl3 --audio-driver Dummy --resolution 844x390 --script "$Q/bootstrap.gd" >"$OUT/native/actual.log" 2>&1
rc=$?;set -e;echo "$rc" >"$OUT/native/actual.exit";tail -35 "$OUT/native/actual.log"
test "$rc" = 0 && test -s "$OUT/native/receipt.json" && test -s "$OUT/native/actual-native-packet.json" && test -s "$OUT/native/actual-native-same-state.png" && ! grep -qE 'SCRIPT ERROR|^ERROR:|SHADER ERROR' "$OUT/native/actual.log"
python3 - "$OUT/native" <<'PY2'
import sys,json,hashlib
from pathlib import Path
d=Path(sys.argv[1]);j=json.loads((d/'receipt.json').read_bytes());assert j['checks']==190 and not j['failures'] and j['native_only'] and not j['webgpu_rendered']
r=json.loads((d/'actual-native-packet.json').read_bytes());assert r['lineage']==3 and r['active'] and r['settlement_authority']['eligible'] and r['terrain_art_current']['eligible'];assert len((d/'actual-native-packet.json').read_bytes())<2000000
(d/'actual-native-proof.json').write_text(json.dumps({'actual_native_190_checks':True,'packet_sha256':hashlib.sha256((d/'actual-native-packet.json').read_bytes()).hexdigest(),'actual_native_same_state_png_sha256':hashlib.sha256((d/'actual-native-same-state.png').read_bytes()).hexdigest(),'tick':r['tick'],'session':r['session'],'sequence':r['sequence'],'actual_native_diagnostic_only':True,'public':False},indent=2)+'\n')
PY2
mkdir "$OUT/renderer-source"
for f in dynamic-battle-scene.mjs bridge-client.mjs tevy-pilot.mjs tevy-catalog-loader.mjs current-terrain-pbr.mjs live-directed-daylight.mjs;do cp "$S/$f" "$OUT/renderer-source/$f";done
cp "$OUT/reference/site/index.icon.png" "$OUT/renderer-source/actual-r191-icon.png"
set +e
timeout --kill-after=15 420 node "$Q/render_actual_native.cjs" "$OUT/renderer-source" "$OUT/actual-assets" "$PT/node_modules/three" "$OUT/native/actual-native-packet.json" "$OUT/native/actual-native-same-state.png" "$OUT/native/receipt.json" "$CHROME" "$OUT/actual" >"$OUT/actual.log" 2>&1
rc=$?;set -e;echo "$rc" >"$OUT/actual.exit";tail -45 "$OUT/actual.log";test "$rc" = 0
