#!/usr/bin/env bash
# Ephemeral GitHub Actions runner only, exact immutable prior native actual; no engine/deploy.
set -euo pipefail
S="$(cd "$(dirname "$0")/.." && pwd)"; OUT="$1"; test ! -e "$OUT"; mkdir -p "$OUT"/{prior,actual}
export PYTHONDONTWRITEBYTECODE=1
(cd "$S";sha256sum -c SHA256SUMS)
python3 "$S/ci/verify_source_lock.py"
: "${GH_TOKEN:?Ephemeral GitHub Actions read token required}"
gh api repos/penny323mo/valley-crown/actions/artifacts/17889836174 > "$OUT/prior/artifact-meta.json"
gh api repos/penny323mo/valley-crown/actions/runs/51890848485 > "$OUT/prior/run-meta.json"
gh api repos/penny323mo/valley-crown/actions/jobs/160431684042 > "$OUT/prior/job-meta.json"
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 180 --max-filesize 19859862 -H "Authorization: Bearer $GH_TOKEN" https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/17889836174/zip -o "$OUT/prior/prior.zip"
python3 "$S/ci/fetch_exact_prior_input.py" "$OUT/prior" "$OUT/source" > "$OUT/actual/immutable-source-proof.json"
mkdir "$OUT/actual/source-proof"
cp "$OUT/source/"{world.png,opening.png,actual-world-audit.json,receipt.json,scene.json,paver-source-audit.json} "$OUT/actual/source-proof/"
cp "$OUT/source/terrain/terrain-pbr.json" "$OUT/actual/source-proof/"
export HOME="${RUNNER_TEMP}/r166e-node-home";mkdir -p "$HOME"
W="$OUT/web";mkdir "$W";cp -a "$S/web/." "$W/"
mkdir -p "$W/public/assets/original" "$W/public/assets/terrain"
cp "$OUT/source/scene.glb" "$OUT/source/scene.json" "$OUT/source/"VCMat_*.gdshader "$W/public/assets/original/"
cp "$OUT/source/terrain/"*.png "$OUT/source/terrain/terrain-pbr.json" "$W/public/assets/terrain/"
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
