#!/usr/bin/env bash
# Called only after the common Godot 4.6.3 downloads, pins and asset staging.
# Neither QA-only Web export is copied into the evidence archive or Pages.
set -euo pipefail
work="$1"; engine="$2"; out="$3"; temp="$4"
tools="$(cd "$(dirname "$0")" && pwd)"
site="$temp/team-site"
mkdir -p "$site/clean" "$site/diagnostic" "$temp/team-playwright"
trap 'if [[ -n "${server_pid:-}" ]]; then kill "$server_pid" 2>/dev/null || true; fi' EXIT
python3 - "$work/project.godot" <<'PY'
from pathlib import Path
import sys
p=Path(sys.argv[1])
text=p.read_text()
old='run/main_scene="res://realm.tscn"'
assert text.count(old)==1
assert '[autoload]' not in text
p.write_text(text.replace(old,'run/main_scene="res://frontier_team_view.tscn"'))
PY
"$engine" --headless --path "$work" --editor --import --quit 2>&1 | tee "$out/team-import.log"
"$engine" --headless --path "$work" --export-release Web "$site/clean/index.html" 2>&1 | tee "$out/team-clean-export.log"
test -s "$site/clean/index.pck"
cp "$tools/team-observer.gd" "$work/team_observer.gd"
printf '\n[autoload]\nTeamWebQA="*res://team_observer.gd"\n' >> "$work/project.godot"
"$engine" --headless --path "$work" --editor --import --quit 2>&1 | tee "$out/team-diagnostic-import.log"
"$engine" --headless --path "$work" --export-release Web "$site/diagnostic/index.html" 2>&1 | tee "$out/team-diagnostic-export.log"
test -s "$site/diagnostic/index.pck"
for target in clean diagnostic; do python3 "$tools/isolate-preview.py" "$site/$target/index.html"; done
cd "$temp/team-playwright"
cp "$tools/team-replay.cjs" .
npm install --no-audit --no-fund playwright@1.56.1
npx playwright install --with-deps chromium
python3 -m http.server 8099 --bind 127.0.0.1 --directory "$site" >"$out/team-http.log" 2>&1 &
server_pid=$!
for _ in {1..30}; do
  if curl -fsS http://127.0.0.1:8099/clean/ >/dev/null; then break; fi
  sleep .2
done
node team-replay.cjs "$out" "$site" 2>&1 | tee "$out/team-replay.log"
