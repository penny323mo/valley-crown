#!/usr/bin/env bash
set -euo pipefail
D="$1";R="$2";G="$3";phase="${4:-source}";O="$R/paid-native-replay"
mkdir -p "$O/packer"
printf '%s\n' 'config_version=5' '[application]' 'config/name="Actual Hex6 Paid V3 Private QA Packer"' > "$O/packer/project.godot"
cp "$D/pack-paid-qa.gd" "$O/packer/pack.gd"
if [[ "$phase" == source ]];then
 python3 - "$R/actual-current-square2-donor.zip" "$O/donor.pck" <<'PY'
from pathlib import Path
import sys,hashlib,io,zipfile
a=Path(sys.argv[1]).read_bytes();assert hashlib.sha256(a).hexdigest()=='4bb409d30ab37184003495d6e04407f42c5c030edc88e3e67d43d4f00526a18c'
z=zipfile.ZipFile(io.BytesIO(a));assert z.testzip() is None;inner=z.read('reference/reference.zip');assert hashlib.sha256(inner).hexdigest()=='03c2e8c0ff871b6e4c0796424b3d8fabcdc9a5699476b95aa9cc4d628bd3bf66'
z=zipfile.ZipFile(io.BytesIO(inner));assert z.testzip() is None;p=z.read('index.pck');assert len(p)==57959956 and hashlib.sha256(p).hexdigest()=='8e4b8d03dd0ef19cd64f627ae5e030a191b5b082adbd4bde2a04762dce6bc74e';Path(sys.argv[2]).write_bytes(p)
PY
fi
run_arm(){
 local arm="$1" count="$2" mode="$3" pack="$4" srcmode=compiled rc
 [[ "$mode" != source ]] || srcmode=source
 local dst="$O/$arm";mkdir -p "$dst"/{data,config,cache}
 local sha;sha="$(sha256sum "$D/qa-native-count$count-paid-barracks.gd"|cut -d' ' -f1)"
 XDG_DATA_HOME="$dst/data" XDG_CONFIG_HOME="$dst/config" XDG_CACHE_HOME="$dst/cache" timeout 120 "$G" --headless --path "$O/packer" --script "$O/packer/pack.gd" -- "$D" "$dst/overlay.pck" "$count" "$srcmode" > "$dst/pack.log" 2>&1
 if grep -Eq '(^|[[:space:]])(ERROR:|SCRIPT ERROR|SHADER ERROR|Parse Error)' "$dst/pack.log";then cat "$dst/pack.log";return 1;fi
 set +e
 XDG_DATA_HOME="$dst/data" XDG_CONFIG_HOME="$dst/config" XDG_CACHE_HOME="$dst/cache" VC_COUNT2_PAID_OVERLAY="$dst/overlay.pck" VC_COUNT2_PAID_OUT="$dst" VC_PAID_MODE="$mode" VC_PAID_QA_SHA="$sha" timeout --kill-after=15 900 "$G" --headless --main-pack "$pack" --script "$D/bootstrap-paid-qa.gd" > "$dst/actual.log" 2>&1
 rc=$?;set -e;echo "$rc">"$dst/actual.exit"
 [[ "$rc" == 0 ]] || { tail -80 "$dst/actual.log";return 1; }
 if grep -Eq '(^|[[:space:]])(ERROR:|SCRIPT ERROR|SHADER ERROR|Parse Error)' "$dst/actual.log";then tail -80 "$dst/actual.log";return 1;fi
}
if [[ "$phase" == source ]];then
 run_arm old2 2 baseline "$O/donor.pck"
 run_arm old4 4 baseline "$O/donor.pck"
 run_arm old6 6-baseline baseline "$O/donor.pck"
 for count in 2 4 6;do run_arm "source$count" "$count" source "$O/donor.pck";done
else
 [[ "$phase" == compiled ]]
 for count in 2 4 6;do run_arm "compiled$count" "$count" candidate "$R/official/index.pck";done
fi
python3 "$D/audit-paid-replay.py" "$D" "$O" "$phase"
