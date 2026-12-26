#!/usr/bin/env bash
set -euo pipefail
[[ $# == 4 ]];S="$(cd "$(dirname "$0")" && pwd -P)";G="$(realpath "$1")";BASE="$(realpath "$2")";SEEDS="$(realpath "$3")";OUT="$(realpath -m "$4")";test -x "$G";test ! -e "$OUT"
echo "97e50e56c0c63f5d4a3e96639ad28487e7845742b784fc126b63b752ebc34c22  $BASE"|sha256sum -c
echo "f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3  $G"|sha256sum -c
(cd "$S";sha256sum -c SHA256SUMS);mkdir -p "$OUT/packer";cp "$S"/{project.godot,pack.gd} "$OUT/packer/"
result=0
for arm in baseline candidate;do
 d="$OUT/$arm";mkdir -p "$d"/{data,config,cache};save="$d/data/godot/app_userdata/Valley Crown Rebuild";mkdir -p "$save";cp "$SEEDS"/*.json "$save/"
 "$G" --headless --path "$OUT/packer" --script "$OUT/packer/pack.gd" -- "$S/runtime" "$d/overlay.pck" "$arm" >"$d/packer.log" 2>&1
 sha256sum "$d/overlay.pck" >"$d/overlay.sha256"
 set +e
 env HOME="$d" XDG_DATA_HOME="$d/data" XDG_CONFIG_HOME="$d/config" XDG_CACHE_HOME="$d/cache" GODOT_SILENCE_ROOT_WARNING=1 VC_W=844 VC_ARM="$arm" VC_OUT="$d/receipt.json" VC_R252J_PINS="$S/source-pins.json" VC_R252J_OVERLAY="$d/overlay.pck" VC_FRAME_DIR="$d" LP_NUM_THREADS=2 timeout --kill-after=20 450 xvfb-run -a -s "-screen 0 1280x720x24 -nolisten tcp" "$G" --main-pack "$BASE" --rendering-method gl_compatibility --rendering-driver opengl3 --audio-driver Dummy --resolution 844x390 --script "$S/bootstrap.gd" >"$d/actual.log" 2>&1
 rc=$?;set -e;echo "$rc" >"$d/actual.exit";tail -15 "$d/actual.log";mkdir "$d/disposable-slots";cp "$save"/*.json "$d/disposable-slots/"
 if [[ "$rc" != 0 ]];then result=1;fi
done
if [[ "$result" == 0 ]];then python3 "$S/compare_native.py" "$OUT" "$S/actual-seed-pins.json";else exit "$result";fi
