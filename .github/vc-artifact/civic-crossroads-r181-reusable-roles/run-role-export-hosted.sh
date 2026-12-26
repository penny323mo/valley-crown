#!/usr/bin/env bash
# Ephemeral authorized hosted runner; exact actual official PCK direct.
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true && $# == 1 ]]
S="$(cd "$(dirname "$0")" && pwd -P)";OUT="$1";test ! -e "$OUT";mkdir -p "$OUT/actual" "$OUT/downloads" "$OUT/xdg/data" "$OUT/xdg/config" "$OUT/xdg/cache"
(cd "$S";sha256sum -c SHA256SUMS)
: "${GH_TOKEN:?ephemeral read-only artifact token}"
gh api repos/penny323mo/valley-crown/actions/artifacts/17889402737 >"$OUT/artifact-meta.json"
gh api repos/penny323mo/valley-crown/actions/runs/51889710367 >"$OUT/run-meta.json"
gh api repos/penny323mo/valley-crown/actions/jobs/160428020687 >"$OUT/job-meta.json"
python3 - "$S" "$OUT" <<'PY'
import hashlib,json,sys
from pathlib import Path
s,o=map(Path,sys.argv[1:]);J=lambda p:json.loads(p.read_bytes());p=J(s/'actual-official-pin.json');a=J(o/'artifact-meta.json');r=J(o/'run-meta.json');j=J(o/'job-meta.json')
assert p['actualPrivateOfficialReferenceOnly'] and not p['publish'] and not p['releaseReady']
assert a['id']==p['artifactId']==17889402737 and a['name']==p['artifactName'] and a['size_in_bytes']==p['outerBytes'] and a['digest']=='sha256:'+p['outerSha256'] and not a['expired']
assert a['workflow_run']['id']==r['id']==j['run_id']==p['runId'] and j['id']==p['jobId'] and r['status']==j['status']=='completed' and r['conclusion']==j['conclusion']=='success'
assert a['workflow_run']['head_sha']==r['head_sha']==p['activation']
assert hashlib.sha256((s/'independent-actual-audit.json').read_bytes()).hexdigest()==p['independentActualAuditSha256']
PY
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 180 --max-filesize 67360088 -H "Authorization: Bearer $GH_TOKEN" https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/17889402737/zip -o "$OUT/official.zip"
python3 "$S/unpack_actual_reference.py" "$OUT/official.zip" "$S/independent-actual-audit.json" "$OUT/reference"
P="$OUT/reference/site/index.pck";echo "a91f6c8820cb667c9d11b5ada24b1d249a69ffe811cef15e6c0d91c92f2fd5c7  $P"|sha256sum -c
curl -fsSL --proto '=https' --retry 2 --max-time 240 --max-filesize 200000000 https://github.com/godotengine/godot-builds/releases/download/4.6.3-stable/Godot_v4.6.3-stable_linux.x86_64.zip -o "$OUT/downloads/godot.zip"
echo "d0bc2113065e481c9c2c2b2c37daa4e8be3fe9e27f0ab9ab0b6096e9a37907f3  $OUT/downloads/godot.zip"|sha256sum -c
G="$OUT/downloads/Godot_v4.6.3-stable_linux.x86_64";unzip -p "$OUT/downloads/godot.zip" Godot_v4.6.3-stable_linux.x86_64 >"$G";chmod +x "$G"
echo "f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3  $G"|sha256sum -c
export HOME="$OUT/xdg" XDG_DATA_HOME="$OUT/xdg/data" XDG_CONFIG_HOME="$OUT/xdg/config" XDG_CACHE_HOME="$OUT/xdg/cache" LP_NUM_THREADS=2 GODOT_SILENCE_ROOT_WARNING=1
export VC_R181_ROLE_PINS="$S/actual-role-packed-input-pins.json" VC_R181_QA_SCRIPT="$S/export_reusable_roles.gd" VC_R181_EXPORT_DIR="$OUT/actual"
set +e
(ulimit -f 4096;timeout --kill-after=15 180 "$G" --headless --main-pack "$P" --script "$S/bootstrap.gd") >"$OUT/actual/actual.log" 2>&1
RC=$?;set -e;echo "$RC" >"$OUT/actual/actual.exit";tail -40 "$OUT/actual/actual.log"
if [[ "$RC" != 0 ]] || [[ ! -s "$OUT/actual/role-export-receipt.json" ]] || grep -qE 'SCRIPT ERROR|^ERROR:|SHADER ERROR' "$OUT/actual/actual.log";then exit 1;fi
python3 "$S/audit_exported_roles.py" "$OUT/actual"
# Preserve exact original applicable license bytes from verified official
# artifact. Text credits remain exact and are not newly granted rights.
python3 - "$S" "$OUT" <<'PY'
from pathlib import Path
import hashlib,json
s,o=map(Path,__import__('sys').argv[1:]);J=lambda p:json.loads(p.read_bytes())
catalog=J(s/'licensed-source-catalog.json');receipt=J(s/'independent-actual-audit.json')
for k,v in catalog['credit_source_paths'].items():
 f='licenses/'+k.removeprefix('rebuild/');p=o/'reference/site'/f
 if f not in receipt['files']:raise RuntimeError('required original license not present: '+f)
 b=p.read_bytes();assert hashlib.sha256(b).hexdigest()==v['sha256'] and len(b)==v['bytes']
 t=o/'actual'/f;t.parent.mkdir(parents=True,exist_ok=True);t.write_bytes(b)
PY
sha256sum "$OUT/actual/"*.glb "$OUT/actual/role-export-receipt.json" "$OUT/actual/reusable-role-catalog-actual-audit.json" >"$OUT/actual/actual-evidence.sha256"
