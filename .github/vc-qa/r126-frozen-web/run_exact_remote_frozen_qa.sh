#!/usr/bin/env bash
# Source-only QA template; never a product/PCK source, no overlay and no Pages.
# Run on remote ephemeral CI only AFTER actual R126 official artifact metadata.
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd)"
R="$1"; [[ ! -e "$R" ]]
: "${ARTIFACT_ID:?actual official artifact ID required}"
: "${ARTIFACT_BYTES:?actual official archive length required}"
: "${ARTIFACT_SHA:?actual official archive SHA required}"
: "${RUN_ID:?actual official run ID required}"
: "${ACTIVATION:?actual official activation commit required}"
: "${PCK_SHA:?actual independently pinned PCK hash required}"
: "${PCK_BYTES:?actual independently pinned PCK size required}"
: "${GH_TOKEN:?ephemeral read-only GitHub Actions token required}"
[[ "$ARTIFACT_ID" =~ ^[0-9]+$ && "$RUN_ID" =~ ^[0-9]+$ && "$ARTIFACT_BYTES" =~ ^[0-9]+$ && "$PCK_BYTES" =~ ^[0-9]+$ && "$ARTIFACT_SHA" =~ ^[0-9a-f]{64}$ && "$PCK_SHA" =~ ^[0-9a-f]{64}$ && "$ACTIVATION" =~ ^[0-9a-f]{40}$ ]]
mkdir -p "$R"/{downloads,qa-data,qa-config,qa-cache,evidence}
R="$(cd "$R" && pwd)"
echo "4bb45b593aa35fd149aad3fbdbb35655cec1777e1f6eb25b3d09b909f77fd86c  $D/qa_frozen_cold_guard_actual.gd" | sha256sum -c
echo "06ef361d633faccac5a66fab11906dec2471b450dd8be3b9232c0f9c57b027b5  $D/genuine-r120-qa-seed.json" | sha256sum -c
gh api "repos/penny323mo/valley-crown/actions/artifacts/$ARTIFACT_ID" > "$R/evidence/artifact-meta.json"
gh api "repos/penny323mo/valley-crown/actions/runs/$RUN_ID" > "$R/evidence/run-meta.json"
python3 - "$R/evidence" <<'PY'
import os,json,sys
from pathlib import Path
p=Path(sys.argv[1]);a=json.load(open(p/'artifact-meta.json'));r=json.load(open(p/'run-meta.json'))
assert a['id']==int(os.environ['ARTIFACT_ID']) and a['name']=='civic-forest-cold-guard-exact-reference-NOT-PUBLIC' and a['size_in_bytes']==int(os.environ['ARTIFACT_BYTES']) and a['digest']=='sha256:'+os.environ['ARTIFACT_SHA'] and not a['expired']
assert r['id']==a['workflow_run']['id']==int(os.environ['RUN_ID']) and r['status']=='completed' and r['conclusion']=='success' and r['head_sha']==a['workflow_run']['head_sha']==os.environ['ACTIVATION']
PY
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 180 --max-filesize 67000000 -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/$ARTIFACT_ID/zip" -o "$R/downloads/reference-outer.zip"
python3 - "$R" <<'PY'
import os,io,zipfile,hashlib,json,sys
from pathlib import Path
p=Path(sys.argv[1]);H=lambda b:hashlib.sha256(b).hexdigest();row=lambda b:{'bytes':len(b),'sha256':H(b)}
outer=(p/'downloads/reference-outer.zip').read_bytes();assert row(outer)=={'bytes':int(os.environ['ARTIFACT_BYTES']),'sha256':os.environ['ARTIFACT_SHA']}
with zipfile.ZipFile(io.BytesIO(outer)) as z:
 assert z.testzip() is None and sorted(z.namelist())==['cache-application.json','pack-audit.json','reference/reference-audit.json','reference/reference.zip']
 ar=z.read('reference/reference-audit.json');pack_audit=json.loads(z.read('pack-audit.json'));inner=z.read('reference/reference.zip')
assert H(ar)=='c83b7c3eb7cb212a46ea72dcc6d40350506f66b5d39ddaf26dc47fccfe1ab3d6'
a=json.loads(ar);assert a['archive']==row(inner)=={'bytes':66007508,'sha256':'8ecef28bd92bc563be774553ec98c2b95090185614e196f5566d88a85adbb02c'} and all(a[k]==v for k,v in pack_audit.items())
assert a['source_commit']=='d710830481bd6e2eb8563458edbc4e47b1581920' and a['source_tree']=='6e6f13f13c015a895fceecc95ab7f826dc74fd56' and a['source_manifest_sha256']=='7818f3c9dd75dc4dbc7dfb222032ed1265224ae5cf5dad2f51ab8b8e301a6ba9'
assert a['entry_count']==1620 and a['uid_count']==778 and a['scene_count']==45 and a['old_uid_exact'] and a['old_uid_raw_records_exact'] and a['exact_other_old_entries']==1619 and a['changed_old_non_scene']==['frontier_v14_civic_forest_canopy.gdc'] and not a['added_entries'] and not a['publish'] and not a['release_ready']
with zipfile.ZipFile(io.BytesIO(inner)) as z:
 assert z.testzip() is None and len(set(z.namelist()))==len(z.namelist())==60
 b=z.read('index.pck')
assert row(b)==a['pack']=={'bytes':int(os.environ['PCK_BYTES']),'sha256':os.environ['PCK_SHA']}
(p/'downloads/actual-index.pck').write_bytes(b)
(p/'evidence/reference-audit.json').write_bytes(ar)
(p/'evidence/frozen-input-proof.json').write_text(json.dumps({'outer':row(outer),'inner':row(inner),'pack':row(b),'source_commit':a['source_commit'],'source_tree':a['source_tree'],'official_audit_sha256':H(ar),'overlay':False,'scope':'actual official frozen PCK only; QA seed is prior genuine disposable browser slot'},indent=2)+'\n')
PY
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 300 --max-filesize 200000000 https://github.com/godotengine/godot-builds/releases/download/4.6.3-stable/Godot_v4.6.3-stable_linux.x86_64.zip -o "$R/downloads/godot.zip"
echo "d0bc2113065e481c9c2c2b2c37daa4e8be3fe9e27f0ab9ab0b6096e9a37907f3  $R/downloads/godot.zip" | sha256sum -c
G="$R/downloads/Godot_v4.6.3-stable_linux.x86_64"
unzip -p "$R/downloads/godot.zip" Godot_v4.6.3-stable_linux.x86_64 > "$G"; chmod +x "$G"
echo "f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3  $G" | sha256sum -c
cd "$R"
set +e
timeout --kill-after=15 240 env XDG_CACHE_HOME="$R/qa-cache" XDG_CONFIG_HOME="$R/qa-config" XDG_DATA_HOME="$R/qa-data" VC_N=4 VC_W=844 VC_PHASE=cold VC_SEED="$D/genuine-r120-qa-seed.json" VC_OUT="$R/evidence/receipt.json" "$G" --headless --audio-driver Dummy --main-pack "$R/downloads/actual-index.pck" --script "$D/qa_frozen_cold_guard_actual.gd" > "$R/evidence/actual.log" 2>&1
rc=$?;set -e;echo "$rc" > "$R/evidence/actual.exit"
[[ "$rc" == 0 ]]
python3 - "$R/evidence" <<'PY'
import json,sys,hashlib,re
from pathlib import Path
p=Path(sys.argv[1]);r=json.load(open(p/'receipt.json'));log=(p/'actual.log').read_bytes()
assert r['checks']==259 and not r['failures'] and r['cold'] and r['count']==4 and not re.search(rb'(^|\s)(ERROR:|SCRIPT ERROR|SHADER ERROR|Parse Error)',log)
print('ACTUAL FROZEN OFFICIAL R126 COLD PASS 259/259',hashlib.sha256((p/'receipt.json').read_bytes()).hexdigest())
PY
# Upload only evidence/ via a separate explicitly authorized remote QA workflow.
# Do not upload user or persistent profiles, temporary runtime/engine or PCK again.
