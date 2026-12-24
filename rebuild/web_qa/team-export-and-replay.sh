#!/usr/bin/env bash
# Called only after the common Godot 4.6.3 downloads, pins and asset staging.
# Neither QA-only Web export is copied into the evidence archive or Pages.
set -euo pipefail
work="$1"; engine="$2"; out="$3"; temp="$4"; src="$5"
tools="$(cd "$(dirname "$0")" && pwd)"
site="$temp/team-site"
fifth=0
if git -C "$src" log -1 --format=%B | grep -F '[team-fifth-hint]' >/dev/null; then
  fifth=1
fi
export VC_TEAM_FIFTH_HINT_QA="$fifth"
mkdir -p "$site/clean" "$site/diagnostic" "$temp/team-playwright"
trap 'if [[ -n "${server_pid:-}" ]]; then kill "$server_pid" 2>/dev/null || true; fi' EXIT
python3 - "$work/project.godot" <<'PY'
from pathlib import Path
import sys
p=Path(sys.argv[1])
text=p.read_text()
# Historical launch scene or R007 explicit product launcher. Only
# this disposable legacy QA project is changed; never the source tree.
known=('run/main_scene="res://realm.tscn"','run/main_scene="res://frontier_realm_launch.tscn"')
assert sum(text.count(x) for x in known)==1
assert text.count('run/main_scene=')==1
assert '[autoload]' not in text
old=next(x for x in known if x in text)
p.write_text(text.replace(old,'run/main_scene="res://frontier_team_view.tscn"',1))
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
if [[ "$fifth" == 1 ]]; then
  # A separate PCK preserves the proven standard observer and never
  # lets optional fixture code reach either ordinary export.
  mkdir "$site/fifth"
  cp "$tools/team-fifth-fixture.gd" "$work/team_fifth_fixture.gd"
  printf '\nTeamFifthFixtureQA="*res://team_fifth_fixture.gd"\n' >> "$work/project.godot"
  "$engine" --headless --path "$work" --editor --import --quit 2>&1 | tee "$out/team-fifth-import.log"
  "$engine" --headless --path "$work" --export-release Web "$site/fifth/index.html" 2>&1 | tee "$out/team-fifth-export.log"
  test -s "$site/fifth/index.pck"
  python3 "$tools/isolate-preview.py" "$site/fifth/index.html"
fi
cd "$temp/team-playwright"
cp "$tools/team-replay.cjs" "$tools/team-terminal-local.cjs" .
npm install --no-audit --no-fund playwright@1.56.1
npx playwright install --with-deps chromium
python3 -m http.server 8099 --bind 127.0.0.1 --directory "$site" >"$out/team-http.log" 2>&1 &
server_pid=$!
for _ in {1..30}; do
  if curl -fsS http://127.0.0.1:8099/clean/ >/dev/null; then break; fi
  sleep .2
done
node team-replay.cjs "$out" "$site" 2>&1 | tee "$out/team-replay.log"

# This is a separate non-public candidate. Package only the observer-free
# export and notices after the exact served-byte, isolation and input checks.
candidate="$(dirname "$out")/frontier-team-clean-candidate"
mkdir "$candidate"
mkdir "$candidate/site" "$candidate/site/notices"
cp "$src/art/ASSET-CREDITS.md" "$src/art/LANDSCAPE-CREDITS.md" "$src/art/fort-source.json" "$src/ui/fonts/NOTO-LICENSE.txt" "$candidate/site/notices/"
(
  cd "$tools/notices/godot-4.6.3"
  echo "b0435e3b3e4e55238f05f4b306f30524a1b2e20147810d436eaa554fa6855c80  LICENSE.txt
b3330849267d56ddd3d62a513817506606c2195034411fe05859f0140bff9d8a  COPYRIGHT.txt" | sha256sum --strict --check
  cp LICENSE.txt "$candidate/site/notices/GODOT-LICENSE.txt"
  cp COPYRIGHT.txt "$candidate/site/notices/GODOT-COPYRIGHT.txt"
)
cp "$src/../game/art/action_characters/licenses/"*.txt "$candidate/site/notices/"
python3 - "$site/clean" "$out/team-web-receipt.json" "$candidate" <<'PY_BUNDLE'
from hashlib import sha256
import json, os, re, shutil, sys
from pathlib import Path

clean, receipt_path, candidate = map(Path, sys.argv[1:])
receipt = json.loads(receipt_path.read_text())
assert receipt["sourceCommit"] == os.environ["GITHUB_SHA"]
assert receipt["clean"]["terminal"]["verdict"] == "full natural match and same-size restart"
assert receipt["clean"]["observer"] is False and "no IndexedDB opened" in receipt["clean"]["canary"]
assert sorted(d["players"] for d in receipt["diagnostic"] if d["charged"] == 70 and d["paidBarracksCompleted"]) == [4, 6]
if os.environ["VC_TEAM_FIFTH_HINT_QA"] == "1":
    fifth = receipt["fifth"]
    setup = fifth["setup"]
    assert fifth["debit"] == 70 and fifth["markerPixels"] >= 15
    assert setup["site"] == [49, -3] and setup["sites"] == 4 and setup["enemyAI"] is False
    assert setup["visible"] == setup["mask"] == 19 and setup["stockLeft"] == 0
    assert fifth["afterTicks"] > setup["ticks"]
    for key, label in [("control", "stable-control"), ("marker", "marker"), ("completed", "completed")]:
        assert sha256((receipt_path.parent / ("fifth-team-six-" + label + ".png")).read_bytes()).hexdigest() == fifth["received"][key]
required = {"index.html", "index.js", "index.pck", "index.wasm"}
assert set(receipt["clean"]["files"]) == required
assert required <= {item.name for item in clean.iterdir()}
for item in clean.iterdir():
    assert item.is_file() and not item.is_symlink() and item.stat().st_size > 0
    # The engine also emits a splash image, icon and optional audio worklets.
    assert re.fullmatch(r"index(?:[.][a-z0-9_-]+)*[.](?:html|js|pck|wasm|png)", item.name), item.name
    expect = receipt["clean"]["files"].get(item.name)
    if expect:
        assert sha256(item.read_bytes()).hexdigest() == expect, item.name
    shutil.copyfile(item, candidate / "site" / item.name)
files = {p.relative_to(candidate/"site").as_posix(): sha256(p.read_bytes()).hexdigest()
         for p in sorted((candidate/"site").rglob("*")) if p.is_file()}
(candidate/"candidate.json").write_text(json.dumps({"sourceCommit": receipt["sourceCommit"],
    "status": "internal-only; opening and four-seat terminal verified; publication not verified",
    "files": files}, indent=2)+"\n")
shutil.copyfile(receipt_path, candidate/"team-web-receipt.json")
PY_BUNDLE
