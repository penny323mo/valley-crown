#!/usr/bin/env bash
set -euo pipefail
D="$1"; O="$2"; mkdir -p "$O/source-assets"
python - "$D/source-origin-pins.json" "$O/source-assets" <<'PY'
import json,sys,subprocess,os,hashlib
from pathlib import Path
p=json.load(open(sys.argv[1]));o=Path(sys.argv[2]);repo=os.environ['GITHUB_REPOSITORY'];assert repo=='penny323mo/valley-crown'
def api(s):return json.loads(subprocess.check_output(['gh','api','repos/'+repo+'/'+s]))
def fetch(label,q):
 a=api('actions/artifacts/'+str(q['id']));r=api('actions/runs/'+str(q['run']));j=api('actions/jobs/'+str(q['job']))
 assert a['id']==q['id'] and a['size_in_bytes']==q['bytes'] and a['digest']=='sha256:'+q['sha256'] and not a['expired'] and a['workflow_run']['id']==q['run'] and a['workflow_run']['head_sha']==q['source']
 assert r['id']==q['run'] and r['head_sha']==q['source'] and r['conclusion']=='success' and j['id']==q['job'] and j['run_id']==q['run'] and j['conclusion']=='success'
 for name,v in [('meta',a),('run',r),('job',j)]:(o/(label+'-'+name+'.json')).write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
 f=o/(label+'.zip');assert not f.exists();subprocess.run(['curl','-fsSL','--proto','=https','--proto-redir','=https','--max-time','300','--max-filesize',str(q['bytes']),'-H','Authorization: Bearer '+os.environ['GH_TOKEN'],'https://api.github.com/repos/'+repo+'/actions/artifacts/'+str(q['id'])+'/zip','-o',str(f)],check=True)
 assert f.stat().st_size==q['bytes'] and hashlib.sha256(f.read_bytes()).hexdigest()==q['sha256']
for label,q in p['artifact_sources'].items():fetch(label,q)
# Final donor marker is absent until independently admitted and sealed.
ad=json.load(open(Path(sys.argv[1]).parent/'final-donor-admission.json'));assert ad['private'] and not ad['public'] and ad['actual_native_paid_route_subtype_admitted'];fetch('final-native',ad['actual_official_artifact'])
PY
R=.github/vc-artifact/civic-crossroads-current-public-safe-mounted-real-12m-webgpu-pair-private
[[ "$(sha256sum "$R/SHA256SUMS" | cut -d' ' -f1)" == "ab73972276c979b144061e320c0ad7a6797d63961d0ec431bca7ccc2b655cac1" ]]
(cd "$R";sha256sum -c SHA256SUMS)
python "$R/materialize_exact_licensed_roles.py" "$GITHUB_WORKSPACE" "$O/generated-roles"
