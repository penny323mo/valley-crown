#!/usr/bin/env bash
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true && $# == 4 ]]
backend="$2";viewport="$3";mode="$4";[[ "$mode" == direct || "$mode" == paid ]];export VC_R206_MODE="$mode";[[ "$backend" == webgl2 ]];[[ "$viewport" == 568x320 || "$viewport" == 844x390 ]]
S="$(cd "$(dirname "$0")" && pwd -P)";OUT="$1";test ! -e "$OUT";mkdir -p "$OUT"
(cd "$S";sha256sum -c SHA256SUMS)
: "${GH_TOKEN:?ephemeral read-only Actions token required}"
test -s "$S/actual-catalog-admission.json" && test -s "$S/assembled-catalog.json"
read -r A R J B < <(python3 - "$S/actual-official-pin.json" <<'PY2'
import json,sys
p=json.load(open(sys.argv[1]));assert p['actualNativeGrandSlotWireVerified'] and p['actualNativeGrandSlotOptOutParityVerified'] and p['actualNativeGrandSlotAuditSha256']=='25268afbde549c47f98cc40d7a9485352181e16838e76f2378f62b00ac05af91' and p['actualNativeCurrentStockAuthorityVerified'] and p['actualNativeStockCacheCombinedChecks']==3744 and p['actualNativeScopedCacheChecks']==263 and p['actualNativeScopedCacheInitialGateVerified'] and p['pckSha256']=='2b5f12a314c2c086978906d7183bf3716d421a28a3fcf1c60b8e6b3612ae9b9f' and p['entryCount']==1749 and p['uidCount']==843 and not p['publish'] and not p['releaseReady'];print(p['artifactId'],p['runId'],p['jobId'],p['outerBytes'])
PY2
)
gh api "repos/penny323mo/valley-crown/actions/artifacts/$A" >"$OUT/artifact-meta.json"
gh api "repos/penny323mo/valley-crown/actions/runs/$R" >"$OUT/run-meta.json"
gh api "repos/penny323mo/valley-crown/actions/jobs/$J" >"$OUT/job-meta.json"
python3 - "$S" "$OUT" <<'PY'
import hashlib,json,sys
from pathlib import Path
s,o=map(Path,sys.argv[1:]);J=lambda p:json.loads(p.read_bytes());p=J(s/'actual-official-pin.json');a=J(o/'artifact-meta.json');r=J(o/'run-meta.json');j=J(o/'job-meta.json')
assert p['actualPrivateOfficialReferenceOnly'] and p['actualNativeGrandSlotWireVerified'] and p['actualNativeGrandSlotOptOutParityVerified'] and p['actualNativeGrandSlotAuditSha256']=='25268afbde549c47f98cc40d7a9485352181e16838e76f2378f62b00ac05af91' and p['actualNativeCurrentStockAuthorityVerified'] and p['actualNativeStockCacheCombinedChecks']==3744 and p['actualNativeScopedCacheChecks']==263 and p['actualNativeScopedCacheInitialGateVerified'] and p['pckSha256']=='2b5f12a314c2c086978906d7183bf3716d421a28a3fcf1c60b8e6b3612ae9b9f' and p['entryCount']==1749 and p['uidCount']==843 and not p['publish'] and not p['releaseReady']
assert a['id']==p['artifactId'] and a['name']==p['artifactName'] and a['size_in_bytes']==p['outerBytes'] and a['digest']=='sha256:'+p['outerSha256'] and not a['expired']
assert a['workflow_run']['id']==r['id']==j['run_id']==p['runId'] and j['id']==p['jobId'] and r['status']==j['status']=='completed' and r['conclusion']==j['conclusion']=='success'
assert a['workflow_run']['head_sha']==r['head_sha']==p['activation']
assert hashlib.sha256((s/'independent-actual-audit.json').read_bytes()).hexdigest()==p['independentActualAuditSha256']
PY
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 180 --max-filesize "$B" -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/$A/zip" -o "$OUT/official.zip"
python3 "$S/unpack_actual_reference.py" "$OUT/official.zip" "$S/independent-actual-audit.json" "$S/actual-official-pin.json" "$OUT/reference"
python3 "$S/fetch_actual_assets.py" "$OUT/asset-inputs"
python3 "$S/materialize_actual_catalog.py" "$OUT/asset-inputs" "$OUT/actual-assets"
PT="$OUT/browser-tools";mkdir "$PT";cp "$S/package.json" "$PT/"
(cd "$PT";npm install --ignore-scripts --no-audit --no-fund)
python3 - "$S/npm-integrity-pins.json" "$PT/package-lock.json" <<'PY'
import json,sys
p,q=(json.load(open(x)) for x in sys.argv[1:])
for k,v in p.items():
 a=q['packages']['node_modules/'+k];assert a['version']==v['version'] and a['integrity']==v['integrity']
PY
python3 "$S/materialize_new_art.py" "$OUT/actual-assets" "$PT/node_modules/three"
python3 "$S/materialize_woods.py" "$OUT/actual-assets" "$PT/node_modules/three"
python3 "$S/materialize_r193_normals.py" "$OUT/actual-assets"
bash "$S/materialize-barracks-hosted.sh" "$S" "$OUT"
bash "$S/bind-envelope-proof-hosted.sh" "$S" "$OUT"
bash "$S/materialize-portraits-hosted.sh" "$S" "$OUT"
test -s "$OUT/actual-assets/verified-assets.json" && test -s "$OUT/reference/site/index.pck"
