#!/usr/bin/env bash
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true && $# == 1 ]]
S="$(cd "$(dirname "$0")" && pwd -P)";OUT="$1";test ! -e "$OUT";mkdir -p "$OUT"
(cd "$S";sha256sum -c SHA256SUMS)
: "${GH_TOKEN:?read-only actual artifact token required}"
id=17907529419
gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/$id" >"$OUT/artifact-meta.json"
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 240 --max-filesize 67450493 -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/$GITHUB_REPOSITORY/actions/artifacts/$id/zip" -o "$OUT/official.zip"
python3 - "$S" "$OUT" <<'PY'
from pathlib import Path
import json,sys,io,zipfile,hashlib
s,o=map(Path,sys.argv[1:]);J=lambda p:json.loads(p.read_bytes());H=lambda b:hashlib.sha256(b).hexdigest();p=J(s/'source-pins.json')['actual_pck'];m=J(o/'artifact-meta.json');b=(o/'official.zip').read_bytes();assert m['id']==p['artifactId'] and m['size_in_bytes']==p['outerBytes']==len(b) and m['digest']=='sha256:'+p['outerSha256']=='sha256:'+H(b) and m['workflow_run']['id']==p['runId'] and m['workflow_run']['head_sha']==p['activation'] and not m['expired']
with zipfile.ZipFile(io.BytesIO(b)) as z:
 assert z.testzip() is None and H(z.read('pack-audit.json'))==p['packAuditSha256'] and H(z.read('reference/reference-audit.json'))==p['referenceAuditSha256'];inner=z.read('reference/reference.zip')
assert len(inner)==p['innerBytes'] and H(inner)==p['innerSha256']
with zipfile.ZipFile(io.BytesIO(inner)) as z:
 assert z.testzip() is None;pack=z.read('index.pck')
assert len(pack)==p['pckBytes'] and H(pack)==p['pckSha256'];(o/'official.pck').write_bytes(pack)
PY
curl -fsSL --proto '=https' --retry 2 --max-time 240 --max-filesize 200000000 https://github.com/godotengine/godot-builds/releases/download/4.6.3-stable/Godot_v4.6.3-stable_linux.x86_64.zip -o "$OUT/godot.zip"
echo "d0bc2113065e481c9c2c2b2c37daa4e8be3fe9e27f0ab9ab0b6096e9a37907f3  $OUT/godot.zip"|sha256sum -c
G="$OUT/Godot_v4.6.3-stable_linux.x86_64";unzip -p "$OUT/godot.zip" Godot_v4.6.3-stable_linux.x86_64 >"$G";chmod +x "$G"
echo "f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3  $G"|sha256sum -c
mkdir "$OUT/packer";cp "$S"/{project.godot,pack.gd} "$OUT/packer/"
"$G" --headless --path "$OUT/packer" --script "$OUT/packer/pack.gd" -- "$S" "$OUT/overlay.pck" >"$OUT/packer.log" 2>&1
sha256sum "$OUT/overlay.pck" >"$OUT/overlay.sha256"
export LP_NUM_THREADS=2 MESA_SHADER_CACHE_MAX_SIZE=8M GODOT_SILENCE_ROOT_WARNING=1 LIBGL_ALWAYS_SOFTWARE=1
export VC_R273_PINS="$S/source-pins.json" VC_R273_OVERLAY="$OUT/overlay.pck"
overall=0
for arm in barracks stable;do
 A="$OUT/actual/$arm";mkdir -p "$A" "$OUT/xdg-$arm"/{data,config,cache}
 export HOME="$OUT/xdg-$arm" XDG_DATA_HOME="$OUT/xdg-$arm/data" XDG_CONFIG_HOME="$OUT/xdg-$arm/config" XDG_CACHE_HOME="$OUT/xdg-$arm/cache"
 export VC_R198_ARM="$arm" VC_R185_RECEIPT="$A/receipt.json" VC_R198_OUT="$A"
 set +e
 timeout --kill-after=15 360 "$G" --headless --main-pack "$OUT/official.pck" --audio-driver Dummy --resolution 844x390 --script "$S/bootstrap.gd" >"$A/actual.log" 2>&1
 rc=$?;set -e;echo "$rc">"$A/actual.exit";tail -20 "$A/actual.log"
 if [[ "$rc" != 0 ]] || ! test -s "$A/receipt.json" || grep -qE 'SCRIPT ERROR|^ERROR:|SHADER ERROR' "$A/actual.log";then overall=1;fi
done
python3 "$S/audit-native.py" "$OUT" || overall=1
exit "$overall"
