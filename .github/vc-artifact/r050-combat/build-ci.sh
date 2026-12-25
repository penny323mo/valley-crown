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
p=Path('approved.json');actual=json.loads(p.read_bytes())
expected={'schema': 'vc-r050-bounded-visible-combat-exact-reference-only-v1', 'source_commit': 'a453647d306163890f8dd5bfd19b4887b6c83c39', 'source_tree': 'eac56d8b78a6d858401ac8dd61fcffed037dc6f1', 'pins_sha256': 'c77e07dc8d93046d461c23060c3c0b6cf13518b30fa1c56f82ee220945458e53', 'artifact_only': True, 'publish': False, 'generated_scene_donor_artifact': 17824949596, 'reference_not_release': True}
assert actual==expected and hashlib.sha256(Path('pins.json').read_bytes()).hexdigest()==expected['pins_sha256']
PY
function prove_ancestor() {
 local phase="$1" tip
 tip="$(git -C "$SOURCE" ls-remote origin refs/heads/main|cut -f1)"
 [[ "$tip" =~ ^[0-9a-f]{40}$ ]]
 # Only built-in ephemeral same-repository read token; no credentials in output.
 gh api "repos/penny323mo/valley-crown/compare/a453647d306163890f8dd5bfd19b4887b6c83c39...${tip}" >"$R/main-compare-$phase.json"
 python3 - "$tip" "$R/main-compare-$phase.json" "$R/main-ancestry-$phase.json" <<'PY'
import hashlib,json,sys
from pathlib import Path
tip,raw,out=sys.argv[1:]
b=Path(raw).read_bytes();a=json.loads(b);base='a453647d306163890f8dd5bfd19b4887b6c83c39';tree='eac56d8b78a6d858401ac8dd61fcffed037dc6f1'
assert a['base_commit']['sha']==base and a['base_commit']['commit']['tree']['sha']==tree and a['merge_base_commit']['sha']==base
assert a['behind_by']==0 and a['status'] in ('identical','ahead')
if tip==base:assert a['status']=='identical' and a['ahead_by']==0
else:assert a['status']=='ahead' and a['ahead_by']>0
if a.get('commits') and len(a['commits'])==a['total_commits']:assert a['commits'][-1]['sha']==tip
Path(out).write_text(json.dumps({'source_commit':base,'source_tree':tree,'observed_main':tip,'comparison_sha256':hashlib.sha256(b).hexdigest(),'status':a['status'],'behind_by':0},sort_keys=True,indent=2)+'\n')
PY
}
prove_ancestor initial
# Actual previously successful same repository artifact, read-only built-in token.
# URL is API only, no signed redirects or token emitted.
gh api "repos/penny323mo/valley-crown/actions/artifacts/17824949596" >"$R/donor-meta.json"
gh api "repos/penny323mo/valley-crown/actions/runs/51727967639" >"$R/donor-run.json"
gh api "repos/penny323mo/valley-crown/actions/jobs/159910011906" >"$R/donor-job.json"
python3 - "$R" <<'PY_DONOR'
import json,sys
from pathlib import Path
r=Path(sys.argv[1]);a=json.loads((r/'donor-meta.json').read_bytes());run=json.loads((r/'donor-run.json').read_bytes())
assert a['id']==17824949596 and a['name']=='r049-formation-exact-reference-NOT-PUBLIC' and a['size_in_bytes']==63245554 and a['digest']=='sha256:6857a4f7565e4279a648bed4e6ccdcd3877b9b3374ca9df6dbef2422464da01b' and not a['expired']
assert a['workflow_run']['id']==51727967639 and run['id']==51727967639 and run['status']=='completed' and run['conclusion']=='success'
job=json.loads((r/'donor-job.json').read_bytes());assert job['id']==159910011906 and job['run_id']==51727967639 and job['status']=='completed' and job['conclusion']=='success'
assert a['workflow_run']['head_sha']==run['head_sha']==job['head_sha']=='602f9090d812f1fab84e183eb875cae3ece85043'
PY_DONOR
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 180 --max-filesize 65000000 -H "Authorization: Bearer $GH_TOKEN" 'https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/17824949596/zip' -o "$R/actual-r049-formation-donor.zip"
python3 "$D/qualify.py" donor-proof "$R/actual-r049-formation-donor.zip"
python3 "$D/qualify.py" stage "$SOURCE" "$R/project"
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
python3 "$D/qualify.py" verify-source "$R/project"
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
exact_run fresh-export --headless --path "$R/project" --export-release Web "$R/fresh-official/index.html"
python3 "$D/qualify.py" apply-donor "$R/project" "$R/fresh-official/index.pck" "$R/actual-r049-formation-donor.zip" "$R/cache-application.json"
exact_run export --headless --path "$R/project" --export-release Web "$R/official/index.html"
prove_ancestor final
set +e
python3 "$D/qualify.py" audit "$R/project" "$R/official" "$R/actual-r049-formation-donor.zip" "$R/cache-application.json" "$R/reference" >"$R/reference-audit.log" 2>&1
rc=$?;set -e;cat "$R/reference-audit.log";echo "$rc">"$R/reference-audit.exit";exit "$rc"
