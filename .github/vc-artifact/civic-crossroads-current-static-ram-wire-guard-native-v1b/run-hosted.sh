#!/usr/bin/env bash
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true && $# == 1 ]];S="$(cd "$(dirname "$0")" && pwd -P)";OUT="$1";test ! -e "$OUT";mkdir -p "$OUT"
(cd "$S";sha256sum -c SHA256SUMS)
: "${GH_TOKEN:?ephemeral read-only Actions token}"
gh api repos/penny323mo/valley-crown/actions/artifacts/17898115076 >"$OUT/artifact-meta.json"
gh api repos/penny323mo/valley-crown/actions/runs/51910310258 >"$OUT/run-meta.json"
gh api repos/penny323mo/valley-crown/actions/jobs/160493831266 >"$OUT/job-meta.json"
python3 - "$S" "$OUT" <<'PY'
from pathlib import Path
import json,sys
s,o=map(Path,sys.argv[1:]);j=lambda p:json.loads(p.read_bytes())
p=j(s/'actual-official-pin.json');a=j(o/'artifact-meta.json');r=j(o/'run-meta.json');k=j(o/'job-meta.json')
assert a['id']==p['artifactId']==17898115076 and a['name']==p['artifactName'] and a['size_in_bytes']==p['outerBytes']==67394303 and a['digest']=='sha256:'+p['outerSha256'] and not a['expired']
assert a['workflow_run']['id']==r['id']==k['run_id']==p['runId']==51910310258 and k['id']==p['jobId']==160493831266 and a['workflow_run']['head_sha']==r['head_sha']==p['activation']=='0d7efd7ab157eebcaa1d9418861918784b36a0ec' and k['conclusion']==r['conclusion']=='success'
assert p['pckSha256']=='6d491d5b2422890645323725954c2ab9085f8ec10892bcd2cdca4267d84a8a79' and p['entryCount']==1751 and p['uidCount']==844 and p['actualNativeNonwoodSameProcessExactWireVerified'] and p['actualNativeNonwoodOptOutNormalizedParityVerified'] and p['actualPrivateOfficialReferenceOnly'] and not p['publish']
assert __import__('hashlib').sha256((s/'independent-actual-audit.json').read_bytes()).hexdigest()==p['independentActualAuditSha256']
PY
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 180 --max-filesize 67394303 -H "Authorization: Bearer $GH_TOKEN" https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/17898115076/zip -o "$OUT/official.zip"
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
mkdir "$OUT/native-source";for f in bootstrap.gd frontier_v21_crossroads_webgpu_bridge.CANDIDATE.gd frontier_paid_village_opening.gd qa_paid_village_native_visible.gd pack.gd project.godot source-pins.json run-readonly-native.sh;do cp "$S/$f" "$OUT/native-source/$f";done;cp "$S/native-SHA256SUMS" "$OUT/native-source/SHA256SUMS"
bash "$OUT/native-source/run-readonly-native.sh" "$G" "$OUT/official.pck" "$OUT/results"
if grep -E '^(ERROR:|SCRIPT ERROR:|Parse Error:|Shader compilation)' "$OUT/results/actual-4/actual.log";then echo "HOLD actual native error";exit 1;fi
python3 - "$OUT/results/actual-4" <<'PY'
from pathlib import Path
import json,sys
p=Path(sys.argv[1]);r=json.loads((p/'receipt.json').read_bytes());assert r['checks']==570 and not r['failures'] and r['advanced_facts']['ticks']==3100 and (p/'actual-native-packet.json').is_file()
PY
# Compare actual prior paid model/packet acquired from immutable original
# terminal success archive despite separately measured strict log HOLD.
gh api repos/penny323mo/valley-crown/actions/artifacts/17900775422 >"$OUT/prior-meta.json"
gh api repos/penny323mo/valley-crown/actions/runs/51917737333/jobs >"$OUT/prior-jobs.json"
python3 - "$OUT" <<'PY'
from pathlib import Path
import json,sys
p=Path(sys.argv[1]);a=json.loads((p/'prior-meta.json').read_bytes());j=json.loads((p/'prior-jobs.json').read_bytes());k=next(x for x in j['jobs']if x['id']==160517491435);assert a['id']==17900775422 and a['size_in_bytes']==1239902 and a['digest']=='sha256:71bd9b8caa125fdcda8b12d5545031bfaf6ddf70db5d93cb4bac94c64337cbd8' and a['workflow_run']['head_sha']=='bbed7549360d67beb929601ad6988beedfad2b9c' and a['workflow_run']['id']==51917737333 and not a['expired'] and k['conclusion']=='success'
PY
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 120 --max-filesize 1239902 -H "Authorization: Bearer $GH_TOKEN" https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/17900775422/zip -o "$OUT/prior.zip"
python3 - "$OUT" <<'PY'
from pathlib import Path
import hashlib,io,zipfile,sys
p=Path(sys.argv[1]);b=(p/'prior.zip').read_bytes();assert len(b)==1239902 and hashlib.sha256(b).hexdigest()=='71bd9b8caa125fdcda8b12d5545031bfaf6ddf70db5d93cb4bac94c64337cbd8';z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None;O=p/'prior';O.mkdir()
for n in ('receipt.json','actual-native-packet.json'):(O/n).write_bytes(z.read('results/actual-4/'+n))
PY
python3 "$S/compare_actual_static_guard.py" "$OUT/prior" "$OUT/results/actual-4" "$OUT/results/actual-static-guard-parity.json"
