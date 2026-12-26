#!/usr/bin/env bash
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true && $# == 2 && ( "$2" == 568x320 || "$2" == 844x390 ) ]]
S="$(cd "$(dirname "$0")" && pwd -P)";BASE="$(cd "$S/../civic-crossroads-r187-tevy-current-game" && pwd -P)";R3="$(cd "$S/../civic-crossroads-r187-webgl2-568-anchor-retry" && pwd -P)";Q="$(cd "$S/../civic-crossroads-r192-webgl2-live-input-trace" && pwd -P)";D="$RUNNER_TEMP/r192c-stationary-worker-reviewed-overlay"
test ! -e "$D";(cd "$S";sha256sum -c SHA256SUMS);(cd "$BASE";sha256sum -c SHA256SUMS);(cd "$R3";sha256sum -c SHA256SUMS);(cd "$Q";sha256sum -c SHA256SUMS)
echo "aea0e4e2b02e511fd6a2c2983a0e43f6a2f56a44567016c332e3195641d7d7d9  $BASE/SHA256SUMS"|sha256sum -c
echo "131753855300985bf913c1b6f4d748ea48863afdaec6e42daee78272264e328f  $R3/SHA256SUMS"|sha256sum -c
echo "1ff924df2c32469d71a96f8cc704384b94fda1f12167ccc4da35afc79bf6b024  $Q/SHA256SUMS"|sha256sum -c
cp -a "$BASE" "$D"
python3 - "$S" "$D" "$R3" "$Q" <<'PY'
from pathlib import Path
import sys,json,hashlib
s,d,r3,r192=map(Path,sys.argv[1:]);q=json.loads((s/'source-delta.json').read_bytes());H=lambda b:hashlib.sha256(b).hexdigest()
assert q['actual_stale_worker_outside_native_22px'] and q['actual_native_accepted_empty_noop'] and not q['public']
m=(d/'SHA256SUMS').read_text()
for f,source,old,new in [('anchors-568-actual.json',r3,q['old_anchor_sha256'],q['new_anchor_sha256']),('run-actual-playable.cjs',s,q['old_original_runner_sha256'],q['new_runner_sha256']),('run-hosted.sh',r192,q['old_hosted_sha256'],q['new_hosted_sha256'])]:
 assert H((d/f).read_bytes())==old and H((source/f).read_bytes())==new
 needle=old+'  '+f;assert m.count(needle)==1;m=m.replace(needle,new+'  '+f);(d/f).write_bytes((source/f).read_bytes())
f='ensure_chromium_minimal.sh';assert H((r192/f).read_bytes())==q['minimal_chromium_sha256'] and not(d/f).exists()
(d/f).write_bytes((r192/f).read_bytes());m+=q['minimal_chromium_sha256']+'  '+f+'\n'
(d/'SHA256SUMS').write_text(m)
PY
(cd "$D";sha256sum -c SHA256SUMS)
bash "$D/run-hosted.sh" "$1" webgl2 "$2"
