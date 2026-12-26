set -euo pipefail
O="$RUNNER_TEMP/integrated-727-source-art-single-windows"
V=.github/vc-artifact/civic-crossroads-current-native-v3-ash-800-single-paid-private
mkdir "$O/native-v3" "$O/v3-proof"
cp "$V/independent-v3-pin.json" "$O/native-v3/independent-pin.json"
for row in '17929090350 51989862664 160745361019 67470910 381057c1ca8d1dc764ae777f4c0985a195c1f7a1c450fa5a7de7c1652d06cede 0400f260578bd11171502e052b471f9810d44ad5 native-v3' '17926973825 51987352072 160737375057 20107589 76e00a5c49e741c30723d607425c829ced0a477a8cbcb66e029979bb8fa5e286 2219e2dbec0d54f59abb7ba70ac9f8eb57dab29c four' '17926189985 51987352072 160737375571 5156679 fa9c584e0ab6dfe5ced5096783f3012abd2e9abf1c7f53bdc505a22a335ca335 2219e2dbec0d54f59abb7ba70ac9f8eb57dab29c warehouse';do
  read -r aid rid jid size sha head label <<<"$row"
  gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/$aid" >"$O/v3-$label-meta.json"
  gh api "repos/$GITHUB_REPOSITORY/actions/jobs/$jid" >"$O/v3-$label-job.json"
  python - "$O" "$aid" "$rid" "$jid" "$size" "$sha" "$head" "$label" <<'PYV3META'
import sys,json
from pathlib import Path
p=Path(sys.argv[1]);aid,rid,jid,size=map(int,sys.argv[2:6]);sha,head,label=sys.argv[6:]
a=json.loads((p/('v3-'+label+'-meta.json')).read_bytes());j=json.loads((p/('v3-'+label+'-job.json')).read_bytes())
names={'native-v3':'civic-crossroads-current-native-count-stage-v3-ash-private-official-exact-reference-NOT-PUBLIC','four':'civic-crossroads-actual-native-stage-v3-work-progress-detached-webgpu-private-actual-webgpu-1168x540-four-private-not-public','warehouse':'civic-crossroads-actual-native-stage-v3-work-progress-detached-webgpu-private-actual-webgpu-1168x540-warehouse-private-not-public'}
assert a['name']==names[label] and a['id']==aid and a['size_in_bytes']==size and a['digest']=='sha256:'+sha and a['workflow_run']['head_sha']==head and a['workflow_run']['id']==j['run_id']==rid and j['id']==jid and not a['expired'] and j['status']=='completed' and j['conclusion']=='success'
PYV3META
  if [[ "$label" == native-v3 ]];then dest="$O/native-v3/outer.zip";cp "$O/v3-$label-meta.json" "$O/native-v3/meta.json";cp "$O/v3-$label-job.json" "$O/native-v3/job.json";else dest="$O/v3-proof/$label.zip";fi
  curl -fsSL --proto '=https' --proto-redir '=https' --max-time 300 --max-filesize "$size" -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/$GITHUB_REPOSITORY/actions/artifacts/$aid/zip" -o "$dest"
  printf '%s  %s\n' "$sha" "$dest"|sha256sum -c -
done
