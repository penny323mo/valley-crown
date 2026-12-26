set -euo pipefail
O="$RUNNER_TEMP/integrated-727-source-art-single-windows"
download() {
  d="$O/$1";aid="$2";rid="$3";jid="$4";size="$5";digest="$6"
  mkdir -p "$d"
  gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/$aid" >"$d/meta.json"
  gh api "repos/$GITHUB_REPOSITORY/actions/runs/$rid" >"$d/run.json"
  gh api "repos/$GITHUB_REPOSITORY/actions/jobs/$jid" >"$d/job.json"
  curl -fsSL --proto '=https' --proto-redir '=https' --max-time 180 --max-filesize "$size" -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/$GITHUB_REPOSITORY/actions/artifacts/$aid/zip" -o "$d/outer.zip"
  python - "$d/outer.zip" "$size" "$digest" "$aid" <<'PY_EXACT_DOWNLOAD'
from pathlib import Path
import hashlib,sys
p=Path(sys.argv[1]);n=int(sys.argv[2]);h=sys.argv[3];aid=sys.argv[4]
b=p.read_bytes();actual=hashlib.sha256(b).hexdigest()
print(f"Actual archived transfer {aid}: bytes={len(b)} expected={n}; sha256={actual} expected={h}",flush=True)
assert len(b)==n and actual==h,(aid,len(b),n,actual,h)
PY_EXACT_DOWNLOAD
}
download warehouse-native 17927454861 51988739209 160741788613 12201830 2d2c73bb882933b9b6086f78826750593db10198394e0a0a2c1c47f7e7c8ace6
download warehouse-detached 17928694254 51991271896 160749848299 2434811 7b06c5563f76343b0d7940ba665c0dfcf0130a2471f65c05830c2bd8a0130913
download prior-v3-800 17931621124 51993313703 160756365311 3388460 b6fe6f4f1b7778cd417f56ee2b97d61ca61e835664ceaf5e77d805ca4989cb42
W=.github/vc-artifact/civic-crossroads-current-native-v3-ash-811-single-paid-physical-cold-private
python "$W/verify-811-marker.py" "$W" "$O/prior-v3-800"
download warden-v1 17930383008 51995487832 160763266387 3269875 aebd70332b9439d3c9d8514ede2cb7dcfdf7ef50978639e444e5ee4314a12ece
download warden-v2 17931189197 51997824330 160770716725 1257007 5d4381b56cc88a04c4aabb3d6797545d6874ae31868e1e505deb3f3f177de828
download prior-seeded-cold 17931288892 51997153893 160768586996 742755 3f0ed4dca9397aedfc1fc3085342d77ddd8a1d9d009ffe3332af53571f7bcd7e
python - "$O" <<'PY811'
from pathlib import Path
import json,hashlib,zipfile,sys
o=Path(sys.argv[1]);checks={
 'warden-v1':(17930383008,51995487832,160763266387,'bd5b31eefb6b66d057ffa31a84c7a10c892f3107','civic-crossroads-original-warden-hall-close-pair-actual-webgpu-844x390-direct-private-not-public'),
 'warden-v2':(17931189197,51997824330,160770716725,'a6005f6d623e60e23f7b706f23307548fb015c5f','civic-crossroads-original-warden-hall-v2-frozen-evidence-api-retry-actual-webgpu-844x390-direct-private-not-public'),
 'prior-seeded-cold':(17931288892,51997153893,160768586996,'28c9b162dd859e929cd5a49c52bf71de25a45cbb','civic-crossroads-current-native-five-stage-road-flag-727-seeded-cold-lifecycle-repair-private-actual-webgpu-844x390-seeded-cold-lifecycle-repair-private-not-public')}
for n,(aid,rid,jid,head,name) in checks.items():
 d=o/n;m,r,j=[json.loads((d/f).read_bytes())for f in ('meta.json','run.json','job.json')]
 assert m['id']==aid and m['name']==name and not m['expired'] and m['workflow_run']['id']==r['id']==j['run_id']==rid and j['id']==jid and r['status']==j['status']=='completed' and r['conclusion']==j['conclusion']=='success' and m['workflow_run']['head_sha']==r['head_sha']==head
 b=(d/'outer.zip').read_bytes();assert len(b)==m['size_in_bytes'] and hashlib.sha256(b).hexdigest()==m['digest'][7:]
 with zipfile.ZipFile(d/'outer.zip') as z:
  assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
  if n=='prior-seeded-cold':
   q=z.read('actual/receipt.json');assert hashlib.sha256(q).hexdigest()=='bafa48521b69dfe98c9547e9f41551ce010d780600b0578458e0fc515eeeb0d2';(d/'receipt.json').write_bytes(q)
PY811
download prior-physical-811 17933496804 51999582594 160776404303 4264643 efbb785b3a46becce522e90f9c629c5e5c1f60b9f3b65213470f721a70051095
python - "$O/prior-physical-811" ".github/vc-artifact/civic-crossroads-current-native-v3-ash-811-public-mode-loopback-private/admission.json" <<'PYPUBLICADMISSION'
from pathlib import Path
import json,hashlib,zipfile,sys
d,a=Path(sys.argv[1]),json.loads(Path(sys.argv[2]).read_bytes())
m,r,j=[json.loads((d/f).read_bytes())for f in ('meta.json','run.json','job.json')]
assert m['id']==a['actual_artifact_id'] and not m['expired'] and m['workflow_run']['id']==r['id']==j['run_id']==a['actual_run_id'] and j['id']==a['actual_job_id']
assert r['status']==j['status']=='completed' and r['conclusion']==j['conclusion']=='success' and m['workflow_run']['head_sha']==r['head_sha']==a['actual_source_commit']
b=(d/'outer.zip').read_bytes();assert len(b)==m['size_in_bytes']==a['actual_outer_bytes'] and hashlib.sha256(b).hexdigest()==m['digest'][7:]==a['actual_outer_sha256']
with zipfile.ZipFile(d/'outer.zip') as z:
 assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
 q=z.read('actual/receipt.json');assert hashlib.sha256(q).hexdigest()==a['actual_independent_receipt_sha256'] and json.loads(q)['complete'] is True
 for x in a['actual_original_pngs']:
  b=z.read('actual/'+x['file']);assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256']
PYPUBLICADMISSION
