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
expected={'schema': 'vc-civic-combined-art-exact-reference-only-v1', 'source_commit': 'fa1bb96ddd2e6eb8586c5a80e1d93e6605d41309', 'source_tree': 'e482458a7a6a60ed9330f96c16d0e001a54b8569', 'donor_independent_audit_sha256': '3b8960feaaaa829fe0b474af2ebac40b777ff4f315a6d94d3222b12053c9821a', 'native_and_headless_scope_proof_sha256': 'a6e2e3738f4d336fd68356af918c3b305f7f67bcd22e28a7c0b6b1e106d821c4', 'source_integration_delta_sha256': 'ebae61be5aab938084e41a904818c4a7da27696d11d3d0f7641c032c5e4f051b', 'publish': False, 'artifact_only': True, 'reference_not_release': True, 'pins_sha256': 'e80b849a86a60a43ab1ba7b323d0f4e34f0c6ef18451ecf0b340b0778a0c7de4'}
assert json.loads(Path('approved.json').read_bytes())==expected
assert hashlib.sha256(Path('pins.json').read_bytes()).hexdigest()==expected['pins_sha256']
PY
function prove_ancestor() {
 local phase="$1" tip
 tip="$(git -C "$SOURCE" ls-remote origin refs/heads/main|cut -f1)"
 [[ "$tip" =~ ^[0-9a-f]{40}$ ]]
 # Only built-in ephemeral same-repository read token; no credentials in output.
 gh api "repos/penny323mo/valley-crown/compare/fa1bb96ddd2e6eb8586c5a80e1d93e6605d41309...${tip}" >"$R/main-compare-$phase.json"
 python3 - "$tip" "$R/main-compare-$phase.json" "$R/main-ancestry-$phase.json" <<'PY'
import hashlib,json,sys
from pathlib import Path
tip,raw,out=sys.argv[1:]
b=Path(raw).read_bytes();a=json.loads(b);base='fa1bb96ddd2e6eb8586c5a80e1d93e6605d41309';tree='e482458a7a6a60ed9330f96c16d0e001a54b8569'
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
gh api "repos/penny323mo/valley-crown/actions/artifacts/17854824595" >"$R/donor-meta.json"
gh api "repos/penny323mo/valley-crown/actions/runs/51804652748" >"$R/donor-run.json"
gh api "repos/penny323mo/valley-crown/actions/jobs/160155580286" >"$R/donor-job.json"
python3 - "$R" <<'PY_DONOR'
import json,sys
from pathlib import Path
r=Path(sys.argv[1]);a=json.loads((r/'donor-meta.json').read_bytes());run=json.loads((r/'donor-run.json').read_bytes());job=json.loads((r/'donor-job.json').read_bytes())
assert a['id']==17854824595 and a['name']=='civic-scale-product-v2-exact-reference-NOT-PUBLIC' and a['size_in_bytes']==66651661 and a['digest']=='sha256:f201799b251c9c2435025bdba457c16047bcc232c290eab367badc648e7688a3' and not a['expired']
assert a['workflow_run']['id']==run['id']==job['run_id']==51804652748 and job['id']==160155580286
assert run['status']==job['status']=='completed' and run['conclusion']==job['conclusion']=='success'
assert a['workflow_run']['head_sha']==run['head_sha']=='263c1efa0bf9bb0974f5598dba0d50af66446414' and job.get('head_sha') in (None,run['head_sha'])
PY_DONOR
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 180 --max-filesize 67000000 -H "Authorization: Bearer $GH_TOKEN" 'https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/17854824595/zip' -o "$R/actual-r116-civic-donor.zip"
python3 "$D/strict_combined_pack.py" donor-proof "$R/actual-r116-civic-donor.zip"
python3 "$D/strict_combined_pack.py" stage "$SOURCE" "$R/project"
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
exact_run import --headless --path "$R/project" --editor --import --quit
python3 "$D/strict_combined_pack.py" source-proof "$R/project"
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
exact_run fresh-export --headless --path "$R/project" --export-release Web "$R/fresh-official/index.html"
python3 "$D/strict_combined_pack.py" apply-old-cache "$R/project" "$R/fresh-official/index.pck" "$R/actual-r116-civic-donor.zip" "$R/cache-application.json"
exact_run export --headless --path "$R/project" --export-release Web "$R/official/index.html"
prove_ancestor final
set +e
(
 set -e
 python3 "$D/strict_combined_pack.py" final-audit "$R/project" "$R/fresh-official/index.pck" "$R/official/index.pck" "$R/actual-r116-civic-donor.zip" "$R/cache-application.json" "$R/pack-audit.json"
 python3 "$D/strict_combined_shell.py" final-site "$R/official" "$R/actual-r116-civic-donor.zip" "$R/pack-audit.json" "$R/reference"
) >"$R/reference-audit.log" 2>&1
rc=$?;set -e;cat "$R/reference-audit.log";echo "$rc">"$R/reference-audit.exit";exit "$rc"
