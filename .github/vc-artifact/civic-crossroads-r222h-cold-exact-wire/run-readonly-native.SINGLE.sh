#!/usr/bin/env bash
set -euo pipefail
[[ $# == 5 ]];S="$(cd "$(dirname "$0")" && pwd -P)";G="$(realpath "$1")";BASE="$(realpath "$2")";OUT="$(realpath -m "$3")";n="$4";pair="$5";[[ "$pair" == official-native || "$pair" == candidate-native || "$pair" == candidate-external ]];[[ "$n" =~ ^(2|4|6)$ ]];test -x "$G";test ! -e "$OUT"
echo "6d491d5b2422890645323725954c2ab9085f8ec10892bcd2cdca4267d84a8a79  $BASE"|sha256sum -c
echo "f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3  $G"|sha256sum -c
(cd "$S";sha256sum -c SHA256SUMS)
mkdir -p "$OUT/packer";cp "$S"/{project.godot,pack.gd} "$OUT/packer/"
impls=("${pair%-*}");pairs=("$pair")
for impl in "${impls[@]}";do
 "$G" --headless --path "$OUT/packer" --script "$OUT/packer/pack.gd" -- "$S" "$OUT/$impl-research.pck" "$impl" >"$OUT/packer-$impl.log" 2>&1
 sha256sum "$OUT/$impl-research.pck" >"$OUT/$impl-overlay.sha256"
done
result=0
for pair in "${pairs[@]}";do
 impl="${pair%-*}";arm="${pair#*-}";d="$OUT/$pair";mkdir -p "$d"/{data,config,cache}
 expect=""
 for phase in save continue;do
  if [[ "$phase" == continue ]];then
   if [[ ! -s "$d/save.receipt.json" || "$(cat "$d/save.exit")" != 0 ]];then echo "cold skipped due actual save failure" >"$d/continue.log";result=1;continue;fi
   expect="$(python3 -c 'import json,sys; p=json.load(open(sys.argv[1])); assert not p["failures"]; print(p["actual_saved_transport_sha256"])' "$d/save.receipt.json")"
  fi
  # Exact same runtime/QA source, only independent execution lane. Headless
  # model lane does not claim native GPU draw reduction; GL external lane
  # measures before/after actual same camera+tick frames and full raw/cold.
  runner=(timeout --kill-after=15 180 "$G" --headless --rendering-method gl_compatibility --audio-driver Dummy --resolution 844x390)
  set +e
  env HOME="$d" XDG_DATA_HOME="$d/data" XDG_CONFIG_HOME="$d/config" XDG_CACHE_HOME="$d/cache" GODOT_SILENCE_ROOT_WARNING=1 VC_R222_COUNT="$n" VC_R222_IMPL="$impl" VC_R222_ARM="$arm" VC_R222_PHASE="$phase" VC_R222_EXPECTED_SAVE_SHA="$expect" VC_R222_SAVE_RECEIPT="$d/save.receipt.json" VC_R222_PINS="$S/source-pins.json" VC_R222_OVERLAY="$OUT/$impl-research.pck" VC_R185_RECEIPT="$d/$phase.receipt.json" LP_NUM_THREADS=2 "${runner[@]}" --main-pack "$BASE" --script "$S/bootstrap.gd" >"$d/$phase.log" 2>&1
  rc=$?;set -e;echo "$rc" >"$d/$phase.exit";{ grep -E "^R185_NATIVE (PASS|HOLD)" "$d/$phase.log" | tail -10 || :; }; [[ ! -s "$d/$phase.receipt.json" ]] || sha256sum "$d/$phase.receipt.json";[[ "$rc" = 0 ]] && ! grep -qE "SCRIPT ERROR|^ERROR:|SHADER ERROR" "$d/$phase.log" || result=1
 done
done
if [[ "$result" == 0 ]];then python3 "$S/audit-single-headless-arm.py" "$OUT/$pair" "$n" "$pair" "$OUT/actual-single-headless-arm.json" || result=1;fi
exit "$result"
