#!/bin/bash
set -euo pipefail
O="$RUNNER_TEMP/r285-opening-proof";mkdir "$O"
gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/17939773718" >"$O/meta.json"
gh api "repos/$GITHUB_REPOSITORY/actions/jobs/160841699294" >"$O/job.json"
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 120 --max-filesize 985190 -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/17939773718/zip" -o "$O/actual.zip"
python - "$O" <<'PY'
import sys,json,hashlib,zipfile,io
from pathlib import Path
p=Path(sys.argv[1]);H=lambda b:hashlib.sha256(b).hexdigest()
a=json.loads((p/'meta.json').read_bytes());j=json.loads((p/'job.json').read_bytes())
assert a['id']==17939773718 and a['size_in_bytes']==985190 and a['digest']=='sha256:324c19c0b4cd3b8e0c633dcd3c9bd407075e84d8d346b00461cebf8354af2d96' and not a['expired'] and a['workflow_run']['id']==j['run_id']==52019414106 and a['workflow_run']['head_sha']=='b3406303d46b5c650674374bfcde24726d9e7cfc' and j['id']==160841699294 and j['status']=='completed' and j['conclusion']=='success'
b=(p/'actual.zip').read_bytes();assert len(b)==985190 and H(b)=='324c19c0b4cd3b8e0c633dcd3c9bd407075e84d8d346b00461cebf8354af2d96';z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
root='integrated-727-source-art-single-windows/'
r0=z.read(root+'actual/receipt.json');assert len(r0)==447700 and H(r0)=='e8c2da17d8205bd9e528234afce140b16a11093988a1b8414d3c6dc277bf1852';r=json.loads(r0)
assert r['complete'] and r['actual_new_game'] and r['actualMarketAssetRequested'] and r['actualNoPaidAction'] and r['actualNoSave'] and not r['errors'] and len(r['titleActions'])==5 and all(x['actual']['reply']['accepted'] for x in r['titleActions'])
f=r['actualFirstRendererReadiness'];e=f['observed']['evidence'];assert not f['hold'] and e['status']=='PRIVATE_PLAYABLE_RENDERER_RESEARCH' and e['actualMarketOptIn'] and e['actualMarketGenericFallbackIds']==[] and e['backend']=='webgpu' and e['missing']==[]
assert r['manifest_sha256']=='891d84f23e8ba675d622a60b333b101accdabf552dd875074fe37163675d45fb' and len(r['screens'])==1
assert H(z.read(root+'actual-r285-market-833-corrected-manifest.json'))==r['manifest_sha256']
assert H(z.read(root+'actual/01-actual-static-new-three-opening.png'))==r['screens'][0]['sha256']=='f9bf68a37eb81839d1872f01f83cd62514242d6b967e59feeb506b71439a6a65'
assert any(x['path']=='assets/market/ACTUAL-DETACHED-MARKET-PROOF.json' and x['sha256']=='22543f77120bf4866fe01926184fbcc6af58f2856b27ee4cc1d8ca7d2b4bcab6' and x['bytes']==4790 for x in r['served'])
(p/'receipt.json').write_bytes(r0);print('Exact actual previous opening proof PASS; new fresh paid will execute ordinary real controls.')
PY
