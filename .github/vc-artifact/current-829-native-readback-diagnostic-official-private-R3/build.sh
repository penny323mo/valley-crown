#!/usr/bin/env bash
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd -P)";R="$1";SOURCE="$2";P="$(cd "$D/../civic-crossroads-current-native-v281-ridge-classifier-private-official" && pwd -P)"
[[ "${GITHUB_ACTIONS:-}" == true && ! -e "$R" ]]
mkdir -p "$R"/{downloads,data/godot/export_templates/4.6.3.stable,config,cache,official,fresh-official}
export XDG_DATA_HOME="$R/data" XDG_CONFIG_HOME="$R/config" XDG_CACHE_HOME="$R/cache" PYTHONDONTWRITEBYTECODE=1
(cd "$D";sha256sum -c SHA256SUMS);(cd "$P";sha256sum -c SHA256SUMS)
test "$(sha256sum "$P/build-ci.sh"|cut -d' ' -f1)" = c1b4f69574cf8147527cfd4ef123f1d7de698abf15c63b73a1473c236f7dbaf2
# Prior exact native source already compiled and all 287 execution exits
# passed; aggregate held only after final-site row-kind serialization.
gh api repos/penny323mo/valley-crown/actions/artifacts/17946285281 >"$R/prior-official-r2-hold-meta.json"
gh api repos/penny323mo/valley-crown/actions/jobs/160886900236 >"$R/prior-official-r2-hold-job.json"
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 180 --max-filesize 161975 -H "Authorization: Bearer $GH_TOKEN" https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/17946285281/zip -o "$R/prior-official-r2-hold.zip"
python3 - "$R" <<'PY'
import pathlib,zipfile,io,json,re,hashlib,sys
p=pathlib.Path(sys.argv[1]);H=lambda b:hashlib.sha256(b).hexdigest()
a=json.loads((p/'prior-official-r2-hold-meta.json').read_bytes());j=json.loads((p/'prior-official-r2-hold-job.json').read_bytes())
assert a['id']==17946285281 and a['workflow_run']['head_sha']=='738d0c2b9aa4b8a5aafb64a89e44a26b7ed5ba29' and a['workflow_run']['id']==j['run_id']==52033983549 and j['id']==160886900236 and j['conclusion']=='failure'
b=(p/'prior-official-r2-hold.zip').read_bytes();assert len(b)==161975 and H(b)=='88d1d1f154f6f25d6e22c7839a618fa253a67713099b6176c0e762b31000810f'
with zipfile.ZipFile(io.BytesIO(b)) as z:
 assert z.testzip() is None
 ex=[n for n in z.namelist() if n.endswith('.exit')];assert len(ex)==287 and all(z.read(n).strip()==b'0' for n in ex)
 assert not any(re.search(r'(^|\s)(ERROR:|SCRIPT ERROR|SHADER ERROR|Parse Error)',line) for n in z.namelist() if n.endswith('.log') for line in z.read(n).decode(errors='replace').splitlines())
 p0=z.read('actual-ridge-compiled-replay/actual-replay-independent-audit.json');assert len(p0)==7204 and H(p0)=='c52efe894705df06ce9ce88afb0857c9aebf5a01aa7dfac5ba601ebd8e4a2d87' and json.loads(p0)['actual_all_package_native_source_scope']
PY
gh api repos/penny323mo/valley-crown/actions/artifacts/17943918877 >"$R/prior-profile-meta.json"
gh api repos/penny323mo/valley-crown/actions/jobs/160875403215 >"$R/prior-profile-job.json"
gh api repos/penny323mo/valley-crown/actions/artifacts/17934212451 >"$R/donor-meta.json"
gh api repos/penny323mo/valley-crown/actions/jobs/160794200038 >"$R/donor-job.json"
python3 - "$R" <<'PY'
import sys,json
from pathlib import Path
o=Path(sys.argv[1]);j=lambda n:json.loads((o/n).read_bytes())
a,b=j('prior-profile-meta.json'),j('prior-profile-job.json');assert a['id']==17943918877 and a['size_in_bytes']==1296906 and a['digest']=='sha256:c25e011aa753eabed7276909c6c813c7e20da26585e696e705ba7e91189d253e' and not a['expired'] and a['workflow_run']['head_sha']=='5ef970e20e6530f9105a8ebf53fa4ca95ee7f3ac' and b['id']==160875403215 and b['run_id']==52030459613 and b['conclusion']=='success'
a,b=j('donor-meta.json'),j('donor-job.json');assert a['id']==17934212451 and a['size_in_bytes']==67483077 and a['digest']=='sha256:9c451855c8952b8f23cc9d0206b36954bb0c5bc0d85b7a338ce666adbd7f2397' and not a['expired'] and a['workflow_run']['head_sha']=='2d2be618d5ff107406390b9fa4d1071a0fe7e1a4' and b['id']==160794200038 and b['conclusion']=='success'
PY
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 180 --max-filesize 1296906 -H "Authorization: Bearer $GH_TOKEN" https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/17943918877/zip -o "$R/prior-profile.zip"
python3 - "$R/prior-profile.zip" <<'PY'
import pathlib,zipfile,json,hashlib,io,sys
b=pathlib.Path(sys.argv[1]).read_bytes();H=lambda x:hashlib.sha256(x).hexdigest()
assert len(b)==1296906 and H(b)=='c25e011aa753eabed7276909c6c813c7e20da26585e696e705ba7e91189d253e'
with zipfile.ZipFile(io.BytesIO(b)) as z:
 assert z.testzip() is None
 root='integrated-727-source-art-single-windows/actual-stage-profile/actual/'
 r=z.read(root+'receipt.json');a=z.read(root+'actual-profile-stage-analysis.json')
 assert len(r)==549711 and H(r)=='cf916a942c46937fd97521eb0b5a0ad2acccf1e0cb1c1b2359e0943efde816c5'
 assert len(a)==57335 and H(a)=='71b2e2304bb4d33d245c74a8f3bd026e2e4a23cacf2c3cac22f9afcdd3d2af1b'
 assert json.loads(r)['complete'] is True and z.read('integrated-727-source-art-single-windows/actual-stage-profile/actual.exit').strip()==b'0'
PY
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
# Observational source only: original actual compiled native current-scope replay above; no new live getter attribution until signed browser.
python3 "$D/official-guard.py" site "$R/official" "$R/donor.zip" "$R/pack-audit.json" "$R/reference"
