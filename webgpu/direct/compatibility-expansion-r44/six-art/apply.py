#!/usr/bin/env python3
from pathlib import Path
import hashlib,sys
BASE=Path('/tmp/vc-r43-six-preview/runtime')
ROOT=Path(__file__).resolve().parent
def sha(s):return hashlib.sha256(s.encode()).hexdigest()
def once(s,a,b):
 assert s.count(a)==1,a
 return s.replace(a,b,1)
def transform_contact(s):
 assert sha(s)=='ffe53043acf76dab0499fec7535220e774f0c6e329d976948e408555d44e5a89'
 s=once(s,"export const SIX_CONTACT_PROFILE=", "import {sixResourcePigments} from './compatibility-six-resource-pigment-r44.mjs';\nexport const SIX_CONTACT_PROFILE=")
 s=once(s,"for(const [v,t] of attenuation){", "const resource=sixResourcePigments(a,g,rendered,cellMap);\n  // One bounded buffer update for both contact and landscape grade.\n  for(const [v,grade] of resource.grades){\n   const i=v*3;for(let k=0;k<3;k++)color.array[i+k]=base[i+k]*(1+(grade.gain[k]-1)*grade.strength);dirty.add(v);\n  }\n  for(const [v,t] of attenuation){")
 s=once(s,"color.array[i]=base[i]*(1-t);color.array[i+1]=base[i+1]*(1-t*.94);color.array[i+2]=base[i+2]*(1-t*.84)","color.array[i]*=(1-t);color.array[i+1]*=(1-t*.94);color.array[i+2]*=(1-t*.84)")
 s=once(s,"actualShadedVertices:dirty.size","actualShadedVertices:attenuation.size,actualResourceGround:resource.receipt")
 return s
def transform_scene(s):
 # Composes with independent scene transforms; single exact anchors.
 s=once(s,"'./compatibility-six-contact-r42.mjs'","'./compatibility-six-contact-r44.mjs'")
 s=once(s,"actualR42SixContact:contact,","actualR42SixContact:contact,actualR44SixResourceGround:contact.actualResourceGround,")
 return s
def main():
 src=Path(sys.argv[1]) if len(sys.argv)>1 else BASE/'compatibility-six-scene-r43.mjs'
 out=Path(sys.argv[2]) if len(sys.argv)>2 else ROOT/'r44-scene-resource-candidate.mjs'
 out.write_text(transform_scene(src.read_text()))
 (ROOT/'compatibility-six-contact-r44.mjs').write_text(transform_contact((BASE/'compatibility-six-contact-r42.mjs').read_text()))
 print(sha(out.read_text()),sha((ROOT/'compatibility-six-contact-r44.mjs').read_text()))
if __name__=='__main__':main()
