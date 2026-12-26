#!/usr/bin/env bash
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true && "$RUNNER_OS" == Windows && $# == 1 ]]
Q="$(cd "$(dirname "$0")" && pwd -P)";OUT="$1";test ! -e "$OUT";mkdir -p "$OUT"
(cd "$Q";sha256sum -c SHA256SUMS)
: "${GH_TOKEN:?read-only artifact token required}"
gh api repos/penny323mo/valley-crown/actions/artifacts/17895812825 >"$OUT/transfer-meta.json"
gh api repos/penny323mo/valley-crown/actions/runs/51906796453/jobs >"$OUT/transfer-jobs.json"
gh api repos/penny323mo/valley-crown/actions/artifacts/17901939561 >"$OUT/horse-meta.json"
gh api repos/penny323mo/valley-crown/actions/runs/51923570517/jobs >"$OUT/horse-jobs.json"
python - "$OUT" <<'PY'
from pathlib import Path
import json,sys
p=Path(sys.argv[1])
for prefix,artifact,size,digest,commit,run,job in [('transfer',17895812825,87800093,'d92bce79e81340867744a1bceeaa51a7f909fd42726d13912e55f9b95b983f38','4fe301b7b20b2bdf6cf76cae9d6bbfbadaca6ccb',51906796453,160482636452),('horse',17901939561,106100,'825d1cb14c9f81c606c19e5d9a8d90532d89608c7798acbfdce10f2024a5770f','f08f6fd722586fc5d9b116562db8fd2d4e1ee91a',51923570517,160536316640)]:
 a=json.loads((p/(prefix+'-meta.json')).read_bytes());j=json.loads((p/(prefix+'-jobs.json')).read_bytes());k=next(x for x in j['jobs']if x['id']==job);assert a['id']==artifact and a['size_in_bytes']==size and a['digest']=='sha256:'+digest and a['workflow_run']['head_sha']==commit and a['workflow_run']['id']==run and not a['expired'] and k['status']=='completed' and k['conclusion']=='success'
PY
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 240 --max-filesize 87800093 -H "Authorization: Bearer $GH_TOKEN" https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/17895812825/zip -o "$OUT/transfer.zip"
python "$Q/verify_exact_prior_gpu_transfer.py" "$OUT/transfer.zip" "$OUT/transfer"
(cd "$OUT/transfer";npm ci --ignore-scripts --no-audit --no-fund)
python - "$OUT/transfer" <<'PINS'
from pathlib import Path
import json,sys
p=Path(sys.argv[1]);a=json.loads((p/'runtime/npm-integrity-pins.json').read_bytes());q=json.loads((p/'package-lock.json').read_bytes());assert all(q['packages']['node_modules/'+k]['version']==v['version'] and q['packages']['node_modules/'+k]['integrity']==v['integrity'] for k,v in a.items())
PINS
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 120 --max-filesize 106100 -H "Authorization: Bearer $GH_TOKEN" https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/17901939561/zip -o "$OUT/horse.zip"
python - "$Q" "$OUT" <<'PY'
from pathlib import Path
import hashlib,json,zipfile,sys
q,o=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest()
a=json.loads((q/'independent-actual-original-cavalry-source-audit.json').read_bytes());z=o/'horse.zip';assert z.stat().st_size==a['outer_bytes'] and H(z.read_bytes())==a['outer_sha256'];d=o/'horse';d.mkdir()
with zipfile.ZipFile(z) as f:
 assert f.testzip() is None and len(f.namelist())==len(set(f.namelist()))
 for r in a['rows']:
  names=[n for n in f.namelist() if n.split('/')[-1]==r['file']];assert len(names)==1;b=f.read(names[0]);assert len(b)==r['actual_bytes'] and H(b)==r['actual_glb_sha256'];(d/r['file']).write_bytes(b)
PY
python "$Q/materialize_exact_licensed_roles.py" "$GITHUB_WORKSPACE" "$OUT/role-assets"
