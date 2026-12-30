#!/usr/bin/env python3
"""Reproduce the exact R45 independent art/live-camera source composition."""
import argparse, hashlib, subprocess, sys, shutil
from pathlib import Path
OUT = {
'compatibility-six-host-r45.mjs':'0d0de00200c72b98ffaaa1926dd8bac4b93a856094f1054e8f85ea4b9e46edc5',
'compatibility-six-interaction-r45.mjs':'b961fb797bbe13c88970931df357b68bb3d8a1c13a7da767f8c09abfe46abd9d',
'compatibility-six-keep-court-r45.mjs':'e77cca02723d9607a55417947c7326fc65e63c588b0a548422403455da61235a',
'compatibility-six-live-camera-r45.mjs':'f7bccefa49efb73a2ef7f6a57f33bc893fae5c3a26d207cb6c7c310af9ad6896',
'compatibility-six-scene-r45.mjs':'734d39912d8bcd710e85584f862cf9e91742116e6666ba5184a6d561ff6ce0d1'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('base',type=Path);p.add_argument('live_lane',type=Path);p.add_argument('art_lane',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
 a.out.mkdir(parents=True,exist_ok=False)
 subprocess.run([sys.executable,str(a.live_lane/'apply.py'),str(a.base/'compatibility-six-host-r44.mjs'),str(a.base/'compatibility-six-interaction-r44.mjs'),str(a.out)],check=True)
 subprocess.run([sys.executable,str(a.art_lane/'apply.py'),str(a.base/'compatibility-six-scene-r44.mjs'),str(a.out/'compatibility-six-scene-r45.mjs')],check=True)
 shutil.copyfile(a.art_lane/'compatibility-six-keep-court-r45.mjs',a.out/'compatibility-six-keep-court-r45.mjs')
 assert {f.name for f in a.out.iterdir()}==set(OUT)
 for name,digest in OUT.items():assert sha(a.out/name)==digest,name
 print('R45 six exact module replay: 5/5')
if __name__=='__main__':main()
