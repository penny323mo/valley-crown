#!/usr/bin/env python3
"""Stage an additive private R45 6P route from exact R38+R39+R40+R41+R42+R43+R44 stage, no native re-export.

Every inherited file is checked against its R38 package manifest or R39 stage
receipt. Only one new HTML alias and the supplied, explicit R43 modules are
added. Godot executable/PCK/wasm URLs remain R39 and authority is unchanged.
"""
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
OLD='frontier-six-r44.html'
NEW='frontier-six-r45.html'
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
def stage(base,mf,prior_receipt,r40_receipt,r41_receipt,r42_receipt,r43_receipt,r44_receipt,dst,modules,asset):
    base,mf,prior_receipt,r40_receipt,r41_receipt,r42_receipt,r43_receipt,r44_receipt,dst=map(Path,(base,mf,prior_receipt,r40_receipt,r41_receipt,r42_receipt,r43_receipt,r44_receipt,dst))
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
    require(r44['schema']=='vc-r44-private-six-route-stage/1' and r44['base_manifest_sha256']==BASE and r44['prior_stage_receipt_sha256']==STAGE and r44['r40_stage_receipt_sha256']==R40 and r44['r41_stage_receipt_sha256']==R41 and r44['r42_stage_receipt_sha256']==R42 and r44['r43_stage_receipt_sha256']==R43 and r44['native_export_pck']==PCK and r44['exact_old_routes'] is True and r44['inherited_file_count']==len(pins) and r44['new_file_count']==len(r44['added']) and r44['new_entry']==OLD,'exact R44 lineage')
    require(not set(pins).intersection(r44['added']),'no R44 pin collisions')
    pins.update(r44['added'])



    require(pins['frontier-six-r39.pck']['sha256']==PCK,'exact native PCK')
    actual={p.relative_to(base).as_posix() for p in base.rglob('*') if p.is_file()}
    require(actual==set(pins),'exact base tree closure')
    for name,pin in pins.items():
        require(record(base/name)==pin,'inherited file mismatch '+name)
    modules=[Path(p) for p in modules]
    names=[p.name for p in modules]
    required={'compatibility-six-host-r45.mjs','compatibility-six-scene-r45.mjs','compatibility-six-keep-court-r45.mjs'}
    require(required.issubset(names),'required R45 module(s) absent')
    require(len(set(names))==len(names) and all(n.endswith('-r45.mjs') for n in names),'duplicate/non-R45 module')
    raw=(base/OLD).read_bytes()
    anchor=b"./runtime/compatibility-six-host-r44.mjs"
    require(raw.count(anchor)==1,'exact old host entry')
    # Single module URL change; the R39 native export, importmap, scripts and
    # executable name all remain identical to the known-good staged route.
    new_html=raw.replace(anchor,b"./runtime/compatibility-six-host-r45.mjs")
    asset=Path(asset)
    asset_rel='assets/strongholds/stone-keep-compound.glb'
    credits_rel='assets/ash/notices/art__strongholds__stone-keep-ensemble-credits.txt'
    require(record(asset)=={'bytes':1446116,'sha256':'f46cb7d6c031e05d42c21087cd86b08345a9a088c0161275c3aeede2720b022c'},'exact existing licensed castle asset')
    require(pins[credits_rel]['sha256']=='328bf369c648afc3621a9994bc0117798e1f1cc89c027c6ab54508e77da31db4','inherit exact credits')
    add_names={NEW,*['runtime/'+n for n in names],asset_rel}
    require(not add_names.intersection(pins),'additive paths only')
    dst.mkdir(parents=True,exist_ok=False)
    for name in sorted(pins):link(base/name,dst/name)
    (dst/NEW).write_bytes(new_html)
    for p in modules:shutil.copyfile(p,dst/'runtime'/p.name)
    (dst/asset_rel).parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(asset,dst/asset_rel)
    added={name:record(dst/name) for name in sorted(add_names)}
    require(all(record(dst/name)==row for name,row in pins.items()),'inherited stage altered')
    require({p.relative_to(dst).as_posix() for p in dst.rglob('*') if p.is_file()}==set(pins)|add_names,'final tree closure')
    result={'schema':'vc-r45-private-six-route-stage/1','base_manifest_sha256':BASE,'prior_stage_receipt_sha256':STAGE,'r40_stage_receipt_sha256':R40,'r41_stage_receipt_sha256':R41,'r42_stage_receipt_sha256':R42,'r43_stage_receipt_sha256':R43,'r44_stage_receipt_sha256':R44,'native_export_pck':PCK,'exact_old_routes':True,'inherited_file_count':len(pins),'new_file_count':len(added),'added':added,'new_entry':NEW,'private':True,'public':False,'nativeMutationByStage':False}
    out=dst.parent/('r45-six-stage-'+dst.name+'.json')
    out.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
    return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('base');p.add_argument('manifest');p.add_argument('prior_receipt');p.add_argument('r40_receipt');p.add_argument('r41_receipt');p.add_argument('r42_receipt');p.add_argument('r43_receipt');p.add_argument('r44_receipt');p.add_argument('dest');p.add_argument('modules',nargs='+');p.add_argument('--asset',required=True);a=p.parse_args()
    print(json.dumps(stage(a.base,a.manifest,a.prior_receipt,a.r40_receipt,a.r41_receipt,a.r42_receipt,a.r43_receipt,a.r44_receipt,a.dest,a.modules,a.asset),sort_keys=True,indent=2))
