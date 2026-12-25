#!/usr/bin/env python3
"""Validate exact independently attested release and create only asset files.
No network, credentials, pushes, Pages mutation, or re-export.
"""
import hashlib,json,stat,sys,zipfile
from pathlib import Path,PurePosixPath
D=Path(__file__).resolve().parent
release,audit,out=map(Path,sys.argv[1:4])
pin=json.loads((D/'asset-pins.json').read_text())
def row(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
assert row(audit.read_bytes())==pin['attestation']['candidate_audit']
a=json.loads(audit.read_text())
assert a['scope'].startswith('R046 short-touch selection and optional visible own role cards only; fresh official import') and a['publish'] is False and a['release_ready'] is False
assert a['source_commit']==pin['source_commit'] and a['source_tree']==pin['source_tree']
assert a['pack']==pin['pack'] and a['archive']==pin['archive'] and a['files']==pin['files']
assert a['entry_count']==1131 and a['source_count']==1136 and a['uid_count']==539 and len(a['entries'])==1131 and len(a['scene_proof'])==35 and sum(k.endswith('.scn') for k in a['entries'])==37 and a['exact_other_entries']==1129
assert a['changed_old_non_scene']==['frontier_team_view.gdc','frontier_v9_console_district_d_lens_view.gdc']
assert a['added_entries']==[] and a['changed_existing_scene_key'] is None
assert a['touch_native_pair_sha256']=='9550bb859b35563528509c777d51a07a8f0a833168f47e701d4f01380718a1f8'
assert a['role_native_pair_sha256']=='8a342d87cf99cdd5fc9c793d9d5d03e235ed4bed0742115745391070469e6b47'
assert a['role_headless_matrix_sha256']=='2a56d110dcb5d4a5aafe77694ede0dea6b447e8687e9aead17f5a5061b025836'
assert row(release.read_bytes())==pin['archive']
assert not out.exists();out.mkdir(parents=True)
asset_path=PurePosixPath(pin['asset_path']).parent
written={}
with zipfile.ZipFile(release) as z:
 assert len(z.infolist())==len(pin['files'])==56 and set(z.namelist())==set(pin['files']) and z.testzip() is None
 for info in z.infolist():
  name=info.filename
  path=PurePosixPath(name)
  assert not path.is_absolute() and '..' not in path.parts and stat.S_ISREG(info.external_attr>>16)
  data=z.read(info);assert row(data)==pin['files'][name],name
  if name!="index.pck" and not name.startswith("licenses/"):continue
  target=out/asset_path/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data);written[name]=row(data)
assert len(written)==37 and written['index.pck']==pin['pack']
# Deliberately deterministic; outer Actions artifact/run digest is verified
# and recorded in the runner receipt but not committed, since it may vary
# across byte-identical artifact attestations or reruns.
manifest={'schema':pin['schema'],'artifact_only':True,'source_commit':pin['source_commit'],'source_tree':pin['source_tree'],'attested_release':pin['archive'],'pack':pin['pack'],'files':written,'engine_base':pin['engine_base'],'engine':pin['engine'],'args':pin['args'],'persistentPaths':[],'origin':pin['origin'],'tag':pin['tag'],'publication':False}
(out/asset_path/'manifest.json').write_text(json.dumps(manifest,sort_keys=True,indent=2)+'\n')
print(json.dumps({'files':len(written)+1,'pack':pin['pack'],'manifest':row((out/asset_path/'manifest.json').read_bytes())},indent=2))
