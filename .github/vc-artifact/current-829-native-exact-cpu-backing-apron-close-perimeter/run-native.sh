#!/usr/bin/env bash
set -euo pipefail
D="$(cd "$(dirname "$0")"&&pwd)"
OUT="$1";mkdir -p "$OUT/actual" "$OUT/downloads" "$OUT/xdg"/{data,config,cache}
python3 "$D/materialize-actual-current-829.py" "$OUT"
curl -fsSL --proto '=https' --retry 2 --max-time 240 --max-filesize 200000000 https://github.com/godotengine/godot-builds/releases/download/4.6.3-stable/Godot_v4.6.3-stable_linux.x86_64.zip -o "$OUT/downloads/godot.zip"
echo "d0bc2113065e481c9c2c2b2c37daa4e8be3fe9e27f0ab9ab0b6096e9a37907f3  $OUT/downloads/godot.zip"|sha256sum -c
G="$OUT/downloads/Godot_v4.6.3-stable_linux.x86_64";unzip -p "$OUT/downloads/godot.zip" Godot_v4.6.3-stable_linux.x86_64 >"$G";chmod +x "$G"
echo "f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3  $G"|sha256sum -c
echo "391e98def1b00b24b50e896b5ded461d1e1a13d81460683f1869fe6739c2d4b0  $OUT/donor.pck"|sha256sum -c
cp "$OUT/"actual-donor-*.json "$OUT/actual/"
export HOME="$OUT/xdg" XDG_DATA_HOME="$OUT/xdg/data" XDG_CONFIG_HOME="$OUT/xdg/config" XDG_CACHE_HOME="$OUT/xdg/cache"
export LP_NUM_THREADS=2 MESA_SHADER_CACHE_MAX_SIZE=8M GODOT_SILENCE_ROOT_WARNING=1 LIBGL_ALWAYS_SOFTWARE=1
export VC_CPU_BACKING_DONOR_PINS="$OUT/actual-donor-packed-path-pins.json" VC_CPU_BACKING_OVERLAY="$OUT/cpu-backing-only-fixture-overlay.pck"
export VC_R198_ARM=new VC_R185_RECEIPT="$OUT/actual/receipt.json" VC_R198_OUT="$OUT/actual" VC_R229_ACCEPTED_CELL="$OUT/actual/actual-candidate-accepted-cell.json"
mkdir -p "$OUT/packer" "$OUT/packer-home"/{data,config,cache}
printf '%s\n' 'config_version=5' '[application]' 'config/name="Current 829 exact CPU backing private packer"' >"$OUT/packer/project.godot"
cp "$D/pack-current-cpu-backing.gd" "$OUT/packer/pack.gd"
set +e
HOME="$OUT/packer-home" XDG_DATA_HOME="$OUT/packer-home/data" XDG_CONFIG_HOME="$OUT/packer-home/config" XDG_CACHE_HOME="$OUT/packer-home/cache" timeout --kill-after=15 120 "$G" --headless --path "$OUT/packer" --script "$OUT/packer/pack.gd" -- "$D" "$VC_CPU_BACKING_OVERLAY" >"$OUT/actual/pack.log" 2>&1
rc=$?;set -e;echo "$rc">"$OUT/actual/pack.exit";cat "$OUT/actual/pack.log"
if [[ "$rc" != 0 ]] || grep -qE 'SCRIPT ERROR|^ERROR:|SHADER ERROR' "$OUT/actual/pack.log";then exit 1;fi
sha256sum "$VC_CPU_BACKING_OVERLAY" >"$OUT/actual/overlay.sha256"
set +e
timeout --kill-after=15 840 xvfb-run -a --server-args="-screen 0 1024x768x24" "$G" --rendering-method gl_compatibility --main-pack "$OUT/donor.pck" --audio-driver Dummy --resolution 844x390 --script "$D/bootstrap-current-cpu-backing.gd" >"$OUT/actual/actual.log" 2>&1
rc=$?;set -e;echo "$rc">"$OUT/actual/actual.exit";tail -45 "$OUT/actual/actual.log"
if [[ "$rc" != 0 ]] || ! test -s "$OUT/actual/receipt.json" || grep -qE 'SCRIPT ERROR|^ERROR:|SHADER ERROR' "$OUT/actual/actual.log";then exit 1;fi
grep -q 'EXACT CURRENT 829 PRIVATE CPU BACKING SOURCE OVERLAY MOUNT PASS' "$OUT/actual/actual.log"
grep -E 'OpenGL.*(llvmpipe|Mesa)' "$OUT/actual/actual.log"
python3 - "$OUT/actual/receipt.json" <<'PY'
import json,sys
p=json.load(open(sys.argv[1]));assert p['schema']=='vc-current-829-exact-native-direct-cpu-apron-close-perimeter-diagnostic-v1' and not p['failures'] and not p['actual_paid'] and not p['actual_readonly_preview']
r=p['result']['actual_cpu_comparisons'];assert [q['label'] for q in r]==['actual_opening_tick1','actual_scout_new_current_gate']
for q in r:
 assert q['all_eight_exact'] and q['current_crop_exact'] and q['actual_model_unchanged'] and q['gpu_crop_sha256']==q['cpu_crop_sha256'] and len(q['arrays'])==8 and all(a['exact'] and a['bytes']>0 and a['gpu_sha256']==a['cpu_sha256'] for a in q['arrays'])
assert p['result']['actual_max_keep_current_cells']>=1 and p['result']['actual_gate_reveal_observations']
s=p['result']['actual_scout_changed_apron'];assert s['actual_no_paid'] and s['revealed_revision']>s['opening_revision'] and s['original_gate_bytes_sha256']!=s['actual_changed_gate_bytes_sha256'] and s['new_current_gate_cell']==r[1]['actual_changed_gate_cell'] and r[1]['actual_changed_gate_inside_current_crop']
assert r[0]['tick']==1 and r[1]['tick']>1 and r[1]['apron_uploads']>r[0]['apron_uploads']
PY
