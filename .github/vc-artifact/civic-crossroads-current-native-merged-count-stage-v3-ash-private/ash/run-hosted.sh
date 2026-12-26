#!/usr/bin/env bash
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true && $# == 2 && ( "$2" == 2 || "$2" == 3 ) ]]
Q="$(cd "$(dirname "$0")" && pwd -P)";OUT="$1";SEAT="$2";test ! -e "$OUT";mkdir -p "$OUT"
OLD="$GITHUB_WORKSPACE/.github/vc-artifact/civic-crossroads-current-stable-source-known-soil-capture-retry"
(cd "$Q";sha256sum -c SHA256SUMS)
: "${GH_TOKEN:?read-only official artifact token}"
gh api repos/penny323mo/valley-crown/actions/artifacts/17922932720 >"$OUT/artifact-meta.json"
gh api repos/penny323mo/valley-crown/actions/runs/51976130654 >"$OUT/run-meta.json"
gh api repos/penny323mo/valley-crown/actions/jobs/160701793193 >"$OUT/job-meta.json"
python3 - "$OUT" "$Q" <<'PY'
import hashlib,json,sys
from pathlib import Path
o,q=map(Path,sys.argv[1:]);j=lambda p:json.loads(p.read_bytes());h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert h(q/'actual-stage-official-pin.json')=='2ca89e51fb8b6b066b3819917070ca575a36402a2c9b71e159322ede72dd0473'
p=j(q/'actual-stage-official-pin.json');a=j(o/'artifact-meta.json');r=j(o/'run-meta.json');k=j(o/'job-meta.json')
assert p['actual_independent_artifact_pass'] and p['actual_283_exits_zero'] and p['actual_strict_no_script_errors'] and p['actual_prior_subtype_gdc_exact'] and p['actual_other_raw_entries_exact']==1756 and p['actual_notice_bytes_exact']==22 and p['actual_raw_scenes_exact']==46 and p['actual_uid_count']==847 and p['public'] is False
assert a['id']==p['actual_reference_artifact']==17922932720 and a['name']=='civic-crossroads-current-native-paid-stage-transport-private-official-exact-reference-NOT-PUBLIC' and a['size_in_bytes']==p['actual_reference_outer']['bytes']==67458543 and a['digest']=='sha256:'+p['actual_reference_outer']['sha256'] and not a['expired']
assert a['workflow_run']['id']==r['id']==k['run_id']==51976130654 and k['id']==160701793193 and a['workflow_run']['head_sha']==r['head_sha']=='ea3567918c49fc71fdaf6c914d96cf9b43cbedcb' and (not k.get('head_sha') or k['head_sha']==r['head_sha']) and k['conclusion']==r['conclusion']=='success'
PY
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 180 --max-filesize 67458543 -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/17922932720/zip" -o "$OUT/official.zip"
mkdir "$OUT/native-source"
for f in frontier_v15_civic_crossroads_product_landscape_view.gd frontier_v25_current_ash_settlement_authority.gd frontier_v21_crossroads_webgpu_bridge.gd ash-native-geometry-source.gd qa_paid_village_native_visible.gd pack.gd bootstrap.gd;do cp "$Q/$f" "$OUT/native-source/$f";done
cp "$OLD/frontier_paid_village_opening.gd" "$OLD/project.godot" "$OUT/native-source/"
echo "0ac393658fad52d32c8740bf4b8b5b841a094643badf75909fcc2eb19686f9b6  $OUT/native-source/frontier_paid_village_opening.gd"|sha256sum -c
python3 - "$OUT" "$Q" <<'PY'
from pathlib import Path
import hashlib,io,json,re,sys,zipfile
o,q=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest()
p=json.loads((q/'actual-stage-official-pin.json').read_bytes());b=(o/'official.zip').read_bytes();assert len(b)==p['actual_reference_outer']['bytes'] and H(b)==p['actual_reference_outer']['sha256']
with zipfile.ZipFile(io.BytesIO(b)) as z:
 assert z.testzip() is None and sorted(z.namelist())==['cache-application.json','pack-audit.json','reference/reference-audit.json','reference/reference.zip']
 audit=z.read('pack-audit.json');assert H(audit)==p['actual_pack_audit_sha256'] and H(z.read('reference/reference-audit.json'))==p['actual_reference_audit_sha256']
 inner=z.read('reference/reference.zip');assert len(inner)==p['actual_inner']['bytes'] and H(inner)==p['actual_inner']['sha256']
with zipfile.ZipFile(io.BytesIO(inner)) as z:
 assert z.testzip() is None;pack=z.read('index.pck');assert len(pack)==p['pack']['bytes']==57945516 and H(pack)==p['pack']['sha256']=='8822fc592f1f3cea03a2e4312684991fa334e8d05508c6876e8a9abf70bd8f9d'
(o/'official.pck').write_bytes(pack)
a=json.loads(audit);entries=a['entries'];assert a['entry_count']==1757 and a['scene_count']==46 and a['uid_count']==847 and len(a['notice_order'])==22 and a['all_22_notice_bytes_unchanged'] and a['changed_old_non_scene']==['frontier_v21_crossroads_webgpu_bridge.gdc'] and a['exact_other_old_entries']==1756
names=set(a['notice_order'])
explicit=['frontier_compact_satellite_match.gdc','frontier_team_match.gdc','frontier_team_view.gdc','frontier_map_layout.gdc','frontier_v15_civic_crossroads_geometry.gdc','frontier_v17_civic_crossroads_timber_match.gdc','frontier_v19_civic_crossroads_product_versions.gdc','frontier_v21_crossroads_webgpu_bridge.gdc','frontier_v21_crossroads_webgpu_bridge.gd.remap','frontier_v15_civic_crossroads_product_landscape_view.gd.remap','frontier_v15_civic_crossroads_product_landscape_view.gdc','frontier_v22_tevy_settlement_authority.gdc','frontier_v22_current_stock_art_authority.gdc','frontier_v22_current_terrain_authority.gdc','frontier_v23_nonwood_stock_art_authority.gdc','frontier_v14_civic_product_route_gate.gdc','frontier_v15_civic_crossroads_product_route_gate.gdc','frontier_realm_launch.tscn.remap','frontier_stronghold_precinct.gdc','frontier_recovery_real_keep.gdc','frontier_v16_crossroads_ash_bastion.gdc','frontier_v16_crossroads_ash_coping_plan.gdc','frontier_settlement.gdc','frontier_compact_production_architecture.gdc','frontier_stronghold_town_art.gdc','frontier_market.gdc','frontier_roof.gdc','frontier_grounding.gdc','frontier_v16_crossroads_ash_matte_cap.gdshader','frontier_roof.gdshader']
assert all(n in entries for n in explicit);names.update(explicit)
for n in entries:
 if re.search(r'(desert-fortress|rider-cottage|/barracks\.glb|/stone-keep-compound|modular_fort_01_(?:trim|wall)|/rider-cottage)',n):names.add(n)
assert len(names)==146
s=o/'native-source';files=['frontier_paid_village_opening.gd','qa_paid_village_native_visible.gd','frontier_v25_current_ash_settlement_authority.gd','frontier_v21_crossroads_webgpu_bridge.gd','frontier_v15_civic_crossroads_product_landscape_view.gd','ash-native-geometry-source.gd']
pins={'schema':'vc-actual-current-ash-source-capture-pins/1','actual_official_pck_sha256':H(pack),'actual_packed_resources':{n:entries[n]for n in sorted(names)},'actual_notice_paths':a['notice_order'],'research_sources':{f:H((s/f).read_bytes())for f in files},'public':False}
(s/'source-pins.json').write_bytes((json.dumps(pins,sort_keys=True,indent=2)+'\n').encode())
PY
curl -fsSL --proto '=https' --retry 2 --max-time 240 --max-filesize 200000000 https://github.com/godotengine/godot-builds/releases/download/4.6.3-stable/Godot_v4.6.3-stable_linux.x86_64.zip -o "$OUT/godot.zip"
echo "d0bc2113065e481c9c2c2b2c37daa4e8be3fe9e27f0ab9ab0b6096e9a37907f3  $OUT/godot.zip"|sha256sum -c
G="$OUT/Godot_v4.6.3-stable_linux.x86_64";unzip -p "$OUT/godot.zip" Godot_v4.6.3-stable_linux.x86_64 >"$G";chmod +x "$G"
echo "f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3  $G"|sha256sum -c
S="$OUT/native-source";mkdir "$OUT/packer";cp "$S"/{project.godot,pack.gd} "$OUT/packer/"
"$G" --headless --path "$OUT/packer" --script "$OUT/packer/pack.gd" -- "$S" "$OUT/ash-research.pck" >"$OUT/packer.log" 2>&1
sha256sum "$OUT/ash-research.pck" >"$OUT/overlay.sha256"
p="$OUT/parser-results";mkdir -p "$p"/{data,config,cache}
set +e
env HOME="$p" XDG_DATA_HOME="$p/data" XDG_CONFIG_HOME="$p/config" XDG_CACHE_HOME="$p/cache" GODOT_SILENCE_ROOT_WARNING=1 VC_R210_PINS="$S/source-pins.json" VC_R210_OVERLAY="$OUT/ash-research.pck" VC_ACTUAL_CLOSE_DIR="$p" VC_ASH_PARSE_ONLY=1 timeout --kill-after=15 180 "$G" --headless --main-pack "$OUT/official.pck" --script "$S/bootstrap.gd" >"$OUT/parser.log" 2>&1
rc=$?;set -e;echo "$rc" >"$OUT/parser.exit";cat "$OUT/parser.log"
if ! [[ "$rc" == 0 ]] || ! grep -Fq 'ASH_V25_EXACT_PARSER_OK' "$OUT/parser.log" || grep -Eiq '^(ERROR:|SCRIPT ERROR:|Parse Error:)' "$OUT/parser.log";then echo "HOLD actual exact native v25 parser";exit 1;fi
d="$OUT/results";mkdir -p "$d"/{data,config,cache}
set +e
env HOME="$d" XDG_DATA_HOME="$d/data" XDG_CONFIG_HOME="$d/config" XDG_CACHE_HOME="$d/cache" GODOT_SILENCE_ROOT_WARNING=1 VC_R210_PINS="$S/source-pins.json" VC_R210_OVERLAY="$OUT/ash-research.pck" VC_R185_LINEAGE=3 VC_R185_RECEIPT="$d/receipt.json" VC_R210_PRELUDE_PNG="$d/actual-native-before-paid.png" VC_ACTUAL_CLOSE_DIR="$d" VC_ASH_TARGET_SEAT="$SEAT" VC_ASH_AUTH_HELPER="res://frontier_v25_current_ash_settlement_authority.gd" VC_ASH_CLOSE="${VC_ASH_CLOSE:-1}" VC_ASH_PARSE_ONLY=0 VC_ASH_CAPTURE_HELPER="res://ash-native-geometry-source.gd" LP_NUM_THREADS=2 timeout --kill-after=20 720 xvfb-run -a -s "-screen 0 1280x720x24 -nolisten tcp" "$G" --verbose --main-pack "$OUT/official.pck" --rendering-method gl_compatibility --rendering-driver opengl3 --audio-driver Dummy --resolution 844x390 --script "$S/bootstrap.gd" >"$d/actual.log" 2>&1
rc=$?;set -e;echo "$rc" >"$d/actual.exit";tail -15 "$d/actual.log"
python3 - "$d" <<'PY'
import pathlib,json,re,sys
p=pathlib.Path(sys.argv[1]);s=(p/'actual.log').read_text(errors='replace');errs=[x for x in s.splitlines()if re.match(r'(?i)^(?:ERROR:|SCRIPT ERROR:|Parse Error:|Shader compilation|R185_NATIVE HOLD|ASH_CURRENT_SOURCE HOLD|WARNING: ObjectDB instances leaked)',x)];r={'engine_exit':int((p/'actual.exit').read_text()),'actual_cleanup_or_script_errors':errs,'strict_no_cleanup_or_script_errors':not errs,'actual_verbose_engine_log':True,'public':False};(p/'actual-strict-cleanup-log.json').write_bytes((json.dumps(r,indent=2)+'\n').encode());print(r);sys.exit(1 if errs or r['engine_exit'] else 0)
PY
python3 "$Q/audit_actual_ash_source.py" "$d" "$S/source-pins.json" "$SEAT"
