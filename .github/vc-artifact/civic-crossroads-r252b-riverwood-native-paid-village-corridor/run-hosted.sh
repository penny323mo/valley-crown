#!/usr/bin/env bash
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true && $# == 1 ]];S="$(cd "$(dirname "$0")" && pwd -P)";OUT="$1";test ! -e "$OUT";mkdir -p "$OUT"
(cd "$S";sha256sum -c SHA256SUMS)
: "${GH_TOKEN:?ephemeral read-only Actions token}"
gh api repos/penny323mo/valley-crown/actions/artifacts/17901443990 >"$OUT/artifact-meta.json"
gh api repos/penny323mo/valley-crown/actions/runs/51920925869 >"$OUT/run-meta.json"
gh api repos/penny323mo/valley-crown/actions/jobs/160527725265 >"$OUT/job-meta.json"
python3 - "$S" "$OUT" <<'PY'
from pathlib import Path
import json,sys
s,o=map(Path,sys.argv[1:]);j=lambda p:json.loads(p.read_bytes())
p=j(s/'actual-official-pin.json');a=j(o/'artifact-meta.json');r=j(o/'run-meta.json');k=j(o/'job-meta.json')
assert a['id']==p['artifactId']==17901443990 and a['name']==p['artifactName'] and a['size_in_bytes']==p['outerBytes']==67402338 and a['digest']=='sha256:'+p['outerSha256'] and not a['expired']
assert a['workflow_run']['id']==r['id']==k['run_id']==p['runId']==51920925869 and k['id']==p['jobId']==160527725265 and a['workflow_run']['head_sha']==r['head_sha']==p['activation']=='0f7e1bd1c01a4d322e99ded3265e82df893f1d80' and k['conclusion']==r['conclusion']=='success'
assert p['pckSha256']=='4e9669b461a022a056b667553fdfb7fb9a56c38a11e1c648e5a9d442f5e3a199' and p['entryCount']==1753 and p['uidCount']==845 and p['actualPrivateOfficialReferenceOnly'] and p['actualNativeCountAware2P6PVerified'] and p['actualNativeCurrentStockAuthorityVerified'] and p['actualPrivateCandidateExportExternallyAdmitted'] and p['actualNativeExternalDrawHeadlessFullColdTraceVerified'] and not p['actualNativeExternalDrawHeadlessFullWarmClipParityVerified'] and not p['publish']
PY
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 180 --max-filesize 67402338 -H "Authorization: Bearer $GH_TOKEN" https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/17901443990/zip -o "$OUT/official.zip"
python3 - "$S" "$OUT" <<'PY'
from pathlib import Path
import hashlib,io,json,sys,zipfile
s,o=map(Path,sys.argv[1:]);h=lambda b:hashlib.sha256(b).hexdigest();p=json.loads((s/'actual-official-pin.json').read_bytes())
b=(o/'official.zip').read_bytes();assert len(b)==p['outerBytes'] and h(b)==p['outerSha256']
with zipfile.ZipFile(io.BytesIO(b)) as z:
 assert z.testzip() is None and sorted(z.namelist())==['cache-application.json','pack-audit.json','reference/reference-audit.json','reference/reference.zip']
 assert h(z.read('pack-audit.json'))==p['packAuditSha256'] and h(z.read('reference/reference-audit.json'))==p['referenceAuditSha256']
 inner=z.read('reference/reference.zip');assert len(inner)==p['innerBytes'] and h(inner)==p['innerSha256']
with zipfile.ZipFile(io.BytesIO(inner)) as z:
 assert z.testzip() is None and len(z.namelist())==p['fileCount']
 pack=z.read('index.pck');assert len(pack)==p['pckBytes'] and h(pack)==p['pckSha256']
(o/'official.pck').write_bytes(pack)
PY
curl -fsSL --proto '=https' --retry 2 --max-time 240 --max-filesize 200000000 https://github.com/godotengine/godot-builds/releases/download/4.6.3-stable/Godot_v4.6.3-stable_linux.x86_64.zip -o "$OUT/godot.zip"
echo "d0bc2113065e481c9c2c2b2c37daa4e8be3fe9e27f0ab9ab0b6096e9a37907f3  $OUT/godot.zip"|sha256sum -c
G="$OUT/Godot_v4.6.3-stable_linux.x86_64";unzip -p "$OUT/godot.zip" Godot_v4.6.3-stable_linux.x86_64 >"$G";chmod +x "$G"
echo "f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3  $G"|sha256sum -c
bash "$S/run-readonly-native.sh" "$G" "$OUT/official.pck" "$OUT/results"
