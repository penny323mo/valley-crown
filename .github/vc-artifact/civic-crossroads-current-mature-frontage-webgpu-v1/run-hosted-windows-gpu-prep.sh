#!/usr/bin/env bash
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true && "$RUNNER_OS" == Windows && $# == 1 ]]
Q="$(cd "$(dirname "$0")" && pwd -P)";OUT="$1";test ! -e "$OUT";mkdir -p "$OUT"
(cd "$Q";sha256sum -c SHA256SUMS)
: "${GH_TOKEN:?read-only native artifact token required}"
# Same previously authenticated materialize job; later R209g live HOLD is not
# claimed as full gameplay, but asset-transfer job actually completed success.
gh api repos/penny323mo/valley-crown/actions/artifacts/17895812825 >"$OUT/transfer-meta.json"
gh api repos/penny323mo/valley-crown/actions/runs/51906796453/jobs >"$OUT/transfer-jobs.json"
python - "$OUT" <<'PY'
from pathlib import Path
import json,sys
p=Path(sys.argv[1]);a=json.loads((p/'transfer-meta.json').read_bytes());j=json.loads((p/'transfer-jobs.json').read_bytes());k=next(x for x in j['jobs']if x['id']==160482636452);assert a['id']==17895812825 and a['name']=='civic-crossroads-r209g-exact-actual-live-transfer-private' and a['size_in_bytes']==87800093 and a['digest']=='sha256:d92bce79e81340867744a1bceeaa51a7f909fd42726d13912e55f9b95b983f38' and a['workflow_run']['head_sha']=='4fe301b7b20b2bdf6cf76cae9d6bbfbadaca6ccb' and a['workflow_run']['id']==51906796453 and not a['expired'] and k['status']=='completed' and k['conclusion']=='success'
PY
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 240 --max-filesize 87800093 -H "Authorization: Bearer $GH_TOKEN" https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/17895812825/zip -o "$OUT/transfer.zip"
python "$Q/verify_exact_prior_gpu_transfer.py" "$OUT/transfer.zip" "$OUT/transfer"
T="$OUT/transfer";(cd "$T";npm ci --ignore-scripts --no-audit --no-fund)
python - "$T" <<'PY'
from pathlib import Path
import json,sys
p=Path(sys.argv[1]);a=json.loads((p/'runtime/npm-integrity-pins.json').read_bytes());q=json.loads((p/'package-lock.json').read_bytes());assert all(q['packages']['node_modules/'+k]['version']==v['version'] and q['packages']['node_modules/'+k]['integrity']==v['integrity'] for k,v in a.items())
PY
python "$Q/materialize_apple_source.py" "$T/assets"
python "$Q/assemble_actual_gpu_overlay.py" "$T" "$Q" "$OUT/source" > "$OUT/actual-gpu-source-binding.json"
# Exact genuine actual native paid AgeII market packet, no stitching.
gh api repos/penny323mo/valley-crown/actions/artifacts/17900775422 >"$OUT/armour-meta.json"
gh api repos/penny323mo/valley-crown/actions/runs/51917737333/jobs >"$OUT/armour-jobs.json"
python - "$OUT" <<'PY2'
from pathlib import Path
import json,sys
p=Path(sys.argv[1]);a=json.loads((p/'armour-meta.json').read_bytes());j=json.loads((p/'armour-jobs.json').read_bytes());k=next(x for x in j['jobs']if x['id']==160517491435);assert a['id']==17900775422 and a['size_in_bytes']==1239902 and a['digest']=='sha256:71bd9b8caa125fdcda8b12d5545031bfaf6ddf70db5d93cb4bac94c64337cbd8' and a['workflow_run']['head_sha']=='bbed7549360d67beb929601ad6988beedfad2b9c' and a['workflow_run']['id']==51917737333 and not a['expired'] and k['status']=='completed' and k['conclusion']=='success'
PY2
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 120 --max-filesize 1239902 -H "Authorization: Bearer $GH_TOKEN" https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/17900775422/zip -o "$OUT/armour.zip"
python "$Q/extract_exact_actual_armour.py" "$Q" "$OUT/armour.zip" "$OUT/native" >"$OUT/actual-native-input-binding.json"
python "$Q/audit_materialized_whole_art.py" "$T/assets" >"$OUT/actual-asset-binding.json"
python "$Q/materialize_exact_licensed_roles.py" "$GITHUB_WORKSPACE" "$OUT/role-assets"
python "$Q/admit_exact_native_armour_catalog.py" "$OUT/role-assets" "$OUT/native" "$T/assets" "$OUT/admitted-armour" >"$OUT/actual-armour-admission-pins.txt"
# Old actual verified assets unmodified, except exact appended catalog/manifest.
cp "$T/assets/assembled-catalog.json" "$OUT/prior-assembled-catalog.json"
cp "$T/assets/verified-assets.json" "$OUT/prior-verified-assets.json"
cp "$OUT/admitted-armour/assembled-catalog.json" "$T/assets/assembled-catalog.json"
cp "$OUT/admitted-armour/verified-assets.json" "$T/assets/verified-assets.json"
cp -r "$OUT/admitted-armour/extended-roles" "$T/assets/extended-roles"
mkdir "$OUT/armour-render"

# Actual native close-camera captured before fixture-only terminal cleanup HOLD.
# Research visual only, never public/production/native strict admission.
gh api repos/penny323mo/valley-crown/actions/artifacts/17901153176 >"$OUT/close-meta.json"
gh api repos/penny323mo/valley-crown/actions/runs/51921455727/jobs >"$OUT/close-jobs.json"
python - "$OUT" <<'PY3'
from pathlib import Path
import json,sys
p=Path(sys.argv[1]);a=json.loads((p/'close-meta.json').read_bytes());j=json.loads((p/'close-jobs.json').read_bytes());k=next(x for x in j['jobs']if x['id']==160529414084);assert a['id']==17901153176 and a['size_in_bytes']==2772020 and a['digest']=='sha256:f0401a679a33046824b569b94bfb9b3ed5790d9b95e4a78af124ffe9e4e43404' and a['workflow_run']['head_sha']=='2944ee0cc359b68d64855a03389bdf515da6b47c' and a['workflow_run']['id']==51921455727 and not a['expired'] and k['status']=='completed' and k['conclusion']=='success'
PY3
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 120 --max-filesize 2772020 -H "Authorization: Bearer $GH_TOKEN" https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/17901153176/zip -o "$OUT/close.zip"
python "$Q/extract_actual_architecture_close.py" "$Q" "$OUT/close.zip" "$OUT/native-close" >"$OUT/actual-close-native-binding.json"
mkdir "$OUT/mature-pair"
