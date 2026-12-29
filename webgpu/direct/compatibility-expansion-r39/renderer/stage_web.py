#!/usr/bin/env python3
"""Add independent R39 native direct route and read-only Three projection.
No public deploy, no old route changes. Copy from pinned local cloud packages."""
import argparse, hashlib, json, os, shutil
from pathlib import Path
BASE='93bf3b58d5bb594ec6b3f5a7f44014028d86b7d586adcab6f93087154f24cb5e'
PCK='64faffd16ea5d4c3ea97d3c3db4e61ce1e70eebca3d251a3f63f0c750421c4e1'
HERE=Path(__file__).resolve().parent
NATIVE='frontier-six-r39.html'
SOURCES=['compatibility-six-authority-r39.mjs','compatibility-six-scene-r39.mjs','compatibility-six-host-r39.mjs']
def record(p):
    h=hashlib.sha256();n=0
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b);n+=len(b)
    return {'bytes':n,'sha256':h.hexdigest()}
def link(src,dst):
    dst.parent.mkdir(parents=True,exist_ok=True)
    try:os.link(src,dst)
    except OSError:shutil.copyfile(src,dst)
def stage(base,native,receipts,dst):
    base,native,receipts,dst=map(Path,(base,native,receipts,dst))
    mf=base.parent/'manifest.json'
    assert record(mf)['sha256']==BASE,'exact R38 source manifest'
    manifest=json.loads(mf.read_text())['files']
    actual={p.relative_to(base).as_posix() for p in base.rglob('*') if p.is_file()}
    assert actual==set(manifest),'R38 tree closure'
    doc=json.loads(receipts.read_text());assert doc['schema']=='vc-r39-private-six-render-bridge-export/1' and doc['actual_web_export_exit']==0 and doc['private']
    pins=doc['outputs'];assert pins['frontier-six-r39.pck']['sha256']==PCK
    assert {p.name for p in native.iterdir() if p.is_file()}==set(pins)
    for name,row in pins.items():assert record(native/name)==row,'native export '+name
    # Full prior package exact, read-only hardlinks; all additive route files.
    dst.mkdir(parents=True,exist_ok=False)
    for name,row in manifest.items():
        assert record(base/name)==row,'base source '+name
        link(base/name,dst/name)
    for name in pins:
        if name!=NATIVE:assert not (dst/name).exists();link(native/name,dst/name)
    raw=(native/NATIVE).read_text()
    fragment='''<script type="importmap">{"imports":{"three":"./vendor/three/build/three.module.js","three/webgpu":"./vendor/three/build/three.webgpu.js","three/tsl":"./vendor/three/build/three.tsl.js","three/addons/":"./vendor/three/examples/jsm/"}}</script>
<script type="module">import {installSixHost} from './runtime/compatibility-six-host-r39.mjs';installSixHost();</script>
'''
    assert raw.count('</head>')==1 and 'ValleyCrownRenderBridge' not in raw and 'importmap' not in raw
    (dst/NATIVE).write_text(raw.replace('</head>',fragment+'</head>',1))
    for name in SOURCES:
        assert not (dst/'runtime'/name).exists();shutil.copyfile(HERE/name,dst/'runtime'/name)
    added={n:record(dst/n) for n in sorted([*pins,*['runtime/'+s for s in SOURCES]])}
    assert all(record(dst/name)==row for name,row in manifest.items()),'old package changed'
    proof={'schema':'vc-r39-separate-six-native-view-stage/1','base_manifest_sha256':BASE,'exact_old_routes':True,'native_export_pck':PCK,'added':added,'readOnly':True,'playableThree':False,'public':False}
    (dst.parent/('r39-six-stage-'+dst.name+'.json')).write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n')
    return proof
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('base');p.add_argument('native');p.add_argument('native_receipt');p.add_argument('dest');a=p.parse_args()
    print(json.dumps(stage(a.base,a.native,a.native_receipt,a.dest),sort_keys=True,indent=2))
