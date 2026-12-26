#!/usr/bin/env bash
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true && $# == 2 ]]
PT="$1";OUT="$2"
test -n "${NODE_PATH:-}" && test -n "${PLAYWRIGHT_BROWSERS_PATH:-}"
mkdir -p "$OUT"
# Exact package integrity prevalidated by parent run-hosted.sh. Use full binary
# with explicit executablePath (headless shell never used by real runner).
"$PT/node_modules/.bin/playwright" install chromium --no-shell
CHROME="$(node -p 'require("playwright").chromium.executablePath()')";test -x "$CHROME"
sha256sum "$CHROME" > "$OUT/chromium.sha256"
# Audit actual dynamic link dependencies rather than generic apt upgrades.
audit_linkage(){
 : > "$OUT/actual-ldd.txt"
 for f in "$CHROME" "$(dirname "$CHROME")"/libEGL.so "$(dirname "$CHROME")"/libGLESv2.so "$(dirname "$CHROME")"/libvk_swiftshader.so; do
  [[ -f "$f" ]] || continue
  printf '\n%s\n' "$f" >>"$OUT/actual-ldd.txt"
  ldd "$f" >>"$OUT/actual-ldd.txt"
 done
 awk '/=> not found/{print $1}' "$OUT/actual-ldd.txt" | sort -u >"$OUT/missing-so.txt"
}
audit_linkage
cp "$OUT/missing-so.txt" "$OUT/initial-missing-so.txt"
# Pin mapping to exact installed playwright-core nativeDeps for Ubuntu24.04 x64.
# Never arbitrary install or blanket upgrade; unknown dependency fails closed.
source /etc/os-release
[[ "$ID" == ubuntu && "$VERSION_ID" == 24.04 && "$(uname -m)" == x86_64 ]]
node - "$PT" "$OUT" <<'NODE'
const fs=require('fs'),path=require('path'),assert=require('assert/strict');
const pt=process.argv[2],out=process.argv[3],f=path.join(pt,'node_modules/playwright-core/lib/server/registry/nativeDeps.js'),deps=require(f).deps;
const missing=fs.readFileSync(path.join(out,'missing-so.txt'),'utf8').trim().split(/\n/).filter(Boolean);
assert(deps['ubuntu24.04-x64']?.lib2package);
const map=deps['ubuntu24.04-x64'].lib2package,selected=missing.map(lib=>{assert(map[lib],"Unmapped actual Chromium SO: "+lib);assert(/^[a-z0-9][a-z0-9+.-]+$/.test(map[lib]));return map[lib];});
fs.writeFileSync(path.join(out,'actual-install-only-mapped.txt'),[...new Set(selected)].join('\n')+(selected.length?'\n':''));
NODE
# New DOM console needs genuine CJK glyphs; native Godot embeds its own fonts.
if [[ -z "$(fc-list :lang=zh-tw family | sed -n '1p')" ]]; then echo fonts-wqy-zenhei >>"$OUT/actual-install-only-mapped.txt"; fi
mapfile -t pkgs < <(sort -u "$OUT/actual-install-only-mapped.txt")
if (( "${#pkgs[@]}" )); then
 # No apt update or upgrades unless separately justified by actual failed index.
 sudo apt-get install -y --no-install-recommends --no-upgrade "${pkgs[@]}" 2>&1 | tee "$OUT/install-missing.log"
fi
audit_linkage;test ! -s "$OUT/missing-so.txt"
test -n "$(fc-list :lang=zh-tw family | sed -n '1p')"
fc-match :lang=zh-tw >"$OUT/actual-cjk-font.txt"
# Real launch preflight, same full executable and flags as actual game. It
# doesn't prove gameplay or claim hardware WebGPU. Actual game test stays strict.
node - "$CHROME" "$OUT" <<'NODE'
const {chromium}=require('playwright'),fs=require('fs'),assert=require('assert/strict');
(async()=>{const browser=await chromium.launch({executablePath:process.argv[2],channel:'chromium',headless:true,args:['--enable-unsafe-webgpu','--enable-unsafe-swiftshader','--use-angle=swiftshader','--no-sandbox','--disable-dev-shm-usage']});try{const page=await browser.newPage();const v=await page.evaluate(()=>({webgl2:!!document.createElement('canvas').getContext('webgl2'),userAgent:navigator.userAgent}));fs.writeFileSync(process.argv[3]+'/actual-launch-preflight.json',JSON.stringify({...v,browserVersion:browser.version(),gameplay:false,public:false},null,2)+'\n');assert(v.webgl2);}finally{await browser.close()}})().catch(e=>{console.error(e);process.exitCode=1});
NODE
