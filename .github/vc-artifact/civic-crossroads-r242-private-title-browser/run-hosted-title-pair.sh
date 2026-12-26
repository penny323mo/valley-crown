#!/usr/bin/env bash
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true && $# == 2 ]];S="$(cd "$(dirname "$0")" && pwd -P)";OUT="$1";viewport="$2";[[ "$viewport" == 568x320 || "$viewport" == 844x390 ]];test ! -e "$OUT";mkdir -p "$OUT"
(cd "$S";sha256sum -c SHA256SUMS)
: "${GH_TOKEN:?ephemeral read-only Actions token}"
read -r A R J B < <(python3 - "$S/actual-private-candidate-pin.json" <<'PY'
import json,sys
p=json.load(open(sys.argv[1]));assert p['actual_independent_candidate_byte_proof_pass'] and p['actual_native_title_optout_parity_verified'] and p['actual_r236_prospective_runtime_and_uid_exact'] and p['actual_native_headless_admission_pending'] and not p['actual_official_or_release_admitted'] and p['entry_count']==1757 and p['uid_count']==847 and not p['publish'] and not p['release_ready'];print(p['artifact_id'],p['run_id'],p['job_id'],p['outer']['bytes'])
PY
)
gh api "repos/penny323mo/valley-crown/actions/artifacts/$A" >"$OUT/artifact-meta.json"
gh api "repos/penny323mo/valley-crown/actions/runs/$R" >"$OUT/run-meta.json"
gh api "repos/penny323mo/valley-crown/actions/jobs/$J" >"$OUT/job-meta.json"
python3 - "$S" "$OUT" <<'PY'
from pathlib import Path
import json,sys
s,o=map(Path,sys.argv[1:]);J=lambda p:json.loads(p.read_bytes());p=J(s/'actual-private-candidate-pin.json');a=J(o/'artifact-meta.json');r=J(o/'run-meta.json');j=J(o/'job-meta.json')
expected='civic-crossroads-r242d-resumed-title-r236-candidate-exact-CANDIDATE-PENDING-NATIVE-NOT-PUBLIC' if p.get('actual_resumed_dual_candidate') else 'civic-crossroads-r242-title-r236-pre-admission-candidate-exact-CANDIDATE-PENDING-NATIVE-NOT-PUBLIC'
if p.get('actual_resumed_dual_candidate'):assert p['actual_original_dual_failed'] and p['actual_resumed_dual_first_pack'] and p['actual_prior_failed_first_proof_sha256']=='3b13165913b3388e62a8b3f8062340290fefd0b489f0e934c7bd230b94e3ea05'
assert a['id']==p['artifact_id'] and a['name']==expected and a['size_in_bytes']==p['outer']['bytes'] and a['digest']=='sha256:'+p['outer']['sha256'] and not a['expired']
assert a['workflow_run']['id']==r['id']==j['run_id']==p['run_id'] and j['id']==p['job_id'] and r['status']==j['status']=='completed' and r['conclusion']==j['conclusion']=='success' and a['workflow_run']['head_sha']==r['head_sha']==p['activation_commit']
PY
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 180 --max-filesize "$B" -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/$A/zip" -o "$OUT/candidate.zip"
python3 - "$S" "$OUT" <<'PY'
import hashlib,io,json,sys,zipfile
from pathlib import Path
s,o=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest();p=json.loads((s/'actual-private-candidate-pin.json').read_bytes());b=(o/'candidate.zip').read_bytes();assert {'bytes':len(b),'sha256':H(b)}==p['outer']
with zipfile.ZipFile(io.BytesIO(b)) as z:
 assert z.testzip() is None and sorted(z.namelist())==['cache-application.json','pack-audit.json','reference/reference-audit.json','reference/reference.zip']
 assert H(z.read('pack-audit.json'))==p['pack_audit_sha256'] and H(z.read('reference/reference-audit.json'))==p['official_audit_sha256']
 inner=z.read('reference/reference.zip');assert {'bytes':len(inner),'sha256':H(inner)}==p['inner']
with zipfile.ZipFile(io.BytesIO(inner)) as z:
 assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))==60 and set(z.namelist())==set(p['files'])
 site=o/'site';site.mkdir()
 for n in z.namelist():
  assert not n.startswith('/') and '..' not in n.split('/');v=z.read(n);assert {'bytes':len(v),'sha256':H(v)}==p['files'][n];f=site/n;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(v)
PY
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
original="$GITHUB_WORKSPACE/.github/vc-artifact/civic-crossroads-r205c-current-touch-568/raw-original-title-navigation.cjs"
# Reuse actual prior exact reviewed original anchor source, never scale.
python3 - "$original" <<'PY'
import hashlib,sys
from pathlib import Path
p=Path(sys.argv[1]);H=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
assert H(p)=="cc1a701ee02b41860bc9224b2f8e22ecc93a4c25a50cb61064ddc330ebe6b6c7" and H(p.parent/'actual-native-title-anchor-catalog.json')=="4c6dcaf1a65af7d820ae37c8c7ef3534c1674c7ea5697efff45dea63b1809b75"
PY
set +e;timeout --kill-after=15 1200 node "$S/run-actual-localized-title-pair.cjs" "$OUT/site" "$S/actual-private-candidate-pin.json" "$CHROME" "$OUT/title-result" "$viewport" 4 "$original" >"$OUT/actual.log" 2>&1
rc=$?;set -e;echo "$rc" >"$OUT/actual.exit";tail -40 "$OUT/actual.log"
test "$rc" = 0 && test -s "$OUT/title-result/actual-title-scope.json"
