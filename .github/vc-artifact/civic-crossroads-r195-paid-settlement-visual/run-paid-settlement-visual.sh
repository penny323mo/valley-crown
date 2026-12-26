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
mkdir -p "$OUT/native/house" "$OUT/native/final" "$OUT/native-xdg/data" "$OUT/native-xdg/config" "$OUT/native-xdg/cache" "$OUT/native-tools"
curl -fsSL --proto '=https' --retry 2 --max-time 240 --max-filesize 200000000 https://github.com/godotengine/godot-builds/releases/download/4.6.3-stable/Godot_v4.6.3-stable_linux.x86_64.zip -o "$OUT/native-tools/godot.zip"
echo "d0bc2113065e481c9c2c2b2c37daa4e8be3fe9e27f0ab9ab0b6096e9a37907f3  $OUT/native-tools/godot.zip"|sha256sum -c
G="$OUT/native-tools/Godot_v4.6.3-stable_linux.x86_64";unzip -p "$OUT/native-tools/godot.zip" Godot_v4.6.3-stable_linux.x86_64 >"$G";chmod +x "$G"
echo "f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3  $G"|sha256sum -c
command -v xvfb-run >/dev/null
set +e
env HOME="$OUT/native-xdg" XDG_DATA_HOME="$OUT/native-xdg/data" XDG_CONFIG_HOME="$OUT/native-xdg/config" XDG_CACHE_HOME="$OUT/native-xdg/cache" LP_NUM_THREADS=2 GODOT_SILENCE_ROOT_WARNING=1 VC_R185_LINEAGE=3 VC_R185_RECEIPT="$OUT/native/receipt.json" VC_R195_PHASE_DIR="$OUT/native" VC_R195_PAID_HELPER="$Q/paid-settlement-native-trace.gd" VC_R191_SOURCE_PINS="$Q/native-packet-source-pins.json" VC_R191_QA_SCRIPT="$Q/qa_native_paid_snapshot.gd" timeout --kill-after=20 720 xvfb-run -a -s "-screen 0 1280x720x24 -nolisten tcp" "$G" --main-pack "$P" --rendering-method gl_compatibility --rendering-driver opengl3 --audio-driver Dummy --resolution 844x390 --script "$Q/bootstrap.gd" >"$OUT/native/actual.log" 2>&1
rc=$?;set -e;echo "$rc" >"$OUT/native/actual.exit";tail -35 "$OUT/native/actual.log"
# Preserve native house capture even if later final checkpoint holds.
native_rc="$rc"
test -s "$OUT/native/receipt.json" && test -s "$OUT/native/house/actual-native-packet.json" && test -s "$OUT/native/house/actual-native-same-state.png"
! sed -n '1,/R191_NATIVE_SNAPSHOT_ACTUAL/p' "$OUT/native/actual.log" | grep -qE 'SCRIPT ERROR|^ERROR:|SHADER ERROR'
python3 - "$OUT/native" <<'PY2'
import sys,json,hashlib
from pathlib import Path
d=Path(sys.argv[1]);j=json.loads((d/'receipt.json').read_bytes());assert j['checks']>=190 and j['native_only'] and not j['webgpu_rendered'] and j['paid_house']['actual_paid_and_done']
assert j['paid_trace'] and all(x['tick_before']==x['tick_after'] for x in j['paid_trace'])
for row in j['capture_rows']:
 p=d/row['phase']; s=json.loads((p/'actual-native-packet.json').read_bytes());assert s['lineage']==3 and s['active'] and s['settlement_authority']['eligible'] and s['terrain_art_current']['eligible']
 assert len((p/'actual-native-packet.json').read_bytes())<2000000
 assert hashlib.sha256((p/'actual-native-packet.json').read_bytes()).hexdigest()==row['packet_sha256'] and hashlib.sha256((p/'actual-native-same-state.png').read_bytes()).hexdigest()==row['native_png_sha256']
 assert row['tick']==s['tick'] and row['sequence']==s['sequence'] and row['session']==s['session']
 assert any(t['id']==j['paid_house']['id'] and t['kind']=='housing' for t in s['settlement_authority']['rows'])
(d/'actual-native-proof.json').write_text(json.dumps({'native_checks':j['checks'],'paid_house':j['paid_house'],'paid_result':j['paid_result'],'actual_full_paid_settlement':j['actual_full_paid_settlement'],'capture_rows':j['capture_rows'],'paid_failures':j['paid_failures'],'actual_native_diagnostic_only':True,'public':False},indent=2)+'\n')
PY2
mkdir "$OUT/renderer-source" "$OUT/actual"
for f in bridge-client.mjs tevy-catalog-loader.mjs current-terrain-pbr.mjs live-directed-daylight.mjs;do cp "$S/$f" "$OUT/renderer-source/$f";done
for f in dynamic-battle-scene.mjs tevy-pilot.mjs keep-envelope-candidate.mjs opening-composition.mjs;do cp "$Q/$f" "$OUT/renderer-source/$f";done
cp "$OUT/reference/site/index.icon.png" "$OUT/renderer-source/actual-r191-icon.png"
house_rc=9;final_rc=9
for phase in house final;do
  if ! test -s "$OUT/native/$phase/actual-native-packet.json"; then continue;fi
  set +e
  timeout --kill-after=15 420 node "$Q/render_actual_paid.cjs" "$OUT/renderer-source" "$OUT/actual-assets" "$PT/node_modules/three" "$OUT/native/$phase/actual-native-packet.json" "$OUT/native/$phase/actual-native-same-state.png" "$OUT/native/receipt.json" "$CHROME" "$OUT/actual/$phase" >"$OUT/actual/$phase.log" 2>&1
  rc=$?;set -e;echo "$rc" >"$OUT/actual/$phase.exit";tail -35 "$OUT/actual/$phase.log"
  if [[ "$phase" == house ]];then house_rc=$rc;else final_rc=$rc;fi
done
# Full settlement must never pass absent actual raw completion or any actual
# complete paid building geometry. Genuine partial frames preserved on HOLD.
python3 - "$OUT" "$native_rc" "$house_rc" "$final_rc" <<'PY2'
import json,sys
from pathlib import Path
o=Path(sys.argv[1]);n=json.loads((o/'native/receipt.json').read_bytes())
r={'schema':'vc-r195-paid-actual-terminal-gate-v1','native_exit':int(sys.argv[2]),'house_visual_exit':int(sys.argv[3]),'final_visual_exit':int(sys.argv[4]),'full_native_paid':n['actual_full_paid_settlement'],'house_paid':n['paid_house'],'paid_result':n['paid_result'],'native_raw_trace':True,'browser_live_input':False,'public':False}
r['pass']=not any(x in (o/'native/actual.log').read_text() for x in ['SCRIPT ERROR','SHADER ERROR','\nERROR:']) and r['native_exit']==r['house_visual_exit']==r['final_visual_exit']==0 and r['full_native_paid'] and not n['failures'] and not n['paid_failures']
(o/'terminal-gate.json').write_text(json.dumps(r,indent=2)+'\n')
assert r['pass'],'HOLD full paid native/renderer qualification; inspect genuine partial artifacts'
PY2
