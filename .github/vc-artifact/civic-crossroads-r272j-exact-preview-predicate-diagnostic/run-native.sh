#!/usr/bin/env bash
set -euo pipefail
D="$(cd "$(dirname "$0")"&&pwd)"
OUT="$1";mkdir -p "$OUT/actual" "$OUT/downloads" "$OUT/xdg"/{data,config,cache}
python3 "$D/materialize-native.py" "$OUT"
curl -fsSL --proto '=https' --retry 2 --max-time 240 --max-filesize 200000000 https://github.com/godotengine/godot-builds/releases/download/4.6.3-stable/Godot_v4.6.3-stable_linux.x86_64.zip -o "$OUT/downloads/godot.zip"
echo "d0bc2113065e481c9c2c2b2c37daa4e8be3fe9e27f0ab9ab0b6096e9a37907f3  $OUT/downloads/godot.zip"|sha256sum -c
G="$OUT/downloads/Godot_v4.6.3-stable_linux.x86_64";unzip -p "$OUT/downloads/godot.zip" Godot_v4.6.3-stable_linux.x86_64 >"$G";chmod +x "$G"
echo "f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3  $G"|sha256sum -c
echo "476e9b00487934dcfa438fdf6e6a9fe640c182c81bfa04309042a30fb7465f13  $OUT/new.pck"|sha256sum -c
cp "$OUT/"*-artifact-meta.json "$OUT/"*-job-meta.json "$OUT/actual-packed-input-pins.json" "$OUT/actual/"
export HOME="$OUT/xdg" XDG_DATA_HOME="$OUT/xdg/data" XDG_CONFIG_HOME="$OUT/xdg/config" XDG_CACHE_HOME="$OUT/xdg/cache"
export LP_NUM_THREADS=2 MESA_SHADER_CACHE_MAX_SIZE=8M GODOT_SILENCE_ROOT_WARNING=1 LIBGL_ALWAYS_SOFTWARE=1
export VC_R198_PINS="$OUT/actual-packed-input-pins.json" VC_R198_QA="$D/qa-native-typed-twin.gd" VC_R229_ACCEPTED_CELL="$OUT/actual/actual-candidate-accepted-cell.json"
export VC_R198_ARM=new VC_R185_RECEIPT="$OUT/actual/receipt.json" VC_R198_OUT="$OUT/actual"
export VC_R265_CPU_PINS="$D/cpu-payload-pins.json" VC_R265_CPU_SOURCE_DIR="$D/payload" VC_R265_CPU_OVERLAY="$OUT/cpu-only-fixture-overlay.pck"
set +e
timeout --kill-after=15 2400 xvfb-run -a --server-args="-screen 0 1024x768x24" "$G" --rendering-method gl_compatibility --main-pack "$OUT/new.pck" --audio-driver Dummy --resolution 844x390 --script "$D/bootstrap-cpu.gd" >"$OUT/actual/actual.log" 2>&1
rc=$?;set -e;echo "$rc">"$OUT/actual/actual.exit";tail -25 "$OUT/actual/actual.log"
if [[ "$rc" != 0 ]] || ! test -s "$OUT/actual/receipt.json" || grep -qE 'SCRIPT ERROR|^ERROR:|SHADER ERROR' "$OUT/actual/actual.log";then exit 1;fi
sha256sum "$OUT/cpu-only-fixture-overlay.pck" >"$OUT/actual/overlay.sha256"
python3 - "$OUT/actual/receipt.json" <<'PY2'
import json,sys
p=json.load(open(sys.argv[1]));assert p['schema']=='vc-r272j-exact-preview-predicate-diagnostic-v1' and not p['failures']
q=p['result'];assert q['actual_initial_twin']['canonical_exact'] and q['actual_initial_twin']['scratch_exact']
assert q['actual_opening_cpu_scene']['pass'] and q['actual_postmove_cpu_scene']['pass']
r=q['actual_command_comparisons'];assert [x['kind'] for x in r]==['direct_own_selection','direct_single_worker_move','nearest_initial_stock_gather']
assert all(x['cpu_reply']['accepted'] and not x['cpu_reply']['hold'] and x['native_bridge_accepted'] and x['actual_model_compare']['pass'] for x in r)
assert len(q['actual_move_ticks'])>0 and all(x['pass'] and x['canonical_exact'] and x['scratch_exact'] for x in q['actual_move_ticks'])
t=q['actual_gather_ticks'];assert 0<len(t)<=300 and all(x['model']['pass'] and x['model']['canonical_exact'] and x['model']['scratch_exact'] and x['native']==x['cpu'] and x['native_owner_deposits']==x['cpu_owner_deposits'] and x['current_mask_exact'] and x['explored_mask_exact'] for x in t)
load=q['actual_positive_cargo'];d=q['actual_deposit'];e=d['event'];assert load['cargo']>0 and load['material']==2 and load['phase']=='deliver' and load['stock']==2 and d['real_return_path_seen'] and e['worker']==1 and e['kind']==2 and e['amount']==load['cargo'] and e['crop_origin']==-1 and d['after']['cargo']==0 and d['after']['cell']==d['after']['home_entry'] and d['after']['iron_deposited']-d['before']['iron_deposited']==e['amount'] and d['after']['bank'][2]-d['before']['bank'][2]==e['amount']
assert q['actual_loaded_cpu_scene']['pass'] and q['actual_deposit_cpu_scene']['pass'] and not p['public'] and not p['webgpu_rendered'] and p['actual_paid'] and p['actual_readonly_preview']
z=q['actual_postcommand_pose_checks'];assert [x['label'] for x in z]==['select','move','gather','arm_barracks','paid_barracks'] and all(x['pass'] and x['actual_original_scope'] and not x['actual_pocket_busy'] and x['delta']==0 and not x['after']['rows'] and x['native_and_cpu_authority_unchanged'] and x['actual_ordered_sight_exact'] for x in z)
b=q['actual_paid_site'];assert b['fee']==[0,70,0] and b['bank_before'][1]-b['bank_after'][1]==70 and b['worker']==1 and b['actual_model_compare']['pass'] and b['cpu_reply']['accepted'] and b['native_bridge_accepted']
assert q['actual_paid_preview_probes'][-1]['cpu_legal'] and all(x['actual_exact'] and x['actual_model_scratch_storage_unchanged'] for x in q['actual_paid_preview_probes'])
t=q['actual_paid_ticks'];assert 0<len(t)<=360 and all(x['model']['pass'] and x['model']['canonical_exact'] and x['model']['scratch_exact'] and x['actual_site_exact'] and x['actor_pose_mismatches']==0 and x['actual_current_mask_exact'] and x['actual_explored_mask_exact'] for x in t) and t[-1]['actual_site_done']
assert q['actual_foundation_cpu_scene']['pass'] and q['actual_completed_cpu_scene']['pass'] and q['actual_completed_paid_tick']>b['tick']
PY2
