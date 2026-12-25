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
assert pin['canonical_prefix_length']==16 and pin['asset_path']=='release-artifacts/vc-'+pin['pack']['sha256'][:16]+'/index.pck' and pin['tag']=='vc-web-'+pin['pack']['sha256'][:16]
assert row(audit.read_bytes())==pin['attestation']['candidate_audit']
a=json.loads(audit.read_text())
assert a['scope'].startswith('actual Civic ordinary optional 2/4/6 title two official exports; exact prior44 scenes and one new same first-second scene') and a['publish'] is False and a['release_ready'] is False
assert a['source_commit']==pin['source_commit'] and a['source_tree']==pin['source_tree']
assert a['pack']==pin['pack'] and a['archive']==pin['archive'] and a['files']==pin['files']
assert a['entry_count']==1614 and a['source_count']==1619 and a['uid_count']==775 and len(a['entries'])==1614 and len(a['scene_proof'])==43 and sum(k.endswith('.scn') for k in a['entries'])==45 and a['exact_other_old_entries']==1549
assert a['changed_old_non_scene']==['.godot/uid_cache.bin', 'frontier_compact_v5_title.gdc', 'frontier_realm_launch.gdc']
assert a['added_entries']==['.godot/exported/133200997/export-6fa1ab435ad9a8d85e9e64c8631bcdcd-frontier_v14_civic_product_title.scn', 'frontier_v14_civic_field_dossier.gd.remap', 'frontier_v14_civic_field_dossier.gdc', 'frontier_v14_civic_product_atlas.gd.remap', 'frontier_v14_civic_product_atlas.gdc', 'frontier_v14_civic_product_camera_frame.gd.remap', 'frontier_v14_civic_product_camera_frame.gdc', 'frontier_v14_civic_product_district_contact.gd.remap', 'frontier_v14_civic_product_district_contact.gdc', 'frontier_v14_civic_product_district_frame.gd.remap', 'frontier_v14_civic_product_district_frame.gdc', 'frontier_v14_civic_product_district_ground.gdshader', 'frontier_v14_civic_product_district_lens.gd.remap', 'frontier_v14_civic_product_district_lens.gdc', 'frontier_v14_civic_product_district_view.gd.remap', 'frontier_v14_civic_product_district_view.gdc', 'frontier_v14_civic_product_field_hud_view.gd.remap', 'frontier_v14_civic_product_field_hud_view.gdc', 'frontier_v14_civic_product_ground.gdshader', 'frontier_v14_civic_product_landscape_view.gd.remap', 'frontier_v14_civic_product_landscape_view.gdc', 'frontier_v14_civic_product_player_view.gd.remap', 'frontier_v14_civic_product_player_view.gdc', 'frontier_v14_civic_product_preview_view.gd.remap', 'frontier_v14_civic_product_preview_view.gdc', 'frontier_v14_civic_product_route_gate.gd.remap', 'frontier_v14_civic_product_route_gate.gdc', 'frontier_v14_civic_product_save_scope.gd.remap', 'frontier_v14_civic_product_save_scope.gdc', 'frontier_v14_civic_product_slot.gd.remap', 'frontier_v14_civic_product_slot.gdc', 'frontier_v14_civic_product_tactical_view.gd.remap', 'frontier_v14_civic_product_tactical_view.gdc', 'frontier_v14_civic_product_terrain.gd.remap', 'frontier_v14_civic_product_terrain.gdc', 'frontier_v14_civic_product_title.tscn.remap', 'frontier_v14_civic_product_title_view.gd.remap', 'frontier_v14_civic_product_title_view.gdc', 'frontier_v14_civic_product_view_checkpoint.gd.remap', 'frontier_v14_civic_product_view_checkpoint.gdc', 'frontier_v14_civic_scale_bounded_ai_v2.gd.remap', 'frontier_v14_civic_scale_bounded_ai_v2.gdc', 'frontier_v14_civic_scale_geometry_v3.gd.remap', 'frontier_v14_civic_scale_geometry_v3.gdc', 'frontier_v14_civic_scale_initial_template_v2.gd.remap', 'frontier_v14_civic_scale_initial_template_v2.gdc', 'frontier_v14_civic_scale_match.gd.remap', 'frontier_v14_civic_scale_match.gdc', 'frontier_v14_civic_scale_match_checkpoint_template_v2.gd.remap', 'frontier_v14_civic_scale_match_checkpoint_template_v2.gdc', 'frontier_v14_civic_scale_match_v2.gd.remap', 'frontier_v14_civic_scale_match_v2.gdc', 'frontier_v14_civic_scale_pockets.gd.remap', 'frontier_v14_civic_scale_pockets.gdc', 'frontier_v14_civic_scale_roster.gd.remap', 'frontier_v14_civic_scale_roster.gdc', 'frontier_v14_civic_scale_session_checkpoint_template_v2.gd.remap', 'frontier_v14_civic_scale_session_checkpoint_template_v2.gdc', 'frontier_v14_civic_tall_ash.gd.remap', 'frontier_v14_civic_tall_ash.gdc', 'frontier_v14_civic_tall_warden_v2.gd.remap', 'frontier_v14_civic_tall_warden_v2.gdc'] and a['old_uid_exact_plus31'] and a['old_uid_raw_records_exact'] and a['new_scene_raw_first_second_match'] and a['changed_and_added_first_second_raw_exact']
for k in ('native_and_headless_scope_proof_sha256','source_integration_delta_sha256'):assert a[k]==pin[k]
assert a['ordinary_primary_shell']=='index-regional-royal.html' and a['ordinary_primary_args']==[] and a['old_shell_configs_preserved'] and len(a['shells'])==14
assert a['shells']['index-regional-royal.html']['args']==[] and a['shells']['index-regional-royal.html']['persistentPaths']==[] and pin['args']==['--main-pack','index.pck']
assert a['files']['index-regional-royal.html']==pin['ordinary_primary_noargs_shell']['file']
assert row(release.read_bytes())==pin['archive']
assert not out.exists();out.mkdir(parents=True)
asset_path=PurePosixPath(pin['asset_path']).parent
written={}
with zipfile.ZipFile(release) as z:
 assert len(z.infolist())==len(pin['files'])==60 and set(z.namelist())==set(pin['files']) and z.testzip() is None
 for info in z.infolist():
  name=info.filename
  path=PurePosixPath(name)
  assert not path.is_absolute() and '..' not in path.parts and stat.S_ISREG(info.external_attr>>16)
  data=z.read(info);assert row(data)==pin['files'][name],name
  if name=='index-regional-royal.html':
   import re
   cfg=json.loads(re.search(rb'const GODOT_CONFIG = (\{[^\n]*\});',data)[1]);assert cfg['args']==[] and cfg['persistentPaths']==[] and cfg['fileSizes']['index.pck']==pin['pack']['bytes']
  if name!="index.pck" and not name.startswith("licenses/"):continue
  target=out/asset_path/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data);written[name]=row(data)
assert len(written)==39 and written['index.pck']==pin['pack']
# Deliberately deterministic; outer Actions artifact/run digest is verified
# and recorded in the runner receipt but not committed, since it may vary
# across byte-identical artifact attestations or reruns.
manifest={'schema':pin['schema'],'artifact_only':True,'source_commit':pin['source_commit'],'source_tree':pin['source_tree'],'attested_release':pin['archive'],'pack':pin['pack'],'files':written,'engine_base':pin['engine_base'],'engine':pin['engine'],'args':pin['args'],'persistentPaths':[],'origin':pin['origin'],'tag':pin['tag'],'publication':False}
(out/asset_path/'manifest.json').write_text(json.dumps(manifest,sort_keys=True,indent=2)+'\n')
expected=json.loads((D/'orphan-blob-rows.json').read_text());actual={}
for f in out.rglob('*'):
 if not f.is_file():continue
 data=f.read_bytes();actual[f.relative_to(out).as_posix()]={'mode':'100644','sha':hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()}
assert len(actual)==40 and actual==expected
print(json.dumps({'files':len(written)+1,'pack':pin['pack'],'manifest':row((out/asset_path/'manifest.json').read_bytes())},indent=2))
