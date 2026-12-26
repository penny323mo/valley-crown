#!/usr/bin/env bash
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true && $# == 1 ]]
S="$(cd "$(dirname "$0")" && pwd -P)";OUT="$1";test ! -e "$OUT";mkdir -p "$OUT"
(cd "$S";sha256sum -c SHA256SUMS)
: "${GH_TOKEN:?read-only actual artifact token required}"
id=17922932720;rid=51976130654;jid=160701793193
gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/$id" >"$OUT/artifact-meta.json"
gh api "repos/$GITHUB_REPOSITORY/actions/runs/$rid" >"$OUT/run-meta.json"
gh api "repos/$GITHUB_REPOSITORY/actions/jobs/$jid" >"$OUT/job-meta.json"
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 240 --max-filesize 67458543 -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/$GITHUB_REPOSITORY/actions/artifacts/$id/zip" -o "$OUT/official.zip"
hold=17925741464
gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/$hold" > "$OUT/count2-hold-meta.json"
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 180 --max-filesize 1839719 -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/$GITHUB_REPOSITORY/actions/artifacts/$hold/zip" -o "$OUT/count2-hold.zip"
python3 - "$S" "$OUT" <<'PY'
from pathlib import Path
import json,sys,io,zipfile,hashlib
s,o=map(Path,sys.argv[1:]);J=lambda p:json.loads(p.read_bytes());H=lambda b:hashlib.sha256(b).hexdigest();pins=J(s/'source-pins.json');p=pins['artifact'];m=J(o/'artifact-meta.json');w=J(o/'run-meta.json');job=J(o/'job-meta.json');b=(o/'official.zip').read_bytes()
assert m['id']==p['id'] and m['name']==p['name'] and m['size_in_bytes']==p['outerBytes']==len(b) and m['digest']=='sha256:'+p['outerSha256']=='sha256:'+H(b) and m['workflow_run']['id']==p['runId'] and m['workflow_run']['head_sha']==p['activation'] and not m['expired']
assert w['id']==p['runId']==job['run_id'] and job['id']==p['jobId'] and w['status']==job['status']=='completed' and w['conclusion']==job['conclusion']=='success'
with zipfile.ZipFile(io.BytesIO(b)) as z:
 assert z.testzip() is None and len(z.namelist())==len(set(z.namelist())) and H(z.read('pack-audit.json'))==p['packAuditSha256'] and H(z.read('reference/reference-audit.json'))==p['referenceAuditSha256'];inner=z.read('reference/reference.zip')
assert len(inner)==p['innerBytes'] and H(inner)==p['innerSha256']
with zipfile.ZipFile(io.BytesIO(inner)) as z:
 assert z.testzip() is None;pack=z.read('index.pck')
assert len(pack)==p['pckBytes'] and H(pack)==p['pckSha256'];(o/'official.pck').write_bytes(pack)
h=pins['actual_2p_hold'];hm=J(o/'count2-hold-meta.json');hb=(o/'count2-hold.zip').read_bytes()
assert hm['id']==h['artifact'] and hm['digest']=='sha256:'+h['outer_sha256']=='sha256:'+H(hb) and hm['size_in_bytes']==len(hb) and not hm['expired'] and hm['workflow_run']['head_sha']=='02fcb5934cab9054b21bd67c0ff37ecf34287a74'
with zipfile.ZipFile(io.BytesIO(hb)) as z:
 assert z.testzip() is None;r=z.read('actual/receipt.json');assert H(r)==h['receipt_sha256'];q=json.loads(r)
 assert not q['complete'] and q['actual_native_opening'] and q['actual_saves_unmodified'] and q['authority']['count']==2 and q['authority']['known']==2813 and q['nonwood']['rows']==4 and not q['markers']
 assert q['checks'][-1]=={'name':'actual native count safe pre-world viewport lease and exact signed model, no late cull','ok':False}
PY
curl -fsSL --proto '=https' --retry 2 --max-time 240 --max-filesize 200000000 https://github.com/godotengine/godot-builds/releases/download/4.6.3-stable/Godot_v4.6.3-stable_linux.x86_64.zip -o "$OUT/godot.zip"
echo "d0bc2113065e481c9c2c2b2c37daa4e8be3fe9e27f0ab9ab0b6096e9a37907f3  $OUT/godot.zip"|sha256sum -c
G="$OUT/Godot_v4.6.3-stable_linux.x86_64";unzip -p "$OUT/godot.zip" Godot_v4.6.3-stable_linux.x86_64 >"$G";chmod +x "$G"
echo "f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3  $G"|sha256sum -c
mkdir "$OUT/packer";cp "$S"/{project.godot,pack.gd} "$OUT/packer/"
export LP_NUM_THREADS=2 MESA_SHADER_CACHE_MAX_SIZE=8M GODOT_SILENCE_ROOT_WARNING=1 LIBGL_ALWAYS_SOFTWARE=1
export VC_R724_PINS="$S/source-pins.json"
overall=0
for var in baseline candidate;do
 timeout --kill-after=15 120 "$G" --headless --path "$OUT/packer" --script "$OUT/packer/pack.gd" -- "$S" "$OUT/$var-overlay.pck" "$var" >"$OUT/$var-packer.log" 2>&1
 sha256sum "$OUT/$var-overlay.pck" >"$OUT/$var-overlay.sha256"
 export VC_R724_OVERLAY="$OUT/$var-overlay.pck";if [[ "$var" == candidate ]];then export VC_R724_CANDIDATE=1;else export VC_R724_CANDIDATE=0;fi
 for arm in 2 4 6;do
  A="$OUT/$var/$arm";home="$OUT/xdg-$var-$arm";mkdir -p "$A" "$home"/{data,cache,config}
  export HOME="$home" XDG_DATA_HOME="$home/data" XDG_CONFIG_HOME="$home/config" XDG_CACHE_HOME="$home/cache"
  export VC_R198_ARM="$arm" VC_R185_RECEIPT="$A/receipt.json" VC_R198_OUT="$A"
  set +e
  timeout --kill-after=15 480 "$G" --headless --main-pack "$OUT/official.pck" --audio-driver Dummy --resolution 844x390 --script "$S/bootstrap.gd" >"$A/actual.log" 2>&1
  rc=$?;set -e;echo "$rc">"$A/actual.exit";tail -12 "$A/actual.log"
  if [[ "$rc" != 0 ]] || ! test -s "$A/receipt.json" || grep -qE 'SCRIPT ERROR|^ERROR:|SHADER ERROR' "$A/actual.log";then overall=1;fi
 done
done
python3 "$S/audit-native-parity.py" "$OUT/baseline" "$OUT/candidate" > "$OUT/parity-audit.json" || overall=1
cat "$OUT/parity-audit.json";exit "$overall"
