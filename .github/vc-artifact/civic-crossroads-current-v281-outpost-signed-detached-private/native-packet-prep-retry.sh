#!/usr/bin/env bash
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true && "$RUNNER_OS" == Linux && $# == 1 ]]
D="$(cd "$(dirname "$0")" && pwd -P)";O="$1";test ! -e "$O";mkdir -p "$O"
(cd "$D";sha256sum -c SHA256SUMS)
: "${GH_TOKEN:?read-only authorized native artifact token}"
read -r aid rid jid size sha head < <(python3 - "$D/official-v281-pin.json" <<'PY'
import json,sys
from pathlib import Path
p=json.loads(Path(sys.argv[1]).read_bytes());assert p['actual_independent_artifact_pass'] and not p['public'] and not p['actual_browser_qualified']
print(p['actual_reference_artifact'],p['actual_reference_run_id'],p['actual_reference_job_id'],p['actual_reference_outer']['bytes'],p['actual_reference_outer']['sha256'],p['actual_reference_source_commit'])
PY
)
gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/$aid" >"$O/native-meta.json"
gh api "repos/$GITHUB_REPOSITORY/actions/jobs/$jid" >"$O/native-job.json"
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 300 --max-filesize "$size" -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/$GITHUB_REPOSITORY/actions/artifacts/$aid/zip" -o "$O/native.zip"
python3 - "$D" "$O" <<'PY'
from pathlib import Path
import json,hashlib,zipfile,io,sys
d,o=map(Path,sys.argv[1:]);J=lambda x:json.loads(x.read_bytes());H=lambda x:hashlib.sha256(x).hexdigest();R=lambda x:{'bytes':len(x),'sha256':H(x)}
p=J(d/'official-v281-pin.json');m=J(o/'native-meta.json');j=J(o/'native-job.json');b=(o/'native.zip').read_bytes()
assert R(b)==p['actual_reference_outer'] and m['id']==p['actual_reference_artifact'] and m['digest']=='sha256:'+H(b) and m['size_in_bytes']==len(b) and m['workflow_run']['id']==j['run_id']==p['actual_reference_run_id'] and m['workflow_run']['head_sha']==p['actual_reference_source_commit'] and j['id']==p['actual_reference_job_id'] and j['status']=='completed' and j['conclusion']=='success' and not m['expired']
assert set(p['actual_added_raw'])=={'frontier_v26_current_outpost_stock_presentation.gd.remap','frontier_v26_current_outpost_stock_presentation.gdc'}
assert set(p['actual_changed_old'])=={'.godot/uid_cache.bin','frontier_v21_crossroads_webgpu_bridge.gdc'}
assert p['prior_pack']['sha256']=='0185bfba02523538ef8a26d7c682bffba5dc43b62755b6456221e5b257994294' and p['actual_raw_scenes_exact']==46 and p['actual_notice_bytes_exact']==22
with zipfile.ZipFile(io.BytesIO(b)) as z:
 assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()));a=z.read('pack-audit.json');r=z.read('reference/reference-audit.json');inner=z.read('reference/reference.zip')
assert H(a)==p['actual_pack_audit_sha256'] and H(r)==p['actual_reference_audit_sha256'] and R(inner)==p['actual_inner']
with zipfile.ZipFile(io.BytesIO(inner)) as z:
 assert z.testzip() is None;pack=z.read('index.pck')
assert R(pack)==p['pack'];(o/'official.pck').write_bytes(pack)
PY
curl -fsSL --proto '=https' --retry 2 --max-time 240 --max-filesize 200000000 https://github.com/godotengine/godot-builds/releases/download/4.6.3-stable/Godot_v4.6.3-stable_linux.x86_64.zip -o "$O/godot.zip"
echo "d0bc2113065e481c9c2c2b2c37daa4e8be3fe9e27f0ab9ab0b6096e9a37907f3  $O/godot.zip"|sha256sum -c -
G="$O/Godot_v4.6.3-stable_linux.x86_64";unzip -p "$O/godot.zip" Godot_v4.6.3-stable_linux.x86_64 >"$G";chmod +x "$G"
echo "f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3  $G"|sha256sum -c -
export LP_NUM_THREADS=2 GODOT_SILENCE_ROOT_WARNING=1
run_native(){
 local scope="$1" q="$2" dst="$O/$1" rc
 mkdir -p "$dst" "$O/home-$scope"/{data,config,cache}
 set +e
 XDG_DATA_HOME="$O/home-$scope/data" XDG_CONFIG_HOME="$O/home-$scope/config" XDG_CACHE_HOME="$O/home-$scope/cache" VC_R185_RECEIPT="$dst/receipt.json" VC_R198_OUT="$dst" timeout --kill-after=15 900 "$G" --headless --main-pack "$O/official.pck" --script "$D/$q" --resolution 844x390 >"$dst/actual.log" 2>&1
 rc=$?;set -e;echo "$rc">"$dst/actual.exit"
 [[ "$rc" == 0 ]] && ! grep -Eq '(^|[[:space:]])(ERROR:|SCRIPT ERROR|SHADER ERROR|Parse Error)' "$dst/actual.log" || { tail -80 "$dst/actual.log";return 1; }
}
echo "48d3b77f4098e162b51874ec0ba86a1611884359989a84cc4176607a10b582cc  $D/qa-r281-wire.gd"|sha256sum -c -
run_native wire qa-r281-wire.gd
echo "5357afd63c5a05f4555376177afe89651a4c3b09a52cfe30398afb172f860f06  $D/qa-r281-camera.gd"|sha256sum -c -
run_native camera qa-r281-camera.gd
python3 "$D/materialize-compiled-packet-pins.py" "$D" "$O" "$O/packets"
