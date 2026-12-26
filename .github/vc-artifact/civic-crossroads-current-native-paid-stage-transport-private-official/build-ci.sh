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
H=lambda n:hashlib.sha256(Path(n).read_bytes()).hexdigest()
p=json.loads(Path('pins.json').read_bytes());a=json.loads(Path('approved.json').read_bytes());w=json.loads(Path('actual-native-stage-transport-admission.json').read_bytes());pr=json.loads(Path('prior-independent-official-pin.json').read_bytes())
assert a['schema']=='vc-current-native-paid-stage-transport-official-activation/1' and a['private'] and not a['public'] and not a['publish'] and a['checksum_manifest_sha256']==H('SHA256SUMS')
assert a['actual_native_stage_transport_admission_sha256']==H('actual-native-stage-transport-admission.json') and w['schema']=='vc-current-native-measured-paid-stage-transport-source/1' and w['actual_native_transport_pass'] is True and w['actual_r3_prior_missing_yaw_causal_hold'] is True and w['private'] and not w['public']
assert w['actual_prior_pck_sha256']==pr['pack']['sha256']=='8ed9bae2cdd6a20bebbfd9998f5ccd6c5307a507514f6b89115513bd5708140d' and H('prior-independent-official-pin.json')=='edc4415ac2868ad5290a97c88d386f2168f245a3c63541b09a2fcf5eb91f936a'
assert w['actual_candidate_bridge_sha256']==H('frontier_v21_crossroads_webgpu_bridge.gd')=='c4f877b6f03582eca688381ce1ea4c5a98a24a90536e40744f3a258070e5e63b' and not w['actual_candidate_webgpu'] and w['actual_frozen_gpu_admission_pending']
assert w['actual_native_stage_audit_sha256']==H('actual-native-stage-transport-audit.json')=='592e24cc48aba8ae85155851f4d2f131c8af8487a2d252c10b0930fdc918db57' and w['actual_native_wire_sha256']==H('actual-native-js-wire-contract.json')=='4f2d1cb141b9c097166140579a7112873e52a87c7532477ce63c65d3044043a6' and w['actual_r3_causal_hold_sha256']==H('actual-r3-causal-hold.json')=='b0f7132c77bde06d074c04abba9c77ab18b7d4da9d7cf2f26b9629ce680e16f9'
assert a['actual_source_manifest_sha256']==p['source_manifest_sha256'] and a['actual_pack_contract_sha256']==H('pack-contract.json')==p['pack_contract_sha256'] and a['actual_pins_sha256']==H('pins.json')
assert p['source_integration_delta_sha256']==H('source-plan.json') and p['source_overlay_binding_sha256']==H('overlay-binding.json')
assert pr['actual_independent_artifact_pass'] and pr['actual_283_exits_zero'] and pr['actual_strict_no_script_errors'] and pr['actual_base_model_guard_bridge_exact']
PY
# Exact immutable actual current native transport success and distinct prior R3 failure.
for item in "17922935013:51974459076:160696539370" "17921499509:51970861185:160685213633"; do
 IFS=: read -r aid rid jid <<<"$item"
 gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/$aid" >"$R/$aid-meta.json"
 gh api "repos/$GITHUB_REPOSITORY/actions/runs/$rid" >"$R/$aid-run.json"
 gh api "repos/$GITHUB_REPOSITORY/actions/jobs/$jid" >"$R/$aid-job.json"
 curl -fsSL --proto '=https' --proto-redir '=https' --max-time 180 --max-filesize 1000000 -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/$GITHUB_REPOSITORY/actions/artifacts/$aid/zip" -o "$R/$aid.zip"
done
python3 - "$R" <<'PY_STAGE_ACTUAL'
from pathlib import Path
import hashlib,json,sys,zipfile
R=Path(sys.argv[1]);H=lambda b:hashlib.sha256(b).hexdigest();J=lambda p:json.loads(p.read_bytes())
a=J(Path('actual-native-stage-transport-admission.json'));n=J(Path('actual-native-stage-transport-audit.json'));r=J(Path('actual-r3-causal-hold.json'))
for aid,p,expected,activation,runid,jobid in [(17922935013,a['actual_native_stage_artifact'],'success','ee6ee1de708859133ffd30a54979c6c76f3abb2a',51974459076,160696539370),(17921499509,r['actual_artifact'],'failure','57f783d5b3fd07494fc9e7064af36d2b56c1cced',51970861185,160685213633)]:
 m=J(R/f'{aid}-meta.json');w=J(R/f'{aid}-run.json');j=J(R/f'{aid}-job.json');z=R/f'{aid}.zip'
 assert m['id']==p['id']==aid and m['size_in_bytes']==p['bytes']==z.stat().st_size and m['digest']=='sha256:'+p['sha256']=='sha256:'+H(z.read_bytes()) and not m['expired']
 assert m['workflow_run']['id']==w['id']==j['run_id']==runid and j['id']==jobid and w['head_sha']==m['workflow_run']['head_sha']==activation and j.get('head_sha') in (None,activation)
 assert w['status']==j['status']=='completed' and w['conclusion']==j['conclusion']==expected
 with zipfile.ZipFile(z) as zz:
  assert zz.testzip() is None and len(set(zz.namelist()))==len(zz.namelist())
  if aid==17922935013:
   assert m['name']==p['name'] and H(zz.read('actual-stage-transport-audit.json'))==a['actual_native_stage_audit_sha256'] and H(zz.read('actual-js-wire-contract.json'))==a['actual_native_wire_sha256']
   for k,h in n['actual_files_sha256'].items():assert H(zz.read('candidate/'+k))==h
   receipt=json.loads(zz.read('candidate/receipt.json'));assert receipt['checks']==132 and not receipt['failures'] and receipt['actual_paid'] and not receipt['webgpu_rendered'] and zz.read('candidate/actual.exit')==b'0\n'
  else:
   raw=zz.read('actual/receipt.json');assert len(raw)==r['actual_receipt']['bytes'] and H(raw)==r['actual_receipt']['sha256'] and r['actual_scope']['actual_renderer_missing_yaw_causal'] and not r['actual_scope']['actual_complete']
assert n['actual_geometry_sha256']==a['actual_native_geometry_sha256'] and n['actual_native_triangles']==444 and n['actual_native_current_cells']==21
PY_STAGE_ACTUAL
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
gh api "repos/penny323mo/valley-crown/actions/artifacts/17918415336" >"$R/donor-meta.json"
gh api "repos/penny323mo/valley-crown/actions/runs/51962875647" >"$R/donor-run.json"
gh api "repos/penny323mo/valley-crown/actions/jobs/160659920656" >"$R/donor-job.json"
python3 - "$R" <<'PY_DONOR'
import json,sys
from pathlib import Path
r=Path(sys.argv[1]);a=json.loads((r/'donor-meta.json').read_bytes());run=json.loads((r/'donor-run.json').read_bytes());job=json.loads((r/'donor-job.json').read_bytes())
assert a['id']==17918415336 and a['name']=='civic-crossroads-r272m-typed-satellite-preview-official-r2-exact-reference-NOT-PUBLIC' and a['size_in_bytes']==67455886 and a['digest']=='sha256:828a3d0722e2fbe3eca70cbe701780b82d98832eef57fe5a7b22fa758e4134a3' and not a['expired']
assert a['workflow_run']['id']==run['id']==job['run_id']==51962875647 and job['id']==160659920656
assert run['status']==job['status']=='completed' and run['conclusion']==job['conclusion']=='success'
assert a['workflow_run']['head_sha']==run['head_sha']=='3b354d32d828e172d5576007d19996798526af8e' and job.get('head_sha') in (None,run['head_sha'])
PY_DONOR
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 180 --max-filesize 68000000 -H "Authorization: Bearer $GH_TOKEN" 'https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/17918415336/zip' -o "$R/actual-r272m-r2-crossroads-candidate.zip"
python3 "$D/strict_crossroads_pack.py" donor-proof "$R/actual-r272m-r2-crossroads-candidate.zip"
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
exact_run actual-provisional-camera-unit --headless --path "$R/project" --script "$D/qa-provisional-draw-budget.gd"
exact_run check-r222-draw-helper --headless --path "$R/project" --check-only --script res://frontier_v24_external_battle_draw_budget.gd
mkdir -p "$R/safe-title-native/data" "$R/safe-title-native/out"
(
 export XDG_DATA_HOME="$R/safe-title-native/data" VC_R198_ARM=new VC_R198_OUT="$R/safe-title-native/out" VC_R185_RECEIPT="$R/safe-title-native/receipt.json"
 exact_run actual-safe-title-native --headless --path "$R/project" --script "$D/qa-native-safe-title-recovery.gd"
)
for arm in barracks stable;do
 A="$R/price-native/actual/$arm";mkdir -p "$A" "$R/price-native/data-$arm"
 (
 export XDG_DATA_HOME="$R/price-native/data-$arm" VC_R198_ARM="$arm" VC_R198_OUT="$A" VC_R185_RECEIPT="$A/receipt.json"
 exact_run "actual-native-price-$arm" --headless --path "$R/project" --script "$D/qa_native_authorized_build_prices.gd"
 )
 cp "$R/actual-native-price-$arm.exit" "$A/actual.exit"
done
python3 "$D/audit-native-price.py" "$R/price-native"
exact_run fresh-export --headless --path "$R/project" --export-release Web "$R/fresh-official/index.html"
python3 "$D/strict_crossroads_pack.py" apply-old-cache "$R/project" "$R/fresh-official/index.pck" "$R/actual-r272m-r2-crossroads-candidate.zip" "$R/cache-application.json"
exact_run export --headless --path "$R/project" --export-release Web "$R/official/index.html"
prove_ancestor final
set +e
(
 set -e
 python3 "$D/strict_crossroads_pack.py" final-audit "$R/project" "$R/fresh-official/index.pck" "$R/official/index.pck" "$R/actual-r272m-r2-crossroads-candidate.zip" "$R/cache-application.json" "$R/pack-audit.json"
 python3 "$D/strict_crossroads_shell.py" final-site "$R/official" "$R/actual-r272m-r2-crossroads-candidate.zip" "$R/pack-audit.json" "$R/reference"
) >"$R/reference-audit.log" 2>&1
rc=$?;set -e;cat "$R/reference-audit.log";echo "$rc">"$R/reference-audit.exit";exit "$rc"
