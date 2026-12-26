#!/usr/bin/env bash
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true && $# == 1 ]];Q="$(cd "$(dirname "$0")" && pwd -P)";OUT="$1";test ! -e "$OUT";mkdir "$OUT"
(cd "$Q";sha256sum -c SHA256SUMS)
R="$(cd "$Q/../civic-crossroads-r210-current-nonwood-visual" && pwd -P)"
echo "48d3448f3917595b4c686299031496c14c8250e61ac79142dd26293d106e9c8f  $R/SHA256SUMS"|sha256sum -c
(cd "$R";sha256sum -c SHA256SUMS)
C="$Q/../r215-private-assembled-runner";test ! -e "$C";mkdir "$C";cp -a "$R/." "$C/"
python3 - "$Q" "$C" <<'PY'
import pathlib,json,hashlib,sys
q,s=map(pathlib.Path,sys.argv[1:]);H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
pin=s/'exact-prior-renderer-module-binding.json';run=s/'run-hosted-actual-nonwood-pair.sh';name='current-terrain-pbr-r199.mjs'
assert H(pin)=='1d71235583edde6dd4374db51040e2051af57f9e6b62be7a322033b3a3473899' and H(run)=='0b745a62bcef2243f24857c20544491830f4a92a0f04c74ad1f541eb3039397d'
v=json.loads(pin.read_bytes());r=v['branches']['2'][name];assert r['sha256']=='019e1bbfd9cae76960ed3ec03cdf4935f83103b8c8f380240c508cb30bc20917'
assert H(q/name)=='c134e48ea22ea5520aacfca5f06bb0ef240aad17344c25a30c6f7e0c0370d9df'
v['branches']['2'][name]={'candidate_file':name,'sha256':H(q/name)}
(s/name).write_bytes((q/name).read_bytes());pin.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
t=run.read_text();assert t.count('for n in 2 4 6;do')==1 and t.count('for arm in old new;do')==1
t=t.replace('for n in 2 4 6;do','for n in 2 6;do').replace('for arm in old new;do','for arm in new;do')
t='\n'.join(x for x in t.splitlines() if 'compare_actual_nonwood_pair.cjs' not in x)+'\n';run.write_text(t)
rows=[]
for row in (s/'SHA256SUMS').read_text().splitlines():
 h,f=row.split('  ',1)
 if f in (pin.name,run.name):h=H(s/f)
 else:assert H(s/f)==h,f
 rows.append(h+'  '+f)
rows.append(H(s/name)+'  '+name);(s/'SHA256SUMS').write_text('\n'.join(rows)+'\n')
PY
: "${GH_TOKEN:?exact prior source artifact read}"
gh api repos/penny323mo/valley-crown/actions/artifacts/17896655890 >"$OUT/baseline-meta.json"
gh api repos/penny323mo/valley-crown/actions/jobs/160485461315 >"$OUT/baseline-job.json"
python3 - "$OUT" <<'PY'
import pathlib,json,sys
o=pathlib.Path(sys.argv[1]);a=json.loads((o/'baseline-meta.json').read_bytes());j=json.loads((o/'baseline-job.json').read_bytes())
assert a['id']==17896655890 and a['size_in_bytes']==2220437 and a['digest']=='sha256:609ca761c7c9d97243118b2df57e7bb3211a4dc09709e01de9d92d0c53f61119' and not a['expired']
assert a['workflow_run']['head_sha']=='2c7ecf01bc973cee645e169f74a0fb6f6df1df5e' and a['workflow_run']['id']==j['run_id']==51907677644 and j['id']==160485461315 and j['conclusion']=='success'
PY
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 120 --max-filesize 2220437 -H "Authorization: Bearer $GH_TOKEN" 'https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/17896655890/zip' -o "$OUT/baseline.zip"
python3 - "$OUT" <<'PY'
import pathlib,zipfile,hashlib,sys
o=pathlib.Path(sys.argv[1]);H=lambda b:hashlib.sha256(b).hexdigest();assert H((o/'baseline.zip').read_bytes())=='609ca761c7c9d97243118b2df57e7bb3211a4dc09709e01de9d92d0c53f61119'
pins={'2p':'9724aa2c771710a74be191aaa5fce272863b05b8ba057643ec0a91fe6a5c52fa','6p':'ff4b58c1fa1f8c64485102ba53a3057fca8311ffc66cefe349119de5637a27e4'}
with zipfile.ZipFile(o/'baseline.zip') as z:
 for c,h in pins.items():
  for f in ['receipt.json','actual-three-frozen-native-count.png']:
   n=c+'/new/'+f; matches=[p for p in z.namelist() if p==n or p.endswith('/'+n)];assert len(matches)==1
   b=z.read(matches[0]);assert not f.endswith('.png') or H(b)==h
   p=o/'baseline'/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
PY
bash "$C/run-hosted-actual-nonwood-pair.sh" "$OUT/candidate"
NODE_PATH="$OUT/candidate/browser-tools/node_modules" node "$Q/compare-pasture.cjs" "$OUT"
