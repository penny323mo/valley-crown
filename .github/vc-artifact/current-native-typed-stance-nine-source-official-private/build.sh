#!/usr/bin/env bash
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd -P)";R="$1";SOURCE="$2";P="$(cd "$D/../civic-crossroads-current-native-v281-ridge-classifier-private-official" && pwd -P)"
P5="$D/../current-829-native-cpu-outpost-cache-cold-union-official-private";A="$D/../civic-crossroads-current-live-donor-polearm-native-official-cleanup-private";N="$D/../civic-crossroads-current-live-donor-polearm-native-private";M="$D/../civic-crossroads-current-native-mounted-arm-pose-event-source-private"
(cd "$P5";sha256sum -c SHA256SUMS);(cd "$A";sha256sum -c SHA256SUMS);(cd "$N";sha256sum -c SHA256SUMS);(cd "$M";sha256sum -c SHA256SUMS;sha256sum -c SHA256SUMS.TABS)
[[ "${GITHUB_ACTIONS:-}" == true && ! -e "$R" ]]
mkdir -p "$R"/{downloads,data/godot/export_templates/4.6.3.stable,config,cache,official,fresh-official}
export XDG_DATA_HOME="$R/data" XDG_CONFIG_HOME="$R/config" XDG_CACHE_HOME="$R/cache" PYTHONDONTWRITEBYTECODE=1
(cd "$D";sha256sum -c SHA256SUMS);(cd "$P";sha256sum -c SHA256SUMS)
test "$(sha256sum "$P/build-ci.sh"|cut -d' ' -f1)" = c1b4f69574cf8147527cfd4ef123f1d7de698abf15c63b73a1473c236f7dbaf2
# Exact independently verified real source adoption, no assertion of browser qualification.
python3 - "$D" <<'PYLOCAL'
import hashlib,json,sys
from pathlib import Path
d=Path(sys.argv[1]);H=lambda b:hashlib.sha256(b).hexdigest();a=json.loads((d/'actual-local-admission.json').read_bytes())
assert a['actual_paid_native_checks']==728 and a['actual_count_new_cold_checks']==95 and a['actual_old4_cold_parity'] and a['actual_old4_new_parity'] and not a['public']
for k,h in a['proof'].items():assert H((d/k).read_bytes())==h
p=json.loads((d/'actual-native-paid-union-parity.json').read_bytes());assert sum(x['checks'] for x in p.values())==728 and all(x['actual_receipt_semantic_exact'] and x['receipt_sha256']==x['reference_receipt_sha256'] for x in p.values())
for n,k in [('actual-old4-parity.json','canonical_packet_exact'),('actual-old4-cold-parity.json','canonical_packet_exact')]:assert json.loads((d/n).read_bytes())[k]
PYLOCAL
# Bind actual already approved five-source official donor and mounted current actual source.
gh api repos/penny323mo/valley-crown/actions/artifacts/17952400313 >"$R/donor-meta.json"
gh api repos/penny323mo/valley-crown/actions/jobs/160932303010 >"$R/donor-job.json"
gh api repos/penny323mo/valley-crown/actions/artifacts/17948442344 >"$R/mounted-meta.json"
gh api repos/penny323mo/valley-crown/actions/jobs/160907965161 >"$R/mounted-job.json"
python3 - "$R" <<'PY'
import pathlib,json,sys
p=pathlib.Path(sys.argv[1]);j=lambda n:json.loads((p/n).read_bytes())
for prefix,aid,size,sha,run,job,commit in [
('donor',17952400313,67500797,'7133b161b6076cd256c2812a2ada7af489e47ac1fe762720d8d69e376a79c6c3',52048071824,160932303010,'2daa8aad19c656687601b46512dbd073f375ec7c'),
('mounted',17948442344,2633275,'424b21baa1e1f69fafaa386d64244cb1fdb54226059a3bbbe3fc3f4411784c30',52040537262,160907965161,'f6275b5c7482080db930399cc55d28a3963869c1')]:
 a,b=j(prefix+'-meta.json'),j(prefix+'-job.json');assert a['id']==aid and a['size_in_bytes']==size and a['digest']=='sha256:'+sha and not a['expired'] and a['workflow_run']['head_sha']==commit and a['workflow_run']['id']==b['run_id']==run and b['id']==job and b['conclusion']=='success'
PY
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 300 --max-filesize 67500797 -H "Authorization: Bearer $GH_TOKEN" https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/17952400313/zip -o "$R/donor.zip"
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 120 --max-filesize 2633275 -H "Authorization: Bearer $GH_TOKEN" https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/17948442344/zip -o "$R/mounted.zip"
python3 - "$R/mounted.zip" <<'PY'
from pathlib import Path
import sys,hashlib,zipfile,json
p=Path(sys.argv[1]);H=lambda b:hashlib.sha256(b).hexdigest()
assert p.stat().st_size==2633275 and H(p.read_bytes())=='424b21baa1e1f69fafaa386d64244cb1fdb54226059a3bbbe3fc3f4411784c30'
with zipfile.ZipFile(p) as z:
 assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
 r=z.read('native-mixed-run/actual/receipt.json');assert H(r)=='a3148c2313d709c28d4a473f5ec8f16bdd235ccebea58941c5502343b35007aa';q=json.loads(r);m=q['actual_mixed_formation']
 assert q['checks']==73 and not q['failures'] and q['native_only'] and not q['webgpu_rendered'] and m['actual_all_paid_roles_hit_and_native_pose_observed'] and m['actual_mounted_wire_same_frame_optout_reset_no_event_replay'] and m['actual_no_opponent_orders'] and m['actual_no_model_injection'] and set(m['actual_hit_roles'])=={'spear','bow','horse'}
PY
for row in '17952057098 nine-proof 3378762' '17952121757 stance-proof 796737';do
 read -r id label size <<<"$row"
 gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/$id" >"$R/$label-meta.json"
 curl -fsSL --proto '=https' --proto-redir '=https' --max-time 180 --max-filesize "$size" -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/$GITHUB_REPOSITORY/actions/artifacts/$id/zip" -o "$R/$label.zip"
done
gh api "repos/$GITHUB_REPOSITORY/actions/jobs/160937971079" >"$R/stance-proof-job.json"
python3 - "$R" "$D" <<'PY_STANCE_PRIOR'
from pathlib import Path
import hashlib,json,sys,zipfile
r,d=map(Path,sys.argv[1:]);H=lambda b:hashlib.sha256(b).hexdigest();J=lambda n:json.loads((r/n).read_bytes())
for n,id,size,h,run,job,commit,jobfile in [
('nine-proof',17952057098,3378762,'eddf8d4d2eb4cd2f01c8a2528cb2716072402a6721b6532b3a8ae186e1e873e0',52048071824,160932303010,'2daa8aad19c656687601b46512dbd073f375ec7c','donor-job.json'),
('stance-proof',17952121757,796737,'dbffcde223b72174ceb6661315200af5291725f8997f53ce868645f955a78255',52049821750,160937971079,'93b969f25422151798d4fc66c7d254191548e963','stance-proof-job.json')]:
 a=J(n+'-meta.json');j=J(jobfile);p=r/(n+'.zip')
 assert p.stat().st_size==size and H(p.read_bytes())==h and a['id']==id and a['size_in_bytes']==size and a['digest']=='sha256:'+h and not a['expired'] and a['workflow_run']['head_sha']==commit and a['workflow_run']['id']==j['run_id']==run and j['id']==job and j['conclusion']=='success'
 with zipfile.ZipFile(p) as z:assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
p=json.loads((d/'actual-nine-source-independent-pin.json').read_bytes())
with zipfile.ZipFile(r/'nine-proof.zip') as z:
 for n,k in [('armour-compiled/actual/receipt.json','armour'),('actual-cold-gate-compiled/cold/receipt.json','cold4'),('actual-count-cold-gate-compiled/cold2/receipt.json','cold2'),('actual-count-cold-gate-compiled/new2/receipt.json','new2'),('actual-count-cold-gate-compiled/new4/receipt.json','new4'),('actual-count-cold-gate-compiled/new6/receipt.json','new6')]:
  b=z.read(n);q=json.loads(b);a=p['actual_native_compiled_'+k];assert H(b)==a['sha256'] and q['checks']==a['checks'] and not q['failures']
 q=json.loads(z.read('mounted-compiled/actual/receipt.json'));assert q['checks']>=73 and not q['failures'] and q['actual_mixed_formation']['actual_all_paid_roles_hit_and_native_pose_observed']
with zipfile.ZipFile(r/'stance-proof.zip')as z:
 for phase,h,c in [('write','185510bc22aa6bb5faafad4a84160dd8b2cba98e25c6d3f6a3eabc82a2c9fd28',76),('cold','403d464036047444d3a6a19baee666631ea05909082541ac72075e7e1cfd10a2',40)]:
  b=z.read('actual/'+phase+'/receipt.json');q=json.loads(b);assert H(b)==h and q['checks']==c and not q['failures'] and q['native_only'] and not q['browser'] and not q['public']
PY_STANCE_PRIOR
python3 "$D/official-guard.py" donor-proof "$R/donor.zip"
python3 "$D/official-guard.py" stage "$SOURCE" "$R/project" "$R/donor.zip"
curl -fSL --proto '=https' --retry 2 --max-time 300 --max-filesize 200000000 https://github.com/godotengine/godot-builds/releases/download/4.6.3-stable/Godot_v4.6.3-stable_linux.x86_64.zip -o "$R/downloads/godot.zip"
curl -fSL --proto '=https' --retry 2 --max-time 600 --max-filesize 2500000000 https://github.com/godotengine/godot-builds/releases/download/4.6.3-stable/Godot_v4.6.3-stable_export_templates.tpz -o "$R/downloads/templates.tpz"
echo "d0bc2113065e481c9c2c2b2c37daa4e8be3fe9e27f0ab9ab0b6096e9a37907f3  $R/downloads/godot.zip"|sha256sum -c
echo "3fbe2c0e2dec9d537ab9ec97bcf8da91dcf23357fc51f67092dd068d839290a8  $R/downloads/templates.tpz"|sha256sum -c
G="$R/downloads/Godot_v4.6.3-stable_linux.x86_64";T="$XDG_DATA_HOME/godot/export_templates/4.6.3.stable/web_nothreads_release.zip"
unzip -p "$R/downloads/godot.zip" Godot_v4.6.3-stable_linux.x86_64 >"$G";unzip -p "$R/downloads/templates.tpz" templates/web_nothreads_release.zip >"$T";chmod +x "$G"
echo "f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3  $G"|sha256sum -c
echo "1446f79dc12f60ce5d244c39fb6628ec298337ca5c4f91a16491feea72aa1bc9  $T"|sha256sum -c
function exact_run() {
 local name="$1";shift;set +e
 timeout --kill-after=20 1000 "$G" "$@" >"$R/$name.log" 2>&1;local rc=$?;set -e;echo "$rc">"$R/$name.exit"
 if [[ "$rc" != 0 ]]||grep -Eq '(^|[[:space:]])(ERROR:|SCRIPT ERROR|SHADER ERROR|Parse Error)' "$R/$name.log";then tail -60 "$R/$name.log";return 1;fi
}
export VC_R159B_UID_CONTRACT="$D/uid-contract.json" VC_R159B_UID_RECEIPT="$R/uid-roundtrip.json"
exact_run exact-uid-roundtrip --headless --path "$R/project" --script "$D/verify_uid_roundtrip.gd"
exact_run import --headless --path "$R/project" --editor --import --quit
python3 "$D/official-guard.py" source-proof "$R/project"
# Exact prior native parser/regression suite, unchanged, on candidate source.
python3 - "$P" "$R" <<'PY'
import sys,hashlib
from pathlib import Path
p,r=map(Path,sys.argv[1:]);b=(p/'build-ci.sh').read_bytes();assert hashlib.sha256(b).hexdigest()=='c1b4f69574cf8147527cfd4ef123f1d7de698abf15c63b73a1473c236f7dbaf2'
s=b.decode();a=s.index('exact_run check-launch ');z=s.index('exact_run fresh-export ',a);(r/'prior-exact-regression-suite.sh').write_text(s[a:z])
PY
(
 D="$P";source "$R/prior-exact-regression-suite.sh"
)
exact_run fresh-export --headless --path "$R/project" --export-release Web "$R/fresh-official/index.html"
python3 "$D/official-guard.py" cache "$R/project" "$R/fresh-official/index.pck" "$R/donor.zip" "$R/cache-application.json"
exact_run export --headless --path "$R/project" --export-release Web "$R/official/index.html"
python3 "$D/official-guard.py" audit "$R/project" "$R/fresh-official/index.pck" "$R/official/index.pck" "$R/donor.zip" "$R/cache-application.json" "$R/pack-audit.json"
# Prior ridge/current outpost scope replay genuine compiled candidate; no source overlay here.
bash "$P/verify-ridge-classifier-replay.sh" "$P" "$R" "$G" compiled
# Exact compiled candidate native ordinary New and same actual prior paid seed Continue.
O="$R/actual-cold-gate-compiled";mkdir "$O"
for mode in new cold; do
 dst="$O/$mode";mkdir -p "$dst" "$O/home-$mode"/{data,config,cache}
 export VC_RIDGE_COLD_MODE="$mode" VC_RIDGE_COLD_SEED="$P5/actual-warm-market.transport.json" VC_RIDGE_COLD_RECEIPT="$dst/receipt.json" VC_RIDGE_COLD_PACKET="$dst/packet.json"
 set +e
 XDG_DATA_HOME="$O/home-$mode/data" XDG_CONFIG_HOME="$O/home-$mode/config" XDG_CACHE_HOME="$O/home-$mode/cache" timeout --kill-after=15 900 "$G" --headless --main-pack "$R/official/index.pck" --audio-driver Dummy --resolution 844x390 --script "$P5/qa-ridge-cold-seed-observe.gd" >"$dst/actual.log" 2>&1
 rc="$?";set -e;echo "$rc">"$dst/actual.exit";[[ "$rc" == 0 ]] || { tail -80 "$dst/actual.log";exit 1; }
 if grep -Eq '(^|[[:space:]])(ERROR:|SCRIPT ERROR|SHADER ERROR|Parse Error)' "$dst/actual.log";then tail -80 "$dst/actual.log";exit 1;fi
done
python3 - "$O" <<'PY_NATIVE'
import sys,json,hashlib
from pathlib import Path
d=Path(sys.argv[1]);H=lambda b:hashlib.sha256(b).hexdigest();out={}
for mode in ['new','cold']:
 p=d/mode;b=(p/'receipt.json').read_bytes();x=json.loads(b);assert not x['failures'] and x['native_only'] and not x['webgpu_rendered'] and x['actual_first_ridge_eligible'] and x['actual_second_ridge_eligible'] and x['actual_private_native_latch_id']==0
 if mode=='cold':assert x['actual_pure_ready_before_mount'] is False and x['actual_pure_ready_at_mount'] is False and x['actual_pure_publish_ready_after_mount'] is True and x['actual_seed_sha256']=='b648216dfc6d5844850dc2582af94eb4b529b644d354577d7dc856f6af97eaf6'
 else:assert x['actual_pure_publish_ready_after_mount'] is False
 assert H((p/'packet.json').read_bytes())==x['actual_first_packet_sha256']
 out[mode]={'receipt_sha256':H(b),'packet_sha256':x['actual_first_packet_sha256'],'checks':x['checks']}
(d/'compiled-cold-gate-audit.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
PY_NATIVE
# Exact current native direct CPU actual scopes verified; compiled native default route source parity unchanged, actual browser opt-in pending.
command -v xvfb-run || { sudo apt-get update;sudo apt-get install -y xvfb xauth; }
# Actual independent paid both variants against compiled bridge; overlay ONLY test/controller.
mkdir -p "$R/armour-compiled/packer" "$R/armour-compiled/qa" "$R/armour-compiled/actual/"{data,config,cache}
cp "$A/pack-qa-only.gd" "$R/armour-compiled/packer/pack.gd"
cp "$N/project.godot" "$R/armour-compiled/packer/project.godot"
cp "$N/frontier_paid_village_opening.gd" "$R/armour-compiled/qa/"
cp "$A/qa-cleanup.gd" "$R/armour-compiled/qa/qa_paid_village_native_visible.gd"
test "$(sha256sum "$R/armour-compiled/qa/qa_paid_village_native_visible.gd"|cut -d' ' -f1)" = 50bc034b31b49e02b732fb2c3977d7856b236effaf3a28fb7f49229242c22733
exact_run armour-qa-pack --headless --path "$R/armour-compiled/packer" --script "$R/armour-compiled/packer/pack.gd" -- "$R/armour-compiled/qa" "$R/armour-compiled/qa-only.pck"
d="$R/armour-compiled/actual";gdc="$(python3 - "$R/pack-audit.json" <<'PY'
import json,sys
print(json.load(open(sys.argv[1]))['entries']['frontier_v21_crossroads_webgpu_bridge.gdc']['sha256'])
PY
)"
set +e
env HOME="$d" XDG_DATA_HOME="$d/data" XDG_CONFIG_HOME="$d/config" XDG_CACHE_HOME="$d/cache" GODOT_SILENCE_ROOT_WARNING=1 VC_COMPILED_ARMOUR_GDC_SHA="$gdc" VC_ROLE_OVERLAY="$R/armour-compiled/qa-only.pck" VC_ROLE_NATIVE_IDENTITY_DIR="$d" VC_R185_LINEAGE=3 VC_R185_RECEIPT="$d/receipt.json" VC_R210_PRELUDE_PNG="$d/actual-native-before-paid.png" LP_NUM_THREADS=2 timeout --kill-after=20 800 xvfb-run -a -s "-screen 0 1280x720x24 -nolisten tcp" "$G" --main-pack "$R/official/index.pck" --rendering-method gl_compatibility --rendering-driver opengl3 --audio-driver Dummy --resolution 844x390 --script "$A/bootstrap-compiled.gd" >"$d/actual.log" 2>&1
rc=$?;set -e;echo "$rc">"$d/actual.exit";[[ "$rc" = 0 ]] || { tail -50 "$d/actual.log";exit 1; }
if grep -Eq '(^|[[:space:]])(ERROR:|SCRIPT ERROR|SHADER ERROR|Parse Error)' "$d/actual.log";then tail -60 "$d/actual.log";exit 1;fi
python3 "$A/audit-compiled-native.py" "$d" >"$R/armour-compiled/compiled-independent.json"
# Mounted source proof on genuinely compiled official model and bridge; overlay only test/controller.
mkdir -p "$R/mounted-compiled/packer" "$R/mounted-compiled/qa" "$R/mounted-compiled/actual/"{data,config,cache}
cp "$A/pack-qa-only.gd" "$R/mounted-compiled/packer/pack.gd"
cp "$M/project.godot" "$R/mounted-compiled/packer/project.godot"
cp "$M/frontier_paid_village_opening.gd" "$M/qa_paid_village_native_visible.gd" "$R/mounted-compiled/qa/"
test "$(sha256sum "$R/mounted-compiled/qa/qa_paid_village_native_visible.gd"|cut -d' ' -f1)" = 70027a6d18716ee77db0710900068f18ca03d24c2afed286ae26f22c6841d654
exact_run mounted-qa-pack --headless --path "$R/mounted-compiled/packer" --script "$R/mounted-compiled/packer/pack.gd" -- "$R/mounted-compiled/qa" "$R/mounted-compiled/qa-only.pck"
d="$R/mounted-compiled/actual";read -r bridge model < <(python3 - "$R/pack-audit.json" <<'PY'
import json,sys
e=json.load(open(sys.argv[1]))['entries'];print(e['frontier_v21_crossroads_webgpu_bridge.gdc']['sha256'],e['frontier_team_match.gdc']['sha256'])
PY
)
set +e
env HOME="$d" XDG_DATA_HOME="$d/data" XDG_CONFIG_HOME="$d/config" XDG_CACHE_HOME="$d/cache" GODOT_SILENCE_ROOT_WARNING=1 VC_COMPILED_MOUNTED_BRIDGE_GDC_SHA="$bridge" VC_COMPILED_MOUNTED_MODEL_GDC_SHA="$model" VC_ROLE_OVERLAY="$R/mounted-compiled/qa-only.pck" VC_ROLE_NATIVE_IDENTITY_DIR="$d" VC_R185_LINEAGE=3 VC_R185_RECEIPT="$d/receipt.json" VC_R210_PRELUDE_PNG="$d/actual-native-before-paid.png" LP_NUM_THREADS=2 timeout --kill-after=20 2200 xvfb-run -a -s "-screen 0 1280x720x24 -nolisten tcp" "$G" --main-pack "$R/official/index.pck" --rendering-method gl_compatibility --rendering-driver opengl3 --audio-driver Dummy --resolution 844x390 --script "$D/bootstrap-compiled-mounted.gd" >"$d/actual.log" 2>&1
rc=$?;set -e;echo "$rc">"$d/actual.exit";[[ "$rc" == 0 ]] || { tail -60 "$d/actual.log";exit 1; }
if grep -Eq '(^|[[:space:]])(ERROR:|SCRIPT ERROR|SHADER ERROR|Parse Error)' "$d/actual.log";then tail -60 "$d/actual.log";exit 1;fi
python3 - "$d" <<'PY'
from pathlib import Path
import json,sys,hashlib,struct
d=Path(sys.argv[1]);H=lambda v:hashlib.sha256(v).hexdigest();q=json.loads((d/'receipt.json').read_bytes());m=q['actual_mixed_formation']
assert q['checks']>=73 and not q['failures'] and q['native_only'] and not q['webgpu_rendered'] and m['actual_all_paid_roles_hit_and_native_pose_observed'] and m['actual_native_mount_committed_impact_pose_sampled'] and m['actual_native_mount_wire_clip_not_inferred'] and m['actual_mounted_wire_same_frame_optout_reset_no_event_replay'] and m['actual_no_opponent_orders'] and m['actual_no_model_injection'] and set(m['actual_hit_roles'])=={'spear','bow','horse'}
p=m['actual_mounted_wire_proofs'];assert p and all(x['actual_default_off_all_other_fields_exact'] for x in p)
h=[x for x in p if x['label'].startswith('mixed-actual-native-mounted-commit-')];assert h and any(r.get('mounted_visual_event',{}).get('tick')==x['tick'] for x in h for r in x['rows'] if r['id']==m['actual_own_paid_ids'][2])
for w in m['packets']:
 raw=(d/(w['label']+'.json')).read_bytes();png=(d/(w['label']+'.png')).read_bytes();assert H(raw)==w['packet_sha256'] and H(png)==w['png_sha256'] and struct.unpack('>II',png[16:24])==(844,390)
 for a in json.loads(raw)['actors']:
  if a['team']==1:assert not set(a)&{'hp','mode','cargo_amount','cool','target','goal','path'}
print('ACTUAL_COMPILED_CURRENT_MOUNTED_SOURCE_MIXED_NATIVE_NOT_WEBGPU')
PY
# Reuse exact original actual old/source paid evidence; run new compiled
# candidate through the identical three-count geometry/ledger packet audits.
gh api repos/penny323mo/valley-crown/actions/artifacts/17939294034 >"$R/paid-logs-meta.json"
python3 - "$R/paid-logs-meta.json" <<'PYLOG'
import json,sys
p=json.load(open(sys.argv[1]));assert p['id']==17939294034 and p['size_in_bytes']==1925832 and p['digest']=='sha256:90ab7e6cafee6505842b79ba336983f39d34e5a580807bf78cfcef2182220f1d' and not p['expired'] and p['workflow_run']['id']==52019735714 and p['workflow_run']['head_sha']=='22aa4ddf3c923040f908e6367040e3aedc484e20'
PYLOG
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 180 --max-filesize 1925832 -H "Authorization: Bearer $GH_TOKEN" https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/17939294034/zip -o "$R/paid-logs.zip"
python3 - "$R" <<'PYPAID'
import sys,hashlib,zipfile
from pathlib import Path
r=Path(sys.argv[1]);b=r/'paid-logs.zip';assert hashlib.sha256(b.read_bytes()).hexdigest()=='90ab7e6cafee6505842b79ba336983f39d34e5a580807bf78cfcef2182220f1d'
with zipfile.ZipFile(b) as z:
 assert z.testzip() is None
 for arm in ['old2','old4','old6','source2','source4','source6']:
  names=[n for n in z.namelist() if n.startswith('paid-native-replay/'+arm+'/')]
  assert len(names)==9
  for n in names:
   assert n.count('/')==2 and '..' not in n and not n.endswith('/')
   p=r/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(z.read(n))
PYPAID
Q="$D/../civic-crossroads-current-native-recovered-square2-hex6-paid-v3-private-official"
(cd "$Q";sha256sum -c SHA256SUMS)
bash "$Q/verify-paid-replay.sh" "$Q" "$R" "$G" compiled
O="$R/actual-count-cold-gate-compiled";mkdir "$O"
for arm in new2 new4 new6 cold2; do
 mode="${arm%?}";count="${arm: -1}"
 dst="$O/$arm";mkdir -p "$dst" "$O/home-$arm"/{data,config,cache}
 export VC_COUNT_COLD_COUNT="$count" VC_COUNT_COLD_BASELINE=0 VC_RIDGE_COLD_MODE="$mode" VC_RIDGE_COLD_SEED="$D/actual-earned-2p.transport.json" VC_RIDGE_COLD_RECEIPT="$dst/receipt.json" VC_RIDGE_COLD_PACKET="$dst/packet.json"
 set +e
 XDG_DATA_HOME="$O/home-$arm/data" XDG_CONFIG_HOME="$O/home-$arm/config" XDG_CACHE_HOME="$O/home-$arm/cache" timeout --kill-after=15 900 "$G" --headless --main-pack "$R/official/index.pck" --audio-driver Dummy --resolution 844x390 --script "$D/qa-count-cold-native.gd" >"$dst/actual.log" 2>&1
 rc="$?";set -e;echo "$rc">"$dst/actual.exit";[[ "$rc" == 0 ]] || { tail -80 "$dst/actual.log";exit 1; }
 if grep -Eq '(^|[[:space:]])(ERROR:|SCRIPT ERROR|SHADER ERROR|Parse Error)' "$dst/actual.log";then tail -80 "$dst/actual.log";exit 1;fi
done
python3 - "$O" <<'PY_NATIVE'
import sys,json,hashlib
from pathlib import Path
d=Path(sys.argv[1]);H=lambda b:hashlib.sha256(b).hexdigest();out={}
for arm in ['new2','new4','new6','cold2']:
 p=d/arm;b=(p/'receipt.json').read_bytes();x=json.loads(b);assert not x['failures'] and x['native_only'] and not x['webgpu_rendered'] and x['actual_first_ridge_eligible'] and x['actual_second_ridge_eligible'] and x['actual_private_native_latch_id']==0
 if arm=='cold2':assert x['actual_pure_ready_before_mount'] is False and x['actual_pure_ready_at_mount'] is False and x['actual_pure_publish_ready_after_mount'] is True and x['actual_seed_sha256']=='5d4b593622f6de46ce779a84cabd2f1fe4444278285d818902a17d91a0227695'
 else:assert x['actual_pure_publish_ready_after_mount'] is False
 assert H((p/'packet.json').read_bytes())==x['actual_first_packet_sha256']
 out[arm]={'receipt_sha256':H(b),'packet_sha256':x['actual_first_packet_sha256'],'checks':x['checks']}
(d/'compiled-cold-gate-audit.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
PY_NATIVE

# New compiled optional native stance, genuinely two independent native OS processes and isolated dual slots.
d="$R/stance-compiled";mkdir -p "$d"/{actual/data,actual/config,actual/cache,packer}
cp "$D/project.godot" "$d/packer/project.godot";cp "$D/pack-stance-qa-only.gd" "$d/packer/pack.gd"
exact_run stance-qa-pack --headless --path "$d/packer" --script "$d/packer/pack.gd" -- "$D/qa_current_typed_stance.gd" "$d/qa-only.pck"
python3 - "$D" "$R" "$d" <<'PY_ID'
import json,sys
from pathlib import Path
D,R,d=map(Path,sys.argv[1:]);q=json.loads((D/'source-delta.json').read_bytes());p=json.loads((R/'pack-audit.json').read_bytes());e=p['entries']
ids=json.loads((D/'compiled-stance-keep.json').read_bytes());n=set(q['replaced_sources'])|{r['source'] for r in q['new_uid_source'].values()}
assert len(ids)==8 and len(n)==18 and not(set(ids)&n)
for k,v in ids.items():assert v==[e[k+'.remap']['sha256'],e[k+'c']['sha256']]
for k in n:ids[k]=[e[k+'.remap']['sha256'],e[k+'c']['sha256']]
assert len(ids)==26 and p['uid_count']==857 and p['entry_count']==1777 and p['old_uid_raw_records_exact'] and p['exact_other_old_entries']==1750 and not any('qa_current_typed_stance' in k for k in e)
(d/'actual-compiled-identity.json').write_text(json.dumps(ids,sort_keys=True,separators=(',',':'))+'\n')
PY_ID
O="$d/actual";mkdir -p "$O"/{write,cold}
for phase in write cold; do
 P="$O/$phase";set +e
 env HOME="$O" XDG_DATA_HOME="$O/data" XDG_CONFIG_HOME="$O/config" XDG_CACHE_HOME="$O/cache" GODOT_SILENCE_ROOT_WARNING=1 VC_STANCE_COMPILED_IDENTITY="$d/actual-compiled-identity.json" VC_ROLE_OVERLAY="$d/qa-only.pck" VC_STANCE_TYPED_OUT="$P" VC_STANCE_PRODUCT_PHASE="$phase" LP_NUM_THREADS=2 timeout --kill-after=20 1100 xvfb-run -a -s "-screen 0 1280x720x24 -nolisten tcp" "$G" --main-pack "$R/official/index.pck" --rendering-method gl_compatibility --rendering-driver opengl3 --audio-driver Dummy --resolution 844x390 --script "$D/bootstrap-compiled-stance.gd" >"$P/actual.log" 2>&1
 rc=$?;set -e;echo "$rc">"$P/actual.exit";tail -40 "$P/actual.log";[[ "$rc" == 0 ]] || exit 1
 if grep -Eq '(^|[[:space:]])(ERROR:|SCRIPT ERROR|SHADER ERROR|Parse Error)' "$P/actual.log";then exit 1;fi
done
python3 - "$O" <<'PY'
from pathlib import Path
import hashlib,json,sys
p=Path(sys.argv[1]);a=json.loads((p/'write/receipt.json').read_bytes());b=json.loads((p/'cold/receipt.json').read_bytes())
for r,n in [(a,'write'),(b,'cold')]:
 assert r['phase']==n and not r['failures'] and r['native_only'] and not r['browser'] and not r['public'] and r['checks']==({'write':76,'cold':40}[n]) and r['screens']
 for x in r['screens']:
  f=p/n/x['file'];assert f.is_file() and hashlib.sha256(f.read_bytes()).hexdigest()==x['sha256'] and x['native_not_webgpu']
A=a['actual'];B=b['actual'];assert A['actual_old_storage_preserved'] and B['actual_both_slot_bytes_unchanged'] and B['actual_independent_native_process'] and A['kind']=='defend'
assert A['old']['sha256']==B['old_sha256'] and A['new']['sha256']==B['new_sha256'] and A['old']['text_sha256']==B['old_text_sha256'] and A['new']['text_sha256']==B['new_text_sha256'] and A['actor']==B['actor'] and A['new']['tick']==B['restored_tick'] and A['new']['current_sha256']==B['current_sha256'] and A['new']['explored_sha256']==B['explored_sha256']
print('ACTUAL_PRIVATE_NATIVE_STANCE_TITLE_RAW_UI_SAVE_INDEPENDENT_PROCESS_CONTINUE_NOT_WEBGPU')
PY

python3 "$D/official-guard.py" site "$R/official" "$R/donor.zip" "$R/pack-audit.json" "$R/reference"
