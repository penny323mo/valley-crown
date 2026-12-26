#!/usr/bin/env bash
set -euo pipefail
[[ $# == 5 ]];D="$(cd "$(dirname "$0")" && pwd -P)";G="$(realpath "$1")";BASE="$(realpath "$2")";SEEDS="$(realpath "$3")";SEED_PINS="$(realpath "$4")";OUT="$(realpath -m "$5")";test -x "$G";test ! -e "$OUT"
echo "6d491d5b2422890645323725954c2ab9085f8ec10892bcd2cdca4267d84a8a79  $BASE"|sha256sum -c
echo "f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3  $G"|sha256sum -c
python3 - "$SEEDS" "$SEED_PINS" <<'PY'
from pathlib import Path
import sys,hashlib,json
s,p=map(Path,sys.argv[1:]);H=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
assert H(p)==__import__('os').environ.get('VC_R242_EXACT_SEED_PINS_SHA256')
for n,r in json.loads(p.read_bytes())['rows'].items():
 f=s/n;assert f.is_file() and f.stat().st_size==r['bytes'] and H(f)==r['sha256']
PY
(cd "$D";sha256sum -c SHA256SUMS)
mkdir -p "$OUT/packer";cp "$D"/{project.godot,pack.gd} "$OUT/packer/"
for arm in legacy candidate;do
 "$G" --headless --path "$OUT/packer" --script "$OUT/packer/pack.gd" -- "$D" "$OUT/$arm-research.pck" "$arm" >"$OUT/packer-$arm.log" 2>&1
 sha256sum "$OUT/$arm-research.pck" >"$OUT/$arm-overlay.sha256"
done
for width in 568 844; do
 for arm in legacy candidate; do
  dir="$OUT/$width/$arm";mkdir -p "$dir"/{data,config,cache}
  export HOME="$dir" XDG_DATA_HOME="$dir/data" XDG_CONFIG_HOME="$dir/config" XDG_CACHE_HOME="$dir/cache" VC_R242_ARM="$arm" VC_R242_WIDTH="$width" VC_R242_RECEIPT="$dir/receipt.json" VC_R242_SEED_DIR="$SEEDS" VC_R242_OVERLAY="$OUT/$arm-research.pck" VC_R242_PINS="$D/r220-overlay-pins.json"
  set +e
  timeout --kill-after=15 420 "$G" --headless --main-pack "$BASE" --audio-driver Dummy --script "$D/bootstrap.gd" >"$dir/actual.log" 2>&1
  rc=$?;set -e;echo "$rc" >"$dir/exit";tail -10 "$dir/actual.log"
  [[ "$rc" == 0 ]] && ! grep -Eq '(^|[[:space:]])(ERROR:|SCRIPT ERROR|SHADER ERROR|Parse Error)' "$dir/actual.log" || exit 1
 done
done
python3 "$D/compare_actual_native_title_parity.py" "$OUT" > "$OUT/independent-audit.json"
