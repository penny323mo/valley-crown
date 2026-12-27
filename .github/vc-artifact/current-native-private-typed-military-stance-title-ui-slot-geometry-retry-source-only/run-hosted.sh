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
cp "$D/frontier_current_timber_military_stance_ai.gd" "$D/frontier_current_timber_military_stance_checkpoint.gd" "$D/frontier_current_timber_military_stance_match.gd" "$D/frontier_current_timber_military_stance_product_save_scope.gd" "$D/frontier_current_timber_military_stance_product_slot.gd" "$D/frontier_current_timber_military_stance_product_view_checkpoint.gd" "$D/frontier_current_timber_military_stance_route_gate.gd" "$D/frontier_current_timber_military_stance_session.gd" "$D/frontier_team_match.gd" "$D/frontier_v15_civic_crossroads_product_landscape_view.gd" "$D/frontier_v15_civic_crossroads_product_player_view.gd" "$D/frontier_v15_civic_crossroads_product_preview_view.gd" "$D/frontier_v15_civic_crossroads_product_tactical_view.gd" "$D/frontier_v15_civic_crossroads_product_title_view.gd" "$D/frontier_v19_civic_crossroads_product_geometry_scope.gd" "$D/frontier_v19_civic_crossroads_product_versions.gd" "$D/frontier_v19_timber_gate_forecourt.gd" "$D/frontier_v20_timber_garrison_compound.gd" "$D/qa_current_typed_stance.gd" "$O/qa/"
env HOME="$O/preflight" XDG_DATA_HOME="$O/preflight" XDG_CONFIG_HOME="$O/preflight" XDG_CACHE_HOME="$O/preflight" GODOT_SILENCE_ROOT_WARNING=1 "$G" --headless --path "$O/packer" --script "$O/packer/pack.gd" -- "$O/qa" "$O/qa-only.pck" >"$O/packer.log" 2>&1
env HOME="$O/preflight" XDG_DATA_HOME="$O/preflight" XDG_CONFIG_HOME="$O/preflight" XDG_CACHE_HOME="$O/preflight" GODOT_SILENCE_ROOT_WARNING=1 VC_ROLE_OVERLAY="$O/qa-only.pck" VC_MILITARY_STANCE_PARSE_ONLY=1 "$G" --headless --main-pack "$O/donor.pck" --script "$D/bootstrap.gd" >"$O/parse.log" 2>&1
if grep -Eq '(^|[[:space:]])(ERROR:|SCRIPT ERROR|SHADER ERROR|Parse Error)' "$O/packer.log" "$O/parse.log";then cat "$O/parse.log";exit 1;fi
# Separate native OS processes, same only isolated actual profile. No seeded or copied slot.
d="$O/actual";mkdir -p "$d"/{write,cold}
for phase in write cold;do
 P="$d/$phase";set +e
 env HOME="$d" XDG_DATA_HOME="$d/data" XDG_CONFIG_HOME="$d/config" XDG_CACHE_HOME="$d/cache" GODOT_SILENCE_ROOT_WARNING=1 VC_ROLE_OVERLAY="$O/qa-only.pck" VC_STANCE_TYPED_OUT="$P" VC_STANCE_PRODUCT_PHASE="$phase" LP_NUM_THREADS=2 timeout --kill-after=20 1100 xvfb-run -a -s "-screen 0 1280x720x24 -nolisten tcp" "$G" --main-pack "$O/donor.pck" --rendering-method gl_compatibility --rendering-driver opengl3 --audio-driver Dummy --resolution 844x390 --script "$D/bootstrap.gd" >"$P/actual.log" 2>&1
 rc=$?;set -e;echo "$rc">"$P/actual.exit";tail -40 "$P/actual.log";[[ "$rc" == 0 ]] || exit 1
 if grep -Eq '(^|[[:space:]])(ERROR:|SCRIPT ERROR|SHADER ERROR|Parse Error)' "$P/actual.log";then exit 1;fi
done
python3 - "$d" <<'PY'
from pathlib import Path
import hashlib,json,sys
p=Path(sys.argv[1]);a=json.loads((p/'write/receipt.json').read_bytes());b=json.loads((p/'cold/receipt.json').read_bytes())
for r,n in [(a,'write'),(b,'cold')]:
 assert r['phase']==n and not r['failures'] and r['native_only'] and not r['browser'] and not r['public'] and r['checks']>0 and r['screens']
 for x in r['screens']:
  f=p/n/x['file'];assert f.is_file() and hashlib.sha256(f.read_bytes()).hexdigest()==x['sha256'] and x['native_not_webgpu']
A=a['actual'];B=b['actual'];assert A['actual_old_storage_preserved'] and B['actual_both_slot_bytes_unchanged'] and B['actual_independent_native_process'] and A['kind']=='defend'
assert A['old']['sha256']==B['old_sha256'] and A['new']['sha256']==B['new_sha256'] and A['old']['text_sha256']==B['old_text_sha256'] and A['new']['text_sha256']==B['new_text_sha256'] and A['actor']==B['actor'] and A['new']['tick']==B['restored_tick'] and A['new']['current_sha256']==B['current_sha256'] and A['new']['explored_sha256']==B['explored_sha256']
print('ACTUAL_PRIVATE_NATIVE_STANCE_TITLE_RAW_UI_SAVE_INDEPENDENT_PROCESS_CONTINUE_NOT_WEBGPU')
PY
