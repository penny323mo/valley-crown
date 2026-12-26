#!/usr/bin/env bash
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd)"; cd "$D"
R="$1"; SOURCE="$2"
[[ ! -e "$R" ]]
mkdir -p "$R"/{downloads,data/godot/export_templates/4.6.3.stable,config,cache,official,fresh-official}
export XDG_DATA_HOME="$R/data" XDG_CONFIG_HOME="$R/config" XDG_CACHE_HOME="$R/cache" PYTHONDONTWRITEBYTECODE=1
: "${VC_R242D_FIRST_PROOF:?exact independently audited prior first proof path}"
cp "$VC_R242D_FIRST_PROOF" "$R/resume-first-proof.json"
gh api repos/penny323mo/valley-crown/actions/artifacts/17901542374 >"$R/prior-first-artifact-meta.json"
gh api repos/penny323mo/valley-crown/actions/artifacts/17901766835 >"$R/prior-first-log-meta.json"
gh api repos/penny323mo/valley-crown/actions/runs/51921378450 >"$R/prior-first-run-meta.json"
gh api repos/penny323mo/valley-crown/actions/jobs/160529166721 >"$R/prior-first-job-meta.json"
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 180 --max-filesize 57923790 -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/17901542374/zip" -o "$R/prior-first.zip"
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 120 --max-filesize 533635 -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/17901766835/zip" -o "$R/prior-actual-logs.zip"
python3 - "$R" <<'PY_FIRST'
from pathlib import Path
import json,hashlib,io,zipfile,sys,re
r=Path(sys.argv[1]);J=lambda p:json.loads(p.read_bytes());H=lambda b:hashlib.sha256(b).hexdigest();p=J(r/'resume-first-proof.json');a=J(r/'prior-first-artifact-meta.json');l=J(r/'prior-first-log-meta.json');j=J(r/'prior-first-job-meta.json');run=J(r/'prior-first-run-meta.json')
assert H((r/'resume-first-proof.json').read_bytes())=='3b13165913b3388e62a8b3f8062340290fefd0b489f0e934c7bd230b94e3ea05' and p['actual_reproduced_inherited_cardinality_failure'] and p['actual_corrected_cardinality_48_layout_pass'] and not p['actual_final_dual_export'] and not p['public']
assert a['id']==p['actual_failed_artifact']==17901542374 and a['size_in_bytes']==p['actual_failed_outer_bytes']==57923790 and a['digest']=='sha256:'+p['actual_failed_outer_sha256'] and not a['expired']
assert l['id']==p['actual_prior_logs_artifact']==17901766835 and l['size_in_bytes']==533635 and l['digest']=='sha256:'+p['actual_prior_logs_sha256'] and not l['expired']
assert a['workflow_run']['head_sha']==l['workflow_run']['head_sha']==run['head_sha']=='f7cbe3b2722f178fdac060fd2bd4c152155a207f' and a['workflow_run']['id']==l['workflow_run']['id']==run['id']==j['run_id']==p['actual_failed_run']==51921378450 and j['id']==p['actual_failed_job']==160529166721 and run['conclusion']==j['conclusion']=='failure'
b=(r/'prior-first.zip').read_bytes();assert len(b)==a['size_in_bytes'] and H(b)==p['actual_failed_outer_sha256']
with zipfile.ZipFile(io.BytesIO(b)) as z:
 assert z.testzip() is None and z.namelist()==['fresh-official/index.pck'];pack=z.read('fresh-official/index.pck');assert {'bytes':len(pack),'sha256':H(pack)}==p['actual_first_pack']
(r/'prior-first-index.pck').write_bytes(pack)
b=(r/'prior-actual-logs.zip').read_bytes();assert len(b)==l['size_in_bytes'] and H(b)==p['actual_prior_logs_sha256']
with zipfile.ZipFile(io.BytesIO(b)) as z:
 assert z.testzip() is None and len(z.namelist())==561 and p['actual_prior_exit0_count']==len(p['actual_prior_log_rows'])==279
 for n,v in p['actual_prior_log_rows'].items():
  log=z.read(n+'.log');ex=z.read(n+'.exit');assert H(log)==v['log_sha256'] and H(ex)==v['exit_sha256'] and ex.strip()==b'0' and not re.search(rb'(^|\s)(ERROR:|SCRIPT ERROR|SHADER ERROR|Parse Error)',log)
 assert H(z.read('uid-roundtrip.json'))==p['actual_uid_roundtrip_sha256']
PY_FIRST

# All inherited proof code and pin data must be the exact reviewed R025 files.
(
 cd ../r025-guarded
 printf '%s\n' '52e91c24e023505d8951d4e513706283029edd76e394f35a048aab1df63b75ab  scene_fields.py' 'bedd06d0a9b6c35c4098770138e5a9a8780c3d4df417432664a9ef075de13c2d  notice_container.py' | sha256sum -c
)
python3 - <<'PY'
import json,hashlib
from pathlib import Path
pins=json.loads(Path('pins.json').read_bytes());expected=json.loads(Path('approved.json').read_bytes())
assert expected['schema']=='vc-r242-title-plus-r236-private-pre-admission-export-only-v1' and expected['publish'] is False and expected['artifact_only'] and expected['reference_not_release']
assert expected['source_commit']==pins['source_commit']=='81e7595d70ea7cceb614c85f2fb94f62af877574' and expected['source_tree']==pins['source_tree']=='2e2eb403d8d4384622a8deeea2aef27bd009d8ff'
assert expected['bound_actual_donor_sha256']==pins['bound_actual_donor_sha256']=='c77335b28233a98d91f4b8c1c57118c9777c82554a00dbb167d83a575fa00ab9'
assert pins['actual_native_headless_admission_pending'] and expected['actual_headless_native_admission_pending'] and expected['private_pre_admission_export_only'] and not expected['native_model_admitted'] and not expected['public'] and 'actual_headless_native_admission_sha256' not in expected
assert hashlib.sha256(Path('pins.json').read_bytes()).hexdigest()==expected['pins_sha256']
assert pins['actual_native_title_optout_parity_verified'] and expected['actual_native_title_admission_sha256']==pins['actual_native_title_admission_sha256']==hashlib.sha256(Path('actual-native-title-admission.json').read_bytes()).hexdigest()
assert hashlib.sha256(Path('pack-contract.json').read_bytes()).hexdigest()==pins['pack_contract_sha256']
PY
function prove_ancestor() {
 local phase="$1" tip
 tip="$(git -C "$SOURCE" ls-remote origin refs/heads/main|cut -f1)"
 [[ "$tip" =~ ^[0-9a-f]{40}$ ]]
 # Only built-in ephemeral same-repository read token; no credentials in output.
 gh api "repos/penny323mo/valley-crown/compare/81e7595d70ea7cceb614c85f2fb94f62af877574...${tip}" >"$R/main-compare-$phase.json"
 python3 - "$tip" "$R/main-compare-$phase.json" "$R/main-ancestry-$phase.json" <<'PY'
import hashlib,json,sys
from pathlib import Path
tip,raw,out=sys.argv[1:]
b=Path(raw).read_bytes();a=json.loads(b);base='81e7595d70ea7cceb614c85f2fb94f62af877574';tree='2e2eb403d8d4384622a8deeea2aef27bd009d8ff'
assert a['base_commit']['sha']==base and a['base_commit']['commit']['tree']['sha']==tree and a['merge_base_commit']['sha']==base
assert a['behind_by']==0 and a['status'] in ('identical','ahead')
if tip==base:assert a['status']=='identical' and a['ahead_by']==0
else:assert a['status']=='ahead' and a['ahead_by']>0
if a.get('commits') and len(a['commits'])==a['total_commits']:assert a['commits'][-1]['sha']==tip
Path(out).write_text(json.dumps({'source_commit':base,'source_tree':tree,'observed_main':tip,'comparison_sha256':hashlib.sha256(b).hexdigest(),'status':a['status'],'behind_by':0},sort_keys=True,indent=2)+'\n')
PY
}
prove_ancestor initial
# Exact actual prior R242b native title opt-out artifact, before export.
gh api repos/penny323mo/valley-crown/actions/artifacts/17901144113 >"$R/title-native-meta.json"
gh api repos/penny323mo/valley-crown/actions/runs/51920436667 >"$R/title-native-run.json"
gh api repos/penny323mo/valley-crown/actions/jobs/160526156861 >"$R/title-native-job.json"
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 120 --max-filesize 20285 -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/17901144113/zip" -o "$R/title-native.zip"
python3 - "$D" "$R" <<'PY_TITLE'
from pathlib import Path
import hashlib,io,json,sys,zipfile,re
d,r=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest();J=lambda p:json.loads(p.read_bytes())
p=J(d/'actual-native-title-admission.json');a=J(r/'title-native-meta.json');run=J(r/'title-native-run.json');job=J(r/'title-native-job.json')
assert a['id']==p['actual_native_artifact']==17901144113 and a['size_in_bytes']==p['actual_native_artifact_bytes']==20285 and a['digest']=='sha256:'+p['actual_native_artifact_sha256'] and not a['expired']
assert a['workflow_run']['head_sha']==run['head_sha']==p['actual_activation']=='7e451c4e72aaa4412e2cd8bc0c93777fc2a69e03' and a['workflow_run']['id']==run['id']==job['run_id']==p['actual_run']==51920436667 and job['id']==p['actual_job']==160526156861 and run['conclusion']==job['conclusion']=='success'
assert p['actual_native_title_optout_parity'] and p['actual_all_492_checks'] and not p['actual_browser_title'] and not p['public']
for n,h in p['actual_four_native_candidate_sources'].items():assert H((d/n).read_bytes())==h
b=(r/'title-native.zip').read_bytes();assert len(b)==a['size_in_bytes'] and H(b)==p['actual_native_artifact_sha256']
with zipfile.ZipFile(io.BytesIO(b)) as z:
 assert z.testzip() is None
 for k,v in p['actual_native_receipts'].items():
  n='results/'+k;bb=z.read(n+'/receipt.json');x=json.loads(bb);assert H(bb)==v['sha256'] and x['checks']==v['checks']==123 and not x['failures'] and x['actual_nonweb'] and z.read(n+'/exit').strip()==b'0'
  assert not re.search(rb'(^|\s)(ERROR:|SCRIPT ERROR|SHADER ERROR|Parse Error)',z.read(n+'/actual.log'))
PY_TITLE
# Exact observed successful donor and read-only Actions token.
gh api "repos/penny323mo/valley-crown/actions/artifacts/17898115076" >"$R/donor-meta.json"
gh api "repos/penny323mo/valley-crown/actions/runs/51910310258" >"$R/donor-run.json"
gh api "repos/penny323mo/valley-crown/actions/jobs/160493831266" >"$R/donor-job.json"
python3 - "$R" <<'PY_DONOR'
import json,sys
from pathlib import Path
r=Path(sys.argv[1]);a=json.loads((r/'donor-meta.json').read_bytes());run=json.loads((r/'donor-run.json').read_bytes());job=json.loads((r/'donor-job.json').read_bytes())
assert a['id']==17898115076 and a['name']=='civic-crossroads-r220-nonwood-namespace-overlay-official-exact-reference-NOT-PUBLIC' and a['size_in_bytes']==67394303 and a['digest']=='sha256:5c342a965190d6bbf96bee67239c6bd895269917bc16f2dd773d597b23fdf0e2' and not a['expired']
assert a['workflow_run']['id']==run['id']==job['run_id']==51910310258 and job['id']==160493831266
assert run['status']==job['status']=='completed' and run['conclusion']==job['conclusion']=='success'
assert a['workflow_run']['head_sha']==run['head_sha']=='0d7efd7ab157eebcaa1d9418861918784b36a0ec' and job.get('head_sha') in (None,run['head_sha'])
PY_DONOR
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 180 --max-filesize 68000000 -H "Authorization: Bearer $GH_TOKEN" 'https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/17898115076/zip' -o "$R/actual-r220-crossroads-donor.zip"
python3 "$D/strict_crossroads_pack.py" donor-proof "$R/actual-r220-crossroads-donor.zip"
python3 "$D/strict_crossroads_pack.py" stage "$SOURCE" "$R/project"
curl -fSL --proto '=https' --retry 2 --max-time 300 --max-filesize 200000000 https://github.com/godotengine/godot-builds/releases/download/4.6.3-stable/Godot_v4.6.3-stable_linux.x86_64.zip -o "$R/downloads/godot.zip"
curl -fSL --proto '=https' --retry 2 --max-time 600 --max-filesize 2500000000 https://github.com/godotengine/godot-builds/releases/download/4.6.3-stable/Godot_v4.6.3-stable_export_templates.tpz -o "$R/downloads/templates.tpz"
echo "d0bc2113065e481c9c2c2b2c37daa4e8be3fe9e27f0ab9ab0b6096e9a37907f3  $R/downloads/godot.zip"|sha256sum -c
echo "3fbe2c0e2dec9d537ab9ec97bcf8da91dcf23357fc51f67092dd068d839290a8  $R/downloads/templates.tpz"|sha256sum -c
G="$R/downloads/Godot_v4.6.3-stable_linux.x86_64"
T="$XDG_DATA_HOME/godot/export_templates/4.6.3.stable/web_nothreads_release.zip"
unzip -p "$R/downloads/godot.zip" Godot_v4.6.3-stable_linux.x86_64 >"$G"
unzip -p "$R/downloads/templates.tpz" templates/web_nothreads_release.zip >"$T"
echo "f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3  $G"|sha256sum -c
echo "1446f79dc12f60ce5d244c39fb6628ec298337ca5c4f91a16491feea72aa1bc9  $T"|sha256sum -c
chmod +x "$G"
function exact_run() {
 local name="$1";shift
 set +e;timeout --kill-after=15 900 "$G" "$@" >"$R/$name.log" 2>&1;local rc=$?;set -e
 echo "$rc">"$R/$name.exit"
 if [[ "$rc" != 0 ]]||grep -Eq '(^|[[:space:]])(ERROR:|SCRIPT ERROR|SHADER ERROR|Parse Error)' "$R/$name.log";then tail -60 "$R/$name.log";return 1;fi
}
export VC_R159B_UID_CONTRACT="$D/pack-contract.json" VC_R159B_UID_RECEIPT="$R/uid-roundtrip.json"
exact_run exact-uid-roundtrip --headless --path "$R/project" --script "$D/verify_uid_roundtrip.gd"
exact_run import --headless --path "$R/project" --editor --import --quit
python3 "$D/strict_crossroads_pack.py" source-proof "$R/project"
# Do not rerun prior 276 exact check rows; genuine prior
# 279 actual exit0 logs and immutable first PCK independently verified.
python3 - "$R" <<'PY_UID'
from pathlib import Path
import sys,hashlib,json,zipfile
r=Path(sys.argv[1]);proof=json.loads((r/'resume-first-proof.json').read_bytes());prior=r/'prior-actual-logs.zip';h=lambda b:hashlib.sha256(b).hexdigest()
with zipfile.ZipFile(prior) as z:
 u=z.read('uid-roundtrip.json');assert h(u)==proof['actual_uid_roundtrip_sha256'] and (r/'uid-roundtrip.json').read_bytes()==u
assert h((r/'prior-first-index.pck').read_bytes())==proof['actual_first_pack']['sha256']
PY_UID
# Fresh exported cache must be materialized byte-for-byte from a real new
# first export; generated scene node IDs may differ between exact imports.
exact_run fresh-export --headless --path "$R/project" --export-release Web "$R/fresh-official/index.html"
python3 - "$D" "$R" <<'PY_COMPARE'
import sys,json
from pathlib import Path
d,r=map(Path,sys.argv[1:]);sys.path.insert(0,str(d))
import strict_crossroads_pack as g
g.load_config()
prior=g.load_donor(r/'actual-r220-crossroads-donor.zip');proof=prior[6]
oldraw=(r/'prior-first-index.pck').read_bytes();newraw=(r/'fresh-official/index.pck').read_bytes()
pin=json.loads((r/'resume-first-proof.json').read_bytes());assert g.row(oldraw)==pin['actual_first_pack']
_,_,ot,oe=g.parse(oldraw);_,_,nt,ne=g.parse(newraw)
assert set(oe)==set(ne) and len(oe)==1757 and len(proof)==44 and list(ot)==list(nt)
assert all(ne[k]==v for k,v in oe.items()if k not in proof),"actual new first export non-scene bytes changed"
assert oe[g.UID]==ne[g.UID] and len(g.uid_map(ne[g.UID]))==847
rows={}
for k in proof:
 a,f=g.canonical(g.expand(oe[k])[0]);b,h=g.canonical(g.expand(ne[k])[0])
 assert a==b and all(f[x]==h[x]for x in f if x!='node_ids')
 rows[k]={'actual_prior_raw':g.row(oe[k]),'actual_fresh_raw':g.row(ne[k]),'canonical':g.row(a),'only_native_generated_node_ids_may_differ':True}
(r/'resume-first-comparison.json').write_text(json.dumps({'schema':'vc-r242d-actual-prior-fresh-first-equivalence/1','actual_prior_first_pack':g.row(oldraw),'actual_new_first_pack':g.row(newraw),'actual_exact_non_scene_entries':len(oe)-len(proof),'actual_uid_cache_raw_exact':True,'actual_44_scene_canonical_and_fields_exact':True,'rows':rows,'actual_source_manifest_sha256':g.P['source_manifest_sha256'],'public':False},sort_keys=True,indent=2)+'\n')
PY_COMPARE
python3 "$D/strict_crossroads_pack.py" apply-old-cache "$R/project" "$R/fresh-official/index.pck" "$R/actual-r220-crossroads-donor.zip" "$R/cache-application.json"
exact_run export --headless --path "$R/project" --export-release Web "$R/official/index.html"
prove_ancestor final
set +e
(
 set -e
 python3 "$D/strict_crossroads_pack.py" final-audit "$R/project" "$R/fresh-official/index.pck" "$R/official/index.pck" "$R/actual-r220-crossroads-donor.zip" "$R/cache-application.json" "$R/pack-audit.json"
 python3 "$D/strict_crossroads_shell.py" final-site "$R/official" "$R/actual-r220-crossroads-donor.zip" "$R/pack-audit.json" "$R/reference"
) >"$R/reference-audit.log" 2>&1
rc=$?;set -e;cat "$R/reference-audit.log";echo "$rc">"$R/reference-audit.exit";exit "$rc"
