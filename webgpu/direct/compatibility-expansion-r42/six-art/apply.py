#!/usr/bin/env python3
"""R42 exact R41-composed scene additive contact grade (read-only art)."""
import argparse
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1:raise ValueError(f'exact contact anchor count {s.count(a)}: {a[:100]}')
    return s.replace(a,b,1)

def transform(s):
    s=once(s,"import {createTevyCatalog} from './tevy-catalog-loader.mjs';","import {createTevyCatalog} from './tevy-catalog-loader.mjs';\nimport {createSixContactGrade} from './compatibility-six-contact-r42.mjs';")
    s=once(s,"const ground=new T.Mesh(new T.BufferGeometry(),materials);scene.add(ground);","const ground=new T.Mesh(new T.BufferGeometry(),materials);scene.add(ground);\n const contactGrade=createSixContactGrade(T);")
    s=once(s,"function resetWorld(){clearNodes();stockFitCache.clear();","function resetWorld(){clearNodes();contactGrade.clear();stockFitCache.clear();")
    s=once(s,"renderer.info.reset();renderer.render(scene,cam);","const contact=contactGrade.apply(a,ground.geometry,rend,live);\n  renderer.info.reset();renderer.render(scene,cam);")
    s=once(s,"actualR41SixArt:{","actualR42SixContact:contact,actualR41SixArt:{")
    return s

transform_scene=transform
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('dest',type=Path);a=p.parse_args()
    if a.source.resolve()==a.dest.resolve():raise ValueError('distinct candidate only')
    a.dest.write_text(transform(a.source.read_text()))
