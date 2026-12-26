#!/usr/bin/env bash
# ONLY ephemeral GitHub Actions runner, no deployment, no local Codex.
set -euo pipefail
S="$(cd "$(dirname "$0")/.." && pwd)"; OUT="$1"; test ! -e "$OUT"; mkdir -p "$OUT"/{reference,actual,downloads}
export PYTHONDONTWRITEBYTECODE=1
(cd "$S";sha256sum -c SHA256SUMS)
python3 "$S/ci/verify_source_lock.py"
: "${GH_TOKEN:?Ephemeral GitHub Actions read token required}"
gh api repos/penny323mo/valley-crown/actions/artifacts/17887885695 > "$OUT/reference/artifact-meta.json"
gh api repos/penny323mo/valley-crown/actions/runs/51884758393 > "$OUT/reference/run-meta.json"
gh api repos/penny323mo/valley-crown/actions/jobs/160412227328 > "$OUT/reference/job-meta.json"
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 180 --max-filesize 67347040 -H "Authorization: Bearer $GH_TOKEN" https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/17887885695/zip -o "$OUT/reference/official.zip"
python3 "$S/ci/fetch_exact_official.py" "$OUT/reference"
curl -fsSL --proto '=https' --proto-redir '=https' --retry 2 --max-time 240 --max-filesize 200000000 https://github.com/godotengine/godot-builds/releases/download/4.6.3-stable/Godot_v4.6.3-stable_linux.x86_64.zip -o "$OUT/downloads/godot.zip"
echo "d0bc2113065e481c9c2c2b2c37daa4e8be3fe9e27f0ab9ab0b6096e9a37907f3  $OUT/downloads/godot.zip"|sha256sum -c
G="$OUT/downloads/Godot_v4.6.3-stable_linux.x86_64";unzip -p "$OUT/downloads/godot.zip" Godot_v4.6.3-stable_linux.x86_64 > "$G";chmod +x "$G"
echo "f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3  $G"|sha256sum -c
rm "$OUT/downloads/godot.zip"
export HOME="$OUT/native-home" XDG_DATA_HOME="$OUT/native-home/data" XDG_CONFIG_HOME="$OUT/native-home/config" XDG_CACHE_HOME="$OUT/native-home/cache" LIBGL_ALWAYS_SOFTWARE=1 GODOT_SILENCE_ROOT_WARNING=1 LP_NUM_THREADS=2
mkdir -p "$HOME" "$XDG_DATA_HOME" "$XDG_CONFIG_HOME" "$XDG_CACHE_HOME"
export VC_ARM=new VC_N=4 VC_W=844 VC_SIDE=warden VC_FRAME_DIR="$OUT/actual" VC_OUT="$OUT/actual/receipt.json"
set +e
timeout --kill-after=15 420 xvfb-run -a -s '-screen 0 844x390x24' "$G" --main-pack "$OUT/reference/index.pck" --rendering-method gl_compatibility --audio-driver Dummy --resolution 844x390 --script "$S/fixture/qa_actual.gd" > "$OUT/actual/actual.log" 2>&1
rc=$?
set -e
printf '%s\n' "$rc" > "$OUT/actual/actual.exit"
if [[ "$rc" != 0 ]] || grep -qE 'SCRIPT ERROR|^ERROR:|SHADER ERROR|R163_TIMBER_TERRAIN_CURRENT HOLD' "$OUT/actual/actual.log";then tail -80 "$OUT/actual/actual.log";exit 1;fi
# Exact current hosted pack and source texture provenance. No generated mesh or fake screenshot.
python3 -c 'import sys;assert sys.version_info[:2]==(3,12)' 
python3 -m venv "$OUT/pyenv"
"$OUT/pyenv/bin/python" -m pip install --require-hashes --only-binary=:all: --disable-pip-version-check -r "$S/ci/python-requirements.txt"
"$OUT/pyenv/bin/python" "$S/ci/audit_actual_glb.py" "$OUT/actual" > "$OUT/actual/actual-world-audit.json"
"$OUT/pyenv/bin/python" "$S/ci/extract_exact_pavers.py" "$OUT/reference/index.pck" "$OUT/reference/pack-audit.json" "$OUT/paver" > "$OUT/actual/paver-source-audit.json"
"$OUT/pyenv/bin/python" "$S/ci/bake_visible_terrain.py" "$OUT/actual" "$OUT/actual/terrain" --paver-source "$OUT/paver" --pack-audit "$OUT/reference/pack-audit.json" --size 1024 > "$OUT/actual/terrain-bake.log" 2>&1
# Restore normal ephemeral CI home only after actual Godot process is done.
export HOME="${RUNNER_TEMP}/r166-node-home";mkdir -p "$HOME"
W="$OUT/web";mkdir "$W";cp -a "$S/web/." "$W/"
mkdir -p "$W/public/assets/original" "$W/public/assets/terrain"
cp "$OUT/actual/scene.glb" "$OUT/actual/scene.json" "$OUT/actual/"VCMat_*.gdshader "$W/public/assets/original/"
cp "$OUT/actual/terrain/"*.png "$OUT/actual/terrain/terrain-pbr.json" "$W/public/assets/terrain/"
# Only actual validated inputs; GLB embeds standard surfaces. Source shader bytes independently checked by browser.
(cd "$W"; npm ci --ignore-scripts --no-audit --no-fund; npm run build)
PT="$OUT/browser-tools";mkdir "$PT";printf '{"private":true,"dependencies":{"playwright":"1.58.0"}}\n' > "$PT/package.json"
(cd "$PT"; npm install --ignore-scripts --no-audit --no-fund)
python3 - "$S/ci/browser-tool-pins.json" "$PT/package-lock.json" <<'PY'
import json,sys
p,q=(json.load(open(x)) for x in sys.argv[1:])
for k,v in p.items():
 a=q['packages']['node_modules/'+k];assert a['version']==v['version'] and a['integrity']==v['integrity']
PY
export PLAYWRIGHT_BROWSERS_PATH="$OUT/browser-binaries"
"$PT/node_modules/.bin/playwright" install --with-deps chromium
(cd "$W";npm run preview -- --port 4379 --strictPort > "$OUT/actual/web-server.log" 2>&1) & SERVER=$!
trap 'kill "$SERVER" 2>/dev/null||true;wait "$SERVER" 2>/dev/null||true' EXIT
for _ in $(seq 1 45);do if curl -fsS http://127.0.0.1:4379/assets/original/scene.json >/dev/null;then break;fi;sleep 1;done
curl -fsS http://127.0.0.1:4379/assets/original/scene.json >/dev/null
set +e
timeout --kill-after=15 1080 node "$S/ci/render-broad-matrix.mjs" http://127.0.0.1:4379/ "$OUT/actual/browser" "$PT" > "$OUT/actual/browser-matrix.log" 2>&1
rc=$?
set -e
printf '%s\n' "$rc" > "$OUT/actual/browser-matrix.exit"
tail -80 "$OUT/actual/browser-matrix.log"
exit "$rc"
