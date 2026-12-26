#!/usr/bin/env bash
# Hosted cloud only. Candidate PCK hash must come from independent actual R213 artifact pin.
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd)"
[[ $# == 6 ]]
G="$1"; OLD="$2"; NEW="$3"; PIN="$4"; SEEDS="$5"; OUT="$6"
[[ ! -e "$OUT" ]]
python3 - "$D" "$G" "$OLD" "$NEW" "$PIN" "$SEEDS" <<'PY'
import hashlib,json,sys
from pathlib import Path
d,g,old,new,pin,seeds=map(Path,sys.argv[1:]);H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert H(g)=='f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3'
assert H(old)=='2b5f12a314c2c086978906d7183bf3716d421a28a3fcf1c60b8e6b3612ae9b9f'
p=json.loads(pin.read_bytes());assert p['actualPrivateOfficialReferenceOnly'] and not p['publish'] and p['pckSha256']==H(new) and p['sourceOverlayBinding']['new_sha256']=='da132b6f3917a1201a1cc94616b3cf2ae7284535ca302eee8edce7b7f94f5ef9'
for f,r in json.loads((d/'genuine-native-transport-input-pins.json').read_bytes())['rows'].items():
 x=seeds/f;assert x.is_file() and x.stat().st_size==r['bytes'] and H(x)==r['sha256']
PY
mkdir -p "$OUT"
for arm in legacy candidate; do
  p="$OLD"; if [[ "$arm" == candidate ]]; then p="$NEW"; fi
  dir="$OUT/$arm"; mkdir -p "$dir"/{data,config,cache}
  export HOME="$dir" XDG_DATA_HOME="$dir/data" XDG_CONFIG_HOME="$dir/config" XDG_CACHE_HOME="$dir/cache" VC_R213_ARM="$arm" VC_R213_RECEIPT="$dir/receipt.json" VC_R213_SEED_DIR="$SEEDS"
  set +e
  timeout --kill-after=15 420 "$G" --headless --main-pack "$p" --audio-driver Dummy --script "$D/qa_native_nonweb_namespace_parity.gd" >"$dir/actual.log" 2>&1
  rc=$?; set -e; echo "$rc" >"$dir/exit"
  [[ "$rc" == 0 ]] && ! grep -Eq '(^|[[:space:]])(ERROR:|SCRIPT ERROR|SHADER ERROR|Parse Error)' "$dir/actual.log" || { tail -40 "$dir/actual.log"; exit 1; }
done
python3 "$D/compare_actual_nonweb_pair.py" "$OUT"
