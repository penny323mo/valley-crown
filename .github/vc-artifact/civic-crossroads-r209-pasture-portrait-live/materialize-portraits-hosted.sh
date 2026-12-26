#!/usr/bin/env bash
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true && $# == 2 ]]
Q="$1";OUT="$2";: "${GH_TOKEN:?read-only Actions token}"
gh api repos/penny323mo/valley-crown/actions/artifacts/17895236178 >"$OUT/portraits-meta.json"
gh api repos/penny323mo/valley-crown/actions/runs/51904038999 >"$OUT/portraits-run.json"
gh api repos/penny323mo/valley-crown/actions/jobs/160473910217 >"$OUT/portraits-job.json"
python3 - "$Q" "$OUT" <<'PY'
import json,sys
from pathlib import Path
q,o=map(Path,sys.argv[1:]);J=lambda p:json.loads(p.read_bytes());p=J(q/'portrait-actual-pins.json');a=J(o/'portraits-meta.json');r=J(o/'portraits-run.json');j=J(o/'portraits-job.json')
assert a['id']==p['artifact_id'] and a['size_in_bytes']==p['outer_bytes'] and a['digest']=='sha256:'+p['outer_sha256'] and not a['expired']
assert a['workflow_run']['id']==r['id']==j['run_id']==p['run_id'] and j['id']==p['job_id'] and a['workflow_run']['head_sha']==r['head_sha'] and r['status']==j['status']=='completed' and r['conclusion']==j['conclusion']=='success'
PY
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 120 --max-filesize 330814 -H "Authorization: Bearer $GH_TOKEN" https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/17895236178/zip -o "$OUT/portrait-studio-actual.zip"
python3 "$Q/materialize_actual_portraits.py" "$Q" "$OUT/portrait-studio-actual.zip" "$OUT/actual-assets"
