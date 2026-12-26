#!/usr/bin/env bash
set -euo pipefail
D="$1";R="$2";G="$3";mode="${4:-source}"
if [[ "$mode" == compiled ]];then O="$R/actual-ridge-compiled-replay";pack="$R/official/index.pck"
else
 O="$R/actual-ridge-native-replay";mkdir -p "$O/packer" "$O/overlay" "$O/packer-home"/{data,config,cache}
 python3 - "$R/actual-current-v281-donor.zip" "$O/donor.pck" <<'PY'
from pathlib import Path
import zipfile,io,hashlib,sys
b=Path(sys.argv[1]).read_bytes();assert len(b)==67476712 and hashlib.sha256(b).hexdigest()=='87721e6121aa94b89f1a0e3ec5dcbde73dc6831312cd5be54af3c9cc859b8bf5'
with zipfile.ZipFile(io.BytesIO(b)) as o:assert o.testzip() is None;i=o.read('reference/reference.zip')
assert len(i)==66744138 and hashlib.sha256(i).hexdigest()=='40862ad0576e12b38518986d37af2fbae63eaeff6887dde6c3a3b03edbe52116'
with zipfile.ZipFile(io.BytesIO(i)) as z:assert z.testzip() is None;b=z.read('index.pck')
assert len(b)==57959460 and hashlib.sha256(b).hexdigest()=='6ef1c33d07996c6c1487b7a1b023b3fd3812a073799a86cc026c99274acda42d';Path(sys.argv[2]).write_bytes(b)
PY
 pack="$O/donor.pck"
 printf '%s\n' 'config_version=5' '[application]' 'config/name="V281 ridge private exact overlay packer"' >"$O/packer/project.godot"
 cp "$D/pack-ridge-classifier.gd" "$O/packer/pack.gd"
 cp "$D/frontier_v21_crossroads_webgpu_bridge.gd" "$D/frontier_v26_current_outpost_stock_presentation.gd" "$D/qa-native-current-ridge-scout.gd" "$D/qa-r281-wire.gd" "$O/overlay/"
 XDG_DATA_HOME="$O/packer-home/data" XDG_CONFIG_HOME="$O/packer-home/config" XDG_CACHE_HOME="$O/packer-home/cache" timeout 120 "$G" --headless --path "$O/packer" --script "$O/packer/pack.gd" -- "$O/overlay" "$O/ridge-overlay.pck" >"$O/pack.log" 2>&1
 if grep -Eq '(^|[[:space:]])(ERROR:|SCRIPT ERROR|SHADER ERROR|Parse Error)' "$O/pack.log";then cat "$O/pack.log";exit 1;fi
fi
mkdir -p "$O"
run_native() {
 local scope="$1" count="$2" dst="$3" script rc
 mkdir -p "$dst" "$O/home-$scope-$count"/{data,config,cache}
 if [[ "$mode" == source ]];then script="$D/bootstrap-ridge-classifier.gd";elif [[ "$scope" == wire ]];then script="$D/qa-r281-wire.gd";else script="$D/qa-native-current-ridge-scout.gd";fi
 set +e
 XDG_DATA_HOME="$O/home-$scope-$count/data" XDG_CONFIG_HOME="$O/home-$scope-$count/config" XDG_CACHE_HOME="$O/home-$scope-$count/cache" VC_RIDGE_OVERLAY="$O/ridge-overlay.pck" VC_RIDGE_QA="$scope" VC_R198_ARM="$count" VC_R185_RECEIPT="$dst/receipt.json" VC_R198_OUT="$dst" timeout --kill-after=15 900 "$G" --headless --main-pack "$pack" --audio-driver Dummy --resolution 844x390 --script "$script" >"$dst/actual.log" 2>&1
 rc="$?";set -e;echo "$rc">"$dst/actual.exit"
 [[ "$rc" == 0 ]] || { tail -80 "$dst/actual.log";return 1; }
 if grep -Eq '(^|[[:space:]])(ERROR:|SCRIPT ERROR|SHADER ERROR|Parse Error)' "$dst/actual.log";then tail -80 "$dst/actual.log";return 1;fi
}
run_native wire 4 "$O/wire"
for c in 2 4 6;do run_native scout "$c" "$O/scout/$c";done
python3 "$D/audit-ridge-classifier-packets.py" "$O/wire" "$O/scout" >"$O/actual-replay-independent-audit.json"
cat "$O/actual-replay-independent-audit.json"
