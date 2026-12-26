#!/usr/bin/env bash
set -euo pipefail
Q="$(cd "$(dirname "$0")"&&pwd)"
D="$(cd "$Q/../civic-crossroads-direct-native-frozen-barracks-box-private"&&pwd)"
OUT="$1";mkdir -p "$OUT/actual" "$OUT/downloads"
python3 "$D/materialize-native.py" "$OUT"
cmp "$OUT/actual-packed-input-pins.json" "$D/actual-packed-input-pins.json"
curl -fsSL --proto '=https' --retry 2 --max-time 240 --max-filesize 200000000 https://github.com/godotengine/godot-builds/releases/download/4.6.3-stable/Godot_v4.6.3-stable_linux.x86_64.zip -o "$OUT/downloads/godot.zip"
echo "d0bc2113065e481c9c2c2b2c37daa4e8be3fe9e27f0ab9ab0b6096e9a37907f3  $OUT/downloads/godot.zip"|sha256sum -c
G="$OUT/downloads/Godot_v4.6.3-stable_linux.x86_64";unzip -p "$OUT/downloads/godot.zip" Godot_v4.6.3-stable_linux.x86_64 >"$G";chmod +x "$G"
echo "f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3  $G"|sha256sum -c
echo "8ed9bae2cdd6a20bebbfd9998f5ccd6c5307a507514f6b89115513bd5708140d  $OUT/new.pck"|sha256sum -c
cp "$OUT/"*-artifact-meta.json "$OUT/"*-job-meta.json "$OUT/actual-packed-input-pins.json" "$OUT/actual/"
# Both arms independent same native model compiled R2 PCK; only candidate bridge telemetry source changes.
export LP_NUM_THREADS=2 MESA_SHADER_CACHE_MAX_SIZE=8M GODOT_SILENCE_ROOT_WARNING=1 LIBGL_ALWAYS_SOFTWARE=1
export VC_R198_PINS="$OUT/actual-packed-input-pins.json" VC_R198_QA="$Q/qa-native-construction-stage-transport.gd" VC_R198_ARM=new
export VC_BOX_BRIDGE_SOURCE="$Q/frontier_v21_crossroads_webgpu_bridge.gd" VC_BOX_BRIDGE_SOURCE_SHA=c4f877b6f03582eca688381ce1ea4c5a98a24a90536e40744f3a258070e5e63b
export VC_R265_CPU_PINS="$D/cpu-payload-pins.json" VC_R265_CPU_SOURCE_DIR="$D/payload"
for ARM in candidate; do
 O="$OUT/actual/$ARM";mkdir -p "$O" "$OUT/xdg-$ARM"/{home,data,cache,config}
 export HOME="$OUT/xdg-$ARM/home" XDG_DATA_HOME="$OUT/xdg-$ARM/data" XDG_CACHE_HOME="$OUT/xdg-$ARM/cache" XDG_CONFIG_HOME="$OUT/xdg-$ARM/config" VC_BOX_ARM="$ARM" VC_R198_OUT="$O" VC_R185_RECEIPT="$O/receipt.json" VC_R229_ACCEPTED_CELL="$O/actual-candidate-accepted-cell.json" VC_R265_CPU_OVERLAY="$OUT/cpu-$ARM-overlay.pck"
 set +e
 timeout --kill-after=15 1500 xvfb-run -a --server-args="-screen 0 1024x768x24" "$G" --rendering-method gl_compatibility --main-pack "$OUT/new.pck" --audio-driver Dummy --resolution 844x390 --script "$D/bootstrap-cpu.gd" >"$O/actual.log" 2>&1
 rc=$?;set -e;echo "$rc">"$O/actual.exit";tail -25 "$O/actual.log"
 sha256sum "$OUT/cpu-$ARM-overlay.pck" >"$O/overlay.sha256" || true
done
python3 "$Q/audit-stage-transport.py" "$OUT/actual"
node "$Q/audit-actual-wire.mjs" "$OUT/actual/candidate/actual-paid-packet.json" > "$OUT/actual/actual-js-wire-contract.json"
