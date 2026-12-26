#!/usr/bin/env bash
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd -P)";R="$1";SOURCE="$2";P="$(cd "$D/../civic-crossroads-current-native-v281-ridge-classifier-private-official" && pwd -P)";N="$(cd "$D/../civic-crossroads-current-live-donor-polearm-native-private" && pwd -P)"
[[ "${GITHUB_ACTIONS:-}" == true && ! -e "$R" ]]
mkdir -p "$R"/{downloads,data/godot/export_templates/4.6.3.stable,config,cache,official,fresh-official}
export XDG_DATA_HOME="$R/data" XDG_CONFIG_HOME="$R/config" XDG_CACHE_HOME="$R/cache" PYTHONDONTWRITEBYTECODE=1
(cd "$D";sha256sum -c SHA256SUMS);(cd "$P";sha256sum -c SHA256SUMS);(cd "$N";sha256sum -c SHA256SUMS)
test "$(sha256sum "$P/build-ci.sh"|cut -d' ' -f1)" = c1b4f69574cf8147527cfd4ef123f1d7de698abf15c63b73a1473c236f7dbaf2
test "$(sha256sum "$N/frontier_v21_crossroads_webgpu_bridge.gd"|cut -d' ' -f1)" = 47b4d093facbdcbc8e01e58ba7a5c8f7212761d2bcba2041578cfb70af572cb6
test ! -e "$D/frontier_v21_crossroads_webgpu_bridge.gd";cp "$N/frontier_v21_crossroads_webgpu_bridge.gd" "$D/"
gh api repos/penny323mo/valley-crown/actions/artifacts/17940885117 >"$R/native-meta.json"
gh api repos/penny323mo/valley-crown/actions/jobs/160844435691 >"$R/native-job.json"
gh api repos/penny323mo/valley-crown/actions/artifacts/17934212451 >"$R/donor-meta.json"
gh api repos/penny323mo/valley-crown/actions/jobs/160794200038 >"$R/donor-job.json"
python3 - "$R" <<'PY'
import sys,json
from pathlib import Path
o=Path(sys.argv[1]);j=lambda n:json.loads((o/n).read_bytes())
a,b=j('native-meta.json'),j('native-job.json');assert a['id']==17940885117 and a['size_in_bytes']==520326 and a['digest']=='sha256:25c188562c6daea4baaa73f6c6d5a5b688caa046b24318c3603d23378e349733' and not a['expired'] and a['workflow_run']['head_sha']=='2a8e4b8cb458a08b238619e671086339a38b0a0d' and a['workflow_run']['id']==b['run_id']==52020792717 and b['id']==160844435691 and b['conclusion']=='success'
a,b=j('donor-meta.json'),j('donor-job.json');assert a['id']==17934212451 and a['size_in_bytes']==67483077 and a['digest']=='sha256:9c451855c8952b8f23cc9d0206b36954bb0c5bc0d85b7a338ce666adbd7f2397' and not a['expired'] and a['workflow_run']['head_sha']=='2d2be618d5ff107406390b9fa4d1071a0fe7e1a4' and a['workflow_run']['id']==b['run_id']==52005127563 and b['id']==160794200038 and b['conclusion']=='success'
PY
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 180 --max-filesize 520326 -H "Authorization: Bearer $GH_TOKEN" https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/17940885117/zip -o "$R/native.zip"
python3 "$D/native-actual-independent.py" "$R/native.zip" >"$R/native-independent-actual.json"
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 300 --max-filesize 67483077 -H "Authorization: Bearer $GH_TOKEN" https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/17934212451/zip -o "$R/donor.zip"
python3 "$D/official-guard.py" donor-proof "$R/donor.zip"
python3 "$D/official-guard.py" stage "$SOURCE" "$R/project"
curl -fSL --proto '=https' --retry 2 --max-time 300 --max-filesize 200000000 https://github.com/godotengine/godot-builds/releases/download/4.6.3-stable/Godot_v4.6.3-stable_linux.x86_64.zip -o "$R/downloads/godot.zip"
curl -fSL --proto '=https' --retry 2 --max-time 600 --max-filesize 2500000000 https://github.com/godotengine/godot-builds/releases/download/4.6.3-stable/Godot_v4.6.3-stable_export_templates.tpz -o "$R/downloads/templates.tpz"
echo "d0bc2113065e481c9c2c2b2c37daa4e8be3fe9e27f0ab9ab0b6096e9a37907f3  $R/downloads/godot.zip"|sha256sum -c
echo "3fbe2c0e2dec9d537ab9ec97bcf8da91dcf23357fc51f67092dd068d839290a8  $R/downloads/templates.tpz"|sha256sum -c
G="$R/downloads/Godot_v4.6.3-stable_linux.x86_64";T="$XDG_DATA_HOME/godot/export_templates/4.6.3.stable/web_nothreads_release.zip"
unzip -p "$R/downloads/godot.zip" Godot_v4.6.3-stable_linux.x86_64 >"$G";unzip -p "$R/downloads/templates.tpz" templates/web_nothreads_release.zip >"$T";chmod +x "$G"
echo "f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3  $G"|sha256sum -c
echo "1446f79dc12f60ce5d244c39fb6628ec298337ca5c4f91a16491feea72aa1bc9  $T"|sha256sum -c
function exact_run() {
 local name="$1";shift;set +e
 timeout --kill-after=20 1000 "$G" "$@" >"$R/$name.log" 2>&1;local rc=$?;set -e;echo "$rc">"$R/$name.exit"
 if [[ "$rc" != 0 ]]||grep -Eq '(^|[[:space:]])(ERROR:|SCRIPT ERROR|SHADER ERROR|Parse Error)' "$R/$name.log";then tail -60 "$R/$name.log";return 1;fi
}
export VC_R159B_UID_CONTRACT="$P/pack-contract.json" VC_R159B_UID_RECEIPT="$R/uid-roundtrip.json"
exact_run exact-uid-roundtrip --headless --path "$R/project" --script "$P/verify_uid_roundtrip.gd"
exact_run import --headless --path "$R/project" --editor --import --quit
python3 "$D/official-guard.py" source-proof "$R/project"
# Exact prior native parser/regression suite, unchanged, on candidate source.
python3 - "$P" "$R" <<'PY'
import sys,hashlib
from pathlib import Path
p,r=map(Path,sys.argv[1:]);b=(p/'build-ci.sh').read_bytes();assert hashlib.sha256(b).hexdigest()=='c1b4f69574cf8147527cfd4ef123f1d7de698abf15c63b73a1473c236f7dbaf2'
s=b.decode();a=s.index('exact_run check-launch ');z=s.index('exact_run fresh-export ',a);(r/'prior-exact-regression-suite.sh').write_text(s[a:z])
PY
(
 D="$P";source "$R/prior-exact-regression-suite.sh"
)
exact_run fresh-export --headless --path "$R/project" --export-release Web "$R/fresh-official/index.html"
python3 "$D/official-guard.py" cache "$R/project" "$R/fresh-official/index.pck" "$R/donor.zip" "$R/cache-application.json"
exact_run export --headless --path "$R/project" --export-release Web "$R/official/index.html"
python3 "$D/official-guard.py" audit "$R/project" "$R/fresh-official/index.pck" "$R/official/index.pck" "$R/donor.zip" "$R/cache-application.json" "$R/pack-audit.json"
# Prior ridge/current outpost scope replay genuine compiled candidate; no source overlay here.
bash "$P/verify-ridge-classifier-replay.sh" "$P" "$R" "$G" compiled
# Actual independent paid both variants against compiled bridge; overlay ONLY test/controller.
mkdir -p "$R/armour-compiled/packer" "$R/armour-compiled/qa" "$R/armour-compiled/actual/"{data,config,cache}
cp "$D/pack-qa-only.gd" "$R/armour-compiled/packer/pack.gd"
cp "$N/project.godot" "$R/armour-compiled/packer/project.godot"
cp "$N/frontier_paid_village_opening.gd" "$R/armour-compiled/qa/"
cp "$D/qa-cleanup.gd" "$R/armour-compiled/qa/qa_paid_village_native_visible.gd"
test "$(sha256sum "$R/armour-compiled/qa/qa_paid_village_native_visible.gd"|cut -d' ' -f1)" = 50bc034b31b49e02b732fb2c3977d7856b236effaf3a28fb7f49229242c22733
exact_run armour-qa-pack --headless --path "$R/armour-compiled/packer" --script "$R/armour-compiled/packer/pack.gd" -- "$R/armour-compiled/qa" "$R/armour-compiled/qa-only.pck"
d="$R/armour-compiled/actual";gdc="$(python3 - "$R/pack-audit.json" <<'PY'
import json,sys
print(json.load(open(sys.argv[1]))['entries']['frontier_v21_crossroads_webgpu_bridge.gdc']['sha256'])
PY
)"
set +e
env HOME="$d" XDG_DATA_HOME="$d/data" XDG_CONFIG_HOME="$d/config" XDG_CACHE_HOME="$d/cache" GODOT_SILENCE_ROOT_WARNING=1 VC_COMPILED_ARMOUR_GDC_SHA="$gdc" VC_ROLE_OVERLAY="$R/armour-compiled/qa-only.pck" VC_ROLE_NATIVE_IDENTITY_DIR="$d" VC_R185_LINEAGE=3 VC_R185_RECEIPT="$d/receipt.json" VC_R210_PRELUDE_PNG="$d/actual-native-before-paid.png" LP_NUM_THREADS=2 timeout --kill-after=20 800 xvfb-run -a -s "-screen 0 1280x720x24 -nolisten tcp" "$G" --main-pack "$R/official/index.pck" --rendering-method gl_compatibility --rendering-driver opengl3 --audio-driver Dummy --resolution 844x390 --script "$D/bootstrap-compiled.gd" >"$d/actual.log" 2>&1
rc=$?;set -e;echo "$rc">"$d/actual.exit";[[ "$rc" = 0 ]] || { tail -50 "$d/actual.log";exit 1; }
if grep -Eq '(^|[[:space:]])(ERROR:|SCRIPT ERROR|SHADER ERROR|Parse Error)' "$d/actual.log";then tail -60 "$d/actual.log";exit 1;fi
python3 "$D/audit-compiled-native.py" "$d" >"$R/armour-compiled/compiled-independent.json"
python3 "$D/official-guard.py" site "$R/official" "$R/donor.zip" "$R/pack-audit.json" "$R/reference"
