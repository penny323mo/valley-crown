#!/usr/bin/env bash
set -euo pipefail
D="$1";R="$2";G="$3"
if [[ "${4:-}" == compiled ]];then
 O="$R/actual-v281-compiled-replay";mkdir -p "$O"
 run_compiled() {
  local scope="$1" count="$2" dst="$3" rc
  mkdir -p "$dst" "$O/home-$scope-$count"/{data,config,cache}
  set +e
  XDG_DATA_HOME="$O/home-$scope-$count/data" XDG_CONFIG_HOME="$O/home-$scope-$count/config" XDG_CACHE_HOME="$O/home-$scope-$count/cache" VC_R185_RECEIPT="$dst/receipt.json" VC_R198_OUT="$dst" VC_R198_ARM="$count" timeout --kill-after=15 900 "$G" --headless --main-pack "$R/official/index.pck" --script "$D/qa-r281-$scope.gd" >"$dst/actual.log" 2>&1
  rc="$?";set -e;echo "$rc">"$dst/actual.exit"
  [[ "$rc" == 0 ]] || { tail -80 "$dst/actual.log";return 1; }
  if grep -Eq '(^|[[:space:]])(ERROR:|SCRIPT ERROR|SHADER ERROR|Parse Error)' "$dst/actual.log";then tail -80 "$dst/actual.log";return 1;fi
 }
 run_compiled wire 4 "$O/wire"
 for count in 2 4 6;do run_compiled count "$count" "$O/count/$count";done
 python3 "$D/audit-v281-packets.py" "$O/wire" "$O/count" >"$O/actual-replay-independent-audit.json"
 exit 0
fi
O="$R/actual-v281-native-replay";mkdir -p "$O/packer"
printf '%s\n' 'config_version=5' '[application]' 'config/name="R281 Private Overlay Packer"' >"$O/packer/project.godot"
cp "$D/pack-r281.gd" "$O/packer/pack-r281.gd"
python3 - "$R/actual-current-count-stage-v3-ash-donor.zip" "$O/donor.pck" <<'PY'
from pathlib import Path
import zipfile,io,hashlib,sys
b=Path(sys.argv[1]).read_bytes();assert hashlib.sha256(b).hexdigest()=='381057c1ca8d1dc764ae777f4c0985a195c1f7a1c450fa5a7de7c1652d06cede'
with zipfile.ZipFile(io.BytesIO(b)) as o:
 assert o.testzip() is None; i=o.read('reference/reference.zip')
assert hashlib.sha256(i).hexdigest()=='e6eb2a4d395b16ba9bb0bfaf68fdeebf301d81b56b28dd4ac776f16ba3e5f355'
with zipfile.ZipFile(io.BytesIO(i)) as z:
 assert z.testzip() is None;b=z.read('index.pck')
assert len(b)==57954456 and hashlib.sha256(b).hexdigest()=='0185bfba02523538ef8a26d7c682bffba5dc43b62755b6456221e5b257994294'
Path(sys.argv[2]).write_bytes(b)
PY
for scope in wire count; do
 mkdir -p "$O/$scope-overlay" "$O/$scope-packer-home"/{data,config,cache}
 cp "$D/frontier_v21_crossroads_webgpu_bridge.gd" "$D/frontier_v26_current_outpost_stock_presentation.gd" "$O/$scope-overlay/"
 cp "$D/qa-r281-$scope.gd" "$O/$scope-overlay/qa-r281-wire.gd"
 XDG_DATA_HOME="$O/$scope-packer-home/data" XDG_CONFIG_HOME="$O/$scope-packer-home/config" XDG_CACHE_HOME="$O/$scope-packer-home/cache" timeout 120 "$G" --headless --path "$O/packer" --script "$O/packer/pack-r281.gd" -- "$O/$scope-overlay" "$O/$scope.pck" >"$O/$scope-pack.log" 2>&1
 if grep -Eq '(^|[[:space:]])(ERROR:|SCRIPT ERROR|SHADER ERROR|Parse Error)' "$O/$scope-pack.log";then cat "$O/$scope-pack.log";exit 1;fi
done
run_native() {
 local scope="$1" count="$2" dst="$3" bootstrap="$4" rc
 mkdir -p "$dst" "$O/home-$scope-$count"/{data,config,cache}
 set +e
 XDG_DATA_HOME="$O/home-$scope-$count/data" XDG_CONFIG_HOME="$O/home-$scope-$count/config" XDG_CACHE_HOME="$O/home-$scope-$count/cache" VC_R281_OVERLAY="$O/$scope.pck" VC_R281_HELPER_SHA=cb73af2e8b205c2dee30074f91f806506081312762f530f9114aef6643b1b59f VC_R185_RECEIPT="$dst/receipt.json" VC_R198_OUT="$dst" VC_R198_ARM="$count" timeout --kill-after=15 900 "$G" --headless --main-pack "$O/donor.pck" --script "$D/$bootstrap" >"$dst/actual.log" 2>&1
 rc="$?";set -e
 echo "$rc" >"$dst/actual.exit"
 [[ "$rc" == 0 ]] || { tail -80 "$dst/actual.log";return 1; }
 if grep -Eq '(^|[[:space:]])(ERROR:|SCRIPT ERROR|SHADER ERROR|Parse Error)' "$dst/actual.log";then tail -80 "$dst/actual.log";return 1;fi
}
run_native wire 4 "$O/wire" bootstrap-r281.gd
for count in 2 4 6;do run_native count "$count" "$O/count/$count" bootstrap-r281-count.gd;done
python3 "$D/audit-v281-packets.py" "$O/wire" "$O/count" >"$O/actual-replay-independent-audit.json"
cat "$O/actual-replay-independent-audit.json"
