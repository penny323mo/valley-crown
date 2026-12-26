#!/usr/bin/env bash
# Ephemeral hosted Actions only, private actual browser QA, no deployment.
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true ]]
[[ $# == 1 ]]
S="$(cd "$(dirname "$0")" && pwd)"; OUT="$1";test ! -e "$OUT";mkdir -p "$OUT"
(cd "$S";sha256sum -c SHA256SUMS)
: "${GH_TOKEN:?ephemeral read-only token required}"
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
PT="$OUT/browser-tools";mkdir "$PT";cp "$S/package.json" "$PT/"
(cd "$PT";npm install --ignore-scripts --no-audit --no-fund)
python3 - "$S/npm-integrity-pins.json" "$PT/package-lock.json" <<'PY'
import json,sys
p,q=(json.load(open(x)) for x in sys.argv[1:])
for k,v in p.items():
 a=q['packages']['node_modules/'+k];assert a['version']==v['version'] and a['integrity']==v['integrity']
PY
export PLAYWRIGHT_BROWSERS_PATH="$OUT/browser-binaries" NODE_PATH="$PT/node_modules"
"$PT/node_modules/.bin/playwright" install --with-deps chromium
CHROME="$(node -p 'require("playwright").chromium.executablePath()')";test -x "$CHROME"
python3 "$S/bind_hosted_candidate.py" "$S/independent-actual-audit.json" "$OUT/reference/reference-audit.json" "$OUT/reference/site" "$PT" "$CHROME" "$OUT/actual-browser-candidate.json"
for lineage in 2 3;do
 set +e
 timeout --kill-after=15 900 node "$S/run-hosted-live-bridge.cjs" "$OUT/actual-browser-candidate.json" "$OUT/reference/site" "$OUT/lineage-$lineage" "$lineage" "$PT/node_modules/three/build" "$CHROME" >"$OUT/lineage-$lineage.log" 2>&1
 rc=$?;set -e;echo "$rc" >"$OUT/lineage-$lineage.exit"
 tail -40 "$OUT/lineage-$lineage.log"
done
python3 - "$OUT" <<'PY'
from pathlib import Path
import json,sys,hashlib
o=Path(sys.argv[1]);rows=[]
for i in (2,3):
 r=o/f'lineage-{i}/receipt.json';rc=(o/f'lineage-{i}.exit').read_text().strip();assert rc=='0' and r.is_file(),(i,rc)
 b=r.read_bytes();j=json.loads(b);assert j['complete'] and not j['errors'] and j['lineage']==i and not j['publication'] and all(x['ok'] for x in j['checks']) and len(j['three'])==2 and all(x['backend']=='webgpu' and x['diagnostic_geometry_only'] and not x['game_render_replacement'] for x in j['three'])
 rows.append({'lineage':i,'receipt_sha256':hashlib.sha256(b).hexdigest(),'checks':len(j['checks'])})
(o/'actual-hosted-two-lineage-summary.json').write_text(json.dumps({'actual_bridge_browser_two_lineages':True,'actual_three_webgpu_diagnostic':True,'game_render_replacement':False,'physical_gpu_unverified':True,'publish':False,'arms':rows},indent=2)+'\n')
PY
