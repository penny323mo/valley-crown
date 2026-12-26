#!/usr/bin/env bash
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true && $# == 2 ]]
count="$2";[[ "$count" == 2 || "$count" == 6 ]]
S="$(cd "$(dirname "$0")" && pwd -P)";OUT="$1";test ! -e "$OUT";mkdir -p "$OUT"
(cd "$S";sha256sum -c SHA256SUMS)
: "${GH_TOKEN:?ephemeral read-only Actions token required}"
read -r A R J B < <(python3 - "$S/actual-official-pin.json" <<'PY2'
import json,sys
p=json.load(open(sys.argv[1]));assert p['actualNativeCurrentStockAuthorityVerified'] and p['actualNativeStockCacheCombinedChecks']==3744 and p['actualNativeScopedCacheChecks']==263 and p['actualNativeScopedCacheInitialGateVerified'] and p['pckSha256']=='84339b5d0f8d2c471d3a51e2810f9403954d4468a2c605a0b33797a919abd9d2' and p['actualNativeCountAware2P6PVerified'] and p['entryCount']==1749 and p['uidCount']==843 and not p['publish'] and not p['releaseReady'];print(p['artifactId'],p['runId'],p['jobId'],p['outerBytes'])
PY2
)
gh api "repos/penny323mo/valley-crown/actions/artifacts/$A" >"$OUT/artifact-meta.json"
gh api "repos/penny323mo/valley-crown/actions/runs/$R" >"$OUT/run-meta.json"
gh api "repos/penny323mo/valley-crown/actions/jobs/$J" >"$OUT/job-meta.json"
python3 - "$S" "$OUT" <<'PY'
import hashlib,json,sys
from pathlib import Path
s,o=map(Path,sys.argv[1:]);J=lambda p:json.loads(p.read_bytes());p=J(s/'actual-official-pin.json');a=J(o/'artifact-meta.json');r=J(o/'run-meta.json');j=J(o/'job-meta.json')
assert p['actualPrivateOfficialReferenceOnly'] and p['actualNativeCurrentStockAuthorityVerified'] and p['actualNativeStockCacheCombinedChecks']==3744 and p['actualNativeScopedCacheChecks']==263 and p['actualNativeScopedCacheInitialGateVerified'] and p['pckSha256']=='84339b5d0f8d2c471d3a51e2810f9403954d4468a2c605a0b33797a919abd9d2' and p['actualNativeCountAware2P6PVerified'] and p['entryCount']==1749 and p['uidCount']==843 and not p['publish'] and not p['releaseReady']
assert a['id']==p['artifactId'] and a['name']==p['artifactName'] and a['size_in_bytes']==p['outerBytes'] and a['digest']=='sha256:'+p['outerSha256'] and not a['expired']
assert a['workflow_run']['id']==r['id']==j['run_id']==p['runId'] and j['id']==p['jobId'] and r['status']==j['status']=='completed' and r['conclusion']==j['conclusion']=='success'
assert a['workflow_run']['head_sha']==r['head_sha']==p['activation']
assert hashlib.sha256((s/'independent-actual-audit.json').read_bytes()).hexdigest()==p['independentActualAuditSha256']
PY
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 180 --max-filesize "$B" -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/$A/zip" -o "$OUT/official.zip"
python3 "$S/unpack_actual_reference.py" "$OUT/official.zip" "$S/independent-actual-audit.json" "$S/actual-official-pin.json" "$OUT/reference"
PT="$OUT/browser-tools";mkdir "$PT";cp "$S/package.json" "$PT/"
(cd "$PT";npm install --ignore-scripts --no-audit --no-fund)
python3 - "$S/npm-integrity-pins.json" "$PT/package-lock.json" <<'PY'
import json,sys
p,q=(json.load(open(x)) for x in sys.argv[1:])
for k,v in p.items():
 a=q['packages']['node_modules/'+k];assert a['version']==v['version'] and a['integrity']==v['integrity']
PY
export PLAYWRIGHT_BROWSERS_PATH="$OUT/browser-binaries" NODE_PATH="$PT/node_modules"
bash "$S/ensure_chromium_minimal.sh" "$PT" "$OUT/chromium-preflight"
CHROME="$(node -p 'require("playwright").chromium.executablePath()')";test -x "$CHROME"
set +e
timeout --kill-after=15 1200 node "$S/run-actual-discovery.cjs" "$OUT/reference/site" "$CHROME" "$OUT/actual" "$count" >"$OUT/actual.log" 2>&1
rc=$?;set -e;echo "$rc" >"$OUT/actual.exit";tail -40 "$OUT/actual.log"
test "$rc" = 0 && test -s "$OUT/actual/receipt.json"
python3 - "$OUT" "$count" <<'PY2'
import hashlib,json,sys
from pathlib import Path
o=Path(sys.argv[1]);r=json.loads((o/'actual/receipt.json').read_bytes());assert r['schema']=='vc-r205-actual-current-native-568-variant-discovery-v1' and r['complete'] and r['actualDiscoveryOnly'] and r['actual_fresh_no_save_no_bridge'] and not r['variantTapExecuted'] and not r['public'] and not r['playable'] and not r['errors']
assert r['count']==int(sys.argv[2]) and [x['id']for x in r['actualOriginalTitleRaw']]==['primary','civic','crossroads','new'+sys.argv[2]] and len(r['actualVariantDiscovery']['originalUnreviewedChooserScreens'])==2
for a in r['actualNativeTitleScreens']:
 assert hashlib.sha256((o/'actual'/a['file']).read_bytes()).hexdigest()==a['sha256']
 if a.get('rawFile'):assert hashlib.sha256((o/'actual'/a['rawFile']).read_bytes()).hexdigest()==a['rawSha256']
PY2
