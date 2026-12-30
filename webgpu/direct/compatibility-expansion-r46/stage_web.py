#!/usr/bin/env python3
"""Stage exact additive R46 6P ore art; prior routes and native pack unchanged."""
import argparse, hashlib, json, os, shutil
from pathlib import Path
BASE='93bf3b58d5bb594ec6b3f5a7f44014028d86b7d586adcab6f93087154f24cb5e'
STAGE='0dc818d9b07c282091f5ed196835ec0be823cc55bbcb842fc3a15ece36018b90'
PCK='64faffd16ea5d4c3ea97d3c3db4e61ce1e70eebca3d251a3f63f0c750421c4e1'
R40='1156d5e83bfb3c04b22c7e3394844855e7a848c4ad2a1f5a1e17418ecec0d679'
R41='d790865fbb542a6f5ef6f5f0b2ae74e008843d6fd3927f18891c40c104aba19a'
R42='821d4ed9e7669712e878cdcaf66aa6cc9cb7770708e14df9b4679d47ca9fe06f'
R43='33a17be73a4b3f3b2d4065d6d97fb7de2321b96d8db287d296d6172899e97986'
R44='955d8dd3d0edd2f5b9fbff2bbf2c3b208cd6f1d74a6fd955381060c5d7813e09'
R45='7ee66264fe19b25ea15a6810d97ea58d1d68dedfb1f68677e0a2d9f2a7a5c935'
OLD='frontier-six-r45.html'
NEW='frontier-six-r46.html'
HOST='0d0de00200c72b98ffaaa1926dd8bac4b93a856094f1054e8f85ea4b9e46edc5'
def record(path):
    h=hashlib.sha256();n=0
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b);n+=len(b)
    return {'bytes':n,'sha256':h.hexdigest()}
def require(condition,msg):
    if not condition:raise ValueError(msg)
def link(src,dst):
    dst.parent.mkdir(parents=True,exist_ok=True)
    try:os.link(src,dst)
    except OSError:shutil.copyfile(src,dst)
def stage(base,mf,prior_receipt,r40_receipt,r41_receipt,r42_receipt,r43_receipt,r44_receipt,r45_receipt,dst,modules,asset):
    base,mf,prior_receipt,r40_receipt,r41_receipt,r42_receipt,r43_receipt,r44_receipt,r45_receipt,dst=map(Path,(base,mf,prior_receipt,r40_receipt,r41_receipt,r42_receipt,r43_receipt,r44_receipt,r45_receipt,dst))
    require(record(mf)['sha256']==BASE,'R38 exact manifest')
    require(record(prior_receipt)['sha256']==STAGE,'R39 exact stage receipt')
    prior=json.loads(prior_receipt.read_text())
    require(prior['schema']=='vc-r39-separate-six-native-view-stage/1' and prior['base_manifest_sha256']==BASE and prior['native_export_pck']==PCK and prior['exact_old_routes'] is True,'R39 exact lineage')
    pins=json.loads(mf.read_text())['files']
    require(not set(pins).intersection(prior['added']),'no inherited pin collisions')
    pins.update(prior['added'])
    require(record(r40_receipt)['sha256']==R40,'R40 exact stage receipt')
    r40=json.loads(r40_receipt.read_text())
    require(r40['schema']=='vc-r40-private-six-read-only-route-stage/1' and r40['base_manifest_sha256']==BASE and r40['prior_stage_receipt_sha256']==STAGE and r40['native_export_pck']==PCK and r40['exact_old_routes'] is True and r40['inherited_file_count']==len(pins) and r40['new_file_count']==len(r40['added']) and r40['new_entry']=='frontier-six-r40.html','exact R40 lineage')
    require(not set(pins).intersection(r40['added']),'no R40 pin collisions')
    pins.update(r40['added'])
    require(record(r41_receipt)['sha256']==R41,'R41 exact stage receipt')
    r41=json.loads(r41_receipt.read_text())
    require(r41['schema']=='vc-r41-private-six-route-stage/1' and r41['base_manifest_sha256']==BASE and r41['prior_stage_receipt_sha256']==STAGE and r41['r40_stage_receipt_sha256']==R40 and r41['native_export_pck']==PCK and r41['exact_old_routes'] is True and r41['inherited_file_count']==len(pins) and r41['new_file_count']==len(r41['added']) and r41['new_entry']=='frontier-six-r41.html','exact R41 lineage')
    require(not set(pins).intersection(r41['added']),'no R41 pin collisions')
    pins.update(r41['added'])
    require(record(r42_receipt)['sha256']==R42,'R42 exact stage receipt')
    r42=json.loads(r42_receipt.read_text())
    require(r42['schema']=='vc-r42-private-six-route-stage/1' and r42['base_manifest_sha256']==BASE and r42['prior_stage_receipt_sha256']==STAGE and r42['r40_stage_receipt_sha256']==R40 and r42['r41_stage_receipt_sha256']==R41 and r42['native_export_pck']==PCK and r42['exact_old_routes'] is True and r42['inherited_file_count']==len(pins) and r42['new_file_count']==len(r42['added']) and r42['new_entry']=='frontier-six-r42.html','exact R42 lineage')
    require(not set(pins).intersection(r42['added']),'no R42 pin collisions')
    pins.update(r42['added'])
    require(record(r43_receipt)['sha256']==R43,'R43 exact stage receipt')
    r43=json.loads(r43_receipt.read_text())
    require(r43['schema']=='vc-r43-private-six-route-stage/1' and r43['base_manifest_sha256']==BASE and r43['prior_stage_receipt_sha256']==STAGE and r43['r40_stage_receipt_sha256']==R40 and r43['r41_stage_receipt_sha256']==R41 and r43['r42_stage_receipt_sha256']==R42 and r43['native_export_pck']==PCK and r43['exact_old_routes'] is True and r43['inherited_file_count']==len(pins) and r43['new_file_count']==len(r43['added']) and r43['new_entry']=='frontier-six-r43.html','exact R43 lineage')
    require(not set(pins).intersection(r43['added']),'no R43 pin collisions')
    pins.update(r43['added'])
    require(record(r44_receipt)['sha256']==R44,'R44 exact stage receipt')
    r44=json.loads(r44_receipt.read_text())
    require(r44['schema']=='vc-r44-private-six-route-stage/1' and r44['base_manifest_sha256']==BASE and r44['prior_stage_receipt_sha256']==STAGE and r44['r40_stage_receipt_sha256']==R40 and r44['r41_stage_receipt_sha256']==R41 and r44['r42_stage_receipt_sha256']==R42 and r44['r43_stage_receipt_sha256']==R43 and r44['native_export_pck']==PCK and r44['exact_old_routes'] is True and r44['inherited_file_count']==len(pins) and r44['new_file_count']==len(r44['added']) and r44['new_entry']=='frontier-six-r44.html','exact R44 lineage')
    require(not set(pins).intersection(r44['added']),'no R44 pin collisions')
    pins.update(r44['added'])



    require(record(r45_receipt)['sha256']==R45,'R45 exact stage receipt')
    r45=json.loads(r45_receipt.read_text())
    require(r45['schema']=='vc-r45-private-six-route-stage/1' and r45['base_manifest_sha256']==BASE and r45['prior_stage_receipt_sha256']==STAGE and r45['r40_stage_receipt_sha256']==R40 and r45['r41_stage_receipt_sha256']==R41 and r45['r42_stage_receipt_sha256']==R42 and r45['r43_stage_receipt_sha256']==R43 and r45['r44_stage_receipt_sha256']==R44 and r45['native_export_pck']==PCK and r45['exact_old_routes'] is True and r45['inherited_file_count']==len(pins) and r45['new_file_count']==len(r45['added']) and r45['new_entry']==OLD,'exact R45 lineage')
    require(not set(pins).intersection(r45['added']),'no R45 pin collisions')
    pins.update(r45['added'])
    require(pins['frontier-six-r39.pck']['sha256']==PCK,'exact native PCK')
    actual={p.relative_to(base).as_posix() for p in base.rglob('*') if p.is_file()}
    require(actual==set(pins),'exact base tree closure')
    for name,pin in pins.items():
        require(record(base/name)==pin,'inherited file mismatch '+name)
    modules=[Path(q) for q in modules]
    names=[q.name for q in modules]
    required={'compatibility-six-scene-r46.mjs','compatibility-six-contact-r46.mjs','compatibility-six-resource-pigment-r46.mjs','compatibility-six-ore-outcrop-r46.mjs'}
    require(set(names)==required and len(names)==len(required),'exact R46 ore modules')
    host_source=base/'runtime/compatibility-six-host-r45.mjs'
    require(record(host_source)['sha256']==HOST,'exact R45 host')
    host=host_source.read_bytes()
    anchor=b'./compatibility-six-scene-r45.mjs'
    require(host.count(anchor)==1,'exact scene import')
    new_host=host.replace(anchor,b'./compatibility-six-scene-r46.mjs')
    raw=(base/OLD).read_bytes()
    anchor=b'./runtime/compatibility-six-host-r45.mjs'
    require(raw.count(anchor)==1,'exact old host entry')
    new_html=raw.replace(anchor,b'./runtime/compatibility-six-host-r46.mjs')
    asset=Path(asset)
    asset_rel='assets/landscape/photo-ore-cluster.glb'
    credits_rel='assets/ash/notices/art__LANDSCAPE-CREDITS.md'
    require(record(asset)=={'bytes':250652,'sha256':'26c8a07cc5ff2f9d9bbb9776df04a0324a8dde9a4fa6f53f25a768f1135a0d74'},'exact existing licensed ore')
    require(pins[credits_rel]['sha256']=='36171f6a2d85df8ed0dbcdb9d6659de57e18ec48e41b39c933e4edccc259d7d3','inherit exact credits')
    add_names={NEW,'runtime/compatibility-six-host-r46.mjs',*['runtime/'+n for n in names],asset_rel}
    require(not add_names.intersection(pins),'additive paths only')
    dst.mkdir(parents=True,exist_ok=False)
    for name in sorted(pins):
        o=dst/name;o.parent.mkdir(parents=True,exist_ok=True);os.link(base/name,o)
    (dst/NEW).write_bytes(new_html)
    (dst/'runtime/compatibility-six-host-r46.mjs').write_bytes(new_host)
    for p in modules:shutil.copyfile(p,dst/'runtime'/p.name)
    (dst/asset_rel).parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(asset,dst/asset_rel)
    added={name:record(dst/name) for name in sorted(add_names)}
    require(all(record(dst/name)==row for name,row in pins.items()),'inherited stage altered')
    require({p.relative_to(dst).as_posix() for p in dst.rglob('*') if p.is_file()}==set(pins)|add_names,'final tree closure')
    result={'schema':'vc-r46-private-six-route-stage/1','base_manifest_sha256':BASE,'prior_stage_receipt_sha256':STAGE,'r40_stage_receipt_sha256':R40,'r41_stage_receipt_sha256':R41,'r42_stage_receipt_sha256':R42,'r43_stage_receipt_sha256':R43,'r44_stage_receipt_sha256':R44,'r45_stage_receipt_sha256':R45,'native_export_pck':PCK,'exact_old_routes':True,'inherited_file_count':len(pins),'new_file_count':len(added),'added':added,'new_entry':NEW,'private':True,'public':False,'nativeMutationByStage':False}
    out=dst.parent/('r46-six-stage-'+dst.name+'.json')
    out.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
    return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('base');p.add_argument('manifest');p.add_argument('prior_receipt');p.add_argument('r40_receipt');p.add_argument('r41_receipt');p.add_argument('r42_receipt');p.add_argument('r43_receipt');p.add_argument('r44_receipt');p.add_argument('r45_receipt');p.add_argument('dest');p.add_argument('modules',nargs='+');p.add_argument('--asset',required=True);a=p.parse_args()
    print(json.dumps(stage(a.base,a.manifest,a.prior_receipt,a.r40_receipt,a.r41_receipt,a.r42_receipt,a.r43_receipt,a.r44_receipt,a.r45_receipt,a.dest,a.modules,a.asset),sort_keys=True,indent=2))
