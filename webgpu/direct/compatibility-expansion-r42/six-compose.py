#!/usr/bin/env python3
"""Compose exact R42 scene (art then fit then touch); never edit the base."""
import argparse, hashlib, importlib.util, subprocess, sys, tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASE='d723f7cfafca759e44df27e56f304251016a275a7a440cbd9e9cf4d36dfadb12'
EXPECTED={'compatibility-six-host-r42.mjs':'8b8cf8f30f92f5841bb9f5fcc6f281a6787281bd758b7cf64aae7e76e847f896','compatibility-six-interaction-r42.mjs':'6a24144495265fbdeda23719b1a8383fef4cb140fb1cc49256a3b68c02d42c6d','compatibility-six-scene-r42.mjs':'4c7b7d8fe7f9360491f9f3e378f4104a19e05866fc46a2dabb4d0c27680d30b9'}
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def load(path):
 spec=importlib.util.spec_from_file_location(path.parent.name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def run(base,host,interaction,out):
 assert sha(base)==BASE
 art=load(HERE/'six-art/apply.py')
 fit=load(HERE/'six-fit/apply.py')
 with tempfile.TemporaryDirectory() as d:
  p=Path(d)/'art-fit.mjs'
  p.write_text(fit.transform(art.transform(base.read_text())))
  assert sha(p)=='3da47b67f0ed7735383c55590a4e8735ce39b6de29f5922f917cea49ad565b5d'
  subprocess.run([sys.executable,str(HERE/'six-touch/apply.py'),str(p),str(host),str(interaction),str(out)],check=True)
  assert all(sha(out/n)==v for n,v in EXPECTED.items())
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('base',type=Path);p.add_argument('host',type=Path);p.add_argument('interaction',type=Path);p.add_argument('out',type=Path);a=p.parse_args();run(a.base,a.host,a.interaction,a.out)
