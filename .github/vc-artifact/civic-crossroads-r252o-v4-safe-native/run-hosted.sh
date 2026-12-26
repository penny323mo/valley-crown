#!/usr/bin/env bash
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true && $# == 1 ]]
S="$(cd "$(dirname "$0")" && pwd -P)";OUT="$1";test ! -e "$OUT";mkdir -p "$OUT"
(cd "$S";sha256sum -c SHA256SUMS)
: "${GH_TOKEN:?read-only actual artifact token required}"
for id in 17907345957 17903256689;do gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/$id" >"$OUT/$id-meta.json";done
python3 - "$S" "$OUT" <<'PY'
from pathlib import Path
import json,sys
s,o=map(Path,sys.argv[1:]);j=lambda p:json.loads(p.read_bytes());p=j(s/'actual-official-v4-pin.json');a=j(o/'17907345957-meta.json');n=j(s/'actual-seed-pins.json');b=j(o/'17903256689-meta.json')
assert a['id']==p['artifact_id']==17907345957 and a['size_in_bytes']==p['outer']['bytes'] and a['digest']=='sha256:'+p['outer']['sha256'] and a['workflow_run']['head_sha']==p['activation_commit'] and a['workflow_run']['id']==p['run_id'] and not a['expired']
assert b['id']==n['actual_artifact'] and b['size_in_bytes']==n['actual_artifact_bytes'] and b['digest']=='sha256:'+n['actual_artifact_sha256'] and b['workflow_run']['head_sha']==n['actual_activation'] and b['workflow_run']['id']==n['actual_run'] and not b['expired']
PY
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 240 --max-filesize 67500422 -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/$GITHUB_REPOSITORY/actions/artifacts/17907345957/zip" -o "$OUT/official.zip"
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 120 --max-filesize 1258183 -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/$GITHUB_REPOSITORY/actions/artifacts/17903256689/zip" -o "$OUT/seed.zip"
python3 - "$S" "$OUT" <<'PY'
from pathlib import Path
import json,sys,io,zipfile,hashlib
s,o=map(Path,sys.argv[1:]);j=lambda p:json.loads(p.read_bytes());H=lambda b:hashlib.sha256(b).hexdigest();row=lambda b:dict(bytes=len(b),sha256=H(b));p=j(s/'actual-official-v4-pin.json');n=j(s/'actual-seed-pins.json')
b=(o/'official.zip').read_bytes();assert row(b)==p['outer']
with zipfile.ZipFile(io.BytesIO(b)) as z:
 assert z.testzip() is None and H(z.read('pack-audit.json'))==p['pack_audit_sha256'] and H(z.read('reference/reference-audit.json'))==p['reference_audit_sha256'];inner=z.read('reference/reference.zip')
assert row(inner)==p['inner']
with zipfile.ZipFile(io.BytesIO(inner)) as z:assert z.testzip() is None;pack=z.read('index.pck')
assert row(pack)==p['pack'];(o/'official.pck').write_bytes(pack)
b=(o/'seed.zip').read_bytes();assert len(b)==n['actual_artifact_bytes'] and H(b)==n['actual_artifact_sha256'];d=o/'seeds';d.mkdir()
with zipfile.ZipFile(io.BytesIO(b)) as z:
 assert z.testzip() is None
 for k,r in n['actual_seed_raw_files'].items():
  a=z.read('results/actual-844/warm/disposable-slots/'+k);c=z.read('results/actual-844/cold/disposable-slots/'+k);assert a==c and row(a)==r;(d/k).write_bytes(a)
print('exact actual official PCK and four actual native raw slots verified')
PY
curl -fsSL --proto '=https' --retry 2 --max-time 240 --max-filesize 200000000 https://github.com/godotengine/godot-builds/releases/download/4.6.3-stable/Godot_v4.6.3-stable_linux.x86_64.zip -o "$OUT/godot.zip"
echo "d0bc2113065e481c9c2c2b2c37daa4e8be3fe9e27f0ab9ab0b6096e9a37907f3  $OUT/godot.zip"|sha256sum -c
G="$OUT/Godot_v4.6.3-stable_linux.x86_64";unzip -p "$OUT/godot.zip" Godot_v4.6.3-stable_linux.x86_64 >"$G";chmod +x "$G"
echo "f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3  $G"|sha256sum -c
bash "$S/run-native.sh" "$G" "$OUT/official.pck" "$OUT/seeds" "$OUT/results"
