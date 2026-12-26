#!/usr/bin/env bash
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true && $# == 1 ]]
S="$(cd "$(dirname "$0")" && pwd -P)";OUT="$1";test ! -e "$OUT";mkdir -p "$OUT/actual" "$OUT/downloads" "$OUT/packer" "$OUT/pack-xdg"/{data,config,cache}
(cd "$S";sha256sum -c SHA256SUMS)
: "${GH_TOKEN:?read-only actual artifact token}"
readarray -t ids < <(python3 - "$S/actual-official-pin.json" <<'PY'
import json,sys
p=json.load(open(sys.argv[1]));print(p['artifactId']);print(p['runId']);print(p['jobId']);print(p['outerBytes']);print(p['pckSha256'])
PY
)
gh api "repos/penny323mo/valley-crown/actions/artifacts/${ids[0]}" >"$OUT/actual/artifact-meta.json"
gh api "repos/penny323mo/valley-crown/actions/runs/${ids[1]}" >"$OUT/actual/run-meta.json"
gh api "repos/penny323mo/valley-crown/actions/jobs/${ids[2]}" >"$OUT/actual/job-meta.json"
python3 - "$S" "$OUT/actual" <<'PY'
import hashlib,json,sys
from pathlib import Path
s,o=map(Path,sys.argv[1:]);J=lambda p:json.loads(p.read_bytes());p=J(s/'actual-official-pin.json');a=J(o/'artifact-meta.json');r=J(o/'run-meta.json');j=J(o/'job-meta.json')
assert p['actualPrivateOfficialReferenceOnly'] and not p['publish'] and not p['releaseReady']
assert a['id']==p['artifactId'] and a['name']==p['artifactName'] and a['size_in_bytes']==p['outerBytes'] and a['digest']=='sha256:'+p['outerSha256'] and not a['expired']
assert a['workflow_run']['id']==r['id']==j['run_id']==p['runId'] and j['id']==p['jobId'] and r['status']==j['status']=='completed' and r['conclusion']==j['conclusion']=='success'
assert a['workflow_run']['head_sha']==r['head_sha']==p['activation']
assert hashlib.sha256((s/'independent-actual-audit.json').read_bytes()).hexdigest()==p['independentActualAuditSha256']
PY
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 180 --max-filesize "${ids[3]}" -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/${ids[0]}/zip" -o "$OUT/official.zip"
python3 "$S/unpack_actual_reference.py" "$OUT/official.zip" "$S/independent-actual-audit.json" "$S/actual-official-pin.json" "$OUT/index.pck"
P="$OUT/index.pck";echo "${ids[4]}  $P"|sha256sum -c
curl -fsSL --proto '=https' --retry 2 --max-time 240 --max-filesize 200000000 https://github.com/godotengine/godot-builds/releases/download/4.6.3-stable/Godot_v4.6.3-stable_linux.x86_64.zip -o "$OUT/downloads/godot.zip"
echo "d0bc2113065e481c9c2c2b2c37daa4e8be3fe9e27f0ab9ab0b6096e9a37907f3  $OUT/downloads/godot.zip"|sha256sum -c
G="$OUT/downloads/Godot_v4.6.3-stable_linux.x86_64";unzip -p "$OUT/downloads/godot.zip" Godot_v4.6.3-stable_linux.x86_64 >"$G";chmod +x "$G"
echo "f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3  $G"|sha256sum -c
cp "$S/pack.gd" "$S/project.godot" "$OUT/packer/"
HOME="$OUT/pack-xdg" XDG_DATA_HOME="$OUT/pack-xdg/data" XDG_CONFIG_HOME="$OUT/pack-xdg/config" XDG_CACHE_HOME="$OUT/pack-xdg/cache" timeout 30 "$G" --headless --path "$OUT/packer" --script "$OUT/packer/pack.gd" -- "$OUT/count-candidate.pck" "$S" >"$OUT/actual/packer.log" 2>&1
test -s "$OUT/count-candidate.pck";test "$(stat -c%s "$OUT/count-candidate.pck")" -lt 150000
sha256sum "$OUT/count-candidate.pck" "$P" >"$OUT/actual/pack-inputs.sha256"
cp "$S/actual-packed-input-pins.json" "$OUT/actual/"
command -v xvfb-run; command -v xauth
export LP_NUM_THREADS=2 MESA_SHADER_CACHE_MAX_SIZE=8M GODOT_SILENCE_ROOT_WARNING=1 LIBGL_ALWAYS_SOFTWARE=1
export VC_R190_PATCH="$OUT/count-candidate.pck" VC_R190_PACK_PINS="$S/actual-packed-input-pins.json"
# Separate real native engines and fresh save profiles. A failure in one
# count cannot be relabeled, cannot block evidence collection for the other.
overall=0
for n in 2 6;do
 A="$OUT/actual/count-$n";mkdir -p "$A" "$OUT/xdg-$n"/{data,config,cache}
 export HOME="$OUT/xdg-$n" XDG_DATA_HOME="$OUT/xdg-$n/data" XDG_CONFIG_HOME="$OUT/xdg-$n/config" XDG_CACHE_HOME="$OUT/xdg-$n/cache"
 export VC_R190_COUNT="$n" VC_R185_RECEIPT="$A/receipt.json" VC_R190_SNAPSHOT_DIR="$A"
 set +e
 timeout --kill-after=15 240 xvfb-run -a -s "-screen 0 1280x720x24" "$G" --main-pack "$P" --rendering-method gl_compatibility --rendering-driver opengl3 --audio-driver Dummy --resolution 844x390 --script "$S/bootstrap.gd" >"$A/actual.log" 2>&1
 rc=$?;set -e;echo "$rc">"$A/actual.exit";tail -20 "$A/actual.log"
 if [[ "$rc" != 0 ]] || ! test -s "$A/receipt.json" || grep -qE 'SCRIPT ERROR|^ERROR:|SHADER ERROR' "$A/actual.log";then overall=1;fi
 (cd "$A";sha256sum actual.log actual.exit $(test -s receipt.json && echo receipt.json || true)>actual-evidence.sha256)
done
exit "$overall"
