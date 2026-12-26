#!/usr/bin/env bash
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true && $# == 1 ]];S="$(cd "$(dirname "$0")" && pwd -P)";OUT="$1";test ! -e "$OUT";mkdir -p "$OUT"
(cd "$S";sha256sum -c SHA256SUMS)
: "${GH_TOKEN:?ephemeral read-only Actions token}"
gh api repos/penny323mo/valley-crown/actions/artifacts/17895211267 >"$OUT/artifact-meta.json"
gh api repos/penny323mo/valley-crown/actions/runs/51903578157 >"$OUT/run-meta.json"
gh api repos/penny323mo/valley-crown/actions/jobs/160472448583 >"$OUT/job-meta.json"
python3 - "$S" "$OUT" <<'PY'
from pathlib import Path
import json,sys
s,o=map(Path,sys.argv[1:]);j=lambda p:json.loads(p.read_bytes())
p=j(s/'actual-official-pin.json');a=j(o/'artifact-meta.json');r=j(o/'run-meta.json');k=j(o/'job-meta.json')
assert a['id']==p['artifactId']==17895211267 and a['name']==p['artifactName'] and a['size_in_bytes']==p['outerBytes']==67385992 and a['digest']=='sha256:'+p['outerSha256'] and not a['expired']
assert a['workflow_run']['id']==r['id']==k['run_id']==p['runId']==51903578157 and k['id']==p['jobId']==160472448583 and a['workflow_run']['head_sha']==r['head_sha']==p['activation']=='c77c5dc3d8156d1e88addc3d23dd278ee708d0eb' and k['conclusion']==r['conclusion']=='success'
assert p['pckSha256']=='2b5f12a314c2c086978906d7183bf3716d421a28a3fcf1c60b8e6b3612ae9b9f' and p['entryCount']==1749 and p['uidCount']==843 and p['actualPrivateOfficialReferenceOnly'] and p['actualNativeCountAware2P6PVerified'] and p['actualNativeCurrentStockAuthorityVerified'] and not p['publish']
PY
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 180 --max-filesize 67385992 -H "Authorization: Bearer $GH_TOKEN" https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/17895211267/zip -o "$OUT/official.zip"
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
mkdir "$OUT/native-source";for f in frontier_v15_civic_crossroads_product_landscape_view.gd frontier_v19_timber_gate_forecourt.gd frontier_v19_civic_crossroads_product_geometry_scope.gd frontier_v15_crossroads_ridge.gd frontier_riverwood_geometry_2p_v1.gd frontier_riverwood_geometry_4p_v1.gd frontier_riverwood_geometry_6p_v1.gd frontier_riverwood_geometry_v1.gd frontier_v23_crossroads_riverwood_initial.gd frontier_v23_crossroads_riverwood_match.gd frontier_v23_crossroads_riverwood_ai.gd frontier_v19_civic_crossroads_product_versions.gd frontier_v23_riverwood_native_capture_bridge.gd qa_riverwood_native_current_visible.gd bootstrap.gd pack.gd project.godot source-pins.json run-readonly-native.sh;do cp "$S/$f" "$OUT/native-source/$f";done;cp "$S/native-SHA256SUMS" "$OUT/native-source/SHA256SUMS"
bash "$OUT/native-source/run-readonly-native.sh" "$G" "$OUT/official.pck" "$OUT/results"
