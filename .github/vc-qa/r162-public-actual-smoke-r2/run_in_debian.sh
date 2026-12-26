#!/bin/bash
set -euo pipefail
test "$(node --version)" = v24.24.0
test "$(dpkg --print-architecture)" = amd64
source /etc/os-release; test "$VERSION_CODENAME" = trixie
apt-get update
apt-get install -y --no-install-recommends ca-certificates curl python3
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
version='156.0.8078.129-1~deb13u1'
fetch() {
 local name="$1" sha="$2" expected="$3" f="$d/$1.deb" uri
 uri="https://deb.debian.org/debian/pool/main/c/chromium/${name}_${version}_amd64.deb"
 # Actual prior public HEAD 200; only these exact retained source package bytes qualify.
 curl --fail --location --proto '=https' --max-time 180 --max-filesize "$expected" "$uri" -o "$f"
 test "$(stat -c %s "$f")" = "$expected"
 printf '%s  %s\n' "$sha" "$f" | sha256sum -c -
}
fetch chromium-common e6f04d70c96c6ed5c7addf57322cb336b4051ca917137658d3f0c27257cabc3c 31678384
fetch chromium-headless-shell c72f52761bf10ef78d98a8d955882686de201aa85eda3f713f75e635dc5c6be4 69372752
apt-get install -y --no-install-recommends "$d/chromium-common.deb" "$d/chromium-headless-shell.deb"
export VC_CHROME=/usr/lib/chromium/chromium-headless-shell
printf '%s  %s\n' 051958040909e20447c5eecd2309516b6004ff2581da5827a8d5d0024f26ce1a "$VC_CHROME" | sha256sum -c -
ldd "$VC_CHROME" | tee /tmp/vc-browser-ldd.txt; ! grep -q 'not found' /tmp/vc-browser-ldd.txt
export PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1
cd /work/qa
npm install --omit=optional --ignore-scripts --no-audit --no-fund --save-exact playwright@1.62.1 playwright-core@1.62.1 pngjs@7.0.0
python3 - <<'PYLOCK'
import json
pins=[json.loads(x) for x in open('npm-public-pins.jsonl')]
lock=json.load(open('package-lock.json'))['packages']
from pathlib import Path
required={'','node_modules/playwright','node_modules/playwright-core','node_modules/pngjs'}
assert len(pins)==4 and required<=set(lock)<=required|{'node_modules/fsevents'}
for p in pins:
 k='node_modules/'+p['name']
 if p.get('optionalOnly'):
  assert p['name']=='fsevents' and not Path(k).exists()
  if k not in lock:continue
  assert lock[k]['optional'] is True and lock[k]['os']==['darwin']
 a=lock[k]
 assert a['version']==p['version'] and a['resolved']==p['dist']['tarball'] and a['integrity']==p['dist']['integrity']
PYLOCK
npm ls --all
# Runtime environment is disclosed. These are distinct hosted runner libraries, not claimed identical to prior native/cloud machine.
mkdir -p /work/environment
cp /tmp/vc-browser-ldd.txt /work/environment/
dpkg-query -W > /work/environment/debian-installed-packages.txt
node --version > /work/environment/node.txt
"$VC_CHROME" --version > /work/environment/chromium.txt
npm ls --all --json > /work/environment/npm-tree.json
cp package-lock.json /work/environment/package-lock.json
cat /etc/os-release > /work/environment/os-release.txt
test "$COUNT" = 2 || test "$COUNT" = 4 || test "$COUNT" = 6
node public_smoke.cjs /work/qa/actual-deployment-pin.json /work/evidence "$COUNT"
