#!/usr/bin/env bash
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true && $# == 2 && "$2" == 568x320 ]]
S="$(cd "$(dirname "$0")" && pwd -P)";BASE="$(cd "$S/../civic-crossroads-r187-tevy-current-game" && pwd -P)";D="$RUNNER_TEMP/r187-webgl2-568-reviewed-overlay"
test ! -e "$D";(cd "$S";sha256sum -c SHA256SUMS);(cd "$BASE";sha256sum -c SHA256SUMS)
echo "aea0e4e2b02e511fd6a2c2983a0e43f6a2f56a44567016c332e3195641d7d7d9  $BASE/SHA256SUMS"|sha256sum -c
cp -a "$BASE" "$D"
python3 - "$S" "$D" <<'PY'
from pathlib import Path
import sys,json,hashlib
s,d=map(Path,sys.argv[1:]);q=json.loads((s/'source-delta.json').read_bytes());H=lambda b:hashlib.sha256(b).hexdigest()
assert q['actual_failure_missing_id_before_tap'] and q['actual_prior_four_anchors_passed'] and q['actual_no_game_render'] and not q['public']
m=(d/'SHA256SUMS').read_text()
for f,old,new in [('anchors-568-actual.json',q['old_anchor_sha256'],q['new_anchor_sha256']),('run-actual-playable.cjs',q['old_runner_sha256'],q['new_runner_sha256'])]:
 assert H((d/f).read_bytes())==old and H((s/f).read_bytes())==new
 needle=old+'  '+f;assert m.count(needle)==1;m=m.replace(needle,new+'  '+f);(d/f).write_bytes((s/f).read_bytes())
(d/'SHA256SUMS').write_text(m)
PY
(cd "$D";sha256sum -c SHA256SUMS)
bash "$D/run-hosted.sh" "$1" webgl2 "$2"
