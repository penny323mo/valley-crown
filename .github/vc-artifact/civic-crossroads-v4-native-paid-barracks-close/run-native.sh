#!/usr/bin/env bash
set -euo pipefail
[[ $# == 4 ]];S="$(cd "$(dirname "$0")" && pwd -P)";G="$(realpath "$1")";BASE="$(realpath "$2")";SEEDS="$(realpath "$3")";OUT="$(realpath -m "$4")";test -x "$G";test ! -e "$OUT"
echo "747b2ed350b454f82d110456549e4014f6278e442cab31d3f424077877fb85fb  $BASE"|sha256sum -c
echo "f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3  $G"|sha256sum -c
(cd "$S";sha256sum -c SHA256SUMS)
d="$OUT/candidate";mkdir -p "$d"/{data,config,cache};save="$d/data/godot/app_userdata/Valley Crown Rebuild";mkdir -p "$save";cp "$SEEDS"/*.json "$save/"
set +e
env HOME="$d" XDG_DATA_HOME="$d/data" XDG_CONFIG_HOME="$d/config" XDG_CACHE_HOME="$d/cache" GODOT_SILENCE_ROOT_WARNING=1 VC_W=844 VC_ARM=candidate VC_OUT="$d/receipt.json" VC_FRAME_DIR="$d" LP_NUM_THREADS=2 timeout --kill-after=20 450 xvfb-run -a -s "-screen 0 1280x720x24 -nolisten tcp" "$G" --main-pack "$BASE" --rendering-method gl_compatibility --rendering-driver opengl3 --audio-driver Dummy --resolution 844x390 --script "$S/qa_native_v4_paid_barracks_close.gd" >"$d/actual.log" 2>&1
rc=$?;set -e;echo "$rc" >"$d/actual.exit";tail -35 "$d/actual.log";[[ "$rc" == 0 ]]
python3 "$S/audit-native.py" "$OUT" "$S/actual-seed-pins.json"
