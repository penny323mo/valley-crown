#!/usr/bin/env bash
set -euo pipefail
O=$1
COUNT=$2
case "$COUNT" in 2) WARDEN_PRIOR=17931102146;; 6) WARDEN_PRIOR=17931098010;; *) exit 1;; esac
gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/$WARDEN_PRIOR" > "$O/prior-warden-count-meta.json"
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 300 -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/$GITHUB_REPOSITORY/actions/artifacts/$WARDEN_PRIOR/zip" -o "$O/prior-warden-count.zip"
python - "$O" "$COUNT" <<'PYWARDENPRIOR'
import json,zipfile,hashlib,sys
from pathlib import Path
d=Path(sys.argv[1]);count=int(sys.argv[2]);p=json.loads((d/'prior-warden-count-meta.json').read_bytes());b=(d/'prior-warden-count.zip').read_bytes();H=lambda b:hashlib.sha256(b).hexdigest()
a={2:(17931102146,1434887,'714a2ecb56fc57415e38e5640b894b0bdd67ed6a60a4ff65b6630d472e3fa144','60817222b9d4bc0148406465ad53d943c3fcf468b2b3c5b960ada8232d48d697',818838,'26d8daf51a00b68d07d2a304739fba83de195231ba65cb3c5958d2a80de025f3',482393,'a779e59729a6414d7b1bc20bed6f200216ade58add389de38a320ad96023c19b'),6:(17931098010,1240216,'8ef4cc6a7e63260860822fc204bebf38d0db0ddd07955c5161f5f1cdaae08420','47bdffe2f6cf73041092b59459068d9ee7c782fa6af89f13ea057a0b686e6f9d',1638132,'0faed0c10520fa89c3c779c4741057c61410cdac5e1b9328dd3e42ebca67c891',378985,'1da1c4b7f2b81235724718f9839aa04460e505b8bba916e111e6670f41a1c1e3')}[count]
assert p['id']==a[0] and p['workflow_run']['id']==51997611416 and p['workflow_run']['head_sha']=='dc89339578330f21f4200b0f87c7c800f79e74d7' and len(b)==a[1] and H(b)==a[2] and p['digest']=='sha256:'+a[2]
z=zipfile.ZipFile(d/'prior-warden-count.zip');assert z.testzip() is None
raw=z.read('actual/receipt.json');assert H(raw)==a[3];r=json.loads(raw);assert r['complete'] and r['count']==count and r['packet_sha256']==a[5] and not r['public'] and not r['live'] and not r['playable'];q=next(x for x in r['arms'] if x['arm']=='new')
assert q['png']['sha256']==a[7] and q['png']['bytes']==a[6] and q['evidence']['tevy']['rendered'][0]['triangles']==15600 and q['evidence']['currentUnderstoryArt']['status']=='PRIVATE_ACTUAL_CURRENT_COUNT_UNDERSTORY' and q['gpu']['actual_backend']=='webgpu'
out=d/'prior-warden-count';out.mkdir()
for name,size,sha in [('actual-frozen-count-packet.json',a[4],a[5]),('actual/'+q['png']['file'],a[6],a[7])]:
 b=z.read(name);assert len(b)==size and H(b)==sha;(out/Path(name).name).write_bytes(b)
PYWARDENPRIOR
rm "$O/prior-warden-count.zip"
