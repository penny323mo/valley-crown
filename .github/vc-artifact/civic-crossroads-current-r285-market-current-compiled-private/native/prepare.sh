#!/bin/bash
set -euo pipefail
Q="$(realpath "$1")"
O="$2"
test ! -e "$O"; mkdir -p "$O"/{dummy,home/data,home/config,home/cache}
O="$(realpath "$O")"
python - "$Q" <<'PY'
import sys,json,hashlib
from pathlib import Path
q=Path(sys.argv[1]);m=json.loads((q/'approved.json').read_bytes())
assert m['private'] and not m['public'] and not m['publish'] and not m['actual_live']
for n,h in m['source_files'].items():assert hashlib.sha256((q/n).read_bytes()).hexdigest()==h,n
PY
gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/17934212451" >"$O/native-meta.json"
gh api "repos/$GITHUB_REPOSITORY/actions/jobs/160794200038" >"$O/native-job.json"
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 300 --max-filesize 67483077 -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/17934212451/zip" -o "$O/native.zip"
python - "$O" <<'PY'
import sys,json,hashlib,zipfile,io
from pathlib import Path
o=Path(sys.argv[1]);a=json.loads((o/'native-meta.json').read_bytes());j=json.loads((o/'native-job.json').read_bytes());H=lambda b:hashlib.sha256(b).hexdigest()
assert a['id']==17934212451 and a['size_in_bytes']==67483077 and a['digest']=='sha256:9c451855c8952b8f23cc9d0206b36954bb0c5bc0d85b7a338ce666adbd7f2397' and not a['expired'] and a['workflow_run']['head_sha']=='2d2be618d5ff107406390b9fa4d1071a0fe7e1a4' and a['workflow_run']['id']==j['run_id']==52005127563 and j['id']==160794200038 and j['status']=='completed' and j['conclusion']=='success'
b=(o/'native.zip').read_bytes();assert len(b)==67483077 and H(b)=='9c451855c8952b8f23cc9d0206b36954bb0c5bc0d85b7a338ce666adbd7f2397'
with zipfile.ZipFile(io.BytesIO(b)) as z:
 assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
 inner=z.read('reference/reference.zip');assert H(inner)=='bc62ab7ed17add32b82a925c86f59368f5df9bf50d04f2e1a200a9bcc36f9146'
 assert H(z.read('reference/reference-audit.json'))=='fc2e6f418376b698fb4f47135c246adf94ec4d35ed959a6066e078be49a3c1b8'
 with zipfile.ZipFile(io.BytesIO(inner)) as x:
  assert x.testzip() is None and len(x.namelist())==len(set(x.namelist()))
  p=x.read('index.pck');assert len(p)==57964884 and H(p)=='391e98def1b00b24b50e896b5ded461d1e1a13d81460683f1869fe6739c2d4b0';(o/'index.pck').write_bytes(p)
PY
curl -fsSL --proto '=https' --proto-redir '=https' --retry 2 --max-time 300 --max-filesize 200000000 https://github.com/godotengine/godot-builds/releases/download/4.6.3-stable/Godot_v4.6.3-stable_linux.x86_64.zip -o "$O/godot.zip"
echo "d0bc2113065e481c9c2c2b2c37daa4e8be3fe9e27f0ab9ab0b6096e9a37907f3  $O/godot.zip"|sha256sum -c
unzip -p "$O/godot.zip" Godot_v4.6.3-stable_linux.x86_64 >"$O/godot";chmod +x "$O/godot"
"$O/godot" --version | grep -Fx '4.6.3.stable.official.7d41c59c4'
printf 'config_version=5\n[application]\nconfig/name="Private exact QA packer"\n' >"$O/dummy/project.godot"
"$O/godot" --headless --path "$O/dummy" --script "$Q/native/packer.gd" -- "$Q/native/overlay" "$O/qa.pck" >"$O/packer.log" 2>&1
echo "6d531b9e084dacc2a9b080e2fdb368c042ed451317a434345c119c815428f1cc  $O/qa.pck"|sha256sum -c
export VC_R185_LINEAGE=3 VC_R285_OVERLAY="$O/qa.pck" VC_R285_OUT="$O" VC_R185_RECEIPT="$O/receipt.json" XDG_DATA_HOME="$O/home/data" XDG_CONFIG_HOME="$O/home/config" XDG_CACHE_HOME="$O/home/cache"
cd "$O"
set +e
timeout 300 "$O/godot" --headless --main-pack "$O/index.pck" --script "$Q/native/bootstrap.gd" >"$O/actual.log" 2>&1
RC=$?
set -e
printf '%s\n' "$RC" >"$O/actual.exit"
tail -n 3 "$O/actual.log" | cut -c1-1000
test "$RC" = 0
python "$Q/native/verify.py" "$Q" "$O"
