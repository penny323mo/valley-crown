#!/usr/bin/env bash
set -euo pipefail
O="$1"
gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/17946624828" >"$O/prior-natural-r2-meta.json"
gh api "repos/$GITHUB_REPOSITORY/actions/jobs/160904983852" >"$O/prior-natural-r2-job.json"
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 180 --max-filesize 1693843 -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/$GITHUB_REPOSITORY/actions/artifacts/17946624828/zip" -o "$O/prior-natural-r2.zip"
python - "$O" <<'PY'
from pathlib import Path
import sys,json,hashlib,zipfile,io
o=Path(sys.argv[1]);H=lambda b:hashlib.sha256(b).hexdigest();a=json.loads((o/'prior-natural-r2-meta.json').read_bytes());j=json.loads((o/'prior-natural-r2-job.json').read_bytes())
assert a['id']==17946624828 and a['size_in_bytes']==1693843 and a['digest']=='sha256:c48e3a2795d7741f7baa81832f9763304a160ecbcaa68fa7476485e9f32cd6e3' and not a['expired'] and a['workflow_run']['head_sha']=='ca26777c6d72238722bd20d8132be4a2be44fce6' and a['workflow_run']['id']==j['run_id']==52039605610 and j['id']==160904983852 and j['status']=='completed' and j['conclusion']=='failure'
b=(o/'prior-natural-r2.zip').read_bytes();assert len(b)==1693843 and H(b)=='c48e3a2795d7741f7baa81832f9763304a160ecbcaa68fa7476485e9f32cd6e3'
with zipfile.ZipFile(io.BytesIO(b)) as z:
 assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))==41
 p='integrated-727-source-art-single-windows/actual/';rb=z.read(p+'receipt.json');assert H(rb)=='e957cd2ae38b9fc4d979283338f54ee92baab982842e25b5c51c8c2664c4249b';r=json.loads(rb)
 assert not r['complete'] and len(r['errors'])==1 and 'HOLD actual photo detail refinement not materially improved or broad current support changed' in r['errors'][0] and r['denied']==[] and len(r['shots'])==3
 for n,h in [('A0','16b3579723d2191c903256c43d4bb7ad7a4f1db12e4d9795d1979c9180d40b5a'),('B','d290d7f909204849e0c72bb02079c8b7d7cf6650a4ee5f19a631f92d5c1ae6f8'),('A1','16b3579723d2191c903256c43d4bb7ad7a4f1db12e4d9795d1979c9180d40b5a')]:assert H(z.read(p+'actual-native-natural-meadow-detail-'+n+'.png'))==h
 (o/'prior-natural-r2-receipt.json').write_bytes(rb)
PY
