#!/usr/bin/env bash
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true && $# == 1 ]];D="$(cd "$(dirname "$0")" && pwd -P)";OUT="$1";test ! -e "$OUT";mkdir -p "$OUT"
(cd "$D";sha256sum -c SHA256SUMS)
: "${GH_TOKEN:?actual ephemeral read-only Actions token}"
gh api repos/penny323mo/valley-crown/actions/artifacts/17900004772 >"$OUT/prior-failure-artifact-meta.json"
gh api repos/penny323mo/valley-crown/actions/jobs/160524394493 >"$OUT/prior-failure-job-meta.json"
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 120 --max-filesize 9033 -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/17900004772/zip" -o "$OUT/prior-failure.zip"
python3 - "$D" "$OUT" <<'PYH'
from pathlib import Path
import json,sys,zipfile,io,hashlib
d,o=map(Path,sys.argv[1:]);J=lambda p:json.loads(p.read_bytes());H=lambda b:hashlib.sha256(b).hexdigest()
p=J(d/'actual-prior-route-hold.json');a=J(o/'prior-failure-artifact-meta.json');j=J(o/'prior-failure-job-meta.json')
assert a['id']==p['actual_prior_artifact']==17900004772 and a['size_in_bytes']==p['actual_prior_artifact_bytes']==9033 and a['digest']=='sha256:'+p['actual_prior_artifact_sha256'] and a['workflow_run']['id']==j['run_id']==p['actual_prior_run']==51919883175 and a['workflow_run']['head_sha']==p['actual_prior_activation'] and j['id']==p['actual_prior_job']==160524394493 and j['conclusion']=='failure'
b=(o/'prior-failure.zip').read_bytes();assert len(b)==a['size_in_bytes'] and H(b)==p['actual_prior_artifact_sha256']
with zipfile.ZipFile(io.BytesIO(b)) as z:
 assert z.testzip() is None
 r=z.read('results/568/legacy/receipt.json');v=json.loads(r);assert H(r)==p['actual_legacy_receipt_sha256'] and H(z.read('results/568/legacy/actual.log'))==p['actual_legacy_log_sha256'] and v['checks']==78 and v['failures']==['actual native return to Civic']
 assert not any('/candidate/receipt.json' in n for n in z.namelist())
PYH
gh api repos/penny323mo/valley-crown/actions/artifacts/17898115076 >"$OUT/artifact-meta.json"
gh api repos/penny323mo/valley-crown/actions/runs/51910310258 >"$OUT/run-meta.json"
gh api repos/penny323mo/valley-crown/actions/jobs/160493831266 >"$OUT/job-meta.json"
gh api repos/penny323mo/valley-crown/actions/artifacts/17896965738 >"$OUT/seed-artifact-meta.json"
gh api repos/penny323mo/valley-crown/actions/runs/51908455264 >"$OUT/seed-run-meta.json"
gh api repos/penny323mo/valley-crown/actions/jobs/160487943194 >"$OUT/seed-job-meta.json"
python3 - "$D" "$OUT" <<'PY'
from pathlib import Path
import json,sys
d,o=map(Path,sys.argv[1:]);J=lambda p:json.loads(p.read_bytes())
p=J(d/'actual-r220-official-pin.json');a=J(o/'artifact-meta.json');r=J(o/'run-meta.json');j=J(o/'job-meta.json')
assert a['id']==p['artifactId']==17898115076 and a['name']==p['artifactName'] and a['size_in_bytes']==p['outerBytes']==67394303 and a['digest']=='sha256:'+p['outerSha256'] and not a['expired']
assert a['workflow_run']['id']==r['id']==j['run_id']==p['runId']==51910310258 and j['id']==p['jobId']==160493831266 and a['workflow_run']['head_sha']==r['head_sha']==p['activation']=='0d7efd7ab157eebcaa1d9418861918784b36a0ec' and j['conclusion']==r['conclusion']=='success'
assert p['pckSha256']=='6d491d5b2422890645323725954c2ab9085f8ec10892bcd2cdca4267d84a8a79' and p['actualPrivateOfficialReferenceOnly'] and not p['publish']
s=J(d/'actual-r213-native-seed-verified.json');a=J(o/'seed-artifact-meta.json');r=J(o/'seed-run-meta.json');j=J(o/'seed-job-meta.json')
assert a['id']==s['actual_artifact_id']==17896965738 and a['size_in_bytes']==s['actual_artifact_bytes']==3963 and a['digest']=='sha256:'+s['actual_artifact_sha256'] and not a['expired']
assert a['workflow_run']['id']==r['id']==j['run_id']==s['actual_run_id']==51908455264 and j['id']==s['actual_job_id']==160487943194 and j['conclusion']=='success' and a['workflow_run']['head_sha']==r['head_sha']=='bbcf7143577541970e812aba235e4073b4d4e3c1' and s['actual_native_nonweb_transport_parity'] and not s['public']
PY
for row in "17898115076 67394303 official" "17896965738 3963 seed-proof";do
 read -r id sz name <<<"$row"
 curl -fsSL --proto '=https' --proto-redir '=https' --max-time 180 --max-filesize "$sz" -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/$id/zip" -o "$OUT/$name.zip"
done
python3 - "$D" "$OUT" <<'PY'
from pathlib import Path
import hashlib,io,json,sys,zipfile
d,o=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest();J=lambda p:json.loads(p.read_bytes())
p=J(d/'actual-r220-official-pin.json');b=(o/'official.zip').read_bytes();assert len(b)==p['outerBytes'] and H(b)==p['outerSha256']
with zipfile.ZipFile(io.BytesIO(b)) as z:
 assert z.testzip() is None and sorted(z.namelist())==['cache-application.json','pack-audit.json','reference/reference-audit.json','reference/reference.zip']
 assert H(z.read('pack-audit.json'))==p['packAuditSha256'] and H(z.read('reference/reference-audit.json'))==p['referenceAuditSha256']
 inner=z.read('reference/reference.zip');assert len(inner)==p['innerBytes'] and H(inner)==p['innerSha256']
with zipfile.ZipFile(io.BytesIO(inner)) as z:
 assert z.testzip() is None and len(z.namelist())==p['fileCount'];pack=z.read('index.pck');assert len(pack)==p['pckBytes'] and H(pack)==p['pckSha256']
(o/'official.pck').write_bytes(pack)
s=J(d/'actual-r213-native-seed-verified.json');b=(o/'seed-proof.zip').read_bytes();assert len(b)==s['actual_artifact_bytes'] and H(b)==s['actual_artifact_sha256']
with zipfile.ZipFile(io.BytesIO(b)) as z:
 assert z.testzip() is None
 for arm in ['legacy','candidate']:
  names=[n for n in z.namelist() if n==arm+'/receipt.json' or n.endswith('/'+arm+'/receipt.json')];assert len(names)==1
  r=z.read(names[0]);assert H(r)==s['actual_receipts_sha256'][arm];v=json.loads(r);assert v['state']['final_profile']==s['actual_native_profile_sha256'] and not v['failures']
PY
# Actual R213 artifact contains receipts, not seed bodies. Reuse already
# committed exact six verified disposable transport bytes, no new seed upload.
S="$GITHUB_WORKSPACE/.github/vc-qa/r213-private-save-namespace-pair"
export VC_R242_EXACT_SEED_PINS_SHA256=d5eb3d83041b791ee4f538e530701a398f081b990d600aac339d0d8e78c03bd1
curl -fsSL --proto '=https' --retry 2 --max-time 240 --max-filesize 200000000 https://github.com/godotengine/godot-builds/releases/download/4.6.3-stable/Godot_v4.6.3-stable_linux.x86_64.zip -o "$OUT/godot.zip"
echo "d0bc2113065e481c9c2c2b2c37daa4e8be3fe9e27f0ab9ab0b6096e9a37907f3  $OUT/godot.zip"|sha256sum -c
G="$OUT/Godot_v4.6.3-stable_linux.x86_64";unzip -p "$OUT/godot.zip" Godot_v4.6.3-stable_linux.x86_64 >"$G";chmod +x "$G"
bash "$D/run_r220_native_title_overlay.sh" "$G" "$OUT/official.pck" "$S" "$S/genuine-native-transport-input-pins.json" "$OUT/results"
