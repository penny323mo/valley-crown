#!/usr/bin/env bash
# Ephemeral authorized hosted runner; exact actual official PCK direct.
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true && $# == 1 ]]
S="$(cd "$(dirname "$0")" && pwd -P)";OUT="$1";test ! -e "$OUT";mkdir -p "$OUT/actual" "$OUT/downloads" "$OUT/xdg/data" "$OUT/xdg/config" "$OUT/xdg/cache"
(cd "$S";sha256sum -c SHA256SUMS)
: "${GH_TOKEN:?ephemeral read-only artifact token}"
gh api repos/penny323mo/valley-crown/actions/artifacts/17889402737 >"$OUT/artifact-meta.json"
gh api repos/penny323mo/valley-crown/actions/runs/51889710367 >"$OUT/run-meta.json"
gh api repos/penny323mo/valley-crown/actions/jobs/160428020687 >"$OUT/job-meta.json"
python3 - "$S" "$OUT" <<'PY'
import hashlib,json,sys
from pathlib import Path
s,o=map(Path,sys.argv[1:]);J=lambda p:json.loads(p.read_bytes());p=J(s/'actual-official-pin.json');a=J(o/'artifact-meta.json');r=J(o/'run-meta.json');j=J(o/'job-meta.json')
assert p['actualPrivateOfficialReferenceOnly'] and not p['publish'] and not p['releaseReady']
assert a['id']==p['artifactId']==17889402737 and a['name']==p['artifactName'] and a['size_in_bytes']==p['outerBytes'] and a['digest']=='sha256:'+p['outerSha256'] and not a['expired']
assert a['workflow_run']['id']==r['id']==j['run_id']==p['runId'] and j['id']==p['jobId'] and r['status']==j['status']=='completed' and r['conclusion']==j['conclusion']=='success'
assert a['workflow_run']['head_sha']==r['head_sha']==p['activation']
assert hashlib.sha256((s/'independent-actual-audit.json').read_bytes()).hexdigest()==p['independentActualAuditSha256']
PY
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 180 --max-filesize 67360088 -H "Authorization: Bearer $GH_TOKEN" https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/17889402737/zip -o "$OUT/official.zip"
python3 "$S/unpack_actual_reference.py" "$OUT/official.zip" "$S/independent-actual-audit.json" "$OUT/reference"
P="$OUT/reference/site/index.pck";echo "a91f6c8820cb667c9d11b5ada24b1d249a69ffe811cef15e6c0d91c92f2fd5c7  $P"|sha256sum -c
curl -fsSL --proto '=https' --retry 2 --max-time 240 --max-filesize 200000000 https://github.com/godotengine/godot-builds/releases/download/4.6.3-stable/Godot_v4.6.3-stable_linux.x86_64.zip -o "$OUT/downloads/godot.zip"
echo "d0bc2113065e481c9c2c2b2c37daa4e8be3fe9e27f0ab9ab0b6096e9a37907f3  $OUT/downloads/godot.zip"|sha256sum -c
G="$OUT/downloads/Godot_v4.6.3-stable_linux.x86_64";unzip -p "$OUT/downloads/godot.zip" Godot_v4.6.3-stable_linux.x86_64 >"$G";chmod +x "$G"
echo "f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3  $G"|sha256sum -c
export HOME="$OUT/xdg" XDG_DATA_HOME="$OUT/xdg/data" XDG_CONFIG_HOME="$OUT/xdg/config" XDG_CACHE_HOME="$OUT/xdg/cache" LP_NUM_THREADS=2 GODOT_SILENCE_ROOT_WARNING=1
command -v xvfb-run >/dev/null
mkdir -p "$OUT/actual/assets"
export VC_ARM=native VC_N=4 VC_LINEAGE=3 VC_OUT="$OUT/actual/receipt.json" VC_ASSET_OUT="$OUT/actual/assets"
export VC_BRIDGE_SCRIPT="res://frontier_v21_crossroads_webgpu_bridge.gd" VC_STATIC_HELPER="$S/export_complete_barracks.gd" VC_LICENSE_CATALOG="$S/licensed-source-catalog.json" VC_R184_QA_SCRIPT="$S/qa_complete_barracks_benchmark.gd"
set +e
timeout --kill-after=20 420 xvfb-run -a -s "-screen 0 1280x720x24 -nolisten tcp" "$G" --main-pack "$P" --rendering-method gl_compatibility --rendering-driver opengl3 --audio-driver Dummy --resolution 844x390 --script "$S/bootstrap.gd" >"$OUT/actual/actual.log" 2>&1
RC=$?;set -e;echo "$RC" >"$OUT/actual/actual.exit";tail -40 "$OUT/actual/actual.log"
if test "$RC" = 0 && test -s "$OUT/actual/receipt.json" && test -s "$OUT/actual/assets/barracks-source.json" && ! grep -qE 'SCRIPT ERROR|^ERROR:|SHADER ERROR' "$OUT/actual/actual.log"; then :; else echo "HOLD actual native export" >&2; exit 1; fi
python3 - "$S" "$OUT" <<'PY3'
import hashlib,json,sys
from pathlib import Path
s,o=map(Path,sys.argv[1:]);J=lambda p:json.loads(p.read_bytes())
a=J(o/'actual/receipt.json');old=J(s/'actual-prior-native-fingerprints.json')
assert not a['failures'] and a['seats']==4 and a['lineage']==3 and a['arm']=='native'
assert old['schema']=='vc-r184-exact-prior-native-fingerprints/1' and old['prior_receipt_sha256']=='812756b0e2c502d9c4a20691c0a1c364994ffc2b35b8bb8a3d1c4c0df05da1d3'
for k in ('raw_menu','marks','tape','extra','own_worker_trace'):
 h=hashlib.sha256(json.dumps(a[k],sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest();assert h==old['fields'][k],f'actual prior authority mismatch {k}'
p=J(o/'actual/assets/paid-proof.json');assert p['id']==3 and p['worker']==1 and p['cell']==[64,10] and p['payment_tick']==201 and p['completion_observed_tick']==601 and p['bank_before']==[155,150,80] and p['bank_after']==[155,80,80] and p['cost']==[0,70,0] and p['controlled_model_api_not_raw_ui']
PY3
python3 "$S/audit_actual_barracks_source.py" "$OUT/actual/assets" --credit-pins-json "$OUT/actual/assets/credit-pins.json" --paid-proof-json "$OUT/actual/assets/paid-proof.json" --output "$OUT/actual/independent-barracks-source-audit.json"
# Preserve exact original applicable license bytes from verified official artifact.
python3 - "$S" "$OUT" <<'PY2'
from pathlib import Path
import hashlib,json
s,o=map(Path,__import__('sys').argv[1:]);J=lambda p:json.loads(p.read_bytes())
catalog=J(s/'licensed-source-catalog.json');receipt=J(s/'independent-actual-audit.json')
for k,v in catalog['credit_source_paths'].items():
 f='licenses/'+k.removeprefix('rebuild/');p=o/'reference/site'/f
 assert f in receipt['files'],f
 b=p.read_bytes();assert hashlib.sha256(b).hexdigest()==v['sha256'] and len(b)==v['bytes']
 dst=o/'actual'/f;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(b)
PY2
find "$OUT/actual" -maxdepth 2 -type f -print0 | sort -z | xargs -0 sha256sum >"$OUT/actual-evidence.sha256"
