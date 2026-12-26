#!/usr/bin/env bash
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true && $# == 2 ]]
Q="$1";OUT="$2";: "${GH_TOKEN:?ephemeral read-only Actions token}"
gh api repos/penny323mo/valley-crown/actions/artifacts/17893888597 >"$OUT/envelope-artifact-meta.json"
gh api repos/penny323mo/valley-crown/actions/runs/51901965015 >"$OUT/envelope-run-meta.json"
gh api repos/penny323mo/valley-crown/actions/jobs/160467279491 >"$OUT/envelope-job-meta.json"
python3 - "$Q" "$OUT" <<'PY'
from pathlib import Path
import json,sys
q,o=map(Path,sys.argv[1:]);J=lambda p:json.loads(p.read_bytes());p=J(q/'actual-r196e-envelope-pair-admission.json');a=J(o/'envelope-artifact-meta.json');r=J(o/'envelope-run-meta.json');j=J(o/'envelope-job-meta.json')
assert a['id']==p['actual_artifact_id']==17893888597 and a['size_in_bytes']==p['actual_outer_bytes'] and a['digest']=='sha256:'+p['actual_outer_sha256'] and not a['expired']
assert a['workflow_run']['id']==r['id']==j['run_id']==p['actual_run'] and j['id']==p['actual_job'] and r['head_sha']==p['actual_activation'] and a['workflow_run']['head_sha']==p['actual_activation'] and r['status']==j['status']=='completed' and r['conclusion']==j['conclusion']=='success'
PY
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 120 --max-filesize 1343705 -H "Authorization: Bearer $GH_TOKEN" https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/17893888597/zip -o "$OUT/envelope-actual.zip"
python3 "$Q/bind_actual_envelope_proof.py" "$Q" "$OUT/envelope-actual.zip" "$OUT/actual-assets"
