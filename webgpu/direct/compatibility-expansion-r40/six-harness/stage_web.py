#!/usr/bin/env python3
"""Stage an additive private R40 6P route from exact R38+R39 stage, no native re-export.

Every inherited file is checked against its R38 package manifest or R39 stage
receipt. Only one new HTML alias and the supplied, explicit R40 modules are
added. Godot executable/PCK/wasm URLs remain R39 and authority is unchanged.
"""
import argparse, hashlib, json, os, shutil
from pathlib import Path
BASE='93bf3b58d5bb594ec6b3f5a7f44014028d86b7d586adcab6f93087154f24cb5e'
STAGE='0dc818d9b07c282091f5ed196835ec0be823cc55bbcb842fc3a15ece36018b90'
PCK='64faffd16ea5d4c3ea97d3c3db4e61ce1e70eebca3d251a3f63f0c750421c4e1'
OLD='frontier-six-r39.html'
NEW='frontier-six-r40.html'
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
def stage(base,mf,prior_receipt,dst,modules):
    base,mf,prior_receipt,dst=map(Path,(base,mf,prior_receipt,dst))
    require(record(mf)['sha256']==BASE,'R38 exact manifest')
    require(record(prior_receipt)['sha256']==STAGE,'R39 exact stage receipt')
    prior=json.loads(prior_receipt.read_text())
    require(prior['schema']=='vc-r39-separate-six-native-view-stage/1' and prior['base_manifest_sha256']==BASE and prior['native_export_pck']==PCK and prior['exact_old_routes'] is True,'R39 exact lineage')
    pins=json.loads(mf.read_text())['files']
    require(not set(pins).intersection(prior['added']),'no inherited pin collisions')
    pins.update(prior['added'])
    require(pins['frontier-six-r39.pck']['sha256']==PCK,'exact native PCK')
    actual={p.relative_to(base).as_posix() for p in base.rglob('*') if p.is_file()}
    require(actual==set(pins),'exact base tree closure')
    for name,pin in pins.items():
        require(record(base/name)==pin,'inherited file mismatch '+name)
    modules=[Path(p) for p in modules]
    names=[p.name for p in modules]
    required={'compatibility-six-host-r40.mjs','compatibility-six-scene-r40.mjs','compatibility-six-work-pump-r40.mjs'}
    require(required.issubset(names),'required R40 module(s) absent')
    require(len(set(names))==len(names) and all(n.endswith('-r40.mjs') for n in names),'duplicate/non-R40 module')
    raw=(base/OLD).read_bytes()
    anchor=b"./runtime/compatibility-six-host-r39.mjs"
    require(raw.count(anchor)==1,'exact old host entry')
    # Single module URL change; the R39 native export, importmap, scripts and
    # executable name all remain identical to the known-good staged route.
    new_html=raw.replace(anchor,b"./runtime/compatibility-six-host-r40.mjs")
    add_names={NEW,*['runtime/'+n for n in names]}
    require(not add_names.intersection(pins),'additive paths only')
    dst.mkdir(parents=True,exist_ok=False)
    for name in sorted(pins):link(base/name,dst/name)
    (dst/NEW).write_bytes(new_html)
    for p in modules:shutil.copyfile(p,dst/'runtime'/p.name)
    added={name:record(dst/name) for name in sorted(add_names)}
    require(all(record(dst/name)==row for name,row in pins.items()),'inherited stage altered')
    require({p.relative_to(dst).as_posix() for p in dst.rglob('*') if p.is_file()}==set(pins)|add_names,'final tree closure')
    result={'schema':'vc-r40-private-six-read-only-route-stage/1','base_manifest_sha256':BASE,'prior_stage_receipt_sha256':STAGE,'native_export_pck':PCK,'exact_old_routes':True,'inherited_file_count':len(pins),'new_file_count':len(added),'added':added,'new_entry':NEW,'private':True,'public':False,'readOnly':True,'playableThree':False}
    out=dst.parent/('r40-six-stage-'+dst.name+'.json')
    out.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
    return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('base');p.add_argument('manifest');p.add_argument('prior_receipt');p.add_argument('dest');p.add_argument('modules',nargs='+');a=p.parse_args()
    print(json.dumps(stage(a.base,a.manifest,a.prior_receipt,a.dest,a.modules),sort_keys=True,indent=2))
