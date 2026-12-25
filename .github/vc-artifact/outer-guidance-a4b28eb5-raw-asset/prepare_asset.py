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
assert a['scope'].startswith('Outer Settlement contextual five-step guidance only; fresh official import') and a['publish'] is False and a['release_ready'] is False
assert a['source_commit']==pin['source_commit'] and a['source_tree']==pin['source_tree']
assert a['pack']==pin['pack'] and a['archive']==pin['archive'] and a['files']==pin['files']
assert a['entry_count']==1171 and a['source_count']==1177 and a['uid_count']==559 and len(a['entries'])==1171 and len(a['scene_proof'])==36 and sum(k.endswith('.scn') for k in a['entries'])==38 and a['exact_other_entries']==1167
assert a['changed_old_non_scene']==['.godot/uid_cache.bin','frontier_outer_settlement_field_hud_view.gdc'] and a['added_entries']==['frontier_outer_settlement_guide.gd.remap','frontier_outer_settlement_guide.gdc']
assert a['changed_existing_scene_key'] is None and list(a['new_gdc'])==['frontier_outer_settlement_guide.gdc'] and list(a['new_remap'])==['frontier_outer_settlement_guide.gd.remap'] and list(a['changed_gdc'])==['frontier_outer_settlement_field_hud_view.gdc']
for k in ('guidance_native_568_sha256','guidance_native_844_sha256','guidance_rebased_headless_sha256'): assert a[k]==pin[k]
assert a['shells']['index-openlands-outer-settlement.html']['args']==['--','--pocket-outer-settlement-save-v1']
assert row(release.read_bytes())==pin['archive']
assert not out.exists();out.mkdir(parents=True)
asset_path=PurePosixPath(pin['asset_path']).parent
written={}
with zipfile.ZipFile(release) as z:
 assert len(z.infolist())==len(pin['files'])==57 and set(z.namelist())==set(pin['files']) and z.testzip() is None
 for info in z.infolist():
  name=info.filename
  path=PurePosixPath(name)
  assert not path.is_absolute() and '..' not in path.parts and stat.S_ISREG(info.external_attr>>16)
  data=z.read(info);assert row(data)==pin['files'][name],name
  if name!="index.pck" and not name.startswith("licenses/"):continue
  target=out/asset_path/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data);written[name]=row(data)
assert len(written)==38 and written['index.pck']==pin['pack']
# Deliberately deterministic; outer Actions artifact/run digest is verified
# and recorded in the runner receipt but not committed, since it may vary
# across byte-identical artifact attestations or reruns.
manifest={'schema':pin['schema'],'artifact_only':True,'source_commit':pin['source_commit'],'source_tree':pin['source_tree'],'attested_release':pin['archive'],'pack':pin['pack'],'files':written,'engine_base':pin['engine_base'],'engine':pin['engine'],'args':pin['args'],'persistentPaths':[],'origin':pin['origin'],'tag':pin['tag'],'publication':False}
(out/asset_path/'manifest.json').write_text(json.dumps(manifest,sort_keys=True,indent=2)+'\n')
print(json.dumps({'files':len(written)+1,'pack':pin['pack'],'manifest':row((out/asset_path/'manifest.json').read_bytes())},indent=2))
