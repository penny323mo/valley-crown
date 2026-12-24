#!/usr/bin/env bash
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd)";cd "$D"
R="$1"
[[ ! -e "$R" ]]
mkdir -p "$R"/{downloads,data/godot/export_templates/4.6.3.stable,config,cache,official,fresh-official}
export XDG_DATA_HOME="$R/data" XDG_CONFIG_HOME="$R/config" XDG_CACHE_HOME="$R/cache"
export PYTHONDONTWRITEBYTECODE=1
GIT_TERMINAL_PROMPT=0 git init -q "$R/source"
git -C "$R/source" remote add origin https://github.com/penny323mo/valley-crown.git
# Continuous Main may legitimately advance; require the exact pinned
# release to be an ancestor of the actual current official Main, not
# equal to its latest ref. Two independent sampled checks surround build.
function prove_ancestor() {
  local phase="$1"
  local tip="$(git -C "$R/source" ls-remote origin refs/heads/main|cut -f1)"
  [[ "$tip" =~ ^[0-9a-f]{40}$ ]]
  # Built-in ephemeral same-repository token, contents:read only.
  # Do not follow redirects or write credential material. Public commit
  # IDs and sanitized status are the only diagnostic output.
  test -n "${GH_TOKEN:-}" || { echo "MAIN_COMPARE missing same-repo read token"; return 1; }
  local response="$R/main-compare-$phase.json" status rc
  echo "MAIN_COMPARE phase=$phase sampled_main=$tip"
  set +e
  status="$(curl -sS --proto '=https' --max-time 90 -H 'Accept: application/vnd.github+json' \
    -H "Authorization: Bearer $GH_TOKEN" \
    "https://api.github.com/repos/penny323mo/valley-crown/compare/cd02ce64d6d4cffb9d6417deed6943f41a5c812f...$tip" \
    --write-out '%{http_code}' -o "$response")"
  rc=$?
  set -e
  if [[ "$rc" != 0 || "$status" != 200 ]]; then
    python3 - "$phase" "$tip" "$rc" "$status" "$response" "$R/main-ancestry-$phase-failure.json" <<'PY_STATUS'
import hashlib,json,pathlib,re,sys
phase,tip,rc,status,raw,out=sys.argv[1:]
p=pathlib.Path(raw);data=p.read_bytes() if p.is_file() else b''
try:message=str(json.loads(data).get('message','')).lower()
except Exception:message=''
category=('rate_limit' if 'rate limit' in message else 'forbidden' if status=='403' else 'not_found' if status=='404' else 'transport_or_http_failure')
record={'phase':phase,'sampled_main':tip,'curl_exit':int(rc),'http_status':status if re.fullmatch(r'[0-9]{3}',status) else 'unknown','category':category,'response_sha256':hashlib.sha256(data).hexdigest(),'response_bytes':len(data)}
pathlib.Path(out).write_text(json.dumps(record,sort_keys=True,indent=2)+'\n')
if p.is_file():p.unlink() # discard only this ephemeral failed response; never print raw body
print('MAIN_COMPARE_FAILURE',json.dumps(record,sort_keys=True))
PY_STATUS
    return 1
  fi
  echo "MAIN_COMPARE phase=$phase HTTP=$status"
  python3 "$D/verify-ancestor.py" "$tip" "$response" "$R/main-ancestry-$phase.json"
}
python3 "$D/validate-approved-pin.py"
prove_ancestor initial
git -C "$R/source" fetch --no-tags --depth=1 origin cd02ce64d6d4cffb9d6417deed6943f41a5c812f
git -C "$R/source" update-ref HEAD cd02ce64d6d4cffb9d6417deed6943f41a5c812f
python3 "$D/verify-build.py" stage "$R/source" "$R/project"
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
  if [[ "$rc" != 0 ]]||grep -Eq '(^|[[:space:]])(ERROR:|SCRIPT ERROR|SHADER ERROR|Parse Error)' "$R/$name.log";then
    tail -60 "$R/$name.log";return 1
  fi
}
exact_run import --headless --path "$R/project" --editor --import --quit
python3 "$D/verify-build.py" verify-source "$R/project"
exact_run check-only --headless --path "$R/project" --check-only --script res://frontier_realm_launch.gd
exact_run check-roster --headless --path "$R/project" --check-only --script res://frontier_v9_pocket_title_hero_parent_exit_view.gd
exact_run check-guarded --headless --path "$R/project" --check-only --script res://frontier_v9_pocket_guarded_player_view.gd
exact_run check-flag --headless --path "$R/project" --check-only --script res://frontier_v9_pocket_player_save_view.gd
# First official export from fully fresh source/import. Its raw PCK is
# retained separately; not the candidate.
exact_run fresh-export --headless --path "$R/project" --export-release Web "$R/fresh-official/index.html"
python3 "$D/materialize-cache.py" "$R/prior-generated-scenes.zip"
python3 "$D/ci_apply_cache.py" "$R" "$D" "$R/prior-generated-scenes.zip" >"$R/cache-application.log" 2>&1
cat "$R/cache-application.log"
# Second official export, reusing only exact pinned prior 32 generated scene
# files. No arbitrary scene byte patch or reference tolerance.
exact_run export --headless --path "$R/project" --export-release Web "$R/official/index.html"
prove_ancestor final
set +e
python3 "$D/verify-build.py" audit "$R/project" "$R/official" "$R/candidate" >"$R/strict-audit.log" 2>&1
audit_rc=$?
set -e
cat "$R/strict-audit.log"
printf '%s\n' "$audit_rc" >"$R/strict-audit.exit"
exit "$audit_rc"
