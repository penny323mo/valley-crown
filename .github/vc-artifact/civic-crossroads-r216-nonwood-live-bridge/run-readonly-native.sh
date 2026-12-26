#!/usr/bin/env bash
set -euo pipefail
# Root-authorized cloud Godot engine and exact already admitted official PCK.
# Do not use user's local device/Codex. Fresh disposable outputs.
[[ $# == 3 ]];S="$(cd "$(dirname "$0")" && pwd -P)";G="$(realpath "$1")";BASE="$(realpath "$2")";OUT="$(realpath -m "$3")";test -x "$G";test ! -e "$OUT"
echo "2b5f12a314c2c086978906d7183bf3716d421a28a3fcf1c60b8e6b3612ae9b9f  $BASE"|sha256sum -c
echo "f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3  $G"|sha256sum -c
(cd "$S";sha256sum -c SHA256SUMS)
mkdir -p "$OUT/packer";cp "$S"/{project.godot,pack.gd} "$OUT/packer/"
for arm in original candidate;do
 "$G" --headless --path "$OUT/packer" --script "$OUT/packer/pack.gd" -- "$S" "$OUT/$arm-research.pck" "$arm" >"$OUT/packer-$arm.log" 2>&1
 sha256sum "$OUT/$arm-research.pck" >"$OUT/$arm-overlay.sha256"
done
result=0
for arm in original candidate;do
 for n in 2 4 6;do
 d="$OUT/$arm-$n";mkdir -p "$d"/{data,config,cache}
 set +e
 env HOME="$d" XDG_DATA_HOME="$d/data" XDG_CONFIG_HOME="$d/config" XDG_CACHE_HOME="$d/cache" GODOT_SILENCE_ROOT_WARNING=1 VC_N="$n" VC_OUT="$d/receipt.json" VC_R216_PINS="$S/source-pins.json" VC_R216_OVERLAY="$OUT/$arm-research.pck" VC_R216_ARM="$arm" VC_R216_OPTOUT="$d/actual-optout-packet.json" VC_R185_LINEAGE=3 VC_R185_RECEIPT="$d/receipt.json" VC_R211_PACKET="$d/actual-nonwood-packet.json" LP_NUM_THREADS=2 timeout --kill-after=20 240 xvfb-run -a -s "-screen 0 1280x720x24 -nolisten tcp" "$G" --main-pack "$BASE" --rendering-method gl_compatibility --rendering-driver opengl3 --audio-driver Dummy --resolution 844x390 --script "$S/bootstrap.gd" >"$d/actual.log" 2>&1
 rc=$?;set -e;echo "$rc" >"$d/actual.exit";tail -10 "$d/actual.log";[[ "$rc" = 0 ]] && ! grep -qE "SCRIPT ERROR|^ERROR:|SHADER ERROR" "$d/actual.log" || result=1
done
done
exit "$result"
