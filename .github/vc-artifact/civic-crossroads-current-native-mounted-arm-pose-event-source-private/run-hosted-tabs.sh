#!/usr/bin/env bash
set -euo pipefail
# Local isolated cloud native proof only; never launch user device or public.
# Args: exact Godot binary, exact official outer ref zip, exact official proof zip,
# actual prior mixed native proof zip, exact generated source dir, new output.
G="$(realpath "$1")";REF="$(realpath "$2")";PROOF="$(realpath "$3")";MIXED="$(realpath "$4")";S="$(realpath "$5")";O="$6"
test ! -e "$O";mkdir -p "$O"/{packer,qa,actual/data,actual/config,actual/cache,preflight}
O="$(realpath "$O")"
printf '%s  %s\n' f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3 "$G" bc543c07b08ae8c45a9c424e099d8ca300b9097630578807bd4754535f11413c "$REF" 018a5c25065215d56e96bab4847ddfaf4ea6dd8f6fd82b64bf11e04afc0ad2de "$PROOF" f733698d0b8cbf58902759303333cb00bd52e0a7cb0e2061b4413a5f61a3ba9f "$MIXED"|sha256sum -c -
(cd "$S";printf '%s\n' \
 '70027a6d18716ee77db0710900068f18ca03d24c2afed286ae26f22c6841d654  qa_paid_village_native_visible.gd' \
 'fe9d777517fde247aad41276614de39f41753d60eb7c723b3656f72ddecd31d6  frontier_paid_village_opening.gd' \
 '383ca4dc0623dcc4f42c5074d11ebeb730e58df2b495e9694ea1f68efffeaa6c  bootstrap-source-tabs.gd' \
 'fa9f0072ac95c1cbeb4188701f10efc2cc90f3be16477d40e265ae99fbb11853  pack.gd' \
 'f633f879da3dba1aca31ce2fedd3cef85836b11c5b04f45c2f697b34942398fb  project.godot' \
 '99d5308d622873ec554fba8ec2a5ecba9ac896e86f7474a0d84fdaa7e1483751  frontier_team_match.gd' \
 '253df7bf12099fd6cd2066f845f39d8a4b79e30ae6dd86d1efe6fe157f39b46f  frontier_v21_crossroads_webgpu_bridge-tabs.gd'|sha256sum -c -)
python3 - "$REF" "$PROOF" "$MIXED" "$O" <<'PY'
from pathlib import Path
import hashlib,json,zipfile,io,sys
a,b,m,o=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest()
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
assert m.stat().st_size==2307109
with zipfile.ZipFile(m)as z:
 assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
 b=z.read('native-mixed-run/actual/receipt.json');assert H(b)=='d8c24235be5ee0fab5c75fba9a7f1bd2631c67cf2b4eaf39249e93d0b2e34268';q=json.loads(b);v=q['actual_mixed_formation'];assert q['checks']==41 and not q['failures'] and q['native_only'] and not q['webgpu_rendered'] and v['actual_all_paid_roles_hit_and_native_pose_observed'] and set(v['actual_hit_roles'])=={'spear','bow','horse'} and v['actual_no_opponent_orders']
PY
cp "$S"/{pack.gd,project.godot} "$O/packer/"
cp "$S"/{frontier_team_match.gd,frontier_paid_village_opening.gd,qa_paid_village_native_visible.gd} "$O/qa/"
cp "$S/frontier_v21_crossroads_webgpu_bridge-tabs.gd" "$O/qa/frontier_v21_crossroads_webgpu_bridge.gd"
env HOME="$O/preflight" XDG_DATA_HOME="$O/preflight" XDG_CONFIG_HOME="$O/preflight" XDG_CACHE_HOME="$O/preflight" GODOT_SILENCE_ROOT_WARNING=1 "$G" --headless --path "$O/packer" --script "$O/packer/pack.gd" -- "$O/qa" "$O/source-proof-overlay.pck" >"$O/packer.log" 2>&1
if grep -Eq '(^|[[:space:]])(ERROR:|SCRIPT ERROR|SHADER ERROR|Parse Error)' "$O/packer.log";then cat "$O/packer.log";exit 1;fi
d="$O/actual";set +e
env HOME="$d" XDG_DATA_HOME="$d/data" XDG_CONFIG_HOME="$d/config" XDG_CACHE_HOME="$d/cache" GODOT_SILENCE_ROOT_WARNING=1 VC_COMPILED_ARMOUR_GDC_SHA=8143e0785cd9db7e099370c5846a9f3388743e5d722bd27306f3ecff76f40554 VC_ROLE_OVERLAY="$O/source-proof-overlay.pck" VC_ROLE_NATIVE_IDENTITY_DIR="$d" VC_R185_LINEAGE=3 VC_R185_RECEIPT="$d/receipt.json" VC_R210_PRELUDE_PNG="$d/actual-native-before-paid.png" LP_NUM_THREADS=2 timeout --kill-after=20 2200 xvfb-run -a -s "-screen 0 1280x720x24 -nolisten tcp" "$G" --main-pack "$O/actual-donor-index.pck" --rendering-method gl_compatibility --rendering-driver opengl3 --audio-driver Dummy --resolution 844x390 --script "$S/bootstrap-source-tabs.gd" >"$d/actual.log" 2>&1
rc=$?;set -e;printf '%s\n' "$rc">"$d/actual.exit"
tail -50 "$d/actual.log"
[[ "$rc" = 0 ]] || exit 1
if grep -Eq '(^|[[:space:]])(ERROR:|SCRIPT ERROR|SHADER ERROR|Parse Error)' "$d/actual.log";then exit 1;fi
python3 - "$d/receipt.json" <<'PY'
from pathlib import Path
import json,sys
q=json.loads(Path(sys.argv[1]).read_bytes());assert not q['failures'] and q['native_only'] and not q['webgpu_rendered'];m=q['actual_mixed_formation'];assert m['actual_all_paid_roles_hit_and_native_pose_observed'] and m['actual_native_mount_attack_pose_sampled'] and m['actual_native_mount_committed_impact_pose_sampled'] and m['actual_native_mount_wire_clip_not_inferred'] and m['actual_ai_enabled_after_paid_prelude'] and m['actual_no_opponent_orders'] and m['actual_no_model_injection'];assert set(m['actual_hit_roles'])=={'spear','bow','horse'};assert m['actual_target_count']<=4 and m['packets'] and m['actual_mounted_wire_same_frame_optout_reset_no_event_replay'];p=m['actual_mounted_wire_proofs'];assert p and all(x['actual_default_off_all_other_fields_exact'] for x in p);h=[x for x in p if x['label'].startswith('mixed-actual-native-mounted-commit-')];assert h and any(r.get('mounted_visual_event',{}).get('tick')==x['tick'] for x in h for r in x['rows'] if r['id']==m['actual_own_paid_ids'][2]);assert m['actual_mounted_geometry'];print('ACTUAL_NATIVE_MOUNTED_CURRENT_ARM_POSE_EVENT_SOURCE_ONLY')
PY
