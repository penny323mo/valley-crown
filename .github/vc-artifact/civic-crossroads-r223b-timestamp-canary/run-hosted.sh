#!/usr/bin/env bash
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true && $# == 1 ]]
D="$(cd "$(dirname "$0")" && pwd)"
O="$1"; mkdir -p "$O"
PT="$RUNNER_TEMP/r223b-exact-playwright"; mkdir -p "$PT"
cp "$D/package.json" "$PT/"
(cd "$PT"; npm install --package-lock-only --ignore-scripts --no-audit --no-fund; node - "$D/npm-integrity-pins.json" <<'NODE'
const assert=require('node:assert/strict'),fs=require('node:fs'),p=JSON.parse(fs.readFileSync(process.argv[2])),l=require(process.cwd()+'/package-lock.json');for(const [k,v] of Object.entries(p)){assert.equal(l.packages['node_modules/'+k].version,v.version);assert.equal(l.packages['node_modules/'+k].integrity,v.integrity);}
NODE
npm ci --ignore-scripts --no-audit --no-fund)
export NODE_PATH="$PT/node_modules" PLAYWRIGHT_BROWSERS_PATH="$RUNNER_TEMP/r223b-browser"
bash "$D/ensure_chromium_minimal.sh" "$PT" "$O/launch"
CHROME="$(node -p 'require("playwright").chromium.executablePath()')"
node "$D/actual-timestamp-canary.cjs" "$CHROME" "$O/canary" 2>&1 | tee "$O/actual.log"
