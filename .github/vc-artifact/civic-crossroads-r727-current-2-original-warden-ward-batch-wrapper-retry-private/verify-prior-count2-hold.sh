#!/usr/bin/env bash
set -euo pipefail
O=$1
gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/17932676798" > "$O/prior-count2-draw-hold-meta.json"
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 300 -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/$GITHUB_REPOSITORY/actions/artifacts/17932676798/zip" -o "$O/prior-count2-draw-hold.zip"
python - "$O" <<'PYBATCHHOLD'
import json,zipfile,hashlib,sys
from pathlib import Path
d=Path(sys.argv[1]);p=json.loads((d/'prior-count2-draw-hold-meta.json').read_bytes());b=(d/'prior-count2-draw-hold.zip').read_bytes();H=lambda b:hashlib.sha256(b).hexdigest()
assert p['id']==17932676798 and p['workflow_run']['id']==52000111275 and p['workflow_run']['head_sha']=='29fe7454243879095d75c877eaa8ae1c433dc5b8' and len(b)==1471957 and p['digest']=='sha256:db0dab82c8c697c20904d27ead95b40d3162e3b4ff1110c9924f6227ff0145da' and H(b)==p['digest'][7:]
z=zipfile.ZipFile(d/'prior-count2-draw-hold.zip');assert z.testzip() is None
raw=z.read('actual/receipt.json');assert H(raw)=='ae73ad681807004d7436e0e1a2e801256dbf866d0edd4948cde28c0572d77835';r=json.loads(raw);assert not r['complete'] and r['count']==2 and len(r['errors'])==1 and 'actual_caster_triangles' in r['errors'][0] and r['packet_sha256']=='26d8daf51a00b68d07d2a304739fba83de195231ba65cb3c5958d2a80de025f3'
old,new=r['arms'];assert old['evidence']['draws']==172 and new['evidence']['draws']==205 and new['evidence']['tevy']['rendered'][0]['triangles']==8292 and new['evidence']['tevy']['rendered'][0]['actual_full_triangle_sat'] and all(a['gpu']['actual_gpu_queue_completed'] and not a['evidence']['missing'] for a in r['arms'])
out=d/'prior-warden-batch';out.mkdir()
for q,sha in [(old,'a779e59729a6414d7b1bc20bed6f200216ade58add389de38a320ad96023c19b'),(new,'20a2da875bec4b29dbf8edac70c05e20924e012f865ede41deb99b5910ccf732')]:
 f=q['png'];raw=z.read('actual/'+f['file']);assert f['sha256']==sha==H(raw) and f['bytes']==len(raw);(out/f['file']).write_bytes(raw)
PYBATCHHOLD
rm "$O/prior-count2-draw-hold.zip"
