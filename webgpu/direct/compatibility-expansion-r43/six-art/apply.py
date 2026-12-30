#!/usr/bin/env python3
"""R43 source-only exact R42 composed six scene keep surface grading."""
import argparse
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1:raise ValueError(f'exact keep finish anchor count {s.count(a)}: {a[:100]}')
    return s.replace(a,b,1)

def transform(s):
    s=once(s,"import {createTevyCatalog} from './tevy-catalog-loader.mjs';","import {createTevyCatalog} from './tevy-catalog-loader.mjs';\nimport {gradeSixKeepFinish} from './compatibility-six-keep-finish-r43.mjs';")
    s=once(s,"let tevy=null,tevyPromise=null;","let tevy=null,tevyPromise=null,keepFinish=null;")
    s=once(s,"if(!artByKey.has(key))artByKey.set(key,gradeSixSource(result.wrapper,key));return result;","if(!artByKey.has(key)){artByKey.set(key,gradeSixSource(result.wrapper,key));if(k==='town_center')keepFinish=gradeSixKeepFinish(T,result);}return result;")
    s=once(s,"actualR42SixContact:contact,actualR41SixArt:{","actualR42SixContact:contact,actualR43SixKeepFinish:rend.some(row=>row.key==='settlement:town_center')&&keepFinish?{...keepFinish,actualAdmittedKeepIds:rend.filter(row=>row.key==='settlement:town_center').map(row=>row.id)}:null,actualR41SixArt:{")
    return s
transform_scene=transform
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('dest',type=Path);a=p.parse_args()
    if a.source.resolve()==a.dest.resolve():raise ValueError('distinct candidate only')
    a.dest.write_text(transform(a.source.read_text()))
