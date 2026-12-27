#!/usr/bin/env bash
set -euo pipefail
D="$(realpath "$1")";O="$2";[[ "${GITHUB_ACTIONS:-}" == true && ! -e "$O" ]];mkdir -p "$O"/{actual/data,actual/config,actual/cache,packer,qa,download,preflight};O="$(realpath "$O")"
(cd "$D";sha256sum -c SHA256SUMS)
for r in '17948842696 reference 67497681' '17949371287 proof 3346335';do
 read -r id name size <<<"$r"
 gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/$id" >"$O/$name-meta.json"
 curl -fsSL --proto '=https' --proto-redir '=https' --max-time 300 --max-filesize "$size" -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/$GITHUB_REPOSITORY/actions/artifacts/$id/zip" -o "$O/$name.zip"
done
gh api "repos/$GITHUB_REPOSITORY/actions/jobs/160911763869" >"$O/reference-job.json"
python3 - "$O" <<'PY'
from pathlib import Path
import zipfile,io,json,hashlib,sys
d=Path(sys.argv[1]);H=lambda b:hashlib.sha256(b).hexdigest();J=lambda n:json.loads((d/n).read_bytes());j=J('reference-job.json')
for n,id,size,h in [('reference',17948842696,67497681,'7627084e45c3d061b6596558c2853cdbe268e3e6a2f0a489caf98a099c15eb2f'),('proof',17949371287,3346335,'4e73ad24ab6d768e6ed80c00cd62a70f468a6f34edd59c22f13a77101301a697')]:
 a=J(n+'-meta.json');p=d/(n+'.zip');assert a['id']==id and a['size_in_bytes']==size and a['digest']=='sha256:'+h and not a['expired'] and a['workflow_run']['head_sha']=='28ffd79f97628839b9c8fac01102d83f410da3c0' and a['workflow_run']['id']==j['run_id']==52041725138 and j['id']==160911763869 and j['conclusion']=='success' and p.stat().st_size==size and H(p.read_bytes())==h
with zipfile.ZipFile(d/'reference.zip')as z:
 assert z.testzip()is None and len(z.namelist())==4
 a=z.read('reference/reference-audit.json');assert H(a)=='84a3db86118a245d99597cdfd14688a8f453d0c27e0c9620e9e624ed93f70c67';p=json.loads(a)
 assert p['pack']=={'bytes':57977876,'sha256':'910c24722ce0fb20f65b5bce683b820192e600705584140d829745fae61185d8'} and p['uid_count']==849 and p['scene_count']==46 and p['exact_other_old_entries']==1759 and not p['publish']
 b=z.read('reference/reference.zip');assert len(b)==66762077 and H(b)=='aff8292e70aeaf9e29ad96921bc5067e927721d9b02ebfb3ee92fdd91a7354c7'
 with zipfile.ZipFile(io.BytesIO(b))as x:
  assert x.testzip()is None;k=x.read('index.pck');assert len(k)==57977876 and H(k)==p['pack']['sha256'];(d/'donor.pck').write_bytes(k)
with zipfile.ZipFile(d/'proof.zip')as z:
 assert z.testzip()is None
 for n,h,count in [('mounted-compiled/actual/receipt.json','108c5cab825e7cd1d11e6b2482118cec7842143a61d1dc265855b5a6d63e81ee',73),('armour-compiled/actual/receipt.json','8e44e21754afeaa9e0d5389245ef3ad7db11d30a317bec11f808b1831ccc2757',65)]:
  b=z.read(n);assert H(b)==h;q=json.loads(b);assert q['checks']==count and not q['failures']
PY
curl -fsSL --proto '=https' --retry 2 --max-time 300 --max-filesize 200000000 https://github.com/godotengine/godot-builds/releases/download/4.6.3-stable/Godot_v4.6.3-stable_linux.x86_64.zip -o "$O/download/godot.zip"
echo "d0bc2113065e481c9c2c2b2c37daa4e8be3fe9e27f0ab9ab0b6096e9a37907f3  $O/download/godot.zip"|sha256sum -c
G="$O/download/Godot_v4.6.3-stable_linux.x86_64";unzip -p "$O/download/godot.zip" Godot_v4.6.3-stable_linux.x86_64 >"$G";chmod +x "$G"
echo "f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3  $G"|sha256sum -c
command -v xvfb-run || { sudo apt-get update;sudo apt-get install -y xvfb xauth; }
cp "$D/project.godot" "$O/packer/project.godot";cp "$D/pack.gd" "$O/packer/pack.gd"
cp "$D/qa_current_typed_stance.gd" "$D/frontier_current_timber_military_stance_match.gd" "$D/frontier_current_timber_military_stance_checkpoint.gd" "$D/frontier_current_timber_military_stance_ai.gd" "$D/frontier_current_timber_military_stance_session.gd" "$D/frontier_team_match.gd" "$O/qa/"
env HOME="$O/preflight" XDG_DATA_HOME="$O/preflight" XDG_CONFIG_HOME="$O/preflight" XDG_CACHE_HOME="$O/preflight" GODOT_SILENCE_ROOT_WARNING=1 "$G" --headless --path "$O/packer" --script "$O/packer/pack.gd" -- "$O/qa" "$O/qa-only.pck" >"$O/packer.log" 2>&1
env HOME="$O/preflight" XDG_DATA_HOME="$O/preflight" XDG_CONFIG_HOME="$O/preflight" XDG_CACHE_HOME="$O/preflight" GODOT_SILENCE_ROOT_WARNING=1 VC_ROLE_OVERLAY="$O/qa-only.pck" VC_MILITARY_STANCE_PARSE_ONLY=1 "$G" --headless --main-pack "$O/donor.pck" --script "$D/bootstrap.gd" >"$O/parse.log" 2>&1
if grep -Eq '(^|[[:space:]])(ERROR:|SCRIPT ERROR|SHADER ERROR|Parse Error)' "$O/packer.log" "$O/parse.log";then cat "$O/parse.log";exit 1;fi
d="$O/actual";set +e
env HOME="$d" XDG_DATA_HOME="$d/data" XDG_CONFIG_HOME="$d/config" XDG_CACHE_HOME="$d/cache" GODOT_SILENCE_ROOT_WARNING=1 VC_ROLE_OVERLAY="$O/qa-only.pck" VC_STANCE_TYPED_OUT="$d" LP_NUM_THREADS=2 timeout --kill-after=20 1300 xvfb-run -a -s "-screen 0 1280x720x24 -nolisten tcp" "$G" --main-pack "$O/donor.pck" --rendering-method gl_compatibility --rendering-driver opengl3 --audio-driver Dummy --resolution 844x390 --script "$D/bootstrap.gd" >"$d/actual.log" 2>&1
rc=$?;set -e;echo "$rc">"$d/actual.exit";tail -45 "$d/actual.log";[[ "$rc" == 0 ]] || exit 1
if grep -Eq '(^|[[:space:]])(ERROR:|SCRIPT ERROR|SHADER ERROR|Parse Error)' "$d/actual.log";then exit 1;fi
python3 - "$d/receipt.json" <<'PY'
import json,sys
q=json.load(open(sys.argv[1]));assert not q['failures'] and q['native_only'] and q['actual_native_session_model_ai_only'] and q['view_slot_ui_browser_not_qualified'] and not q['public']
assert [x['tick'] for x in q['equivalence']]==[0,60,120] and len({x['actual_common_ai_sha256']for x in q['equivalence']})>1
assert [x['label'] for x in q['phases']]==['stop-current-native-session','stop-after-ordinary-ai','defend-current-native-session','defend-after-ordinary-ai','ordinary-move-retired-stance-session'] and all(x['next_tick_sha256'] for x in q['phases'])
assert q['phases'][0]['stance']['kind']==q['phases'][1]['stance']['kind']=='stop' and q['phases'][2]['stance']['kind']==q['phases'][3]['stance']['kind']=='defend' and q['phases'][4]['stance']=={}
print('ACTUAL_NATIVE_TYPED_STANCE_SESSION_AI_NOT_VIEW_SLOT_UI_WEBGPU')
PY
