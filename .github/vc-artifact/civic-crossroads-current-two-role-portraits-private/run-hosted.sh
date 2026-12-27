#!/usr/bin/env bash
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true && "$RUNNER_OS" == Windows && $# == 1 ]]
S="$(cd "$(dirname "$0")" && pwd -P)"; O="$1"; test ! -e "$O"; mkdir -p "$O"
D="$GITHUB_WORKSPACE/.github/vc-artifact/civic-crossroads-safe-verified-art-selected-static-direct-lf-private"
Q="$GITHUB_WORKSPACE/.github/vc-artifact/civic-crossroads-current-public-safe-mounted-real-12m-webgpu-pair-private"
: "${GH_TOKEN:?read-only GitHub artifact token}"
(cd "$S";sha256sum -c SHA256SUMS)
(cd "$D";sha256sum -c SHA256SUMS)
(cd "$Q";sha256sum -c SHA256SUMS)
id=17908731345;gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/$id" >"$O/transfer-meta.json"
python - "$O/transfer-meta.json" <<'PY'
import json,sys
p=json.load(open(sys.argv[1]));assert p['id']==17908731345 and p['digest']=='sha256:df595c519d595c039d40287681174ebd63914a11282451ad84124c02302a5e1c' and p['name']=='civic-crossroads-r268c-actual-safe-device-recovery-exact-transfer-private' and p['workflow_run']['id']==51939379343 and p['workflow_run']['head_sha']=='931fd700c56384b311d9bab3784dcde6e34197ad' and not p['expired']
PY
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 300 -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/$GITHUB_REPOSITORY/actions/artifacts/$id/zip" -o "$O/transfer.zip"
python "$D/verify-transfer.py" "$O/transfer.zip" "$O/transfer" "df595c519d595c039d40287681174ebd63914a11282451ad84124c02302a5e1c" "18e2ba210589fdbc2a9e3b71536a65e72b2c0f581683e9465ff6e027a02757cb"
rm "$O/transfer.zip"
(cd "$O/transfer";npm ci --ignore-scripts --no-audit --no-fund)
python - "$O/transfer" <<'PY'
import sys,json
from pathlib import Path
p=Path(sys.argv[1]);a=json.loads((p/'runtime/npm-integrity-pins.json').read_bytes());q=json.loads((p/'package-lock.json').read_bytes())
for k,v in a.items():
 x=q['packages']['node_modules/'+k];assert x['version']==v['version'] and x['integrity']==v['integrity']
PY
# Previous exact licensed native horse/core proof (three actual archives, read-only).
bash "$Q/prepare-actual-pair-assets.sh" "$O"
id=17945408292;run=52026708200;job=160863279419
gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/$id" >"$O/armour-meta.json"
gh api "repos/$GITHUB_REPOSITORY/actions/runs/$run" >"$O/armour-run.json"
gh api "repos/$GITHUB_REPOSITORY/actions/jobs/$job" >"$O/armour-job.json"
python - "$O" <<'PY'
from pathlib import Path
import json,sys
o=Path(sys.argv[1]);a,r,j=[json.loads((o/('armour-'+k+'.json')).read_bytes()) for k in ('meta','run','job')]
assert a['id']==17945408292 and a['size_in_bytes']==4419784 and a['digest']=='sha256:29646b25c5594809ba1f883ed821548d8be2deae91fe6c32c6e3a23fd73caf52' and not a['expired'] and a['workflow_run']['id']==r['id']==j['run_id']==52026708200 and a['workflow_run']['head_sha']==r['head_sha']=='e2b15717f96421bb5e8f41b329f2f7d7678e4585' and j['id']==160863279419 and r['conclusion']==j['conclusion']=='success'
PY
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 120 --max-filesize 4419784 -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/$GITHUB_REPOSITORY/actions/artifacts/$id/zip" -o "$O/armour.zip"
python "$S/materialize-role-input.py" "$S" "$Q" "$O"
