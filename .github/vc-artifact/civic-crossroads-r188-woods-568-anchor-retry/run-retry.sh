#!/usr/bin/env bash
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true && $# == 4 ]]
S="$(cd "$(dirname "$0")" && pwd -P)"; OLD="$1"; BASE="$2"; OUT="$3"; TEMP="$4"
test ! -e "$OUT" && test ! -e "$TEMP"
(cd "$S";sha256sum -c SHA256SUMS)
(cd "$OLD";sha256sum -c SHA256SUMS)
mkdir "$TEMP";cp -a "$OLD/." "$TEMP/source"
python3 - "$S" "$TEMP/source" <<'PY'
from pathlib import Path
import hashlib,json,sys
s,d=map(Path,sys.argv[1:]);h=lambda b:hashlib.sha256(b).hexdigest();j=lambda p:json.loads(p.read_bytes())
p=j(s/'source-delta.json');assert h((d/'SHA256SUMS').read_bytes())==p['prior_r188_runtime_sha256_manifest'] and h((d/'run-actual-playable.cjs').read_bytes())==p['prior_exact_runner_sha256']
anchor=d/'anchors-568-actual.json';assert h(anchor.read_bytes())==p['old_anchor_sha256']
replacement=(s/anchor.name).read_bytes();assert h(replacement)==p['new_exact_actual_anchor_sha256'];assert [x['id'] for x in json.loads(replacement)]==['primary','civic','crossroads','new4','variantTimber4']
rows={str(x.relative_to(d)):h(x.read_bytes()) for x in d.rglob('*') if x.is_file()}
anchor.write_bytes(replacement)
m=j(d/'runtime-overlay-files.json');assert m['overlay'][anchor.name]==p['old_anchor_sha256'];m['overlay'][anchor.name]=h(replacement)
(d/'runtime-overlay-files.json').write_text(json.dumps(m,sort_keys=True,indent=2)+'\n')
sums=d/'SHA256SUMS';names=[x.split('  ')[1] for x in sums.read_text().splitlines()];sums.write_text(''.join(f'{h((d/n).read_bytes())}  {n}\n' for n in names))
now={str(x.relative_to(d)):h(x.read_bytes()) for x in d.rglob('*') if x.is_file()};assert set(now)==set(rows) and {n for n in rows if rows[n]!=now[n]}=={'anchors-568-actual.json','runtime-overlay-files.json','SHA256SUMS'}
(d/'retry-overlay-receipt.json').write_text(json.dumps({'actual_single_runtime_file_replaced':anchor.name,'old_sha256':p['old_anchor_sha256'],'new_sha256':p['new_exact_actual_anchor_sha256'],'unchanged_runner_sha256':p['prior_exact_runner_sha256'],'metadata_only_changed':['runtime-overlay-files.json','SHA256SUMS'],'no_other_delivery_source_change':True,'public':False},sort_keys=True,indent=2)+'\n')
PY
bash "$TEMP/source/run-overlay.sh" "$BASE" "$OUT" "$TEMP/runtime" 568x320
