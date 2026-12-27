#!/usr/bin/env bash
set -euo pipefail
O="$1"
gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/17947715692" >"$O/prior-natural-meta.json"
gh api "repos/$GITHUB_REPOSITORY/actions/jobs/160901633755" >"$O/prior-natural-job.json"
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 180 --max-filesize 1686947 -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/$GITHUB_REPOSITORY/actions/artifacts/17947715692/zip" -o "$O/prior-natural.zip"
python - "$O" <<'PY'
from pathlib import Path
import sys,json,hashlib,zipfile,io
o=Path(sys.argv[1]);H=lambda b:hashlib.sha256(b).hexdigest();a=json.loads((o/'prior-natural-meta.json').read_bytes());j=json.loads((o/'prior-natural-job.json').read_bytes())
assert a['id']==17947715692 and a['size_in_bytes']==1686947 and a['digest']=='sha256:f7b640138f170555d61a281c72ae1afc5de7ff7488c62a1cd29be9b9e805605e' and not a['expired'] and a['workflow_run']['head_sha']=='77a30deb11b4d740192d8ec3bc288e1e35941859' and a['workflow_run']['id']==j['run_id']==52038548964 and j['id']==160901633755 and j['status']=='completed' and j['conclusion']=='success'
b=(o/'prior-natural.zip').read_bytes();assert len(b)==1686947 and H(b)=='f7b640138f170555d61a281c72ae1afc5de7ff7488c62a1cd29be9b9e805605e'
with zipfile.ZipFile(io.BytesIO(b)) as z:
 assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))==41
 p='integrated-727-source-art-single-windows/actual/';rb=z.read(p+'receipt.json');png=z.read(p+'actual-native-natural-meadow-B.png');assert H(rb)=='7e920291ed67926763cf074441eb1ac7b8da9ccfb3b656619398c489b24a2d17' and H(png)=='16b3579723d2191c903256c43d4bb7ad7a4f1db12e4d9795d1979c9180d40b5a';r=json.loads(rb);f=r['checks'][0]
 assert r['complete'] and r['errors']==r['denied']==[] and not r['actual_live'] and not r['public'] and f['actualExactNativeAndOtherSources'] and f['actualBaselineRepeatExact'] and f['changed']==179117 and f['significant']==139253 and f['outside']==0 and f['actualDraws']==[204,204]
 (o/'prior-natural-B.png').write_bytes(png);(o/'prior-natural-receipt.json').write_bytes(rb)
PY
