#!/usr/bin/env bash
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd -P)";O="$1";test ! -e "$O";mkdir "$O"
(cd "$D";sha256sum -c SHA256SUMS)
python3 - "$D" <<'PY'
import json,hashlib,sys
from pathlib import Path
d=Path(sys.argv[1]);p=json.loads((d/'approved.json').read_bytes())
assert p=={'schema':'vc-private-current-829-armour-831-live-paid-activation/1','private':True,'public':False,'publish':False,'actual_raw_paid_pending':True,'checksum_manifest_sha256':hashlib.sha256((d/'SHA256SUMS').read_bytes()).hexdigest(),'exact_candidate_manifest_sha256':'a600883e7f710fb9d7e4576edd850fc4be34ba25e0c006c24d49f78d2fe51ea2','exact_new_native_pck_sha256':'2fee788374a64005e16b589211739e09e9aac519665c14294bc29ae3c6df25f8'}
PY
for spec in '17941966018 67485192 reference' '17941781435 183718 proof' '17941163221 1351144 detached';do
 read -r id bytes n <<< "$spec"
 gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/$id" >"$O/$n-meta.json"
 curl -fsSL --proto '=https' --proto-redir '=https' --max-time 300 --max-filesize "$bytes" -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/$GITHUB_REPOSITORY/actions/artifacts/$id/zip" -o "$O/$n.zip"
done
gh api "repos/$GITHUB_REPOSITORY/actions/jobs/160852828063" >"$O/official-job.json"
gh api "repos/$GITHUB_REPOSITORY/actions/jobs/160855764478" >"$O/detached-job.json"
python3 - "$O" <<'PY'
import json,hashlib,sys
from pathlib import Path
p=Path(sys.argv[1]);H=lambda b:hashlib.sha256(b).hexdigest();J=lambda n:json.loads((p/n).read_bytes())
for n,id,run,head,size,sha in [('reference',17941966018,52023421691,'7eaffb57ef875e217e53c2b84da8f4706f25c39c',67485192,'bc543c07b08ae8c45a9c424e099d8ca300b9097630578807bd4754535f11413c'),('proof',17941781435,52023421691,'7eaffb57ef875e217e53c2b84da8f4706f25c39c',183718,'018a5c25065215d56e96bab4847ddfaf4ea6dd8f6fd82b64bf11e04afc0ad2de'),('detached',17941163221,52024355160,'6490fa5a233ed5162f57687842b8966a15b3a8da',1351144,'2d6389e0c5b7a88d63981277b1b5fbe5886f12c1a2e9472b77eab48b53778cb3')]:
 a=J(n+'-meta.json');b=(p/(n+'.zip')).read_bytes();assert a['id']==id and a['workflow_run']['id']==run and a['workflow_run']['head_sha']==head and a['size_in_bytes']==len(b)==size and a['digest']=='sha256:'+H(b)=='sha256:'+sha and not a['expired']
for n,id,run in [('official-job.json',160852828063,52023421691),('detached-job.json',160855764478,52024355160)]:
 j=J(n);assert j['id']==id and j['run_id']==run and j['conclusion']=='success' and j['status']=='completed'
PY
