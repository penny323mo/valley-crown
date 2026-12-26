#!/usr/bin/env bash
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd)"; cd "$D"
R="$1"; SOURCE="$2"
[[ ! -e "$R" ]]
mkdir -p "$R"/{downloads,data/godot/export_templates/4.6.3.stable,config,cache,official,fresh-official}
export XDG_DATA_HOME="$R/data" XDG_CONFIG_HOME="$R/config" XDG_CACHE_HOME="$R/cache" PYTHONDONTWRITEBYTECODE=1
# All inherited proof code and pin data must be the exact reviewed R025 files.
(
 cd ../r025-guarded
 printf '%s\n' '52e91c24e023505d8951d4e513706283029edd76e394f35a048aab1df63b75ab  scene_fields.py' 'bedd06d0a9b6c35c4098770138e5a9a8780c3d4df417432664a9ef075de13c2d  notice_container.py' | sha256sum -c
)
python3 - <<'PY'
import json,hashlib
from pathlib import Path
pins=json.loads(Path('pins.json').read_bytes());expected=json.loads(Path('approved.json').read_bytes())
assert expected['schema']=='vc-r252o-private-v4-safe-viewport-official-activation/1' and expected['publish'] is False and expected['artifact_only'] and expected['reference_not_release']
assert expected['source_commit']==pins['source_commit']=='81e7595d70ea7cceb614c85f2fb94f62af877574' and expected['source_tree']==pins['source_tree']=='2e2eb403d8d4384622a8deeea2aef27bd009d8ff'
assert expected['bound_actual_donor_sha256']==pins['bound_actual_donor_sha256']=='df0a7c53575380e73c3b1dcd77d6a7fd66be39a5e740febdf8dd04315a64ec41'
assert not pins['actual_native_headless_admission_pending'] and expected['actual_raw_native_v4_admitted'] and expected['actual_imported_uid_registry_pending'] and not expected['public'] and not expected['browser_live_admitted']
assert hashlib.sha256(Path('actual-r252-native-proof.json').read_bytes()).hexdigest()==expected['actual_r252_native_sha256']==pins['native_and_headless_scope_proof_sha256']
assert hashlib.sha256(Path('actual-r252-raw-uid-proof.json').read_bytes()).hexdigest()==expected['actual_r252_raw_uid_sha256']
assert hashlib.sha256(Path('actual-r236-admitted-donor-pin.json').read_bytes()).hexdigest()==expected['actual_r236_admitted_donor_sha256']
native=json.loads(Path('actual-r252-native-proof.json').read_bytes());uid=json.loads(Path('actual-r252-raw-uid-proof.json').read_bytes());donor=json.loads(Path('actual-r236-admitted-donor-pin.json').read_bytes())
assert native['actual_total_checks']==630 and native['actual_native_product_scope_pass'] and native['old_R236_full_visual_clip_HOLD_preserved'] and not native['actual_live_web_host_pass'] and uid['actual_combined_distinct']==857 and uid['actual_raw_mounted_sidecars_exact'] and not uid['actual_official_imported_uid_registry'] and donor['actualPrivateCandidateExportExternallyAdmitted'] and donor['actualNativeExternalDrawHeadlessFullStrictWarmVisualGateHold']
assert hashlib.sha256(Path('pins.json').read_bytes()).hexdigest()==expected['pins_sha256']
assert hashlib.sha256(Path('pack-contract.json').read_bytes()).hexdigest()==pins['pack_contract_sha256']
pair=json.loads(Path('actual-r252j-guard-pair.json').read_bytes());oldv4=json.loads(Path('actual-r252c-prior-v4-pin.json').read_bytes())
assert hashlib.sha256(Path('actual-r252j-guard-pair.json').read_bytes()).hexdigest()==expected['actual_r252j_guard_pair_sha256']==pins['actual_R252j_native_guard_pair_sha256']
assert pair['actual_authority_pair_pass'] and pair['actual_authority_fields_exact_except_only_explicit_local_visual_phase'] and pair['all_four_raw_slots_exact_both'] and pair['actual_full_packet_strict_comparator_HOLD'] and not pair['actual_full_packet_exact'] and pair['actual_only_local_visual_phase_differences']==145 and not pair['actual_browser_verified'] and not pair['public']
assert hashlib.sha256(Path('actual-r252c-prior-v4-pin.json').read_bytes()).hexdigest()==expected['actual_previous_v4_pin_sha256'] and oldv4['pack']['sha256']=='97e50e56c0c63f5d4a3e96639ad28487e7845742b784fc126b63b752ebc34c22'
assert hashlib.sha256(Path('actual-r252o-native-safe-audit.json').read_bytes()).hexdigest()==pins['actual_r252o_native_safe_audit_sha256']==expected['actual_r252o_native_safe_audit_sha256']
assert hashlib.sha256(Path('actual-r268d-safe-browser-audit.json').read_bytes()).hexdigest()==pins['actual_r268d_safe_browser_audit_sha256']==expected['actual_r268d_safe_browser_audit_sha256']

PY
function prove_ancestor() {
 local phase="$1" tip
 tip="$(git -C "$SOURCE" ls-remote origin refs/heads/main|cut -f1)"
 [[ "$tip" =~ ^[0-9a-f]{40}$ ]]
 # Only built-in ephemeral same-repository read token; no credentials in output.
 gh api "repos/penny323mo/valley-crown/compare/81e7595d70ea7cceb614c85f2fb94f62af877574...${tip}" >"$R/main-compare-$phase.json"
 python3 - "$tip" "$R/main-compare-$phase.json" "$R/main-ancestry-$phase.json" <<'PY'
import hashlib,json,sys
from pathlib import Path
tip,raw,out=sys.argv[1:]
b=Path(raw).read_bytes();a=json.loads(b);base='81e7595d70ea7cceb614c85f2fb94f62af877574';tree='2e2eb403d8d4384622a8deeea2aef27bd009d8ff'
assert a['base_commit']['sha']==base and a['base_commit']['commit']['tree']['sha']==tree and a['merge_base_commit']['sha']==base
assert a['behind_by']==0 and a['status'] in ('identical','ahead')
if tip==base:assert a['status']=='identical' and a['ahead_by']==0
else:assert a['status']=='ahead' and a['ahead_by']>0
if a.get('commits') and len(a['commits'])==a['total_commits']:assert a['commits'][-1]['sha']==tip
Path(out).write_text(json.dumps({'source_commit':base,'source_tree':tree,'observed_main':tip,'comparison_sha256':hashlib.sha256(b).hexdigest(),'status':a['status'],'behind_by':0},sort_keys=True,indent=2)+'\n')
PY
}
prove_ancestor initial
# Exact observed successful donor and read-only Actions token.
gh api "repos/penny323mo/valley-crown/actions/artifacts/17901443990" >"$R/donor-meta.json"
gh api "repos/penny323mo/valley-crown/actions/runs/51920925869" >"$R/donor-run.json"
gh api "repos/penny323mo/valley-crown/actions/jobs/160527725265" >"$R/donor-job.json"
python3 - "$R" <<'PY_DONOR'
import json,sys
from pathlib import Path
r=Path(sys.argv[1]);a=json.loads((r/'donor-meta.json').read_bytes());run=json.loads((r/'donor-run.json').read_bytes());job=json.loads((r/'donor-job.json').read_bytes())
assert a['id']==17901443990 and a['name']=='civic-crossroads-r236-native-draw-pre-admission-candidate-exact-CANDIDATE-PENDING-NATIVE-NOT-PUBLIC' and a['size_in_bytes']==67402338 and a['digest']=='sha256:f1855afc95eb930f03f7cb53f192115b425d6025ee4adb3aec867a5ca57197c6' and not a['expired']
assert a['workflow_run']['id']==run['id']==job['run_id']==51920925869 and job['id']==160527725265
assert run['status']==job['status']=='completed' and run['conclusion']==job['conclusion']=='success'
assert a['workflow_run']['head_sha']==run['head_sha']=='0f7e1bd1c01a4d322e99ded3265e82df893f1d80' and job.get('head_sha') in (None,run['head_sha'])
PY_DONOR
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 180 --max-filesize 68000000 -H "Authorization: Bearer $GH_TOKEN" 'https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/17901443990/zip' -o "$R/actual-r236-crossroads-donor.zip"
python3 "$D/strict_crossroads_pack.py" donor-proof "$R/actual-r236-crossroads-donor.zip"
PYTHONPATH="$D" python3 - "$R/actual-r236-crossroads-donor.zip" "$R/prior-uid-paths.json" <<'PY_PRIOR_UID'
from pathlib import Path
import json,sys
import strict_crossroads_pack as gate
gate.load_config();donor=gate.load_donor(Path(sys.argv[1]));m=gate.uid_map(donor[5][gate.UID])
assert len(m)==845 and set(m.values())=={int(x) for x in gate.C['reserved_uid_ids']}
Path(sys.argv[2]).write_text(json.dumps({k:str(v) for k,v in sorted(m.items())},sort_keys=True,indent=2)+'\n')
PY_PRIOR_UID

python3 "$D/strict_crossroads_pack.py" stage "$SOURCE" "$R/project"
curl -fSL --proto '=https' --retry 2 --max-time 300 --max-filesize 200000000 https://github.com/godotengine/godot-builds/releases/download/4.6.3-stable/Godot_v4.6.3-stable_linux.x86_64.zip -o "$R/downloads/godot.zip"
curl -fSL --proto '=https' --retry 2 --max-time 600 --max-filesize 2500000000 https://github.com/godotengine/godot-builds/releases/download/4.6.3-stable/Godot_v4.6.3-stable_export_templates.tpz -o "$R/downloads/templates.tpz"
echo "d0bc2113065e481c9c2c2b2c37daa4e8be3fe9e27f0ab9ab0b6096e9a37907f3  $R/downloads/godot.zip"|sha256sum -c
echo "3fbe2c0e2dec9d537ab9ec97bcf8da91dcf23357fc51f67092dd068d839290a8  $R/downloads/templates.tpz"|sha256sum -c
G="$R/downloads/Godot_v4.6.3-stable_linux.x86_64"
T="$XDG_DATA_HOME/godot/export_templates/4.6.3.stable/web_nothreads_release.zip"
unzip -p "$R/downloads/godot.zip" Godot_v4.6.3-stable_linux.x86_64 >"$G"
unzip -p "$R/downloads/templates.tpz" templates/web_nothreads_release.zip >"$T"
echo "f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3  $G"|sha256sum -c
echo "1446f79dc12f60ce5d244c39fb6628ec298337ca5c4f91a16491feea72aa1bc9  $T"|sha256sum -c
chmod +x "$G"
function exact_run() {
 local name="$1";shift
 set +e;timeout --kill-after=15 900 "$G" "$@" >"$R/$name.log" 2>&1;local rc=$?;set -e
 echo "$rc">"$R/$name.exit"
 if [[ "$rc" != 0 ]]||grep -Eq '(^|[[:space:]])(ERROR:|SCRIPT ERROR|SHADER ERROR|Parse Error)' "$R/$name.log";then tail -60 "$R/$name.log";return 1;fi
}
export VC_R159B_UID_CONTRACT="$D/pack-contract.json" VC_R159B_UID_RECEIPT="$R/uid-roundtrip.json"
exact_run exact-uid-roundtrip --headless --path "$R/project" --script "$D/verify_uid_roundtrip.gd"
exact_run import --headless --path "$R/project" --editor --import --quit
export VC_R252_PRIOR_UID_PATHS="$R/prior-uid-paths.json" VC_R252_IMPORTED_UID_RECEIPT="$R/imported-uid-roundtrip.json"
exact_run imported-uid-roundtrip --headless --path "$R/project" --script "$D/verify_imported_uid_roundtrip.gd"

python3 "$D/strict_crossroads_pack.py" source-proof "$R/project"
exact_run check-launch --headless --path "$R/project" --check-only --script res://frontier_realm_launch.gd
exact_run check-atlas --headless --path "$R/project" --check-only --script res://frontier_spacious_civic_atlas.gd
exact_run check-hud --headless --path "$R/project" --check-only --script res://frontier_v9_pocket_guarded_field_hud_view.gd
exact_run check-inner-keep --headless --path "$R/project" --check-only --script res://frontier_v9_pocket_civic_mass.gd
exact_run check-outer-keep --headless --path "$R/project" --check-only --script res://frontier_v9_pocket_outer_keep.gd
exact_run check-guarded --headless --path "$R/project" --check-only --script res://frontier_v9_pocket_guarded_player_view.gd
exact_run check-ordinary --headless --path "$R/project" --check-only --script res://frontier_v9_pocket_player_save_view.gd
exact_run check-bounded --headless --path "$R/project" --check-only --script res://frontier_v9_pocket_bounded_haul_field_hud_view.gd
exact_run check-bounded-codec --headless --path "$R/project" --check-only --script res://bounded_haul_typed_session_checkpoint.gd
exact_run check-team --headless --path "$R/project" --check-only --script res://frontier_team_view.gd
exact_run check-guarded-placement --headless --path "$R/project" --check-only --script res://frontier_v9_pocket_guarded_preview_view.gd
exact_run check-haul-placement --headless --path "$R/project" --check-only --script res://frontier_v9_pocket_bounded_haul_preview_view.gd
exact_run check-tactical-console --headless --path "$R/project" --check-only --script res://frontier_v9_pocket_tactical_console_view.gd
exact_run check-tactical-helper --headless --path "$R/project" --check-only --script res://frontier_v9_pocket_tactical_console.gd
exact_run check-opening-ai --headless --path "$R/project" --check-only --script res://opening_frontier_hold_ai.gd
exact_run check-opening-codec --headless --path "$R/project" --check-only --script res://opening_ready_typed_session_checkpoint.gd
exact_run check-opening-console --headless --path "$R/project" --check-only --script res://frontier_v9_pocket_opening_ready_tactical_console_view.gd
exact_run check-district-frame --headless --path "$R/project" --check-only --script res://frontier_v9_console_district_d_frame.gd
exact_run check-district-lens --headless --path "$R/project" --check-only --script res://frontier_v9_console_district_d_lens.gd
exact_run check-district-view --headless --path "$R/project" --check-only --script res://frontier_v9_console_district_d_lens_view.gd
exact_run check-outer-guidance --headless --path "$R/project" --check-only --script res://frontier_outer_settlement_guide.gd
exact_run check-outer-field --headless --path "$R/project" --check-only --script res://frontier_outer_settlement_field_hud_view.gd
exact_run check-outer-model --headless --path "$R/project" --check-only --script res://frontier_outer_settlement_match.gd
exact_run check-outer-session --headless --path "$R/project" --check-only --script res://frontier_outer_settlement_session_checkpoint.gd
exact_run check-outer-console --headless --path "$R/project" --check-only --script res://frontier_outer_settlement_tactical_console_view.gd
exact_run check-formation-helper --headless --path "$R/project" --check-only --script res://frontier_v9_bounded_group_formation.gd
exact_run check-r050-combat --headless --path "$R/project" --check-only --script res://frontier_v9_bounded_visible_combat.gd
exact_run check-r048b-landscape --headless --path "$R/project" --check-only --script res://frontier_v9_bounded_coherent_landscape_view.gd
exact_run check-regional-primary --headless --path "$R/project" --check-only --script res://frontier_compact_v5_title.gd
exact_run check-regional-product --headless --path "$R/project" --check-only --script res://frontier_v10_regional_product_landscape_view.gd
exact_run check-regional-private --headless --path "$R/project" --check-only --script res://frontier_v10_regional_landscape_view.gd
exact_run check-regional-bootstrap --headless --path "$R/project" --check-only --script res://frontier_v10_regional_initial_template.gd
exact_run check-regional-checkpoint --headless --path "$R/project" --check-only --script res://frontier_v10_regional_match_checkpoint.gd
exact_run check-regional-css-metrics --headless --path "$R/project" --check-only --script res://frontier_v10_regional_product_css_metrics.gd
exact_run check-regional-product-tactical --headless --path "$R/project" --check-only --script res://frontier_v10_regional_product_tactical_view.gd
exact_run check-royal-camera_frame --headless --path "$R/project" --check-only --script res://frontier_v10_regional_royal_camera_frame.gd
exact_run check-royal-council_ai --headless --path "$R/project" --check-only --script res://frontier_v10_regional_royal_council_ai.gd
exact_run check-royal-council_match --headless --path "$R/project" --check-only --script res://frontier_v10_regional_royal_council_match.gd
exact_run check-royal-council_match_checkpoint --headless --path "$R/project" --check-only --script res://frontier_v10_regional_royal_council_match_checkpoint.gd
exact_run check-royal-council_session_checkpoint --headless --path "$R/project" --check-only --script res://frontier_v10_regional_royal_council_session_checkpoint.gd
exact_run check-royal-district_frame --headless --path "$R/project" --check-only --script res://frontier_v10_regional_royal_district_frame.gd
exact_run check-royal-district_lens --headless --path "$R/project" --check-only --script res://frontier_v10_regional_royal_district_lens.gd
exact_run check-royal-product_district_view --headless --path "$R/project" --check-only --script res://frontier_v10_regional_royal_product_district_view.gd
exact_run check-royal-product_field_hud_view --headless --path "$R/project" --check-only --script res://frontier_v10_regional_royal_product_field_hud_view.gd
exact_run check-royal-product_group_formation --headless --path "$R/project" --check-only --script res://frontier_v10_regional_royal_product_group_formation.gd
exact_run check-royal-product_landscape_view --headless --path "$R/project" --check-only --script res://frontier_v10_regional_royal_product_landscape_view.gd
exact_run check-royal-product_load_witness --headless --path "$R/project" --check-only --script res://frontier_v10_regional_royal_product_load_witness.gd
exact_run check-royal-product_match_witness --headless --path "$R/project" --check-only --script res://frontier_v10_regional_royal_product_match_witness.gd
exact_run check-royal-product_player_view --headless --path "$R/project" --check-only --script res://frontier_v10_regional_royal_product_player_view.gd
exact_run check-royal-product_preview_view --headless --path "$R/project" --check-only --script res://frontier_v10_regional_royal_product_preview_view.gd
exact_run check-royal-product_route_gate --headless --path "$R/project" --check-only --script res://frontier_v10_regional_royal_product_route_gate.gd
exact_run check-royal-product_save_scope --headless --path "$R/project" --check-only --script res://frontier_v10_regional_royal_product_save_scope.gd
exact_run check-royal-product_save_witness --headless --path "$R/project" --check-only --script res://frontier_v10_regional_royal_product_save_witness.gd
exact_run check-royal-product_session_witness --headless --path "$R/project" --check-only --script res://frontier_v10_regional_royal_product_session_witness.gd
exact_run check-royal-product_slot --headless --path "$R/project" --check-only --script res://frontier_v10_regional_royal_product_slot.gd
exact_run check-royal-product_slot_witness --headless --path "$R/project" --check-only --script res://frontier_v10_regional_royal_product_slot_witness.gd
exact_run check-royal-product_tactical_view --headless --path "$R/project" --check-only --script res://frontier_v10_regional_royal_product_tactical_view.gd
exact_run check-royal-product_title_view --headless --path "$R/project" --check-only --script res://frontier_v10_regional_royal_product_title_view.gd
exact_run check-royal-product_view_checkpoint --headless --path "$R/project" --check-only --script res://frontier_v10_regional_royal_product_view_checkpoint.gd
exact_run check-royal-product_view_witness --headless --path "$R/project" --check-only --script res://frontier_v10_regional_royal_product_view_witness.gd
exact_run check-curved-2 --headless --path "$R/project" --check-only --script res://frontier_v11_river_marches_access_road_lab.gd
exact_run check-curved-4 --headless --path "$R/project" --check-only --script res://frontier_v11_river_marches_access_shape_lab.gd
exact_run check-curved-6 --headless --path "$R/project" --check-only --script res://frontier_v11_river_marches_geometry_lab.gd
exact_run check-curved-10 --headless --path "$R/project" --check-only --script res://frontier_v11_river_marches_road_tail_lab.gd
exact_run check-curved-14 --headless --path "$R/project" --check-only --script res://frontier_v12_meandering_product_camera_frame.gd
exact_run check-curved-15 --headless --path "$R/project" --check-only --script res://frontier_v12_meandering_product_css_metrics.gd
exact_run check-curved-16 --headless --path "$R/project" --check-only --script res://frontier_v12_meandering_product_district_frame.gd
exact_run check-curved-17 --headless --path "$R/project" --check-only --script res://frontier_v12_meandering_product_district_lens.gd
exact_run check-curved-18 --headless --path "$R/project" --check-only --script res://frontier_v12_meandering_product_district_view.gd
exact_run check-curved-19 --headless --path "$R/project" --check-only --script res://frontier_v12_meandering_product_field_hud_view.gd
exact_run check-curved-20 --headless --path "$R/project" --check-only --script res://frontier_v12_meandering_product_group_formation.gd
exact_run check-curved-21 --headless --path "$R/project" --check-only --script res://frontier_v12_meandering_product_landscape_view.gd
exact_run check-curved-22 --headless --path "$R/project" --check-only --script res://frontier_v12_meandering_product_load_witness.gd
exact_run check-curved-23 --headless --path "$R/project" --check-only --script res://frontier_v12_meandering_product_match_witness.gd
exact_run check-curved-24 --headless --path "$R/project" --check-only --script res://frontier_v12_meandering_product_player_view.gd
exact_run check-curved-25 --headless --path "$R/project" --check-only --script res://frontier_v12_meandering_product_preview_view.gd
exact_run check-curved-26 --headless --path "$R/project" --check-only --script res://frontier_v12_meandering_product_route_gate.gd
exact_run check-curved-27 --headless --path "$R/project" --check-only --script res://frontier_v12_meandering_product_save_scope.gd
exact_run check-curved-28 --headless --path "$R/project" --check-only --script res://frontier_v12_meandering_product_save_witness.gd
exact_run check-curved-29 --headless --path "$R/project" --check-only --script res://frontier_v12_meandering_product_session_checkpoint.gd
exact_run check-curved-30 --headless --path "$R/project" --check-only --script res://frontier_v12_meandering_product_session_witness.gd
exact_run check-curved-31 --headless --path "$R/project" --check-only --script res://frontier_v12_meandering_product_slot.gd
exact_run check-curved-32 --headless --path "$R/project" --check-only --script res://frontier_v12_meandering_product_slot_witness.gd
exact_run check-curved-33 --headless --path "$R/project" --check-only --script res://frontier_v12_meandering_product_tactical_view.gd
exact_run check-curved-35 --headless --path "$R/project" --check-only --script res://frontier_v12_meandering_product_title_view.gd
exact_run check-curved-36 --headless --path "$R/project" --check-only --script res://frontier_v12_meandering_product_view_checkpoint.gd
exact_run check-curved-37 --headless --path "$R/project" --check-only --script res://frontier_v12_meandering_product_view_witness.gd
exact_run check-curved-38 --headless --path "$R/project" --check-only --script res://frontier_v12_meandering_river_ai.gd
exact_run check-curved-39 --headless --path "$R/project" --check-only --script res://frontier_v12_meandering_river_civic_atlas.gd
exact_run check-curved-40 --headless --path "$R/project" --check-only --script res://frontier_v12_meandering_river_geometry_lab.gd
exact_run check-curved-41 --headless --path "$R/project" --check-only --script res://frontier_v12_meandering_river_match.gd
exact_run check-curved-42 --headless --path "$R/project" --check-only --script res://frontier_v12_meandering_river_match_checkpoint.gd
exact_run check-curved-43 --headless --path "$R/project" --check-only --script res://frontier_v12_meandering_river_surface.gd
exact_run check-curved-44 --headless --path "$R/project" --check-only --script res://frontier_v12_meandering_river_terrain.gd
exact_run check-blueprint-card --headless --path "$R/project" --check-only --script res://frontier_v10_regional_blueprint_card.gd
exact_run check-command-folio --headless --path "$R/project" --check-only --script res://frontier_v10_regional_command_folio.gd
exact_run check-adaptive-00 --headless --path "$R/project" --check-only --script res://frontier_v10_regional_mobilization_adaptive_budget_ai.gd
exact_run check-adaptive-01 --headless --path "$R/project" --check-only --script res://frontier_v10_regional_mobilization_ai.gd
exact_run check-adaptive-02 --headless --path "$R/project" --check-only --script res://frontier_v10_regional_royal_adaptive_ai.gd
exact_run check-adaptive-03 --headless --path "$R/project" --check-only --script res://frontier_v10_regional_royal_adaptive_product_load_witness.gd
exact_run check-adaptive-04 --headless --path "$R/project" --check-only --script res://frontier_v10_regional_royal_adaptive_product_match_witness.gd
exact_run check-adaptive-05 --headless --path "$R/project" --check-only --script res://frontier_v10_regional_royal_adaptive_product_save_scope.gd
exact_run check-adaptive-06 --headless --path "$R/project" --check-only --script res://frontier_v10_regional_royal_adaptive_product_save_witness.gd
exact_run check-adaptive-07 --headless --path "$R/project" --check-only --script res://frontier_v10_regional_royal_adaptive_product_session_witness.gd
exact_run check-adaptive-08 --headless --path "$R/project" --check-only --script res://frontier_v10_regional_royal_adaptive_product_slot.gd
exact_run check-adaptive-09 --headless --path "$R/project" --check-only --script res://frontier_v10_regional_royal_adaptive_product_slot_witness.gd
exact_run check-adaptive-10 --headless --path "$R/project" --check-only --script res://frontier_v10_regional_royal_adaptive_product_view_checkpoint.gd
exact_run check-adaptive-11 --headless --path "$R/project" --check-only --script res://frontier_v10_regional_royal_adaptive_product_view_witness.gd
exact_run check-adaptive-12 --headless --path "$R/project" --check-only --script res://frontier_v10_regional_royal_adaptive_session_checkpoint.gd
exact_run check-high-marches-00 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_ai_rev_b.gd
exact_run check-high-marches-01 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_geometry_rev_b.gd
exact_run check-high-marches-02 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_match_checkpoint_rev_b.gd
exact_run check-high-marches-03 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_match_rev_b.gd
exact_run check-high-marches-04 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_pockets_plan_rev_b.gd
exact_run check-high-marches-05 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_product_camera_frame.gd
exact_run check-high-marches-06 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_product_civic_atlas.gd
exact_run check-high-marches-07 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_product_district_frame.gd
exact_run check-high-marches-08 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_product_district_lens.gd
exact_run check-high-marches-09 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_product_district_view.gd
exact_run check-high-marches-10 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_product_field_hud_view.gd
exact_run check-high-marches-11 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_product_group_formation.gd
exact_run check-high-marches-12 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_product_landscape_view.gd
exact_run check-high-marches-13 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_product_load_witness.gd
exact_run check-high-marches-14 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_product_match_witness.gd
exact_run check-high-marches-15 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_product_player_view.gd
exact_run check-high-marches-16 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_product_preview_view.gd
exact_run check-high-marches-17 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_product_route_gate.gd
exact_run check-high-marches-18 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_product_save_scope.gd
exact_run check-high-marches-19 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_product_save_witness.gd
exact_run check-high-marches-20 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_product_session_witness.gd
exact_run check-high-marches-21 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_product_slot.gd
exact_run check-high-marches-22 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_product_slot_witness.gd
exact_run check-high-marches-23 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_product_tactical_view.gd
exact_run check-high-marches-24 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_product_terrain.gd
exact_run check-high-marches-25 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_product_title_view.gd
exact_run check-high-marches-26 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_product_view_checkpoint.gd
exact_run check-high-marches-27 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_product_view_witness.gd
exact_run check-high-marches-28 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_roster_plan_rev_b.gd
exact_run check-high-marches-29 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_session_checkpoint_rev_b.gd
exact_run check-neutral-crown --headless --path "$R/project" --check-only --script res://frontier_neutral_crown_precinct.gd
exact_run check-royal-paid-forge --headless --path "$R/project" --check-only --script res://frontier_royal_paid_forge_art.gd
exact_run check-frontier-settlement-00 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_frontier_settlement_ai.gd
exact_run check-frontier-settlement-01 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_frontier_settlement_match.gd
exact_run check-frontier-settlement-02 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_frontier_settlement_match_checkpoint.gd
exact_run check-frontier-settlement-03 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_frontier_settlement_product_camera_frame.gd
exact_run check-frontier-settlement-04 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_frontier_settlement_product_civic_atlas.gd
exact_run check-frontier-settlement-05 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_frontier_settlement_product_district_frame.gd
exact_run check-frontier-settlement-06 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_frontier_settlement_product_district_lens.gd
exact_run check-frontier-settlement-07 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_frontier_settlement_product_district_view.gd
exact_run check-frontier-settlement-08 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_frontier_settlement_product_field_hud_view.gd
exact_run check-frontier-settlement-09 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_frontier_settlement_product_group_formation.gd
exact_run check-frontier-settlement-10 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_frontier_settlement_product_landscape_view.gd
exact_run check-frontier-settlement-11 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_frontier_settlement_product_load_witness.gd
exact_run check-frontier-settlement-12 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_frontier_settlement_product_match_witness.gd
exact_run check-frontier-settlement-13 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_frontier_settlement_product_player_view.gd
exact_run check-frontier-settlement-14 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_frontier_settlement_product_preview_view.gd
exact_run check-frontier-settlement-15 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_frontier_settlement_product_route_gate.gd
exact_run check-frontier-settlement-16 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_frontier_settlement_product_save_scope.gd
exact_run check-frontier-settlement-17 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_frontier_settlement_product_save_witness.gd
exact_run check-frontier-settlement-18 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_frontier_settlement_product_session_witness.gd
exact_run check-frontier-settlement-19 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_frontier_settlement_product_slot.gd
exact_run check-frontier-settlement-20 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_frontier_settlement_product_slot_witness.gd
exact_run check-frontier-settlement-21 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_frontier_settlement_product_tactical_view.gd
exact_run check-frontier-settlement-22 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_frontier_settlement_product_terrain.gd
exact_run check-frontier-settlement-23 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_frontier_settlement_product_title_view.gd
exact_run check-frontier-settlement-24 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_frontier_settlement_product_view_checkpoint.gd
exact_run check-frontier-settlement-25 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_frontier_settlement_product_view_witness.gd
exact_run check-frontier-settlement-26 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_frontier_settlement_session_checkpoint.gd
exact_run check-css-safe-00 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_frontier_settlement_product_camera_frame.gd
exact_run check-css-safe-01 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_frontier_settlement_product_district_frame.gd
exact_run check-css-safe-02 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_frontier_settlement_product_district_view.gd
exact_run check-css-safe-03 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_frontier_settlement_product_tactical_view.gd
exact_run check-css-safe-04 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_product_camera_frame.gd
exact_run check-css-safe-05 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_product_district_frame.gd
exact_run check-css-safe-06 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_product_district_view.gd
exact_run check-css-safe-07 --headless --path "$R/project" --check-only --script res://frontier_v13_high_marches_product_tactical_view.gd
exact_run check-css-safe-08 --headless --path "$R/project" --check-only --script res://frontier_v9_pocket_guarded_field_hud.gd
exact_run check-cartway-helper --headless --path "$R/project" --check-only --script res://frontier_royal_standard4_settled_cartway.gd
exact_run check-civic-00 --headless --path "$R/project" --check-only --script res://frontier_v14_civic_field_dossier.gd
exact_run check-civic-01 --headless --path "$R/project" --check-only --script res://frontier_v14_civic_product_atlas.gd
exact_run check-civic-02 --headless --path "$R/project" --check-only --script res://frontier_v14_civic_product_camera_frame.gd
exact_run check-civic-03 --headless --path "$R/project" --check-only --script res://frontier_v14_civic_product_district_contact.gd
exact_run check-civic-04 --headless --path "$R/project" --check-only --script res://frontier_v14_civic_product_district_frame.gd
exact_run check-civic-05 --headless --path "$R/project" --check-only --script res://frontier_v14_civic_product_district_lens.gd
exact_run check-civic-06 --headless --path "$R/project" --check-only --script res://frontier_v14_civic_product_district_view.gd
exact_run check-civic-07 --headless --path "$R/project" --check-only --script res://frontier_v14_civic_product_field_hud_view.gd
exact_run check-civic-08 --headless --path "$R/project" --check-only --script res://frontier_v14_civic_product_landscape_view.gd
exact_run check-civic-09 --headless --path "$R/project" --check-only --script res://frontier_v14_civic_product_player_view.gd
exact_run check-civic-10 --headless --path "$R/project" --check-only --script res://frontier_v14_civic_product_preview_view.gd
exact_run check-civic-11 --headless --path "$R/project" --check-only --script res://frontier_v14_civic_product_route_gate.gd
exact_run check-civic-12 --headless --path "$R/project" --check-only --script res://frontier_v14_civic_product_save_scope.gd
exact_run check-civic-13 --headless --path "$R/project" --check-only --script res://frontier_v14_civic_product_slot.gd
exact_run check-civic-14 --headless --path "$R/project" --check-only --script res://frontier_v14_civic_product_tactical_view.gd
exact_run check-civic-15 --headless --path "$R/project" --check-only --script res://frontier_v14_civic_product_terrain.gd
exact_run check-civic-16 --headless --path "$R/project" --check-only --script res://frontier_v14_civic_product_title_view.gd
exact_run check-civic-17 --headless --path "$R/project" --check-only --script res://frontier_v14_civic_product_view_checkpoint.gd
exact_run check-civic-18 --headless --path "$R/project" --check-only --script res://frontier_v14_civic_scale_bounded_ai_v2.gd
exact_run check-civic-19 --headless --path "$R/project" --check-only --script res://frontier_v14_civic_scale_geometry_v3.gd
exact_run check-civic-20 --headless --path "$R/project" --check-only --script res://frontier_v14_civic_scale_initial_template_v2.gd
exact_run check-civic-21 --headless --path "$R/project" --check-only --script res://frontier_v14_civic_scale_match.gd
exact_run check-civic-22 --headless --path "$R/project" --check-only --script res://frontier_v14_civic_scale_match_checkpoint_template_v2.gd
exact_run check-civic-23 --headless --path "$R/project" --check-only --script res://frontier_v14_civic_scale_match_v2.gd
exact_run check-civic-24 --headless --path "$R/project" --check-only --script res://frontier_v14_civic_scale_pockets.gd
exact_run check-civic-25 --headless --path "$R/project" --check-only --script res://frontier_v14_civic_scale_roster.gd
exact_run check-civic-26 --headless --path "$R/project" --check-only --script res://frontier_v14_civic_scale_session_checkpoint_template_v2.gd
exact_run check-civic-27 --headless --path "$R/project" --check-only --script res://frontier_v14_civic_tall_ash.gd
exact_run check-civic-28 --headless --path "$R/project" --check-only --script res://frontier_v14_civic_tall_warden_v2.gd
exact_run check-combined-0 --headless --path "$R/project" --check-only --script res://frontier_v14_civic_barracks_guard_tower.gd
exact_run check-combined-1 --headless --path "$R/project" --check-only --script res://frontier_v14_civic_forest_canopy.gd
exact_run check-combined-2 --headless --path "$R/project" --check-only --script res://frontier_v14_civic_forest_dense_shell.gd
exact_run check-crossroads-00 --headless --path "$R/project" --check-only --script res://frontier_v15_civic_crossroads_barracks_guard_tower.gd
exact_run check-crossroads-01 --headless --path "$R/project" --check-only --script res://frontier_v15_civic_crossroads_bounded_ai.gd
exact_run check-crossroads-02 --headless --path "$R/project" --check-only --script res://frontier_v15_civic_crossroads_field_dossier.gd
exact_run check-crossroads-03 --headless --path "$R/project" --check-only --script res://frontier_v15_civic_crossroads_forest_canopy.gd
exact_run check-crossroads-04 --headless --path "$R/project" --check-only --script res://frontier_v15_civic_crossroads_forest_dense_shell.gd
exact_run check-crossroads-05 --headless --path "$R/project" --check-only --script res://frontier_v15_civic_crossroads_geometry.gd
exact_run check-crossroads-06 --headless --path "$R/project" --check-only --script res://frontier_v15_civic_crossroads_initial_template.gd
exact_run check-crossroads-07 --headless --path "$R/project" --check-only --script res://frontier_v15_civic_crossroads_match.gd
exact_run check-crossroads-08 --headless --path "$R/project" --check-only --script res://frontier_v15_civic_crossroads_match_checkpoint.gd
exact_run check-crossroads-09 --headless --path "$R/project" --check-only --script res://frontier_v15_civic_crossroads_match_checkpoint_template.gd
exact_run check-crossroads-10 --headless --path "$R/project" --check-only --script res://frontier_v15_civic_crossroads_pockets.gd
exact_run check-crossroads-11 --headless --path "$R/project" --check-only --script res://frontier_v15_civic_crossroads_product_atlas.gd
exact_run check-crossroads-12 --headless --path "$R/project" --check-only --script res://frontier_v15_civic_crossroads_product_camera_frame.gd
exact_run check-crossroads-13 --headless --path "$R/project" --check-only --script res://frontier_v15_civic_crossroads_product_district_contact.gd
exact_run check-crossroads-14 --headless --path "$R/project" --check-only --script res://frontier_v15_civic_crossroads_product_district_frame.gd
exact_run check-crossroads-15 --headless --path "$R/project" --check-only --script res://frontier_v15_civic_crossroads_product_district_lens.gd
exact_run check-crossroads-16 --headless --path "$R/project" --check-only --script res://frontier_v15_civic_crossroads_product_district_view.gd
exact_run check-crossroads-17 --headless --path "$R/project" --check-only --script res://frontier_v15_civic_crossroads_product_field_hud_view.gd
exact_run check-crossroads-18 --headless --path "$R/project" --check-only --script res://frontier_v15_civic_crossroads_product_landscape_view.gd
exact_run check-crossroads-19 --headless --path "$R/project" --check-only --script res://frontier_v15_civic_crossroads_product_player_view.gd
exact_run check-crossroads-20 --headless --path "$R/project" --check-only --script res://frontier_v15_civic_crossroads_product_preview_view.gd
exact_run check-crossroads-21 --headless --path "$R/project" --check-only --script res://frontier_v15_civic_crossroads_product_route_gate.gd
exact_run check-crossroads-22 --headless --path "$R/project" --check-only --script res://frontier_v15_civic_crossroads_product_save_scope.gd
exact_run check-crossroads-23 --headless --path "$R/project" --check-only --script res://frontier_v15_civic_crossroads_product_slot.gd
exact_run check-crossroads-24 --headless --path "$R/project" --check-only --script res://frontier_v15_civic_crossroads_product_tactical_view.gd
exact_run check-crossroads-25 --headless --path "$R/project" --check-only --script res://frontier_v15_civic_crossroads_product_terrain.gd
exact_run check-crossroads-26 --headless --path "$R/project" --check-only --script res://frontier_v15_civic_crossroads_product_title_view.gd
exact_run check-crossroads-27 --headless --path "$R/project" --check-only --script res://frontier_v15_civic_crossroads_product_view_checkpoint.gd
exact_run check-crossroads-28 --headless --path "$R/project" --check-only --script res://frontier_v15_civic_crossroads_roster.gd
exact_run check-crossroads-29 --headless --path "$R/project" --check-only --script res://frontier_v15_civic_crossroads_session_checkpoint.gd
exact_run check-crossroads-30 --headless --path "$R/project" --check-only --script res://frontier_v15_civic_crossroads_session_checkpoint_template.gd
exact_run check-crossroads-31 --headless --path "$R/project" --check-only --script res://frontier_v15_crossroads_ridge.gd
exact_run check-r139-00 --headless --path "$R/project" --check-only --script res://frontier_v16_civic_crossroads_affordable_ai.gd
exact_run check-r139-01 --headless --path "$R/project" --check-only --script res://frontier_v16_civic_crossroads_affordable_session.gd
exact_run check-r139-02 --headless --path "$R/project" --check-only --script res://frontier_v16_civic_crossroads_product_save_scope.gd
exact_run check-r139-03 --headless --path "$R/project" --check-only --script res://frontier_v16_civic_crossroads_product_slot.gd
exact_run check-r139-04 --headless --path "$R/project" --check-only --script res://frontier_v16_civic_crossroads_product_versions.gd
exact_run check-r139-05 --headless --path "$R/project" --check-only --script res://frontier_v16_civic_crossroads_product_view_checkpoint.gd
exact_run check-r141-00 --headless --path "$R/project" --check-only --script res://frontier_v16_crossroads_warden_gatecourt.gd
exact_run check-r149c-00 --headless --path "$R/project" --check-only --script res://frontier_resource_variant_plan.gd
exact_run check-r149c-01 --headless --path "$R/project" --check-only --script res://frontier_v17_civic_crossroads_timber_ai.gd
exact_run check-r149c-02 --headless --path "$R/project" --check-only --script res://frontier_v17_civic_crossroads_timber_initial.gd
exact_run check-r149c-03 --headless --path "$R/project" --check-only --script res://frontier_v17_civic_crossroads_timber_match.gd
exact_run check-r149c-04 --headless --path "$R/project" --check-only --script res://frontier_v17_civic_crossroads_timber_match_checkpoint.gd
exact_run check-r149c-05 --headless --path "$R/project" --check-only --script res://frontier_v18_civic_crossroads_timber_home_recall_ai.gd
exact_run check-r149c-06 --headless --path "$R/project" --check-only --script res://frontier_v19_civic_crossroads_product_geometry_scope.gd
exact_run check-r149c-07 --headless --path "$R/project" --check-only --script res://frontier_v19_civic_crossroads_product_versions.gd
exact_run check-r149c-08 --headless --path "$R/project" --check-only --script res://frontier_v19_civic_crossroads_timber_product_save_scope.gd
exact_run check-r149c-09 --headless --path "$R/project" --check-only --script res://frontier_v19_civic_crossroads_timber_product_slot.gd
exact_run check-r149c-10 --headless --path "$R/project" --check-only --script res://frontier_v19_civic_crossroads_timber_product_view_checkpoint.gd
exact_run check-r149c-11 --headless --path "$R/project" --check-only --script res://frontier_v19_civic_crossroads_timber_secure_composition_ai.gd
exact_run check-r149c-12 --headless --path "$R/project" --check-only --script res://frontier_v19_civic_crossroads_timber_secure_composition_session.gd
exact_run check-r154-00 --headless --path "$R/project" --check-only --script res://frontier_v17_crossroads_command_table.gd
exact_run check-r154-01 --headless --path "$R/project" --check-only --script res://frontier_v17_crossroads_console_geometry_proposal.gd
exact_run check-r162-00 --headless --path "$R/project" --check-only --script res://frontier_v16_crossroads_ash_bastion.gd
exact_run check-r162-01 --headless --path "$R/project" --check-only --script res://frontier_v16_crossroads_ash_coping_plan.gd
exact_run check-r162-02 --headless --path "$R/project" --check-only --script res://frontier_v19_timber_gate_forecourt.gd
exact_run check-r164-00 --headless --path "$R/project" --check-only --script res://frontier_v20_timber_garrison_compound.gd
exact_run check-r180-bridge --headless --path "$R/project" --check-only --script res://frontier_v21_crossroads_webgpu_bridge.gd
exact_run check-r186-terrain --headless --path "$R/project" --check-only --script res://frontier_v22_current_terrain_authority.gd
exact_run check-r186-tevy --headless --path "$R/project" --check-only --script res://frontier_v22_tevy_settlement_authority.gd
exact_run check-r188-stock --headless --path "$R/project" --check-only --script res://frontier_v22_current_stock_art_authority.gd
exact_run check-r216-nonwood --headless --path "$R/project" --check-only --script res://frontier_v23_nonwood_stock_art_authority.gd
exact_run check-r222-draw-helper --headless --path "$R/project" --check-only --script res://frontier_v24_external_battle_draw_budget.gd
exact_run check-r252-v4-0 --headless --path "$R/project" --check-only --script res://frontier_riverwood_geometry_2p_v1.gd
exact_run check-r252-v4-1 --headless --path "$R/project" --check-only --script res://frontier_riverwood_geometry_4p_v1.gd
exact_run check-r252-v4-2 --headless --path "$R/project" --check-only --script res://frontier_riverwood_geometry_6p_v1.gd
exact_run check-r252-v4-3 --headless --path "$R/project" --check-only --script res://frontier_riverwood_geometry_v1.gd
exact_run check-r252-v4-4 --headless --path "$R/project" --check-only --script res://frontier_v15_civic_crossroads_product_landscape_view.gd
exact_run check-r252-v4-5 --headless --path "$R/project" --check-only --script res://frontier_v15_civic_crossroads_product_player_view.gd
exact_run check-r252-v4-6 --headless --path "$R/project" --check-only --script res://frontier_v15_civic_crossroads_product_preview_view.gd
exact_run check-r252-v4-7 --headless --path "$R/project" --check-only --script res://frontier_v15_civic_crossroads_product_title_view.gd
exact_run check-r252-v4-8 --headless --path "$R/project" --check-only --script res://frontier_v15_crossroads_ridge.gd
exact_run check-r252-v4-9 --headless --path "$R/project" --check-only --script res://frontier_v19_civic_crossroads_product_geometry_scope.gd
exact_run check-r252-v4-10 --headless --path "$R/project" --check-only --script res://frontier_v19_civic_crossroads_product_versions.gd
exact_run check-r252-v4-11 --headless --path "$R/project" --check-only --script res://frontier_v19_timber_gate_forecourt.gd
exact_run check-r252-v4-12 --headless --path "$R/project" --check-only --script res://frontier_v21_crossroads_webgpu_bridge.gd
exact_run check-r252-v4-13 --headless --path "$R/project" --check-only --script res://frontier_v23_crossroads_riverwood_ai.gd
exact_run check-r252-v4-14 --headless --path "$R/project" --check-only --script res://frontier_v23_crossroads_riverwood_initial.gd
exact_run check-r252-v4-15 --headless --path "$R/project" --check-only --script res://frontier_v23_crossroads_riverwood_match.gd
exact_run check-r252-v4-16 --headless --path "$R/project" --check-only --script res://frontier_v23_crossroads_riverwood_match_checkpoint.gd
exact_run check-r252-v4-17 --headless --path "$R/project" --check-only --script res://frontier_v23_crossroads_riverwood_product_save_scope.gd
exact_run check-r252-v4-18 --headless --path "$R/project" --check-only --script res://frontier_v23_crossroads_riverwood_product_slot.gd
exact_run check-r252-v4-19 --headless --path "$R/project" --check-only --script res://frontier_v23_crossroads_riverwood_product_view_checkpoint.gd
exact_run check-r252-v4-20 --headless --path "$R/project" --check-only --script res://frontier_v23_crossroads_riverwood_session.gd
exact_run fresh-export --headless --path "$R/project" --export-release Web "$R/fresh-official/index.html"
python3 "$D/strict_crossroads_pack.py" apply-old-cache "$R/project" "$R/fresh-official/index.pck" "$R/actual-r236-crossroads-donor.zip" "$R/cache-application.json"
exact_run export --headless --path "$R/project" --export-release Web "$R/official/index.html"
prove_ancestor final
set +e
(
 set -e
 python3 "$D/strict_crossroads_pack.py" final-audit "$R/project" "$R/fresh-official/index.pck" "$R/official/index.pck" "$R/actual-r236-crossroads-donor.zip" "$R/cache-application.json" "$R/pack-audit.json"
 python3 "$D/strict_crossroads_shell.py" final-site "$R/official" "$R/actual-r236-crossroads-donor.zip" "$R/pack-audit.json" "$R/reference"
 gh api "repos/penny323mo/valley-crown/actions/artifacts/17907345957" >"$R/actual-r252k-prior-v4-artifact-meta.json"
 python3 - "$D/actual-r252k-prior-v4-pin.json" "$R/actual-r252k-prior-v4-artifact-meta.json" <<'PY_PREVIOUS_SAFE_V4'
import json,sys
p,a=[json.load(open(x)) for x in sys.argv[1:]]
assert a['id']==p['artifact_id'] and a['size_in_bytes']==p['outer']['bytes'] and a['digest']=='sha256:'+p['outer']['sha256'] and a['workflow_run']['head_sha']==p['activation_commit'] and a['workflow_run']['id']==p['run_id'] and not a['expired']
PY_PREVIOUS_SAFE_V4
 curl -fsSL --proto '=https' --proto-redir '=https' --max-time 240 --max-filesize 67500422 -H "Authorization: Bearer $GH_TOKEN" 'https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/17907345957/zip' -o "$R/actual-r252k-prior-v4.zip"
 python3 "$D/compare_previous_v4_safe.py" "$R/actual-r252k-prior-v4.zip" "$R/reference/reference.zip" "$R/previous-v4-two-gdc-safe-comparison.json"

) >"$R/reference-audit.log" 2>&1
rc=$?;set -e;cat "$R/reference-audit.log";echo "$rc">"$R/reference-audit.exit";exit "$rc"
