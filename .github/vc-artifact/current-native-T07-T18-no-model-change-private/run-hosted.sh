#!/usr/bin/env bash
set -euo pipefail
D="$(realpath "$1")";O="$2";[[ "${GITHUB_ACTIONS:-}" == true && ! -e "$O" ]];mkdir -p "$O"/{actual/data,actual/config,actual/cache,packer,qa,download,preflight};O="$(realpath "$O")"
(cd "$D";sha256sum -c SHA256SUMS)
for r in '17948491077 reference 67493141' '17948730480 proof 215594' '17924142537 prior 285623';do
 read -r id name size <<<"$r"
 gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/$id" >"$O/$name-meta.json"
 curl -fsSL --proto '=https' --proto-redir '=https' --max-time 300 --max-filesize "$size" -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/$GITHUB_REPOSITORY/actions/artifacts/$id/zip" -o "$O/$name.zip"
done
gh api "repos/$GITHUB_REPOSITORY/actions/jobs/160905810333" >"$O/reference-job.json"
gh api "repos/$GITHUB_REPOSITORY/actions/jobs/160714040921" >"$O/prior-job.json"
python3 - "$O" <<'PY'
from pathlib import Path
import zipfile,io,json,hashlib,sys
d=Path(sys.argv[1]);H=lambda b:hashlib.sha256(b).hexdigest();J=lambda n:json.loads((d/n).read_bytes())
for n,aid,size,h,run,job,commit,conclusion in [
 ('reference',17948491077,67493141,'c0066a4963bb2b1b106061e03b5252f48c384c6390c80566a454c2c627171674',52039856836,160905810333,'13ec7a88744ce48f54d334d27137632b8932cbbf','success'),
 ('proof',17948730480,215594,'b01a7127187ed62afbfe545f8f6f8b936d1012a79c4550568dc4bd134e1a081b',52039856836,160905810333,'13ec7a88744ce48f54d334d27137632b8932cbbf','success'),
 ('prior',17924142537,285623,'cd765cde83325b3026064bd944dd827b84c0fbdbc81a762b068e805d81061438',51980003574,160714040921,'e95f10d505e30d7c0ba470ae45d2c7a4f4cb9a34','failure')]:
 a=J(n+'-meta.json');j=J(('reference' if n=='proof' else n)+'-job.json');p=d/(n+'.zip')
 assert a['id']==aid and a['size_in_bytes']==size and a['digest']=='sha256:'+h and not a['expired'] and a['workflow_run']['head_sha']==commit and a['workflow_run']['id']==j['run_id']==run and j['id']==job and j['conclusion']==conclusion and p.stat().st_size==size and H(p.read_bytes())==h
with zipfile.ZipFile(d/'reference.zip')as z:
 assert z.testzip()is None and len(z.namelist())==len(set(z.namelist()))
 a=z.read('reference/reference-audit.json');assert H(a)=='f3330ab7e3a3a030e8b81a174f45495a2760e0b04580017ef0434606840c8db0'
 p=json.loads(a);assert p['pack']=={'bytes':57971396,'sha256':'4ed384218cf529d44fe04b14faec26df8f4759f1d427e3653c631ac26df22c86'} and p['uid_count']==849 and p['scene_count']==46 and not p['publish'] and not p['release_ready']
 b=z.read('reference/reference.zip');assert len(b)==66757257 and H(b)=='4ab4a181039e8d33821a673445ba4c9447bf7717aab1193d2e749bc033cdccfe'
 with zipfile.ZipFile(io.BytesIO(b))as x:
  assert x.testzip()is None;k=x.read('index.pck');assert len(k)==57971396 and H(k)==p['pack']['sha256'];(d/'donor.pck').write_bytes(k)
with zipfile.ZipFile(d/'proof.zip')as z:
 assert z.testzip()is None and H(z.read('actual-ridge-compiled-replay/actual-replay-independent-audit.json'))=='6cf083f5f853bb8de954b1db330db47c6cb68d8167c9a57849a734d37835c7f6' and H(z.read('actual-cold-gate-compiled/compiled-cold-gate-audit.json'))=='8e8e6a4dd8bb83510564d9307738a89178d8e220c5f735eb3257ea5a0df92434'
with zipfile.ZipFile(d/'prior.zip')as z:
 assert z.testzip()is None
 m=[n for n in z.namelist() if n.endswith('/receipt.json') and H(z.read(n))=='43142e8b81cb65968f65d92be83b2ad50a58b7a0f9b59278d85e69d20d0c4532'];assert len(m)==1
 q=json.loads(z.read(m[0]));assert q['failures'] and q['native_only'] and len(q['stage_rows'])==24
 assert any(x['id']==8 and x['goal']==[-64,-9] and x['accepted'] for x in q['scout_orders'])
 assert any(x.get('site')==2 and x['kind']=='housing' and x['tick']==240 and x['accepted'] and x['cell']==[-66,-9] for x in q['actual_controlled_orders'])
 assert any(x.get('site')==2 and x['kind']=='housing_complete' and x['tick']==384 and x['hp']==180 for x in q['actual_controlled_orders'])
PY
curl -fsSL --proto '=https' --retry 2 --max-time 300 --max-filesize 200000000 https://github.com/godotengine/godot-builds/releases/download/4.6.3-stable/Godot_v4.6.3-stable_linux.x86_64.zip -o "$O/download/godot.zip"
echo "d0bc2113065e481c9c2c2b2c37daa4e8be3fe9e27f0ab9ab0b6096e9a37907f3  $O/download/godot.zip"|sha256sum -c
G="$O/download/Godot_v4.6.3-stable_linux.x86_64";unzip -p "$O/download/godot.zip" Godot_v4.6.3-stable_linux.x86_64 >"$G";chmod +x "$G"
echo "f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3  $G"|sha256sum -c
command -v xvfb-run || { sudo apt-get update;sudo apt-get install -y xvfb xauth; }
cp "$D/project.godot" "$O/packer/project.godot";cp "$D/pack-qa-only.gd" "$O/packer/pack.gd"
cp "$D/qa_paid_village_native_visible.gd" "$D/frontier_paid_village_opening.gd" "$O/qa/"
env HOME="$O/preflight" XDG_DATA_HOME="$O/preflight" XDG_CONFIG_HOME="$O/preflight" XDG_CACHE_HOME="$O/preflight" GODOT_SILENCE_ROOT_WARNING=1 "$G" --headless --path "$O/packer" --script "$O/packer/pack.gd" -- "$O/qa" "$O/qa-only.pck" >"$O/packer.log" 2>&1
env HOME="$O/preflight" XDG_DATA_HOME="$O/preflight" XDG_CONFIG_HOME="$O/preflight" XDG_CACHE_HOME="$O/preflight" GODOT_SILENCE_ROOT_WARNING=1 VC_ROLE_OVERLAY="$O/qa-only.pck" VC_T07_T18_PARSE_ONLY=1 "$G" --headless --main-pack "$O/donor.pck" --script "$D/bootstrap.gd" >"$O/parse.log" 2>&1
if grep -Eq '(^|[[:space:]])(ERROR:|SCRIPT ERROR|SHADER ERROR|Parse Error)' "$O/packer.log" "$O/parse.log";then cat "$O/parse.log";exit 1;fi
d="$O/actual";set +e
env HOME="$d" XDG_DATA_HOME="$d/data" XDG_CONFIG_HOME="$d/config" XDG_CACHE_HOME="$d/cache" GODOT_SILENCE_ROOT_WARNING=1 VC_ROLE_OVERLAY="$O/qa-only.pck" VC_R185_LINEAGE=3 VC_R185_RECEIPT="$d/receipt.json" LP_NUM_THREADS=2 timeout --kill-after=20 1300 xvfb-run -a -s "-screen 0 1280x720x24 -nolisten tcp" "$G" --main-pack "$O/donor.pck" --rendering-method gl_compatibility --rendering-driver opengl3 --audio-driver Dummy --resolution 844x390 --script "$D/bootstrap.gd" >"$d/actual.log" 2>&1
rc=$?;set -e;echo "$rc">"$d/actual.exit";tail -45 "$d/actual.log";[[ "$rc" == 0 ]] || exit 1
if grep -Eq '(^|[[:space:]])(ERROR:|SCRIPT ERROR|SHADER ERROR|Parse Error)' "$d/actual.log";then exit 1;fi
python3 - "$d/receipt.json" <<'PY'
import json,sys
q=json.load(open(sys.argv[1]));assert not q['failures'] and q['native_only'] and q['actual_original_model_unmodified'] and q['actual_storage_unchanged'] and not q['actual_webgpu'] and q['actual_STOP_DEFEND_not_tested']
a,b=q['actual_T07'],q['actual_T18']
assert a['hit'] and a['complete'] and a['owner']==2 and a['attack_tick']<a['hit_tick']<a['complete_tick'] and a['hp_initial']>a['hp_after_hit']==a['hp_complete']>0 and a['remaining_after_hit']>0 and a['remaining_complete']<=0.00001
assert b['actual_current_in_range_move_samples'] and b['actual_no_auto_acquisition'] and b['actual_target_hp_unchanged'] and b['tick']<b['arrival_tick']
print('ACTUAL_NATIVE_T07_T18_SCOPED_NOT_WEBGPU_NOT_STOP_DEFEND')
PY
