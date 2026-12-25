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
assert a['scope'].startswith('actual High Marches CSS-safe V2/V3 two official exports; exact prior44 scenes') and a['publish'] is False and a['release_ready'] is False
assert a['source_commit']==pin['source_commit'] and a['source_tree']==pin['source_tree']
assert a['pack']==pin['pack'] and a['archive']==pin['archive'] and a['files']==pin['files']
assert a['entry_count']==1549 and a['source_count']==1552 and a['uid_count']==742 and len(a['entries'])==1549 and len(a['scene_proof'])==42 and sum(k.endswith('.scn') for k in a['entries'])==44 and a['exact_other_old_entries']==1540
assert a['changed_old_non_scene']==['frontier_v13_high_marches_frontier_settlement_product_camera_frame.gdc', 'frontier_v13_high_marches_frontier_settlement_product_district_frame.gdc', 'frontier_v13_high_marches_frontier_settlement_product_district_view.gdc', 'frontier_v13_high_marches_frontier_settlement_product_tactical_view.gdc', 'frontier_v13_high_marches_product_camera_frame.gdc', 'frontier_v13_high_marches_product_district_frame.gdc', 'frontier_v13_high_marches_product_district_view.gdc', 'frontier_v13_high_marches_product_tactical_view.gdc', 'frontier_v9_pocket_guarded_field_hud.gdc']
assert a['added_entries']==[] and a['old_uid_exact'] and a['changed_and_added_first_second_raw_exact']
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
