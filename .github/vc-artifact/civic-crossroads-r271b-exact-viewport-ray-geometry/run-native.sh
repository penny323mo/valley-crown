#!/usr/bin/env bash
set -euo pipefail
D="$(cd "$(dirname "$0")"&&pwd)"
OUT="$1";mkdir -p "$OUT/actual" "$OUT/downloads" "$OUT/xdg"/{data,config,cache}
python3 "$D/materialize-native.py" "$OUT"
curl -fsSL --proto '=https' --retry 2 --max-time 240 --max-filesize 200000000 https://github.com/godotengine/godot-builds/releases/download/4.6.3-stable/Godot_v4.6.3-stable_linux.x86_64.zip -o "$OUT/downloads/godot.zip"
echo "d0bc2113065e481c9c2c2b2c37daa4e8be3fe9e27f0ab9ab0b6096e9a37907f3  $OUT/downloads/godot.zip"|sha256sum -c
G="$OUT/downloads/Godot_v4.6.3-stable_linux.x86_64";unzip -p "$OUT/downloads/godot.zip" Godot_v4.6.3-stable_linux.x86_64 >"$G";chmod +x "$G"
echo "f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3  $G"|sha256sum -c
echo "476e9b00487934dcfa438fdf6e6a9fe640c182c81bfa04309042a30fb7465f13  $OUT/new.pck"|sha256sum -c
cp "$OUT/"*-artifact-meta.json "$OUT/"*-job-meta.json "$OUT/actual-packed-input-pins.json" "$OUT/actual/"
export HOME="$OUT/xdg" XDG_DATA_HOME="$OUT/xdg/data" XDG_CONFIG_HOME="$OUT/xdg/config" XDG_CACHE_HOME="$OUT/xdg/cache"
export LP_NUM_THREADS=2 MESA_SHADER_CACHE_MAX_SIZE=8M GODOT_SILENCE_ROOT_WARNING=1 LIBGL_ALWAYS_SOFTWARE=1
export VC_R198_PINS="$OUT/actual-packed-input-pins.json" VC_R198_QA="$D/qa-native-cpu-camera.gd" VC_R229_ACCEPTED_CELL="$OUT/actual/actual-candidate-accepted-cell.json"
export VC_R198_ARM=new VC_R185_RECEIPT="$OUT/actual/receipt.json" VC_R198_OUT="$OUT/actual"
export VC_R265_CPU_PINS="$D/cpu-payload-pins.json" VC_R265_CPU_SOURCE_DIR="$D/payload" VC_R265_CPU_OVERLAY="$OUT/cpu-only-fixture-overlay.pck"
set +e
timeout --kill-after=15 840 xvfb-run -a --server-args="-screen 0 1024x768x24" "$G" --rendering-method gl_compatibility --main-pack "$OUT/new.pck" --audio-driver Dummy --resolution 844x390 --script "$D/bootstrap-cpu.gd" >"$OUT/actual/actual.log" 2>&1
rc=$?;set -e;echo "$rc">"$OUT/actual/actual.exit";tail -25 "$OUT/actual/actual.log"
if [[ "$rc" != 0 ]] || ! test -s "$OUT/actual/receipt.json" || grep -qE 'SCRIPT ERROR|^ERROR:|SHADER ERROR' "$OUT/actual/actual.log";then exit 1;fi
sha256sum "$OUT/cpu-only-fixture-overlay.pck" >"$OUT/actual/overlay.sha256"
python3 - "$OUT/actual/receipt.json" <<'PY2'
import json,sys
p=json.load(open(sys.argv[1]));assert p['schema']=='vc-r271b-actual-exact-viewport-ray-geometry-v1' and not p['failures']
r=p['result']['actual_camera_comparisons'];assert len(r)==11 and p['result']['actual_opening_seed_not_independently_rederived']
prior=p['result']['actual_original_geometry_diagnostic'];assert prior['actual_facts_exact'] and not prior['actual_projection_exact'] and sum(not x['ray_origin_exact'] for x in prior['samples'])==4
assert all(x['physical_geometry_exact'] and x['pass'] and x['actual_basis_exact'] and x['actual_projection_exact'] and x['actual_tick']==1 and len(x['samples'])==5 for x in r)
assert all(x['model_unchanged'] and x['native_accepted']==x['cpu_accepted'] and x['rejected_cpu_unchanged'] for x in r[1:])
assert r[-1]['native_accepted']==r[-2]['native_accepted']==False and all(x['native_accepted'] for x in r[1:-2])
PY2
