#!/usr/bin/env bash
set -euo pipefail
S="$(cd "$(dirname "$0")"&&pwd)"
OUT="$1";mkdir -p "$OUT/actual" "$OUT/downloads"
python3 "$S/materialize_native_one.py" "$OUT"
curl -fsSL --proto '=https' --retry 2 --max-time 240 --max-filesize 200000000 https://github.com/godotengine/godot-builds/releases/download/4.6.3-stable/Godot_v4.6.3-stable_linux.x86_64.zip -o "$OUT/downloads/godot.zip"
echo "d0bc2113065e481c9c2c2b2c37daa4e8be3fe9e27f0ab9ab0b6096e9a37907f3  $OUT/downloads/godot.zip"|sha256sum -c
G="$OUT/downloads/Godot_v4.6.3-stable_linux.x86_64";unzip -p "$OUT/downloads/godot.zip" Godot_v4.6.3-stable_linux.x86_64 >"$G";chmod +x "$G"
echo "f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3  $G"|sha256sum -c
sha256sum "$OUT/new.pck" >"$OUT/actual/pack-inputs.sha256"
cp "$OUT/"*-artifact-meta.json "$OUT/"*-job-meta.json "$OUT/actual-packed-input-pins.json" "$OUT/actual/"
export LP_NUM_THREADS=2 MESA_SHADER_CACHE_MAX_SIZE=8M GODOT_SILENCE_ROOT_WARNING=1 LIBGL_ALWAYS_SOFTWARE=1
export VC_R198_PINS="$OUT/actual-packed-input-pins.json" VC_R198_QA="$S/qa_native_preview.gd" VC_R229_ACCEPTED_CELL="$OUT/actual/actual-candidate-accepted-cell.json"
overall=0
for arm in new;do
 A="$OUT/actual/$arm";mkdir -p "$A" "$OUT/xdg-$arm"/{data,config,cache}
 export HOME="$OUT/xdg-$arm" XDG_DATA_HOME="$OUT/xdg-$arm/data" XDG_CONFIG_HOME="$OUT/xdg-$arm/config" XDG_CACHE_HOME="$OUT/xdg-$arm/cache"
 export VC_R198_ARM="$arm" VC_R185_RECEIPT="$A/receipt.json" VC_R198_OUT="$A"
 P="$OUT/new.pck"
 set +e
 timeout --kill-after=15 360 "$G" --headless --main-pack "$P" --audio-driver Dummy --resolution 844x390 --script "$S/bootstrap.gd" >"$A/actual.log" 2>&1
 rc=$?;set -e;echo "$rc">"$A/actual.exit";tail -20 "$A/actual.log"
 if [[ "$rc" != 0 ]] || ! test -s "$A/receipt.json" || grep -qE 'SCRIPT ERROR|^ERROR:|SHADER ERROR' "$A/actual.log";then overall=1;fi
done
python3 - "$OUT/actual/new/receipt.json" <<'PY_NATIVE'
import json,sys
r=json.load(open(sys.argv[1]));assert r['schema']=='vc-r264-actual-native-viewport3d-optout-and-readonly-barracks-v1' and not r['failures'] and r['actual_paid'] and r['actual_readonly_preview']
x=r['result'];a=x['actual_viewport_probe'];assert a['native_host_absent'] and a['explicit_qa_toggle'] and not a['browser_host_tested'] and a['actual_disabled_before_restore'] and a['actual_restored']==a['saved_disable_3d']==False
assert x['actual_viewport_strict_authority_before_sha256']==x['actual_viewport_strict_authority_after_sha256']
PY_NATIVE
exit "$overall"
