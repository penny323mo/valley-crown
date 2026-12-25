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
assert a['scope']=='fresh official R031 bounded-haul reference only, no publication/browser' and a['publish'] is False and a['release_ready'] is False
assert a['source_commit']==pin['source_commit'] and a['source_tree']==pin['source_tree']
assert a['pack']==pin['pack'] and a['archive']==pin['archive'] and a['files']==pin['files']
assert a['entry_count']==1071 and a['source_count']==1078 and a['uid_count']==511 and len(a['entries'])==1071 and len(a['scene_proof'])==33 and sum(k.endswith('.scn') for k in a['entries'])==35
assert a['changed_old_non_scene']==['.godot/uid_cache.bin', 'frontier_realm_launch.gdc']
assert a['added_entries']==['.godot/exported/133200997/export-cf54a717864252dfc1d388fcbe1dec7a-frontier_v9_pocket_bounded_haul_title.scn', 'bounded_haul_checkpoint_base.gd.remap', 'bounded_haul_checkpoint_base.gdc', 'bounded_haul_typed_session_checkpoint.gd.remap', 'bounded_haul_typed_session_checkpoint.gdc', 'frontier_v9_pocket_bounded_haul_field_hud_view.gd.remap', 'frontier_v9_pocket_bounded_haul_field_hud_view.gdc', 'frontier_v9_pocket_bounded_haul_player_view.gd.remap', 'frontier_v9_pocket_bounded_haul_player_view.gdc', 'frontier_v9_pocket_bounded_haul_preview_view.gd.remap', 'frontier_v9_pocket_bounded_haul_preview_view.gdc', 'frontier_v9_pocket_bounded_haul_save_scope.gd.remap', 'frontier_v9_pocket_bounded_haul_save_scope.gdc', 'frontier_v9_pocket_bounded_haul_slot.gd.remap', 'frontier_v9_pocket_bounded_haul_slot.gdc', 'frontier_v9_pocket_bounded_haul_title.tscn.remap', 'frontier_v9_pocket_bounded_haul_title_view.gd.remap', 'frontier_v9_pocket_bounded_haul_title_view.gdc', 'frontier_v9_pocket_bounded_haul_view_checkpoint.gd.remap', 'frontier_v9_pocket_bounded_haul_view_checkpoint.gdc', 'guard_bounded_second_haul_ai.gd.remap', 'guard_bounded_second_haul_ai.gdc']
assert a['native_receipt_sha256']=='9d7a15fd7260e3c82fb72dfc808ca0080ebc88e1fca6da0b55278af5d187fe5f'

assert row(release.read_bytes())==pin['archive']
assert not out.exists();out.mkdir(parents=True)
asset_path=PurePosixPath(pin['asset_path']).parent
written={}
with zipfile.ZipFile(release) as z:
 assert len(z.infolist())==len(pin['files'])==54 and set(z.namelist())==set(pin['files']) and z.testzip() is None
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
