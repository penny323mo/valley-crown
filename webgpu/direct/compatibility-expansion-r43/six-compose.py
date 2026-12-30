#!/usr/bin/env python3
"""Compose R43 six scene/host/interaction from exact R42 files, never edit base."""
import argparse,hashlib,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASE={'compatibility-six-scene-r42.mjs':'4c7b7d8fe7f9360491f9f3e378f4104a19e05866fc46a2dabb4d0c27680d30b9','compatibility-six-host-r42.mjs':'8b8cf8f30f92f5841bb9f5fcc6f281a6787281bd758b7cf64aae7e76e847f896','compatibility-six-interaction-r42.mjs':'6a24144495265fbdeda23719b1a8383fef4cb140fb1cc49256a3b68c02d42c6d'}
EXPECTED={'compatibility-six-scene-r43.mjs':'607804b111b0efe8b6d42dda02dbd4f43734e362d7df2e799cb0815988deec3a','compatibility-six-host-r43.mjs':'c7cb58f9548efba4be341536da4982649d3a8543710d2f88cc2d7616709a3f85','compatibility-six-interaction-r43.mjs':'db6f07660726a4eebf8ba0dbdc4d4e732d7a2ba559d87e4cda38355430b89c35'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run(runtime,out):
 assert all(sha(runtime/n)==v for n,v in BASE.items())
 out.mkdir(parents=True,exist_ok=False)
 subprocess.run([sys.executable,str(HERE/'six-art/apply.py'),str(runtime/'compatibility-six-scene-r42.mjs'),str(out/'compatibility-six-scene-r43.mjs')],check=True)
 subprocess.run([sys.executable,str(HERE/'six-touch/apply.py'),str(runtime/'compatibility-six-host-r42.mjs'),str(runtime/'compatibility-six-interaction-r42.mjs'),str(out)],check=True)
 assert all(sha(out/n)==v for n,v in EXPECTED.items())
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('runtime',type=Path);p.add_argument('out',type=Path);a=p.parse_args();run(a.runtime,a.out)
