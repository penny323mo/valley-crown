#!/usr/bin/env bash
set -euo pipefail
[[ $# == 3 ]];S="$(cd "$(dirname "$0")" && pwd -P)";G="$(realpath "$1")";BASE="$(realpath "$2")";OUT="$(realpath -m "$3")";test -x "$G";test ! -e "$OUT"
echo "4e9669b461a022a056b667553fdfb7fb9a56c38a11e1c648e5a9d442f5e3a199  $BASE"|sha256sum -c
echo "f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3  $G"|sha256sum -c
(cd "$S";sha256sum -c SHA256SUMS)
mkdir -p "$OUT/packer";cp "$S"/{project.godot,pack.gd} "$OUT/packer/"
"$G" --headless --path "$OUT/packer" --script "$OUT/packer/pack.gd" -- "$S/runtime" "$OUT/riverwood-native-product-private.pck" >"$OUT/packer.log" 2>&1
sha256sum "$OUT/riverwood-native-product-private.pck" >"$OUT/overlay.sha256"
mkdir "$OUT/uid-profile"
env HOME="$OUT/uid-profile" XDG_DATA_HOME="$OUT/uid-profile/data" XDG_CONFIG_HOME="$OUT/uid-profile/config" XDG_CACHE_HOME="$OUT/uid-profile/cache" GODOT_SILENCE_ROOT_WARNING=1 VC_R238_PINS="$S/source-pins.json" VC_R238_OVERLAY="$OUT/riverwood-native-product-private.pck" VC_R238_UID_CONTRACT="$S/uid-contract.json" VC_R238_UID_RECEIPT="$OUT/actual-uid-roundtrip.json" timeout --kill-after=10 120 "$G" --headless --main-pack "$BASE" --script "$S/uid-bootstrap.gd" >"$OUT/actual-uid-roundtrip.log" 2>&1

result=0
for w in 568 844;do
 d="$OUT/actual-$w";mkdir -p "$d"/{data,config,cache}
 save="$d/data/godot/app_userdata/Valley Crown Rebuild";mkdir -p "$save";cp "$S"/seeds/*.json "$save/"
 h=390;[[ $w == 568 ]] && h=320
 for phase in warm cold;do
  mkdir "$d/$phase"
  set +e
  env HOME="$d" XDG_DATA_HOME="$d/data" XDG_CONFIG_HOME="$d/config" XDG_CACHE_HOME="$d/cache" GODOT_SILENCE_ROOT_WARNING=1 VC_W="$w" VC_PHASE="$phase" VC_OUT="$d/$phase/receipt.json" VC_R238_PINS="$S/source-pins.json" VC_R238_OVERLAY="$OUT/riverwood-native-product-private.pck" VC_FRAME_DIR="$d/$phase" LP_NUM_THREADS=2 timeout --kill-after=20 600 xvfb-run -a -s "-screen 0 1280x720x24 -nolisten tcp" "$G" --main-pack "$BASE" --rendering-method gl_compatibility --rendering-driver opengl3 --audio-driver Dummy --resolution "${w}x${h}" --script "$S/bootstrap.gd" >"$d/$phase/actual.log" 2>&1
  rc=$?;set -e;echo "$rc" >"$d/$phase/actual.exit";tail -15 "$d/$phase/actual.log"
  mkdir "$d/$phase/disposable-slots";cp "$save"/*.json "$d/$phase/disposable-slots/" 
  if [[ "$rc" != 0 ]];then result=1;break;fi
 done
done
exit "$result"
