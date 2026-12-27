#!/usr/bin/env bash
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true && "$RUNNER_OS" == Windows && $# == 1 ]]
S="$(cd "$(dirname "$0")" && pwd -P)"; O="$1";test ! -e "$O";mkdir -p "$O";: "${GH_TOKEN:?read-only actual artifact token}"
(cd "$S";sha256sum -c SHA256SUMS)
for row in "R1 17946897795 52038021086 160899957824 70613 0062d92f067e2fd7be6998ee32d84860b76608cb48fd13066a91569af9602ec8 ff7e8cdea8fe2a842f57be763e4a2ce27398ca26" "R2 17947750949 52038373027 160901081752 63800 998262ee71843e091836a63ffbbe328aeea428a839387e2e1bc648b36dadaaa4 4e78607d2ced022abc895f409b2172610159a9bc";do
 read -r arm id run job n sha head <<<"$row"
 gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/$id" >"$O/$arm-meta.json"
 gh api "repos/$GITHUB_REPOSITORY/actions/runs/$run" >"$O/$arm-run.json"
 gh api "repos/$GITHUB_REPOSITORY/actions/jobs/$job" >"$O/$arm-job.json"
 python - "$O" "$arm" "$id" "$run" "$job" "$n" "$sha" "$head" <<'PY'
import json,sys
from pathlib import Path
d,k,aid,rid,jid,n,sha,head=sys.argv[1:];d=Path(d);a,r,j=[json.loads((d/(k+'-'+s+'.json')).read_bytes())for s in ('meta','run','job')]
assert a['id']==int(aid) and a['size_in_bytes']==int(n) and a['digest']=='sha256:'+sha and not a['expired'] and a['workflow_run']['id']==r['id']==j['run_id']==int(rid) and a['workflow_run']['head_sha']==r['head_sha']==head and j['id']==int(jid) and r['conclusion']==j['conclusion']=='success'
PY
 curl -fsSL --proto '=https' --proto-redir '=https' --max-time 120 --max-filesize "$n" -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/$GITHUB_REPOSITORY/actions/artifacts/$id/zip" -o "$O/$arm.zip"
 echo "$sha  $O/$arm.zip"|sha256sum -c
done
