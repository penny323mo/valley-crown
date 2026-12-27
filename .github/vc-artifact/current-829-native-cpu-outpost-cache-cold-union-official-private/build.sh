#!/usr/bin/env bash
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd -P)";R="$1";SOURCE="$2";P="$(cd "$D/../civic-crossroads-current-native-v281-ridge-classifier-private-official" && pwd -P)"
[[ "${GITHUB_ACTIONS:-}" == true && ! -e "$R" ]]
mkdir -p "$R"/{downloads,data/godot/export_templates/4.6.3.stable,config,cache,official,fresh-official}
export XDG_DATA_HOME="$R/data" XDG_CONFIG_HOME="$R/config" XDG_CACHE_HOME="$R/cache" PYTHONDONTWRITEBYTECODE=1
(cd "$D";sha256sum -c SHA256SUMS);(cd "$P";sha256sum -c SHA256SUMS)
test "$(sha256sum "$P/build-ci.sh"|cut -d' ' -f1)" = c1b4f69574cf8147527cfd4ef123f1d7de698abf15c63b73a1473c236f7dbaf2
# Bind exact current actual source parity paid and changed apron independently.
python3 "$D/verify-actual-cpu-native-scopes.py" "$R"
gh api repos/penny323mo/valley-crown/actions/artifacts/17934212451 >"$R/donor-meta.json"
gh api repos/penny323mo/valley-crown/actions/jobs/160794200038 >"$R/donor-job.json"
python3 - "$R" <<'PY'
import pathlib,json,sys
p=pathlib.Path(sys.argv[1]);a=json.loads((p/'donor-meta.json').read_bytes());j=json.loads((p/'donor-job.json').read_bytes())
assert a['id']==17934212451 and a['size_in_bytes']==67483077 and a['digest']=='sha256:9c451855c8952b8f23cc9d0206b36954bb0c5bc0d85b7a338ce666adbd7f2397' and not a['expired'] and a['workflow_run']['head_sha']=='2d2be618d5ff107406390b9fa4d1071a0fe7e1a4' and a['workflow_run']['id']==j['run_id']==52005127563 and j['id']==160794200038 and j['conclusion']=='success'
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
# Exact compiled candidate native ordinary New and same actual prior paid seed Continue.
O="$R/actual-cold-gate-compiled";mkdir "$O"
for mode in new cold; do
 dst="$O/$mode";mkdir -p "$dst" "$O/home-$mode"/{data,config,cache}
 export VC_RIDGE_COLD_MODE="$mode" VC_RIDGE_COLD_SEED="$D/actual-warm-market.transport.json" VC_RIDGE_COLD_RECEIPT="$dst/receipt.json" VC_RIDGE_COLD_PACKET="$dst/packet.json"
 set +e
 XDG_DATA_HOME="$O/home-$mode/data" XDG_CONFIG_HOME="$O/home-$mode/config" XDG_CACHE_HOME="$O/home-$mode/cache" timeout --kill-after=15 900 "$G" --headless --main-pack "$R/official/index.pck" --audio-driver Dummy --resolution 844x390 --script "$D/qa-ridge-cold-seed-observe.gd" >"$dst/actual.log" 2>&1
 rc="$?";set -e;echo "$rc">"$dst/actual.exit";[[ "$rc" == 0 ]] || { tail -80 "$dst/actual.log";exit 1; }
 if grep -Eq '(^|[[:space:]])(ERROR:|SCRIPT ERROR|SHADER ERROR|Parse Error)' "$dst/actual.log";then tail -80 "$dst/actual.log";exit 1;fi
done
python3 - "$O" <<'PY_NATIVE'
import sys,json,hashlib
from pathlib import Path
d=Path(sys.argv[1]);H=lambda b:hashlib.sha256(b).hexdigest();out={}
for mode in ['new','cold']:
 p=d/mode;b=(p/'receipt.json').read_bytes();x=json.loads(b);assert not x['failures'] and x['native_only'] and not x['webgpu_rendered'] and x['actual_first_ridge_eligible'] and x['actual_second_ridge_eligible'] and x['actual_private_native_latch_id']==0
 if mode=='cold':assert x['actual_pure_ready_before_mount'] is False and x['actual_pure_ready_at_mount'] is False and x['actual_pure_publish_ready_after_mount'] is True and x['actual_seed_sha256']=='b648216dfc6d5844850dc2582af94eb4b529b644d354577d7dc856f6af97eaf6'
 else:assert x['actual_pure_publish_ready_after_mount'] is False
 assert H((p/'packet.json').read_bytes())==x['actual_first_packet_sha256']
 out[mode]={'receipt_sha256':H(b),'packet_sha256':x['actual_first_packet_sha256'],'checks':x['checks']}
(d/'compiled-cold-gate-audit.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
PY_NATIVE
# Exact current native direct CPU actual scopes verified; compiled native default route source parity unchanged, actual browser opt-in pending.
python3 "$D/official-guard.py" site "$R/official" "$R/donor.zip" "$R/pack-audit.json" "$R/reference"
