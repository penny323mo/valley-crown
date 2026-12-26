#!/usr/bin/env bash
set -euo pipefail
# Root-authorized cloud Godot engine and exact already admitted official PCK.
# Do not use user's local device/Codex. Fresh disposable outputs.
[[ $# == 3 ]];S="$(cd "$(dirname "$0")" && pwd -P)";G="$(realpath "$1")";BASE="$(realpath "$2")";OUT="$(realpath -m "$3")";test -x "$G";test ! -e "$OUT"
echo "727defb1c26b7541de5532a8f48441e80684ff356cf57d91cfb644d3e5636a27  $BASE"|sha256sum -c
echo "f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3  $G"|sha256sum -c
(cd "$S";sha256sum -c SHA256SUMS)
mkdir -p "$OUT/packer";cp "$S"/{project.godot,pack.gd} "$OUT/packer/"
"$G" --headless --path "$OUT/packer" --script "$OUT/packer/pack.gd" -- "$S" "$OUT/paid-village-research.pck" >"$OUT/packer.log" 2>&1
sha256sum "$OUT/paid-village-research.pck" >"$OUT/overlay.sha256"
result=0
for n in 4;do
 d="$OUT/actual-$n";mkdir -p "$d"/{data,config,cache}
 set +e
 env HOME="$d" XDG_DATA_HOME="$d/data" XDG_CONFIG_HOME="$d/config" XDG_CACHE_HOME="$d/cache" GODOT_SILENCE_ROOT_WARNING=1 VC_N="$n" VC_OUT="$d/receipt.json" VC_R210_PINS="$S/source-pins.json" VC_R210_OVERLAY="$OUT/paid-village-research.pck" VC_R185_LINEAGE=3 VC_R185_RECEIPT="$d/receipt.json" VC_R210_PRELUDE_PNG="$d/actual-native-before-paid.png" VC_R191_ACTUAL_SNAPSHOT="$d/actual-native-packet.json" VC_R191_ACTUAL_NATIVE_PNG="$d/actual-native-same-state.png" VC_ADV_ARMOUR_PACKET="$d/actual-armour-packet.json" VC_ADV_ARMOUR_PNG="$d/actual-armour-native.png" VC_ADV_ARMOUR_RECEIPT="$d/actual-armour-stage.json" VC_ACTUAL_CLOSE_DIR="$d" LP_NUM_THREADS=2 timeout --kill-after=20 600 xvfb-run -a -s "-screen 0 1280x720x24 -nolisten tcp" "$G" --verbose --main-pack "$BASE" --rendering-method gl_compatibility --rendering-driver opengl3 --audio-driver Dummy --resolution 844x390 --script "$S/bootstrap.gd" >"$d/actual.log" 2>&1
 rc=$?;set -e;echo "$rc" >"$d/actual.exit";tail -10 "$d/actual.log";[[ "$rc" = 0 ]]||result=1
 if ! python3 - "$d" <<'PYLOG'
import pathlib,json,re,sys
p=pathlib.Path(sys.argv[1]);s=(p/'actual.log').read_text(errors='replace');errs=[x for x in s.splitlines()if re.match(r'(?i)^(?:ERROR:|SCRIPT ERROR:|Parse Error:|Shader compilation|R185_NATIVE HOLD|WARNING: ObjectDB instances leaked)',x)];r={'engine_exit':int((p/'actual.exit').read_text()),'actual_cleanup_or_script_errors':errs,'strict_no_cleanup_or_script_errors':not errs,'actual_verbose_engine_log':True,'public':False};(p/'actual-strict-cleanup-log.json').write_text(json.dumps(r,indent=2)+'\n');print(r);sys.exit(1 if errs or r['engine_exit'] else 0)
PYLOG
 then result=1;fi
done
exit "$result"
