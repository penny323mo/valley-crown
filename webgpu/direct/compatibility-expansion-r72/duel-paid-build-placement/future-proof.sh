#!/bin/sh
# Future distinct native proof; invoke only after root explicitly starts it.
set -eu
BASE=/workspace/scratch/539b1a9434de/vc-r67-duel-native-product-source
PROJECT=/workspace/scratch/539b1a9434de/vc-r72-duel-placement-source
RUN=/workspace/scratch/539b1a9434de/vc-r72-duel-placement-proof-run
ENGINE=/tmp/vc-r32-work/pack/godot
SRC=/tmp/vc-r72-prep/duel-paid-build-placement
[ "$(sha256sum "$ENGINE" | cut -d' ' -f1)" = f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3 ]
[ ! -e "$PROJECT" ] && [ ! -e "$RUN" ] || { echo "HOLD: candidate or proof run already exists; do not retry." >&2; exit 2; }
cp -a "$BASE" "$PROJECT"
python "$SRC/compose.py" "$PROJECT"
mkdir -p "$RUN/config" "$RUN/data" "$RUN/cache"
set +e
env XDG_CONFIG_HOME="$RUN/config" XDG_DATA_HOME="$RUN/data" XDG_CACHE_HOME="$RUN/cache" timeout 120 "$ENGINE" --headless --path "$PROJECT" --script res://proof_r72_duel_native_house_placement.gd > "$RUN/run.log" 2>&1
rc=$?
set -e
printf '%s\n' "$rc" > "$RUN/exit-code.txt"
tail -n 30 "$RUN/run.log"
exit "$rc"
