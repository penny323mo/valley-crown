#!/usr/bin/env python3
"""Compose R41 six-player scene from exact R40 with deterministic transforms."""
import argparse, hashlib, importlib.util
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASE="f728b98da550f01a3d5e9028bc68e48bd141c24966dbfa3833173095070b436d"
EXPECTED="d723f7cfafca759e44df27e56f304251016a275a7a440cbd9e9cf4d36dfadb12"
def digest(x):return hashlib.sha256(x).hexdigest()
def load(path,name):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def run(base,out):
 raw=base.read_bytes();assert digest(raw)==BASE
 art=load(HERE/'six-art/apply.py','vcArt')
 fit=load(HERE/'six-fit/apply.py','vcFit')
 new=fit.transform(art.transform_scene(raw.decode())).encode();assert digest(new)==EXPECTED
 out.write_bytes(new)
 print(EXPECTED)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('base',type=Path);p.add_argument('out',type=Path);a=p.parse_args();run(a.base,a.out)
