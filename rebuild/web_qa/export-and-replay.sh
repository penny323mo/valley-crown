#!/usr/bin/env bash
# Run on an isolated Linux GitHub-hosted runner. No deploy, no secrets.
set -euo pipefail
tool_dir="$(cd "$(dirname "$0")" && pwd)"
src="$(realpath "$1")"
out="$(realpath -m "$2")"
temp="$(mktemp -d)"
trap 'rm -rf "$temp"; if [[ -n "${server_pid:-}" ]]; then kill "$server_pid" 2>/dev/null || true; fi' EXIT
mkdir -p "$out" "$temp/project" "$temp/data/godot/export_templates/4.6.3.stable"
export XDG_CACHE_HOME="$temp/cache" XDG_DATA_HOME="$temp/data" XDG_CONFIG_HOME="$temp/config"
rsync -a --exclude=.godot --exclude=dist "$src/" "$temp/project/"
work="$temp/project"
engine_name="Godot_v4.6.3-stable_linux.x86_64"
base="https://github.com/godotengine/godot/releases/download/4.6.3-stable"
curl --fail --location --retry 2 --max-time 180 "$base/$engine_name.zip" -o "$temp/engine.zip"
unzip -q "$temp/engine.zip" -d "$temp"
engine="$temp/$engine_name"
echo "f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3  $engine"|sha256sum --strict --check
archive="${VC_VERIFIED_TEMPLATE_ARCHIVE:-$temp/templates.tpz}"
if [[ ! -f "$archive" ]]; then
  curl --fail --location --retry 2 --max-time 360 "$base/Godot_v4.6.3-stable_export_templates.tpz" -o "$archive"
fi
test "$(wc -c <"$archive")" -eq 1255918323
echo "3fbe2c0e2dec9d537ab9ec97bcf8da91dcf23357fc51f67092dd068d839290a8  $archive"|sha256sum --strict --check
tpl="$temp/data/godot/export_templates/4.6.3.stable/web_nothreads_release.zip"
unzip -p "$archive" templates/web_nothreads_release.zip >"$tpl"
echo "1446f79dc12f60ce5d244c39fb6628ec298337ca5c4f91a16491feea72aa1bc9  $tpl"|sha256sum --strict --check
debug_tpl="${tpl%release.zip}debug.zip"
unzip -p "$archive" templates/web_nothreads_debug.zip >"$debug_tpl"
test -s "$debug_tpl"
cp "$tool_dir/export_presets.cfg" "$work/"
if [[ -e "$work/tools/pull_fort.py" ]]; then /usr/bin/python3 "$work/tools/pull_fort.py"; fi
if [[ -e "$work/tools/pull_settlement.py" ]]; then /usr/bin/python3 "$work/tools/pull_settlement.py" "$work/art/settlement"; fi
if [[ -e "$work/tools/stage_landscape.py" ]]; then /usr/bin/python3 "$work/tools/stage_landscape.py" "$work/art/landscape"; fi
if [[ -e "$work/tools/subset_frontier_fonts.py" ]]; then /usr/bin/python3 "$work/tools/subset_frontier_fonts.py"; fi
if [[ -f "$tool_dir/stage-latest.sh" ]]; then bash "$tool_dir/stage-latest.sh" "$work" "$src"; fi
if [[ -n "${VC_MSAA_PROBE:-}" ]]; then
  probe="$tool_dir/../../tools/frontier-msaa"
  if [[ "$VC_MSAA_PROBE" == web ]]; then
    mkdir "$temp/chromium"; cd "$temp/chromium"
    npm install --no-audit --no-fund playwright@1.56.1
    npx playwright install --with-deps chromium
    export NODE_PATH="$temp/chromium/node_modules"
  fi
  bash "$probe/run-isolated.sh" "$VC_MSAA_PROBE" "$work" "$engine" "$out"
  exit 0
fi
if [[ "${VC_TEAM_WEB_QA:-0}" == 1 ]]; then
  bash "$tool_dir/team-export-and-replay.sh" "$work" "$engine" "$out" "$temp" "$src"
  exit 0
fi
mkdir "$out/production" "$temp/qa"
"$engine" --headless --path "$work" --editor --import --quit 2>&1|tee "$out/import.log"
"$engine" --headless --path "$work" --export-release Web "$out/production/index.html" 2>&1 | tee "$out/export.log"
test -s "$out/production/index.pck"
# The rebuilt preview shares a Pages origin with the live game. Do not mount
# Godot's default /userfs, even for an application that doesn't explicitly save.
python3 "$tool_dir/isolate-preview.py" "$out/production/index.html"
mkdir -p "$out/production/notices"
cp "$src/art/ASSET-CREDITS.md" "$src/art/LANDSCAPE-CREDITS.md" "$src/art/fort-source.json" "$src/ui/fonts/NOTO-LICENSE.txt" "$out/production/notices/"
(
  cd "$tool_dir/notices/godot-4.6.3"
  echo "b0435e3b3e4e55238f05f4b306f30524a1b2e20147810d436eaa554fa6855c80  LICENSE.txt
b3330849267d56ddd3d62a513817506606c2195034411fe05859f0140bff9d8a  COPYRIGHT.txt" | sha256sum --strict --check
  cp LICENSE.txt "$out/production/notices/GODOT-LICENSE.txt"
  cp COPYRIGHT.txt "$out/production/notices/GODOT-COPYRIGHT.txt"
)
cp "$src/../game/art/action_characters/licenses/"*.txt "$out/production/notices/"
# Keep the observer strictly separate from published export bytes.
# The preserved legacy Realm diagnostic replays target realm.tscn and
# observe fields on SceneTree.current_scene. Product export above remains
# untouched; only this disposable diagnostic project is routed to legacy.
python3 - "$work/project.godot" <<'PYLEGACY'
from pathlib import Path
import sys
p=Path(sys.argv[1]);text=p.read_text()
legacy='run/main_scene="res://realm.tscn"'
launcher='run/main_scene="res://frontier_realm_launch.tscn"'
assert text.count(legacy)+text.count(launcher)==1
assert text.count('run/main_scene=')==1
if launcher in text:p.write_text(text.replace(launcher,legacy,1))
PYLEGACY
observer=web_observer.gd
if [[ "${FRONTIER_PARALLEL_HUD:-0}" == 1 ]]; then observer=parallel-observer.gd; fi
if [[ "${VC_REALM_FOOTPRINT_QA:-0}" == 1 ]]; then
  test "${FRONTIER_PARALLEL_HUD:-0}" != 1
  observer=realm-footprint-observer.gd
fi
cp "$tool_dir/$observer" "$work/web_observer.gd"
if grep -q '^\[autoload\]' "$work/project.godot"; then
 sed -i '/^\[autoload\]/a FrontierQA="*res://web_observer.gd"' "$work/project.godot"
else
 printf '\n[autoload]\nFrontierQA="*res://web_observer.gd"\n' >>"$work/project.godot"
fi
"$engine" --headless --path "$work" --editor --import --quit 2>&1|tee "$out/import-qa.log"
"$engine" --headless --path "$work" --export-release Web "$temp/qa/index.html" 2>&1|tee "$out/export-qa.log"
test -s "$temp/qa/index.pck"
if [[ "${VC_REALM_FOOTPRINT_QA:-0}" == 1 ]]; then
  python3 "$tool_dir/isolate-preview.py" "$temp/qa/index.html"
fi
cd "$temp"
cp "$tool_dir/replay.cjs" "$tool_dir/production-smoke.cjs" "$tool_dir/parallel-training.cjs" .
if [[ "${VC_REALM_FOOTPRINT_QA:-0}" == 1 ]]; then cp "$tool_dir/realm-footprint-replay.cjs" .; fi
npm install --no-audit --no-fund playwright@1.56.1
npx playwright install --with-deps chromium
ln -s "$out/production" "$temp/qa/production-exact"
python3 -m http.server 8080 --bind 127.0.0.1 --directory "$temp/qa" >"$out/http.log" 2>&1 &
server_pid=$!
for _ in {1..30}; do curl -fsS http://127.0.0.1:8080/ >/dev/null&&break; sleep .2; done
node production-smoke.cjs "$out/production" 2>&1 | tee "$out/production-smoke.log" || { cp frontier-production-*.png "$out/" 2>/dev/null || true; exit 1; }
if [[ "${FRONTIER_PARALLEL_HUD:-0}" == 1 ]]; then
  node parallel-training.cjs 2>&1 | tee "$out/parallel-training.log" || { cp frontier-*.png "$out/" 2>/dev/null || true; exit 1; }
  cp frontier-parallel-training-proof.json "$out/"
elif [[ "${VC_REALM_FOOTPRINT_QA:-0}" == 1 ]]; then
  timeout 495s node realm-footprint-replay.cjs 2>&1 | tee "$out/realm-footprint-replay.log" || { cp frontier-*.png "$out/" 2>/dev/null || true; exit 1; }
  cp frontier-footprint-proof.json "$out/"
  if [[ "${VC_REALM_CURRENT_CLEAN:-0}" == 1 ]]; then cp frontier-footprint-guide.json "$out/"; fi
else
  node replay.cjs 2>&1 | tee "$out/replay.log" || { cp frontier-*.png "$out/" 2>/dev/null || true; exit 1; }
fi
cp frontier-*.png "$out/"
if [[ "${VC_REALM_CURRENT_CLEAN:-0}" == 1 ]]; then
  test "${VC_REALM_FOOTPRINT_QA:-0}" = 1
  cp "$tool_dir/realm-current-footprint-production.cjs" .
  # Generate a distinct current-source runner from the calibrated frozen test
  # using a checked transform. The historical script remains untouched.
  python3 "$tool_dir/realm-current-terminal.py" "$tool_dir/realm-clean-terminal.cjs" "$out" "$temp"
  timeout 700s node realm-current-footprint-production.cjs "$out" | tee "$out/clean-footprint.log"
  timeout 1440s node realm-current-terminal.cjs realm-current-exact-input.zip "$out" | tee "$out/clean-terminal.log"
  python3 "$tool_dir/realm-current-terminal.py" --verify "$out" "$temp"
fi
