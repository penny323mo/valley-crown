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
export VC_R198_PINS="$OUT/actual-packed-input-pins.json" VC_R198_QA="$D/qa-native-role-catalog.gd" VC_R229_ACCEPTED_CELL="$OUT/actual/actual-candidate-accepted-cell.json"
export VC_R198_ARM=new VC_R185_RECEIPT="$OUT/actual/receipt.json" VC_R198_OUT="$OUT/actual"
export VC_R265_CPU_PINS="$D/cpu-payload-pins.json" VC_R265_CPU_SOURCE_DIR="$D/payload" VC_R265_CPU_OVERLAY="$OUT/cpu-only-fixture-overlay.pck"
set +e
timeout --kill-after=15 840 xvfb-run -a --server-args="-screen 0 1024x768x24" "$G" --rendering-method gl_compatibility --main-pack "$OUT/new.pck" --audio-driver Dummy --resolution 844x390 --script "$D/bootstrap-cpu.gd" >"$OUT/actual/actual.log" 2>&1
rc=$?;set -e;echo "$rc">"$OUT/actual/actual.exit";tail -25 "$OUT/actual/actual.log"
if [[ "$rc" != 0 ]] || ! test -s "$OUT/actual/receipt.json" || grep -qE 'SCRIPT ERROR|^ERROR:|SHADER ERROR' "$OUT/actual/actual.log";then exit 1;fi
sha256sum "$OUT/cpu-only-fixture-overlay.pck" >"$OUT/actual/overlay.sha256"
python3 - "$OUT/actual/receipt.json" <<'PY'
import json,sys
p=json.load(open(sys.argv[1]));assert p['schema']=='vc-r267-actual-native-local-role-catalog-parity-v1' and not p['failures'] and p['actual_paid'] and p['actual_readonly_preview']
r=p['result']['actual_role_catalog_comparisons'];assert [q['label'] for q in r]==['actual_opening_tick1','actual_completed_paid_site','actual_completed_paid_site_reframed']
for q in r:
 assert q['pass'] and q['catalog_local_only'] and q['actual_model_unchanged'] and q['actual_current_source_instances']>0 and q['actual_typed_catalog_bytes']>0
 for x in q['actual_instance_pose_records']:
  assert x['pass'] and x['typed_roundtrip_exact'] and x['actual_reconstructed_meshes_exact'] and x['actual_authoritative_root_pose_exact'] and x['actual_instance_pose_not_in_wire'] and not x['actual_mesh_mismatches']
assert all(x['role'].startswith('keep:')for x in r[0]['actual_instance_pose_records']) and all(any(x['role'].startswith('barracks:')for x in q['actual_instance_pose_records'])for q in r[1:])
assert r[1]['actual_unique_role_source_prototypes']==r[2]['actual_unique_role_source_prototypes'] and r[1]['actual_typed_catalog_bytes']==r[2]['actual_typed_catalog_bytes']
assert r[0]['actual_tick']==1 and r[1]['actual_tick']==r[2]['actual_tick']>1 and p['result']['actual_completed_paid_tick']==r[2]['actual_tick']
PY
