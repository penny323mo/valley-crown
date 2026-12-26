set -euo pipefail
O="$RUNNER_TEMP/integrated-727-source-art-single-windows"
D=.github/vc-artifact/civic-crossroads-native-12m-ash-daylight-identity-retry-private
(cd "$D";sha256sum -c SHA256SUMS)
for row in '17925271266 51981007009 160717223107 9935684 aeb4269e88ecc2f02993db3d7d18e6daeae7939c4f0badd578eadb2bc2881e70 9f091e7bf86e75290732085d096a3445ee61fef6 seat2' '17925365657 51981007009 160717223370 9957080 11b0d075ca0e079d8d41ab1f3aaf2b03c176494a6e2067161783465fc57b0d82 9f091e7bf86e75290732085d096a3445ee61fef6 seat3' '17928220331 51987653029 160738348666 67470278 e3ae7ed9ef71267824d569e2f3140e1dcf6f3314419b14e2cf18584c46c54b39 675683c1c96062157ae93dbd66f42dcdcf3a5566 native-v25' '17926831434 51985897513 160732768952 9177339 9c9d68bd0c25fbe8a3ac54d0874d5f7aa9339310b6cdfb3b8827992787848ffd a4042e5e07d4de04830aee2981fa1638aff8f0b2 ash-daylight';do
  read -r aid rid jid size sha head label <<<"$row"
  gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/$aid" >"$O/$label-meta.json"
  gh api "repos/$GITHUB_REPOSITORY/actions/jobs/$jid" >"$O/$label-job.json"
  python - "$O" "$aid" "$rid" "$jid" "$size" "$sha" "$head" "$label" <<'PYV25META'
import sys,json
from pathlib import Path
p=Path(sys.argv[1]);aid,rid,jid,size=map(int,sys.argv[2:6]);sha,head,label=sys.argv[6:]
a=json.loads((p/(label+'-meta.json')).read_bytes());j=json.loads((p/(label+'-job.json')).read_bytes())
assert a['id']==aid and a['size_in_bytes']==size and a['digest']=='sha256:'+sha and a['workflow_run']['head_sha']==head and a['workflow_run']['id']==j['run_id']==rid and j['id']==jid and not a['expired'] and j['status']=='completed' and j['conclusion']=='success'
PYV25META
  curl -fsSL --proto '=https' --proto-redir '=https' --max-time 300 --max-filesize "$size" -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/$GITHUB_REPOSITORY/actions/artifacts/$aid/zip" -o "$O/$label.zip"
  printf '%s  %s\n' "$sha" "$O/$label.zip"|sha256sum -c -
done
python "$D/materialize-ash-source.py" "$O/seat2.zip" "$O/seat3.zip" "$O/ash-source"
python - "$O" <<'PYV25PROOF'
from pathlib import Path
import json,sys,hashlib,zipfile
p=Path(sys.argv[1]);H=lambda b:hashlib.sha256(b).hexdigest()
with zipfile.ZipFile(p/'ash-daylight.zip') as z:
 assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
 b=z.read('detached-actual-ash/final-receipt.json')
assert H(b)=='de173be7b70c25fae5f7ea648ebc7bd9894de0b622702ef165752142632abd89'
d=json.loads(b);assert d['private'] and not d['public'] and not d['playable'] and not d['errors'] and not d['denied'] and len(d['roles'])==4
(p/'ash-daylight-proof.json').write_bytes(b)
PYV25PROOF
