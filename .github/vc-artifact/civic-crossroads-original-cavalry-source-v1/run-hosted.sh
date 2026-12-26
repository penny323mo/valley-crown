#!/usr/bin/env bash
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == true && $# == 1 ]];S="$(cd "$(dirname "$0")" && pwd -P)";OUT="$1";test ! -e "$OUT";mkdir -p "$OUT"
(cd "$S";sha256sum -c SHA256SUMS)
: "${GH_TOKEN:?ephemeral read-only Actions token}"
gh api repos/penny323mo/valley-crown/actions/artifacts/17898115076 >"$OUT/artifact-meta.json"
gh api repos/penny323mo/valley-crown/actions/runs/51910310258 >"$OUT/run-meta.json"
gh api repos/penny323mo/valley-crown/actions/jobs/160493831266 >"$OUT/job-meta.json"
python3 - "$S" "$OUT" <<'PY'
from pathlib import Path
import json,sys
s,o=map(Path,sys.argv[1:]);j=lambda p:json.loads(p.read_bytes())
p=j(s/'actual-official-pin.json');a=j(o/'artifact-meta.json');r=j(o/'run-meta.json');k=j(o/'job-meta.json')
assert a['id']==p['artifactId']==17898115076 and a['name']==p['artifactName'] and a['size_in_bytes']==p['outerBytes']==67394303 and a['digest']=='sha256:'+p['outerSha256'] and not a['expired']
assert a['workflow_run']['id']==r['id']==k['run_id']==p['runId']==51910310258 and k['id']==p['jobId']==160493831266 and a['workflow_run']['head_sha']==r['head_sha']==p['activation']=='0d7efd7ab157eebcaa1d9418861918784b36a0ec' and k['conclusion']==r['conclusion']=='success'
assert p['pckSha256']=='6d491d5b2422890645323725954c2ab9085f8ec10892bcd2cdca4267d84a8a79' and p['entryCount']==1751 and p['uidCount']==844 and p['actualNativeNonwoodSameProcessExactWireVerified'] and p['actualNativeNonwoodOptOutNormalizedParityVerified'] and p['actualPrivateOfficialReferenceOnly'] and not p['publish']
assert __import__('hashlib').sha256((s/'independent-actual-audit.json').read_bytes()).hexdigest()==p['independentActualAuditSha256']
PY
curl -fsSL --proto '=https' --proto-redir '=https' --max-time 180 --max-filesize 67394303 -H "Authorization: Bearer $GH_TOKEN" https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/17898115076/zip -o "$OUT/official.zip"
python3 - "$S" "$OUT" <<'PY'
from pathlib import Path
import hashlib,io,json,sys,zipfile
s,o=map(Path,sys.argv[1:]);h=lambda b:hashlib.sha256(b).hexdigest();p=json.loads((s/'actual-official-pin.json').read_bytes())
b=(o/'official.zip').read_bytes();assert len(b)==p['outerBytes'] and h(b)==p['outerSha256']
with zipfile.ZipFile(io.BytesIO(b)) as z:
 assert z.testzip() is None and sorted(z.namelist())==['cache-application.json','pack-audit.json','reference/reference-audit.json','reference/reference.zip']
 assert h(z.read('pack-audit.json'))==p['packAuditSha256'] and h(z.read('reference/reference-audit.json'))==p['referenceAuditSha256']
 inner=z.read('reference/reference.zip');assert len(inner)==p['innerBytes'] and h(inner)==p['innerSha256']
with zipfile.ZipFile(io.BytesIO(inner)) as z:
 assert z.testzip() is None and len(z.namelist())==p['fileCount']
 pack=z.read('index.pck');assert len(pack)==p['pckBytes'] and h(pack)==p['pckSha256']
(o/'official.pck').write_bytes(pack)
PY
curl -fsSL --proto '=https' --retry 2 --max-time 240 --max-filesize 200000000 https://github.com/godotengine/godot-builds/releases/download/4.6.3-stable/Godot_v4.6.3-stable_linux.x86_64.zip -o "$OUT/godot.zip"
echo "d0bc2113065e481c9c2c2b2c37daa4e8be3fe9e27f0ab9ab0b6096e9a37907f3  $OUT/godot.zip"|sha256sum -c
G="$OUT/Godot_v4.6.3-stable_linux.x86_64";unzip -p "$OUT/godot.zip" Godot_v4.6.3-stable_linux.x86_64 >"$G";chmod +x "$G"
echo "f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3  $G"|sha256sum -c

mkdir "$OUT/results" "$OUT/packer"
cp "$S/project.godot" "$S/pack.gd" "$OUT/packer/"
"$G" --headless --path "$OUT/packer" --script "$OUT/packer/pack.gd" -- "$S/qa_original_horse_role_export.gd" "$OUT/original-cavalry-source.pck" >"$OUT/results/packer.log" 2>&1
sha256sum "$OUT/original-cavalry-source.pck" >"$OUT/results/overlay.sha256"

mkdir -p "$OUT/isolated/data" "$OUT/isolated/config" "$OUT/isolated/cache"
set +e
env HOME="$OUT/isolated" XDG_DATA_HOME="$OUT/isolated/data" XDG_CONFIG_HOME="$OUT/isolated/config" XDG_CACHE_HOME="$OUT/isolated/cache" GODOT_SILENCE_ROOT_WARNING=1 VC_ORIGINAL_HORSE_PINS="$S/source-pins.json" VC_ORIGINAL_HORSE_OVERLAY="$OUT/original-cavalry-source.pck" VC_ORIGINAL_HORSE_OUT="$OUT/results" LP_NUM_THREADS=2 timeout --kill-after=20 240 "$G" --headless --main-pack "$OUT/official.pck" --script "$S/bootstrap.gd" >"$OUT/results/actual.log" 2>&1
rc=$?;set -e;echo "$rc" >"$OUT/results/actual.exit";tail -20 "$OUT/results/actual.log"
[[ "$rc" == 0 ]] || exit "$rc"
python3 - "$OUT/results" <<'PYA'
import pathlib,json,hashlib,struct,re,sys
p=pathlib.Path(sys.argv[1]);r=json.loads((p/'original-horse-export-receipt.json').read_bytes());assert not r['failures'] and len(r['rows'])==2 and r['source_role_only'] and not r['public']
assert not re.search(r'(?mi)^(?:ERROR:|SCRIPT ERROR:|Parse Error:|WARNING: ObjectDB instances leaked)',(p/'actual.log').read_text())
out=[]
for x in r['rows']:
 f=p/x['file'];b=f.read_bytes();assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256'];magic,version,total=struct.unpack_from('<4sII',b);assert magic==b'glTF' and version==2 and total==len(b);length,t=struct.unpack_from('<II',b,12);assert t==0x4e4f534a;d=json.loads(b[20:20+length]);assert d['meshes'] and d['materials'] and d['nodes'] and len(d.get('animations',[]))==3
 animations={a['name']:a for a in d['animations']};assert set(animations)=={'idle','walk','attack'} and all(a['channels']and a['samplers']for a in animations.values())
 roots=d['scenes'][d.get('scene',0)]['nodes'];seen=set();stack=list(roots)
 while stack:
  node_id=stack.pop();assert node_id not in seen;seen.add(node_id);stack.extend(d['nodes'][node_id].get('children',[]))
 tri=sum(d['accessors'][pr['indices']]['count']//3 if 'indices' in pr else d['accessors'][pr['attributes']['POSITION']]['count']//3 for n in seen if 'mesh' in d['nodes'][n] for pr in d['meshes'][d['nodes'][n]['mesh']]['primitives'])
 assert any('COLOR_0' in pr['attributes'] for mesh in d['meshes'] for pr in mesh['primitives'])
 assert tri==x['native_geometry']['triangles'];assert set(x['source_node_paths'])=={'mount_body','mount_rider','mount_grip','mount_lance'}
 out.append({'team':x['team'],'file':x['file'],'actual_glb_sha256':x['sha256'],'actual_glb_triangles':tri,'exact_native_triangles':True,'actual_source_animation_channels':{k:len(v['channels'])for k,v in animations.items()},'actual_source_node_paths':x['source_node_paths'],'actual_original_factory_audited':True,'actual_external_horse_used':False})
(p/'independent-actual-source-export-audit.json').write_text(json.dumps({'schema':'vc-original-cavalry-source-export-audit/1','actual_original_factory_source_only':True,'actual_rows':out,'gameplay_rendered':False,'public':False},indent=2)+'\n')
PYA

