#!/usr/bin/env bash
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true && $# == 4 ]]
S="$(cd "$(dirname "$0")" && pwd -P)"; BASE="$1"; OUT="$2"; WORK="$3"; VIEW="$4"
[[ "$VIEW" == 568x320 || "$VIEW" == 844x390 ]]
test ! -e "$OUT" && test ! -e "$WORK"
(cd "$S";sha256sum -c SHA256SUMS)
python3 - "$S" "$BASE" "$WORK" <<'PY'
from pathlib import Path
import hashlib,json,sys
s,b,w=map(Path,sys.argv[1:])
g=lambda x:hashlib.sha1(b'blob '+str(len(x)).encode()+b'\0'+x).hexdigest(); h=lambda x:hashlib.sha256(x).hexdigest()
j=lambda x:json.loads(x.read_bytes())
pin=j(s/'actual-r187-base-git-blobs.json')
# Entire immutable existing 68-file candidate prefix verified, even files not reused.
assert set(pin)=={str(p.relative_to(b)) for p in b.rglob('*') if p.is_file()}
for n,v in pin.items(): assert g((b/n).read_bytes())==v,n
p=j(s/'actual-official-pin.json');prior=j(s/'prior-r186-actual-official-pin.json')
assert p['pckSha256']=='357fe13d04dcc01f3fec5bacffdacadb61b2cb4476686c298e0e988f939acc3e' and p['actualNativeCurrentStockAuthorityVerified'] and p['entryCount']==1749 and p['uidCount']==843
assert p['sourceCommit']=='be8ec44b73ef6015795b833ac5c1f80fe25403ab' and p['oldOtherPayloadsExact']==1745 and not p['publish'] and not p['releaseReady']
assert prior['pckSha256']=='5877bfcb08ceed611503c436b6d6ae747f47c01edde2e2e5411d21ec262d9676' and prior['actualNativeLifecycleBridgeVerified'] and prior['actualNativeCurrentTevyAuthorityVerified']
a=j(s/'independent-actual-audit.json');assert a['actual_independent_artifact_pass'] and a['pack']['sha256']==p['pckSha256'] and p['independentActualAuditSha256']==h((s/'independent-actual-audit.json').read_bytes())
# Explicit overlay rows only; never reuse old approved marker.
m=j(s/'runtime-overlay-files.json'); assert set(m['overlay'])=={n for n in m['overlay'] if (s/n).is_file()}
w.mkdir(exist_ok=False)
for n in m['base']:
 assert n in pin and n not in m['overlay'] and n not in ['approved.json','SHA256SUMS']
 dst=w/n;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes((b/n).read_bytes())
for n,v in m['overlay'].items():
 data=(s/n).read_bytes();assert h(data)==v
 dst=w/n;dst.parent.mkdir(parents=True,exist_ok=True);assert not dst.exists();dst.write_bytes(data)
assert all((w/n).is_file() for n in ['actual-catalog-admission.json','assembled-catalog.json','actual-official-pin.json','current-woods-pilot.mjs'])
rows={str(x.relative_to(w)):h(x.read_bytes()) for x in w.rglob('*') if x.is_file()}
(w/'SHA256SUMS').write_text(''.join(f'{sha}  {n}\n' for n,sha in sorted(rows.items())))
PY
bash "$WORK/run-hosted.sh" "$OUT" webgl2 "$VIEW"
