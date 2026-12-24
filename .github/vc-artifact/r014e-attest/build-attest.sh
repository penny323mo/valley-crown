#!/usr/bin/env bash
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd)"
BASE="$(dirname "$D")/r014e"
R="$1";test ! -e "$R";mkdir -p "$R/artifacts" "$R/meta" "$R/downloads"
test -n "${GH_TOKEN:-}"
# Never log credential material or archive redirect URLs.
api() {
 curl -fsS --proto '=https' --max-time 90 -H 'Accept: application/vnd.github+json' -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/penny323mo/valley-crown/$1" -o "$2"
}
api actions/runs/51681968615 "$R/meta/run.json"
api actions/jobs/159759346093 "$R/meta/job.json"
for id in 17807830252 17806867240 17805854398; do api "actions/artifacts/$id" "$R/meta/$id.json";done
python3 "$D/verify-origin.py" "$R/meta"
for id in 17807830252 17806867240 17805854398; do
 curl -fsSL --proto '=https' --proto-redir '=https' --max-time 180 --max-filesize 100000000 -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/$id/zip" -o "$R/artifacts/$id.zip"
done
echo "7a9883c4fb2d5109cfb54614c21814d477664b9cc2f84f4b3534453b1264d33e  $R/artifacts/17807830252.zip" | sha256sum -c
echo "8ee4a076269061d6546065409cbb120e8ca992b401ddc40d0d300c1b7c0290e6  $R/artifacts/17806867240.zip" | sha256sum -c
echo "69a561f3d5f20179a21b0dbd6f9687dd408fbba48b3e9698bdc16354e0fb1fea  $R/artifacts/17805854398.zip" | sha256sum -c
# Actual immutable source pinned separately from latest checkout/approval.
GIT_TERMINAL_PROMPT=0 git init -q "$R/source"
git -C "$R/source" remote add origin https://github.com/penny323mo/valley-crown.git
git -C "$R/source" fetch --no-tags --depth=1 origin 4d13807fed986363512cb03bf8ca315501613791
git -C "$R/source" update-ref HEAD 4d13807fed986363512cb03bf8ca315501613791
python3 "$BASE/verify-build.py" stage "$R/source" "$R/project"
# Same official pinned template as prior exact CI, no fresh engine/export.
curl -fSL --proto '=https' --retry 2 --max-time 600 --max-filesize 2500000000 https://github.com/godotengine/godot-builds/releases/download/4.6.3-stable/Godot_v4.6.3-stable_export_templates.tpz -o "$R/downloads/templates.tpz"
echo "3fbe2c0e2dec9d537ab9ec97bcf8da91dcf23357fc51f67092dd068d839290a8  $R/downloads/templates.tpz"|sha256sum -c
unzip -p "$R/downloads/templates.tpz" templates/web_nothreads_release.zip >"$R/downloads/web_nothreads_release.zip"
echo "1446f79dc12f60ce5d244c39fb6628ec298337ca5c4f91a16491feea72aa1bc9  $R/downloads/web_nothreads_release.zip"|sha256sum -c
python3 "$D/attest.py" "$BASE" "$R/artifacts" "$R/project" "$R/downloads/web_nothreads_release.zip" "$R/candidate"
