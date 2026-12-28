"""R8 natural landscape: native-water optical surface and weathered woodland.
All artwork is additive and current tile groups/material gates are unchanged.
No new resources, invented river cells, navigability or authoritative relief.
"""
from pathlib import Path

def once(s,a,b):
 if s.count(a)!=1:raise ValueError('R8 terrain exact anchor '+a[:170])
 return s.replace(a,b,1)

def transform_scene(s):
 s=once(s,'from "./compatibility-terrain-meadow-r7.mjs"','from "./compatibility-terrain-meadow-r8.mjs"')
 s=once(s,'import {createCurrentFogVeil}', 'import {createR8CurrentWaterMaterial} from "./compatibility-native-water-r8.mjs";\nimport {createCurrentFogVeil}')
 s=once(s,'new T.MeshStandardMaterial({color:0x365c65,roughness:.9}),','createR8CurrentWaterMaterial(),')
 return s

def transform_terrain(s):
 # Red-brown compacted wet clay, broken mineral grit, damp/dry margins.
 # Interpret the existing cart channels; no planform, footprint or elevation edits.
 s=once(s,'const wheelSoil=mix(rutSoil,wornCenter,.16);', '''const wheelSoil=mix(rutSoil,wornCenter,.16);
 const wetClay=color(new T.Color().setRGB(.255,.204,.155,T.SRGBColorSpace));
 const laneWeather=smoothstep(.20,.78,D.b.mul(.54).add(roadLum.mul(.66)).sub(D.a.mul(.16)));''')
 s=once(s,'tone=mix(tone,wheelSoil,wheelCov.mul(float(.84).add(raggedness.mul(.14))));', '''tone=mix(tone,wheelSoil,wheelCov.mul(float(.84).add(raggedness.mul(.14))));
 tone=mix(tone,mix(wetClay,phTrack.mul(vec3(.56,.49,.37)),.16),wheelCov.mul(laneWeather).mul(.70));
 // Shallow grass roots return at the weathered edge; entirely native verge.
 const erodedMargin=sideCov.mul(float(1).sub(bedCore)).mul(smoothstep(.09,.31,shoulderLum));
 tone=mix(tone,field.mul(vec3(.81,.89,.66)),erodedMargin.mul(.56));''')
 # Native site paving: stone joints and edges already source-pinned, improve
 # color separation between native gravel and rough masonry.
 s=once(s,'tone=mix(tone,dirt,earthWeight.mul(.82));tone=mix(tone,scan,stoneWeight.mul(.88));', '''tone=mix(tone,mix(dirt,phTrack.mul(vec3(.88,.80,.66)),.26),earthWeight.mul(.90));
 const masonryLum=dot(scan,vec3(.25,.62,.13));
 const mortar=smoothstep(.12,.32,masonryLum);
 const stoneColor=mix(scan.mul(vec3(.80,.84,.87)),scan.mul(vec3(1.08,1.04,.91)),mortar);
 tone=mix(tone,stoneColor,stoneWeight.mul(.96));''')
 # Actual open grass material: deeper fern/moss versus ochre grass, exposed
 # irregular soil with nap directional diversity from exact photos.
 s=once(s,'pasture=mix(pasture,exposedSoil,naturalScuff.mul(.89).max(soilFingers));', '''pasture=mix(pasture,exposedSoil,naturalScuff.mul(.89).max(soilFingers));
  // Weathered ground has narrow brown roots reaching through mixed grass;
  // no stripes or polygons, and no geometry/walkability edit.
  const dryRoot=smoothstep(.46,.79,scuffBreak.mul(.55).add(dryCore.mul(.45)).add(fineDetail.mul(.30)));
  const grassNap=smoothstep(.42,.72,smallWet.mul(.46).add(grassIslands.mul(.34)).add(clumpDetail.mul(.54)));
  pasture=mix(pasture,mix(exposedSoil,pasture,.24),dryRoot.mul(dryPatch).mul(.44));
  pasture=mix(pasture,pasture.mul(vec3(1.20,1.17,.85)),grassNap.mul(float(1).sub(wetCore)).mul(.40));''')
 # Woodland floor - warm mineral litter flecks among green moss, sheltered
 # roots, all inside already validated current woodland masks.
 s=once(s,'const fernMoss=tone.mul(vec3(.69,.79,.64));\n  tone=mix(tone,fernMoss,fringe.mul(.48));\n  tone=mix(tone,litter,roots.mul(.89));', '''const fernMoss=tone.mul(vec3(.58,.81,.56));
  const decomposed=smoothstep(.055,.28,dot(WB,vec3(.27,.64,.09)));
  const rootHumus=mix(litter.mul(vec3(.69,.75,.64)),litter.mul(vec3(1.18,1.03,.79)),decomposed);
  const leafOchre=color(new T.Color().setRGB(.502,.357,.202,T.SRGBColorSpace));
  const dryLeaves=smoothstep(.05,.25,leafGrain).mul(roots);
  tone=mix(tone,fernMoss,fringe.mul(.62));
  tone=mix(tone,rootHumus,roots.mul(.91));
  tone=mix(tone,mix(rootHumus,leafOchre,.36),dryLeaves.mul(.48));''')
 s=once(s,'mix(float(.88),float(.74),wheelCov),reliefWeight.mul(.72)','mix(float(.89),mix(float(.76),float(.58),laneWeather),wheelCov),reliefWeight.mul(.72)')
 s=once(s,'actualPhotoWeight:.31,actualR7Landscape:', 'actualPhotoWeight:.31,actualR8Landscape:{actualNativeWeatheredClayRuts:true,actualNativePavingStoneChroma:true,actualPastureRootsAndNap:true,actualWoodlandHumusLeafLitter:true,actualCurrentOnlyMaterialCoverage:true,noAddedSampler:true,noWorldDisplacement:true},actualR7Landscape:')
 return s

WATER='''/** Current native water material only. Group 1 existing terrain classification
 * decides the exact extent; explored-water stays its separate memory material.
 * Opaque, no transmission/refraction buffers, no displacement or invented banks.
 */
import * as T from 'three/webgpu';
import {positionWorld,time,vec2,vec3,color,sin,cos,dot,mix,smoothstep,float,normalMap} from 'three/tsl';
export function createR8CurrentWaterMaterial(){
 const P=positionWorld.xz;
 const a=dot(P,vec2(.74,.32)),b=dot(P,vec2(-.36,.91));
 const wavA=a.mul(4.4).add(sin(b.mul(.78)).mul(.65)).add(time.mul(.70));
 const wavB=b.mul(6.2).add(sin(a.mul(.51)).mul(.86)).sub(time.mul(.52));
 const wavC=a.mul(8.8).add(b.mul(2.7)).add(time.mul(.33));
 const wave=sin(wavA).mul(.55).add(sin(wavB).mul(.29)).add(sin(wavC).mul(.16));
 const waterTone=sin(a.mul(.39).add(sin(b.mul(.22)).mul(.9))).mul(.5).add(.5);
 const deep=color(new T.Color().setRGB(.113,.280,.285,T.SRGBColorSpace));
 const green=color(new T.Color().setRGB(.265,.461,.430,T.SRGBColorSpace));
 const glint=color(new T.Color().setRGB(.583,.707,.643,T.SRGBColorSpace));
 const crest=smoothstep(.37,.91,wave);
 const m=new T.MeshStandardNodeMaterial({name:'VC_R8_CURRENT_NATIVE_WATER',side:T.DoubleSide});
 m.colorNode=mix(mix(deep,green,waterTone.mul(.78)),glint,crest.mul(.31));
 m.roughnessNode=mix(float(.40),float(.25),crest);m.metalness=.06;
 const dx=cos(wavA).mul(.12).add(cos(wavC).mul(.045));
 const dy=cos(wavB).mul(.10).add(cos(wavC).mul(.035));
 m.normalNode=normalMap(vec3(dx.add(.5),dy.add(.5),1),vec2(.40,.40));
 return m;
}
'''
FERN='''
 function fern(anchor,yaw,h){
  const s=Math.sin(yaw),c=Math.cos(yaw),q=(d,y,u)=>[anchor[0]+s*d+c*u,y,anchor[1]+c*d-s*u];
  for(let j=0;j<4;j++){
   const t=.22+j*.19,d=t*.095,y=h*t,span=.07*(1-t*.57);
   for(const sign of [-1,1]){
    const a=vertex(q(d,y,0),shades[0]);vertex(q(d+.012,y+.027,span*.66*sign),shades[1]);vertex(q(d+.033,y+.036,span*sign),shades[2]);vertex(q(d+.032,y+.061,span*.35*sign),shades[1]);tri.push(a,a+1,a+2,a,a+2,a+3);
   }
  }
 }
'''

def overlay(p):
 s=(Path(p)/'runtime/compatibility-terrain-meadow-r7.mjs').read_text()
 s=once(s,'function stone(x,z,r,h){',FERN+'\n function stone(x,z,r,h){')
 s=once(s,'broadleaf([.038,-.05],2.22,.31,2);','broadleaf([.038,-.05],2.22,.31,2);fern([-.055,-.025],.68,.37);')
 s=once(s,'seed([.013,-.035],1.21,.31);seed([-.052,.058],2.69,.27);','seed([.013,-.035],1.21,.31);seed([-.052,.058],2.69,.27);broadleaf([.025,.026],1.31,.29,1);')
 s=once(s,'actualR7BroadleafAndGravelVerge:true,','actualR8FernAndOpenMeadowBroadleaf:true,actualR7BroadleafAndGravelVerge:true,')
 return {'runtime/compatibility-terrain-meadow-r8.mjs':s.encode(),'runtime/compatibility-native-water-r8.mjs':WATER.encode()}
