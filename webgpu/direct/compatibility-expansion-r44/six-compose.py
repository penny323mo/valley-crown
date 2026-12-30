#!/usr/bin/env python3
"""Reproduce R44 exact six source from R43 runtime plus isolated lanes."""
import argparse,hashlib,importlib.util,subprocess,sys
from pathlib import Path
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
PINS={
'compatibility-six-host-r43.mjs':'c7cb58f9548efba4be341536da4982649d3a8543710d2f88cc2d7616709a3f85',
'compatibility-six-interaction-r43.mjs':'db6f07660726a4eebf8ba0dbdc4d4e732d7a2ba559d87e4cda38355430b89c35',
'compatibility-six-scene-r43.mjs':'607804b111b0efe8b6d42dda02dbd4f43734e362d7df2e799cb0815988deec3a',
'compatibility-six-contact-r42.mjs':'ffe53043acf76dab0499fec7535220e774f0c6e329d976948e408555d44e5a89',
}
OUT={
'compatibility-six-contact-r44.mjs':'37b3a6ce3e6a67c4ca35fc063252696b10dd7442cab7321d7153239dfe09fa5c',
'compatibility-six-gesture-feedback-r44.mjs':'6bd24b31558a40a746b623bc289651c4bb12670537bc6dd95aec8c954966daeb',
'compatibility-six-host-r44.mjs':'caf84a0eb2b1b3c0e6fc6a56f4b4fc17babe7dec13d6eb58249108f3d5fc1e36',
'compatibility-six-interaction-r44.mjs':'f26602c7c6d0fba605983180aee0ec620f9f265881c6613d96b715b5b89b8119',
'compatibility-six-resource-pigment-r44.mjs':'15d6ed443fd81de4f075742d0b4922eee13c13bd1b15268f711efbec57b41b6f',
'compatibility-six-scene-r44.mjs':'2f4eec6e2b932d78309b4f01c92621fc0fb8e9a38900b1fc27ff13f2b63433cd',
}
def main():
 p=argparse.ArgumentParser();p.add_argument('base',type=Path);p.add_argument('gesture_lane',type=Path);p.add_argument('art_lane',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
 for name,digest in PINS.items(): assert sha(a.base/name)==digest,name
 a.out.mkdir(parents=True,exist_ok=False)
 subprocess.run([sys.executable,str(a.gesture_lane/'apply.py'),str(a.base/'compatibility-six-host-r43.mjs'),str(a.base/'compatibility-six-interaction-r43.mjs'),str(a.out)],check=True)
 spec=importlib.util.spec_from_file_location('r44sixart',a.art_lane/'apply.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 (a.out/'compatibility-six-scene-r44.mjs').write_text(m.transform_scene((a.base/'compatibility-six-scene-r43.mjs').read_text()))
 (a.out/'compatibility-six-contact-r44.mjs').write_text(m.transform_contact((a.base/'compatibility-six-contact-r42.mjs').read_text()))
 (a.out/'compatibility-six-resource-pigment-r44.mjs').write_bytes((a.art_lane/'compatibility-six-resource-pigment-r44.mjs').read_bytes())
 assert {f.name for f in a.out.iterdir()}==set(OUT)
 for name,digest in OUT.items():assert sha(a.out/name)==digest,name
 print('R44 six exact module replay: 6/6')
if __name__=='__main__': main()
