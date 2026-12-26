#!/usr/bin/env bash
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true && "$RUNNER_OS" == Windows && $# == 1 ]]
D="$(cd "$(dirname "$0")" && pwd -P)";O="$1";: "${GH_TOKEN:?read-only GitHub artifact token}"
# Exact earlier genuine output artifacts, not the protected private horse.
for entry in "stable 17912024047 3437066 92b2cd54a953298754bc396708d38d8f0aedaebcd4846b4700d0cc36a1fc2bbb 51948439691 160614639405 a85740f7a35c4b27b50e2dbde938d0c70cb3a47e" "paid 17909004473 1657476 19fcb838bf699f22559dd8687b392a0698aa71f6d3429dfc0607be2404f10b00 51942805031 160596987564 12a7efc4d49bd557ad4cf01ec5d6236680bad5bb" "core 17901939561 106100 825d1cb14c9f81c606c19e5d9a8d90532d89608c7798acbfdce10f2024a5770f 51923570517 160536316640 f08f6fd722586fc5d9b116562db8fd2d4e1ee91a"; do
 read -r label id bytes sha run job commit <<<"$entry"
 gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/$id" >"$O/$label-meta.json"
 gh api "repos/$GITHUB_REPOSITORY/actions/runs/$run" >"$O/$label-run.json"
 gh api "repos/$GITHUB_REPOSITORY/actions/jobs/$job" >"$O/$label-job.json"
 python - "$O" "$label" "$id" "$bytes" "$sha" "$run" "$job" "$commit" <<'PY'
from pathlib import Path
import json,sys
o=Path(sys.argv[1]);label,id,n,sha,run,job,commit=sys.argv[2:];a=json.loads((o/(label+'-meta.json')).read_bytes());r=json.loads((o/(label+'-run.json')).read_bytes());j=json.loads((o/(label+'-job.json')).read_bytes());assert a['id']==int(id) and a['size_in_bytes']==int(n) and a['digest']=='sha256:'+sha and not a['expired'] and a['workflow_run']['id']==r['id']==j['run_id']==int(run) and a['workflow_run']['head_sha']==r['head_sha']==commit and j['id']==int(job) and r['conclusion']==j['conclusion']=='success'
PY
 curl -fsSL --proto '=https' --proto-redir '=https' --max-time 180 --max-filesize "$bytes" -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/$GITHUB_REPOSITORY/actions/artifacts/$id/zip" -o "$O/$label.zip"
 echo "$sha  $O/$label.zip"|sha256sum -c
done
python "$D/materialize_exact_licensed_roles.py" "$GITHUB_WORKSPACE" "$O/exact-role-sources"
