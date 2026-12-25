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
assert a['scope']=='R034h distinct six-seat Standard opening with R032 tactical console and R035 placement; fresh official import and first export; second official export with explicit 33 unchanged R032 generated scene donors and fresh one new scene, not fresh-all; artifact only' and a['publish'] is False and a['release_ready'] is False
assert a['source_commit']==pin['source_commit'] and a['source_tree']==pin['source_tree']
assert a['pack']==pin['pack'] and a['archive']==pin['archive'] and a['files']==pin['files']
assert a['entry_count']==1097 and a['source_count']==1103 and a['uid_count']==523 and len(a['entries'])==1097 and len(a['scene_proof'])==34 and sum(k.endswith('.scn') for k in a['entries'])==36
assert a['changed_old_non_scene']==['.godot/uid_cache.bin', 'frontier_realm_launch.gdc']
assert a['added_entries']==['.godot/exported/133200997/export-ba95f405f45ab1eb0b395b36a8157cfd-frontier_v9_pocket_opening_ready_title.scn', 'frontier_v9_pocket_opening_ready_field_hud_view.gd.remap', 'frontier_v9_pocket_opening_ready_field_hud_view.gdc', 'frontier_v9_pocket_opening_ready_player_view.gd.remap', 'frontier_v9_pocket_opening_ready_player_view.gdc', 'frontier_v9_pocket_opening_ready_preview_view.gd.remap', 'frontier_v9_pocket_opening_ready_preview_view.gdc', 'frontier_v9_pocket_opening_ready_save_scope.gd.remap', 'frontier_v9_pocket_opening_ready_save_scope.gdc', 'frontier_v9_pocket_opening_ready_slot.gd.remap', 'frontier_v9_pocket_opening_ready_slot.gdc', 'frontier_v9_pocket_opening_ready_tactical_console_view.gd.remap', 'frontier_v9_pocket_opening_ready_tactical_console_view.gdc', 'frontier_v9_pocket_opening_ready_title.tscn.remap', 'frontier_v9_pocket_opening_ready_title_view.gd.remap', 'frontier_v9_pocket_opening_ready_title_view.gdc', 'frontier_v9_pocket_opening_ready_view_checkpoint.gd.remap', 'frontier_v9_pocket_opening_ready_view_checkpoint.gdc', 'opening_frontier_hold_ai.gd.remap', 'opening_frontier_hold_ai.gdc', 'opening_ready_typed_session_checkpoint.gd.remap', 'opening_ready_typed_session_checkpoint.gdc']
assert a['typed_cold_sha256']=='059714eeb690ec47843971349c8dffc1d159bfb8e3da27c63611726d612a6576' and a['integrated_headless_sha256']=='7d555547ca74cb5a4d32dd8eb0897b9304cec686144965aeedad6888137e2786' and a['scene_cache_receipt_sha256']=='fd45dc11b109cd41210328c2bed330c2bd8965d98654418de716ebfe619844d8'
assert a['native_receipt_sha256']=='70aba6f87b9d416fae64062629397ef3dfc8caf5d26fc8fad952ae29f6ac7c30'

assert row(release.read_bytes())==pin['archive']
assert not out.exists();out.mkdir(parents=True)
asset_path=PurePosixPath(pin['asset_path']).parent
written={}
with zipfile.ZipFile(release) as z:
 assert len(z.infolist())==len(pin['files'])==55 and set(z.namelist())==set(pin['files']) and z.testzip() is None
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
