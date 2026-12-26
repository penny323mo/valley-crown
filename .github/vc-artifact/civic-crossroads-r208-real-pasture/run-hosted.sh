#!/usr/bin/env bash
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true && $# == 4 ]]
Q="$(cd "$(dirname "$0")" && pwd -P)"; R201="$1"; OLD="$2"; BASE="$3"; OUT="$4"
test ! -e "$OUT";mkdir -p "$OUT"
(cd "$Q"; sha256sum -c SHA256SUMS)
[[ "$(sha256sum "$R201/SHA256SUMS" | cut -d' ' -f1)" == 13c679a938f2cc4ac0b12b5cec0d0d63f87c6f09a188a3baa61269373f515ce1 ]]
(cd "$R201";sha256sum -c SHA256SUMS)
mkdir "$OUT/candidate";cp -a "$R201/." "$OUT/candidate/"
python3 - "$Q" "$OUT/candidate" <<'PY'
import pathlib,json,hashlib,sys
q,s=map(pathlib.Path,sys.argv[1:]);H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
n='current-terrain-pbr-r193.mjs'; pin='actual-prior-art-pins.json'
old='0e6ad6d6f2b74b1ee23f5787cdc9bc4ba480a63a19ae696f03b05e60ecc45973';new='80320143418d296be4c05d1f5a31685bd30a958d161e58a8513fd4bb87f7bd8c'
assert H(s/n)==old and H(q/n)==new and H(s/pin)=='d8171a2f50e4716f023b76b363089a89916759e6262c7330b7c2684095eb8c88'
(s/n).write_bytes((q/n).read_bytes()); text=(s/pin).read_text();assert text.count(old)==1;(s/pin).write_text(text.replace(old,new))
rows=(s/'SHA256SUMS').read_text().splitlines()
out=[]
for row in rows:
 h,f=row.split('  ',1)
 if f in (n,pin):h=H(s/f)
 else:assert h==H(s/f),f
 out.append(h+'  '+f)
(s/'SHA256SUMS').write_text('\n'.join(out)+'\n')
PY
: "${GH_TOKEN:?read-only hosted token}"
gh api repos/penny323mo/valley-crown/actions/artifacts/17893818083 >"$OUT/baseline-meta.json"
gh api repos/penny323mo/valley-crown/actions/jobs/160466958686 >"$OUT/baseline-job.json"
python3 - "$OUT" <<'PY'
import pathlib,json,sys
o=pathlib.Path(sys.argv[1]);a=json.loads((o/'baseline-meta.json').read_bytes());j=json.loads((o/'baseline-job.json').read_bytes())
assert a['id']==17893818083 and a['size_in_bytes']==1386780 and a['digest']=='sha256:d09ac02e451c98b90f8633b43b2831b65a70852bff111a078769a54aeea54775' and not a['expired']
assert a['workflow_run']['head_sha']=='ce5b2ac3780e331f22351aa07ca1285b5301d528' and a['workflow_run']['id']==j['run_id']==51901865656 and j['id']==160466958686 and j['conclusion']=='success'
PY
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 120 --max-filesize 1386780 -H "Authorization: Bearer $GH_TOKEN" 'https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/17893818083/zip' -o "$OUT/baseline.zip"
python3 - "$OUT" <<'PY'
import pathlib,zipfile,hashlib,json,sys
o=pathlib.Path(sys.argv[1]);H=lambda b:hashlib.sha256(b).hexdigest()
assert H((o/'baseline.zip').read_bytes())=='d09ac02e451c98b90f8633b43b2831b65a70852bff111a078769a54aeea54775'
names={
'combined/receipt.json':None,
'combined/actual-integrated-canvas-same-stock-state.png':'7f17792570592860d549d13b81ca5f4865733fa406382d46ebd2cab809cc2ae3',
'combined/actual-integrated-compact-hud-frozen.png':'ce89d9073c840cf5dbac581927f1d3222004787419647a544b2504c25f744eea'}
with zipfile.ZipFile(o/'baseline.zip') as z:
 for n,h in names.items():
  matches=[x for x in z.namelist() if x==n or x.endswith('/'+n)];assert len(matches)==1
  b=z.read(matches[0]);assert h is None or H(b)==h
  p=o/'baseline'/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
PY
bash "$OUT/candidate/run-integrated-archived.sh" "$OLD" "$BASE" "$OUT/actual"
NODE_PATH="$OUT/actual/browser-tools/node_modules" node "$Q/compare-r208.cjs" "$OUT"
