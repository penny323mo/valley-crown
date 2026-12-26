#!/usr/bin/env bash
set -euo pipefail
D="$1";R="$2";G="$3";phase="${4:-source}"; O="$R/paid-native-replay"
mkdir -p "$O/packer"
printf '%s\n' 'config_version=5' '[application]' 'config/name="Square2 Paid V3 Private QA Packer"' > "$O/packer/project.godot"
cp "$D/pack-paid-qa.gd" "$O/packer/pack.gd"
if [[ "$phase" == source ]];then
 python3 - "$R/actual-current-v281-donor.zip" "$O/donor.pck" <<'PY'
from pathlib import Path
import sys,hashlib,io,zipfile
a=Path(sys.argv[1]).read_bytes();assert hashlib.sha256(a).hexdigest()=='87721e6121aa94b89f1a0e3ec5dcbde73dc6831312cd5be54af3c9cc859b8bf5'
z=zipfile.ZipFile(io.BytesIO(a));assert z.testzip() is None;inner=z.read('reference/reference.zip');assert hashlib.sha256(inner).hexdigest()=='40862ad0576e12b38518986d37af2fbae63eaeff6887dde6c3a3b03edbe52116'
z=zipfile.ZipFile(io.BytesIO(inner));assert z.testzip() is None;p=z.read('index.pck');assert len(p)==57959460 and hashlib.sha256(p).hexdigest()=='6ef1c33d07996c6c1487b7a1b023b3fd3812a073799a86cc026c99274acda42d';Path(sys.argv[2]).write_bytes(p)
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
 XDG_DATA_HOME="$dst/data" XDG_CONFIG_HOME="$dst/config" XDG_CACHE_HOME="$dst/cache" VC_COUNT2_PAID_OVERLAY="$dst/overlay.pck" VC_COUNT2_PAID_OUT="$dst" VC_PAID_MODE="$mode" VC_PAID_QA_SHA="$sha" timeout --kill-after=15 900 "$G" --headless --main-pack "$pack" --script "$D/bootstrap-paid-qa.gd" >"$dst/actual.log" 2>&1
 rc=$?;set -e;echo "$rc">"$dst/actual.exit"
 [[ "$rc" == 0 ]] || { tail -80 "$dst/actual.log";return 1; }
 if grep -Eq '(^|[[:space:]])(ERROR:|SCRIPT ERROR|SHADER ERROR|Parse Error)' "$dst/actual.log";then tail -80 "$dst/actual.log";return 1;fi
}
if [[ "$phase" == source ]];then
 run_arm old4 4 baseline "$O/donor.pck"
 run_arm source2 2 source "$O/donor.pck"
 run_arm source4 4 source "$O/donor.pck"
else
 [[ "$phase" == compiled ]]
 run_arm compiled2 2 candidate "$R/official/index.pck"
 run_arm compiled4 4 candidate "$R/official/index.pck"
fi
python3 "$D/audit-paid-replay.py" "$D" "$O" "$phase"
