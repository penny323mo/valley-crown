#!/usr/bin/env bash
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true && $# == 1 ]]
S="$(cd "$(dirname "$0")" && pwd -P)";O="$1";test ! -e "$O";mkdir -p "$O"
(cd "$S";sha256sum -c SHA256SUMS)
: "${GH_TOKEN:?ephemeral read-only Actions token}"
gh api repos/penny323mo/valley-crown/actions/artifacts/17934212451 >"$O/artifact-meta.json"
gh api repos/penny323mo/valley-crown/actions/runs/52005127563 >"$O/run-meta.json"
gh api repos/penny323mo/valley-crown/actions/jobs/160794200038 >"$O/job-meta.json"
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 300 --max-filesize 67483077 -H "Authorization: Bearer $GH_TOKEN" https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/17934212451/zip -o "$O/official.zip"
python3 - "$S" "$O" <<'PY'
from pathlib import Path
import hashlib,io,json,sys,zipfile
s,o=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest();J=lambda n:json.loads((o/n).read_bytes())
a,r,j=J('artifact-meta.json'),J('run-meta.json'),J('job-meta.json')
assert a['id']==17934212451 and a['size_in_bytes']==67483077 and a['digest']=='sha256:9c451855c8952b8f23cc9d0206b36954bb0c5bc0d85b7a338ce666adbd7f2397' and not a['expired'] and a['workflow_run']['head_sha']==r['head_sha']=='2d2be618d5ff107406390b9fa4d1071a0fe7e1a4' and a['workflow_run']['id']==r['id']==j['run_id']==52005127563 and j['id']==160794200038 and r['conclusion']==j['conclusion']=='success'
b=(o/'official.zip').read_bytes();assert len(b)==67483077 and H(b)=='9c451855c8952b8f23cc9d0206b36954bb0c5bc0d85b7a338ce666adbd7f2397'
with zipfile.ZipFile(io.BytesIO(b)) as z:
 assert len(z.namelist())==len(set(z.namelist())) and z.testzip() is None and set(z.namelist())=={'reference/reference-audit.json','cache-application.json','reference/reference.zip','pack-audit.json'}
 pa=z.read('pack-audit.json');ra=z.read('reference/reference-audit.json');inner=z.read('reference/reference.zip')
 assert H(pa)=='181ca45841403c471fcd4ba49b7a1ef6493e9106c482dd1cfb0ca2e2ca521240' and H(ra)=='fc2e6f418376b698fb4f47135c246adf94ec4d35ed959a6066e078be49a3c1b8' and len(inner)==66750477 and H(inner)=='bc62ab7ed17add32b82a925c86f59368f5df9bf50d04f2e1a200a9bcc36f9146'
 q=json.loads(ra);pins=json.loads((s/'source-pins.json').read_bytes())
 assert q['entry_count']==1761 and q['uid_count']==849 and q['scene_count']==46 and not q['publish'] and not q['release_ready']
 assert all(q['entries'][n]['sha256']==h for n,h in pins['actual_packed_resources'].items())
 assert all(H((s/n).read_bytes())==h for n,h in pins['research_sources'].items())
 (o/'reference-audit.json').write_bytes(ra)
with zipfile.ZipFile(io.BytesIO(inner)) as z:
 assert len(z.namelist())==len(set(z.namelist())) and z.testzip() is None
 pack=z.read('index.pck');assert len(pack)==57964884 and H(pack)==pins['actual_donor_pck_sha256']=='391e98def1b00b24b50e896b5ded461d1e1a13d81460683f1869fe6739c2d4b0'
(o/'official.pck').write_bytes(pack)
PY
curl -fsSL --proto '=https' --retry 2 --max-time 240 --max-filesize 200000000 https://github.com/godotengine/godot-builds/releases/download/4.6.3-stable/Godot_v4.6.3-stable_linux.x86_64.zip -o "$O/godot.zip"
echo "d0bc2113065e481c9c2c2b2c37daa4e8be3fe9e27f0ab9ab0b6096e9a37907f3  $O/godot.zip"|sha256sum -c
G="$O/Godot_v4.6.3-stable_linux.x86_64";unzip -p "$O/godot.zip" Godot_v4.6.3-stable_linux.x86_64 >"$G";chmod +x "$G"
echo "f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3  $G"|sha256sum -c
mkdir -p "$O/packer" "$O/results/actual-4/"{data,config,cache}
cp "$S"/{project.godot,pack.gd} "$O/packer/"
"$G" --headless --path "$O/packer" --script "$O/packer/pack.gd" -- "$S" "$O/results/role-probe.pck" >"$O/results/packer.log" 2>&1
sha256sum "$O/results/role-probe.pck" >"$O/results/overlay.sha256"
d="$O/results/actual-4";set +e
env HOME="$d" XDG_DATA_HOME="$d/data" XDG_CONFIG_HOME="$d/config" XDG_CACHE_HOME="$d/cache" GODOT_SILENCE_ROOT_WARNING=1 VC_ROLE_SOURCE_PINS="$S/source-pins.json" VC_ROLE_OVERLAY="$O/results/role-probe.pck" VC_ROLE_NATIVE_IDENTITY_DIR="$d" VC_R185_LINEAGE=3 VC_R185_RECEIPT="$d/receipt.json" VC_R210_PRELUDE_PNG="$d/actual-native-before-paid.png" LP_NUM_THREADS=2 timeout --kill-after=20 800 xvfb-run -a -s "-screen 0 1280x720x24 -nolisten tcp" "$G" --main-pack "$O/official.pck" --rendering-method gl_compatibility --rendering-driver opengl3 --audio-driver Dummy --resolution 844x390 --script "$S/bootstrap.gd" >"$d/actual.log" 2>&1
rc=$?;set -e;echo "$rc" >"$d/actual.exit";tail -18 "$d/actual.log";exit "$rc"
