#!/usr/bin/env python3
"""Add ground-only composition to exact R63 scene. Output additive module and scene.
No browser, export, push or deployment."""
from pathlib import Path
import argparse,hashlib,shutil
P=argparse.ArgumentParser();P.add_argument('scene',type=Path);P.add_argument('output',type=Path);args=P.parse_args()
assert hashlib.sha256(args.scene.read_bytes()).hexdigest()=='d88182a9dd0b6142a0196bdf78a06c6fc8bf092f5c9a0da5fcaf54caf40f1786'
assert args.scene.resolve()!=args.output.resolve()
s=args.scene.read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a))
 s=s.replace(a,b)
rep("import {createProgressiveAdmission,currentProgressiveScope} from './parallel-progressive-r63.mjs';","import {createProgressiveAdmission,currentProgressiveScope} from './parallel-progressive-r63.mjs';\nimport {composeCurrentLandscape,landscapeSignature} from './parallel-landscape-r66.mjs';")
rep("const art=gradeParallelGroundR53(a,g,sixGroundPigments(a,g),worldAppearanceCache,roadPhotoEnabled);","const art=composeCurrentLandscape(a,g,gradeParallelGroundR53(a,g,sixGroundPigments(a,g),worldAppearanceCache,roadPhotoEnabled));")
rep("a.road.b64];","a.road.b64,landscapeSignature(a)];")
args.output.mkdir(parents=True,exist_ok=True)
f=args.output/'compatibility-parallel-scene-r66-landscape.mjs';f.write_text(s)
shutil.copyfile(Path(__file__).with_name('parallel-landscape-r66.mjs'),args.output/'parallel-landscape-r66.mjs')
print(f)
