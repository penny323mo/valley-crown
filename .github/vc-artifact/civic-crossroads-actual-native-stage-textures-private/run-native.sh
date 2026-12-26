#!/usr/bin/env bash
set -euo pipefail
D="$(cd "$(dirname "$0")"&&pwd)"
OUT="$1";mkdir -p "$OUT/actual" "$OUT/downloads"
python3 "$D/materialize-native.py" "$OUT"
cmp "$OUT/actual-packed-input-pins.json" "$D/actual-packed-input-pins.json"
curl -fsSL --proto '=https' --retry 2 --max-time 240 --max-filesize 200000000 https://github.com/godotengine/godot-builds/releases/download/4.6.3-stable/Godot_v4.6.3-stable_linux.x86_64.zip -o "$OUT/downloads/godot.zip"
echo "d0bc2113065e481c9c2c2b2c37daa4e8be3fe9e27f0ab9ab0b6096e9a37907f3  $OUT/downloads/godot.zip"|sha256sum -c
G="$OUT/downloads/Godot_v4.6.3-stable_linux.x86_64";unzip -p "$OUT/downloads/godot.zip" Godot_v4.6.3-stable_linux.x86_64 >"$G";chmod +x "$G"
echo "f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3  $G"|sha256sum -c
echo "8ed9bae2cdd6a20bebbfd9998f5ccd6c5307a507514f6b89115513bd5708140d  $OUT/new.pck"|sha256sum -c
cp "$OUT/"*-artifact-meta.json "$OUT/"*-job-meta.json "$OUT/actual-packed-input-pins.json" "$OUT/actual/"
# Read three actual packed imported textures only; no model/scene/overlay.
mkdir -p "$OUT/xdg-resource"/{home,data,cache,config}
export HOME="$OUT/xdg-resource/home" XDG_DATA_HOME="$OUT/xdg-resource/data" XDG_CACHE_HOME="$OUT/xdg-resource/cache" XDG_CONFIG_HOME="$OUT/xdg-resource/config"
export LP_NUM_THREADS=2 MESA_SHADER_CACHE_MAX_SIZE=8M GODOT_SILENCE_ROOT_WARNING=1 LIBGL_ALWAYS_SOFTWARE=1
export VC_TEXTURE_EXPORT_OUT="$OUT/actual" VC_TEXTURE_EXPORT_PCK="$OUT/new.pck"
cp "$D/actual-stage-tree-audit.json" "$D/native-art-credit-exact.md" "$D/civic-original-provenance.json" "$D/civic-derived-provenance.json" "$D/R132-COMPACT-PRODUCTION-PROVENANCE.json" "$OUT/actual/"
set +e
timeout --kill-after=15 180 xvfb-run -a --server-args="-screen 0 1024x768x24" "$G" --rendering-method gl_compatibility --main-pack "$OUT/new.pck" --audio-driver Dummy --resolution 844x390 --script "$D/export-native-stage-textures.gd" >"$OUT/actual/actual.log" 2>&1
rc=$?;set -e;echo "$rc">"$OUT/actual/actual.exit";tail -25 "$OUT/actual/actual.log"
echo "8ed9bae2cdd6a20bebbfd9998f5ccd6c5307a507514f6b89115513bd5708140d  $OUT/new.pck"|sha256sum -c
test "$rc" = 0
python3 "$D/audit-native-stage-textures.py" "$OUT/actual" "$D"
