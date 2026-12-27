#!/usr/bin/env bash
set -euo pipefail
# Local isolated cloud native proof only; never launch user device or public.
# Args: exact Godot binary, exact official outer ref zip, exact official proof zip,
# exact generated source dir (five files), new empty work destination.
G="$(realpath "$1")";REF="$(realpath "$2")";PROOF="$(realpath "$3")";S="$(realpath "$4")";O="$5"
test ! -e "$O";mkdir -p "$O"/{packer,qa,actual/data,actual/config,actual/cache,preflight}
O="$(realpath "$O")"
printf '%s  %s\n' f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3 "$G" bc543c07b08ae8c45a9c424e099d8ca300b9097630578807bd4754535f11413c "$REF" 018a5c25065215d56e96bab4847ddfaf4ea6dd8f6fd82b64bf11e04afc0ad2de "$PROOF"|sha256sum -c -
(cd "$S";printf '%s\n' \
 '9722d87c112eacdd252ef99d4b5f692b59b8ecec7cc9f932188b2f7e10da879f  qa_paid_village_native_visible.gd' \
 'fe9d777517fde247aad41276614de39f41753d60eb7c723b3656f72ddecd31d6  frontier_paid_village_opening.gd' \
 'c74ce8ad4b98df518c4b291bc46920b0c0563f04cfa49f6219ee5c4b0c016072  bootstrap-compiled.gd' \
 '2c81172738c739308be4f344e56e10fd350cbdab7a4a6c27e969be2250c43273  pack.gd' \
 'f633f879da3dba1aca31ce2fedd3cef85836b11c5b04f45c2f697b34942398fb  project.godot'|sha256sum -c -)
python3 - "$REF" "$PROOF" "$O" <<'PY'
from pathlib import Path
import hashlib,json,zipfile,io,sys
a,b,o=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest()
assert a.stat().st_size==67485192 and b.stat().st_size==183718
with zipfile.ZipFile(a)as z:
 assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
 raw=z.read('reference/reference.zip');assert len(raw)==66752603 and H(raw)=='10e1bb86a3a0be1907397d9f2e969d0509a06afb6111c66a337842397bc07423'
 audit=z.read('reference/reference-audit.json');assert H(audit)=='5987f1a753d542f549b709e9f778cd6e14948ddf21b77858fb61abf44ed4c2f7'
 with zipfile.ZipFile(io.BytesIO(raw))as x:
  assert x.testzip() is None and len(x.namelist())==60
  p=x.read('index.pck');assert len(p)==57967492 and H(p)=='2fee788374a64005e16b589211739e09e9aac519665c14294bc29ae3c6df25f8'
  (o/'actual-donor-index.pck').write_bytes(p)
with zipfile.ZipFile(b)as z:
 assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
 n=[n for n in z.namelist()if n.endswith('/receipt.json') and H(z.read(n))=='cb393ea421711d0c8dedcb9c921609c2ba9785c18bcce0886188d4640ed75333']
 assert len(n)==1;j=json.loads(z.read(n[0]));assert j['checks']==65 and not j['failures']
PY
cp "$S"/{pack.gd,project.godot} "$O/packer/"
cp "$S"/{frontier_paid_village_opening.gd,qa_paid_village_native_visible.gd} "$O/qa/"
env HOME="$O/preflight" XDG_DATA_HOME="$O/preflight" XDG_CONFIG_HOME="$O/preflight" XDG_CACHE_HOME="$O/preflight" GODOT_SILENCE_ROOT_WARNING=1 "$G" --headless --path "$O/packer" --script "$O/packer/pack.gd" -- "$O/qa" "$O/qa-only.pck" >"$O/packer.log" 2>&1
if grep -Eq '(^|[[:space:]])(ERROR:|SCRIPT ERROR|SHADER ERROR|Parse Error)' "$O/packer.log";then cat "$O/packer.log";exit 1;fi
d="$O/actual";set +e
env HOME="$d" XDG_DATA_HOME="$d/data" XDG_CONFIG_HOME="$d/config" XDG_CACHE_HOME="$d/cache" GODOT_SILENCE_ROOT_WARNING=1 VC_COMPILED_ARMOUR_GDC_SHA=8143e0785cd9db7e099370c5846a9f3388743e5d722bd27306f3ecff76f40554 VC_ROLE_OVERLAY="$O/qa-only.pck" VC_ROLE_NATIVE_IDENTITY_DIR="$d" VC_R185_LINEAGE=3 VC_R185_RECEIPT="$d/receipt.json" VC_R210_PRELUDE_PNG="$d/actual-native-before-paid.png" LP_NUM_THREADS=2 timeout --kill-after=20 2200 xvfb-run -a -s "-screen 0 1280x720x24 -nolisten tcp" "$G" --main-pack "$O/actual-donor-index.pck" --rendering-method gl_compatibility --rendering-driver opengl3 --audio-driver Dummy --resolution 844x390 --script "$S/bootstrap-compiled.gd" >"$d/actual.log" 2>&1
rc=$?;set -e;printf '%s\n' "$rc">"$d/actual.exit"
tail -50 "$d/actual.log"
[[ "$rc" = 0 ]] || exit 1
if grep -Eq '(^|[[:space:]])(ERROR:|SCRIPT ERROR|SHADER ERROR|Parse Error)' "$d/actual.log";then exit 1;fi
python3 - "$d/receipt.json" <<'PY'
from pathlib import Path
import json,sys
q=json.loads(Path(sys.argv[1]).read_bytes());assert not q['failures'] and q['native_only'] and not q['webgpu_rendered'];m=q['actual_mixed_formation'];assert m['actual_all_paid_roles_hit_and_native_pose_observed'] and m['actual_native_mount_attack_pose_sampled'] and m['actual_native_mount_committed_impact_pose_sampled'] and m['actual_native_mount_wire_clip_not_inferred'] and m['actual_ai_enabled_after_paid_prelude'] and m['actual_no_opponent_orders'] and m['actual_no_model_injection'];assert set(m['actual_hit_roles'])=={'spear','bow','horse'};assert m['actual_target_count']<=4 and m['packets'];print('ACTUAL_NATIVE_MIXED_PAID_COMBAT_SCOPE_ONLY')
PY
