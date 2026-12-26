#!/usr/bin/env bash
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true && $# == 1 ]];S="$(cd "$(dirname "$0")" && pwd -P)";OUT="$1";test ! -e "$OUT";mkdir -p "$OUT"
(cd "$S";sha256sum -c SHA256SUMS)
: "${GH_TOKEN:?ephemeral read-only Actions token}"
readarray -t pins < <(python3 - "$S" <<'PY'
import json,sys,pathlib
p=json.loads((pathlib.Path(sys.argv[1])/'actual-official-pin.json').read_bytes());print(p['artifactId']);print(p['runId']);print(p['jobId']);print(p['outerBytes'])
PY
)
gh api "repos/penny323mo/valley-crown/actions/artifacts/${pins[0]}" >"$OUT/artifact-meta.json"
gh api "repos/penny323mo/valley-crown/actions/runs/${pins[1]}" >"$OUT/run-meta.json"
gh api "repos/penny323mo/valley-crown/actions/jobs/${pins[2]}" >"$OUT/job-meta.json"
python3 - "$S" "$OUT" <<'PY'
from pathlib import Path
import json,sys,hashlib
s,o=map(Path,sys.argv[1:]);j=lambda p:json.loads(p.read_bytes());p=j(s/'actual-official-pin.json');a=j(o/'artifact-meta.json');r=j(o/'run-meta.json');k=j(o/'job-meta.json');f=j(s/'prior-actual-paid-native-pass.json')
assert a['id']==p['artifactId'] and a['name']==p['artifactName'] and a['size_in_bytes']==p['outerBytes'] and a['digest']=='sha256:'+p['outerSha256'] and not a['expired']
assert a['workflow_run']['id']==r['id']==k['run_id']==p['runId'] and k['id']==p['jobId'] and a['workflow_run']['head_sha']==r['head_sha']==p['activation'] and k['conclusion']==r['conclusion']=='success'
assert f['actual_native_checks']==75 and f['actual_clean_cavalry_wire_verified'] and f['actual_strict_zero_errors'] and p['entryCount']==1757 and p['uidCount']==847 and p['actualCurrentCavalryRigOptionalMetaGuardCompiled'] and not p['actualCurrentCavalryRigOptionalMetaGuardNativePaidVerified'] and p['actualCurrentPriceLogisticsGuardedNativeCandidate'] and not p['publish']
assert p['pckSha256']!=f['actual_guarded_native_pck_sha256'] and p['actualLatestPriceAndLogisticsOnlyGuardOneChangedGDC'] and p['actualOtherRawEntriesExact']==1756
assert hashlib.sha256((s/'independent-actual-audit.json').read_bytes()).hexdigest()==p['independentActualAuditSha256']
PY
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 180 --max-filesize "${pins[3]}" -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/${pins[0]}/zip" -o "$OUT/official.zip"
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
 assert z.testzip() is None and len(z.namelist())==p['fileCount'];pack=z.read('index.pck');assert len(pack)==p['pckBytes'] and h(pack)==p['pckSha256']
(o/'official.pck').write_bytes(pack)
PY
curl -fsSL --proto '=https' --retry 2 --max-time 240 --max-filesize 200000000 https://github.com/godotengine/godot-builds/releases/download/4.6.3-stable/Godot_v4.6.3-stable_linux.x86_64.zip -o "$OUT/godot.zip"
echo "d0bc2113065e481c9c2c2b2c37daa4e8be3fe9e27f0ab9ab0b6096e9a37907f3  $OUT/godot.zip"|sha256sum -c
G="$OUT/Godot_v4.6.3-stable_linux.x86_64";unzip -p "$OUT/godot.zip" Godot_v4.6.3-stable_linux.x86_64 >"$G";chmod +x "$G"
echo "f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3  $G"|sha256sum -c
mkdir "$OUT/native-source";for f in bootstrap.gd frontier_paid_village_opening.gd qa_paid_village_native_visible.gd pack.gd project.godot source-pins.json run-readonly-native.sh;do cp "$S/$f" "$OUT/native-source/$f";done;cp "$S/native-SHA256SUMS" "$OUT/native-source/SHA256SUMS"
bash "$OUT/native-source/run-readonly-native.sh" "$G" "$OUT/official.pck" "$OUT/results"
