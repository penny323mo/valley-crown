#!/usr/bin/env bash
set -euo pipefail
[[ $# == 4 ]];S="$(cd "$(dirname "$0")" && pwd -P)";G="$(realpath "$1")";BASE="$(realpath "$2")";OUT="$(realpath -m "$3")";n="$4";[[ "$n" =~ ^(2|4|6)$ ]];test -x "$G";test ! -e "$OUT"
echo "6d491d5b2422890645323725954c2ab9085f8ec10892bcd2cdca4267d84a8a79  $BASE"|sha256sum -c
echo "f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3  $G"|sha256sum -c
(cd "$S";sha256sum -c SHA256SUMS)
mkdir -p "$OUT/packer" "$OUT/candidate-external"/{data,config,cache}
cp "$S"/{project.godot,pack.gd} "$OUT/packer/"
"$G" --headless --path "$OUT/packer" --script "$OUT/packer/pack.gd" -- "$S" "$OUT/candidate-research.pck" candidate >"$OUT/packer-candidate.log" 2>&1
sha256sum "$OUT/candidate-research.pck" >"$OUT/candidate-overlay.sha256"
d="$OUT/candidate-external"
set +e
env HOME="$d" XDG_DATA_HOME="$d/data" XDG_CONFIG_HOME="$d/config" XDG_CACHE_HOME="$d/cache" GODOT_SILENCE_ROOT_WARNING=1 VC_R222_COUNT="$n" VC_R222_IMPL=candidate VC_R222_ARM=external VC_R222_PHASE=save VC_R222_PINS="$S/source-pins.json" VC_R222_OVERLAY="$OUT/candidate-research.pck" VC_R185_RECEIPT="$d/opening.receipt.json" LP_NUM_THREADS=2 timeout --kill-after=15 420 xvfb-run -a -s "-screen 0 1280x720x24 -nolisten tcp" "$G" --main-pack "$BASE" --rendering-method gl_compatibility --rendering-driver opengl3 --audio-driver Dummy --resolution 844x390 --script "$S/bootstrap.gd" >"$d/opening.log" 2>&1
rc=$?;set -e;echo "$rc" >"$d/opening.exit";tail -20 "$d/opening.log"
[[ "$rc" == 0 ]] && ! grep -qE "SCRIPT ERROR|^ERROR:|SHADER ERROR" "$d/opening.log"
python3 "$S/audit-opening-gl.py" "$d/opening.receipt.json" "$n" "$OUT/actual-gl-opening-only.json"
