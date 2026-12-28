"""R9 landscape composition: stronger field boundaries and exposed heath,
old chalk/clay cart tracks, subtly varied living meadow/roadside height.
Native authority, exact original photo pins, geometry and fog are preserved.
"""
from pathlib import Path

def once(s,a,b):
 if s.count(a)!=1: raise ValueError('R9 terrain exact anchor '+a[:130])
 return s.replace(a,b,1)

def transform_scene(s):
 return once(s,'from "./compatibility-terrain-meadow-r8.mjs"','from "./compatibility-terrain-meadow-r9.mjs"')

def transform_terrain(s):
 # A tactile muted limestone/alder country road: lighter crown set against
 # deeply weathered compressed dark clay. The existing native per-subcell
 # rut, verge, wheel, bed and current gates are still the only masks.
 s=once(s,'const ochre=color(new T.Color().setRGB(.55,.460,.341,T.SRGBColorSpace));','const ochre=color(new T.Color().setRGB(.59,.501,.379,T.SRGBColorSpace));')
 s=once(s,'const pale=color(new T.Color().setRGB(.732,.664,.528,T.SRGBColorSpace));','const pale=color(new T.Color().setRGB(.794,.739,.625,T.SRGBColorSpace));')
 s=once(s,'const packed=color(new T.Color().setRGB(.241,.199,.143,T.SRGBColorSpace));','const packed=color(new T.Color().setRGB(.211,.171,.126,T.SRGBColorSpace));')
 s=once(s,'const wheelSoil=mix(rutSoil,wornCenter,.16);','const wheelSoil=mix(rutSoil,wornCenter,.085);')
 s=once(s,'const dryTurf=mix(field.mul(vec3(1.07,1.03,.80)),wornCenter,.27);','const dryTurf=mix(field.mul(vec3(.94,.91,.70)),wornCenter,.42);')
 s=once(s,'const packedGravel=mix(wornCenter,phTrack.mul(vec3(1.03,.98,.87)),.32);','const packedGravel=mix(wornCenter,phTrack.mul(vec3(1.03,.98,.87)),.24);')
 s=once(s,'tone=mix(tone,mix(pale,wornCenter,.30),gravelCrown.mul(gritPatch).mul(.42));','tone=mix(tone,mix(pale,wornCenter,.24),gravelCrown.mul(gritPatch).mul(.63));')
 s=once(s,'tone=mix(tone,sourceTexture,reserved.mul(.17));','tone=mix(tone,sourceTexture,reserved.mul(.095));')
 # Replace a long chain of generic value-noise calls with six coherent
 # deterministic fields; reeds/heather, close bare grazing and pasture use
 # existing photo frequencies and source wet/fallow weighting.
 start='  // Nonperiodic, world-metre irregular pasture materials.'
 end='  // Blend continuously into *unpainted* portions of native road/paid/gate'
 a=s.index(start);b=s.index(end,a)
 block=r'''  // Broad Crown upland: subdued moss in native damp pockets, bright
  // sunlit short grazing in open ground, amber heather on dry surfaces.
  // Domain-warped value noise creates coherent 6-15m zones with broken
  // boundaries; only native current grass receives this material.
  // Original pinned photos/normals supply detail; no procedural objects,
  // authoritative terrain, painted routes, or extra texture samplers.
  const h=p=>fract(sin(dot(p,vec2(127.1,311.7))).mul(43758.5453123));
  const n=p=>{const i=floor(p),f=fract(p),u=f.mul(f).mul(vec2(3).sub(f.mul(2)));return mix(mix(h(i),h(i.add(vec2(1,0))),u.x),mix(h(i.add(vec2(0,1))),h(i.add(vec2(1,1))),u.x),u.y);};
  const warp=vec2(n(q.mul(.063).add(vec2(7.2,3.1))),n(q.mul(.066).add(vec2(2.3,15.7)))).sub(.5).mul(6.7);
  const w=q.add(warp);
  const broadWet=n(w.mul(.080).add(vec2(8.9,1.7)));
  const midWet=n(w.mul(.23).add(vec2(3.3,9.1)));
  const smallWet=n(w.mul(.61).add(vec2(13.7,8.2)));
  const moisture=clamp(broadWet.mul(.77).add(midWet.mul(.23)).add(D.b.mul(.39)).sub(D.a.mul(.26)),0,1);
  const photoMid=texture(meadow,rot.mul(.23).add(warp.mul(.033))).rgb,photoBroad=texture(meadow,q.mul(.077).add(warp.mul(.026))).rgb;
  const photoClump=texture(meadow,q.mul(.39).add(warp.mul(.020))).rgb,photoFine=texture(meadow,rot.mul(.71).add(warp.mul(.014))).rgb;
  const greenLum=c=>dot(c,vec3(.23,.68,.09));
  const clumpDetail=clamp(greenLum(photoClump).sub(greenLum(photoBroad)).mul(2.3),-.24,.24),fineDetail=clamp(greenLum(photoFine).sub(greenLum(photoClump)).mul(2.1),-.23,.23);
  const edge=smallWet.sub(.5).mul(.14).add(clumpDetail.mul(.20));
  const damp=smoothstep(.40,.67,moisture.add(edge));
  const dry=smoothstep(.30,.58,float(1).sub(moisture).add(edge).add(D.a.mul(.13))).mul(float(1).sub(damp));
  // The distinct palette is intentionally subdued relative to bright R8.
  // Coherent massed field color still reads at normal mobile RTS zoom.
  const moss=color(new T.Color().setRGB(.244,.345,.191,T.SRGBColorSpace));
  const graze=color(new T.Color().setRGB(.382,.470,.274,T.SRGBColorSpace));
  const straw=color(new T.Color().setRGB(.589,.527,.346,T.SRGBColorSpace));
  const heath=color(new T.Color().setRGB(.396,.333,.190,T.SRGBColorSpace));
  let pasture=mix(mix(graze,moss,damp.mul(.98)),straw,dry.mul(.96));
  const heathCov=smoothstep(.42,.70,midWet.mul(.76).add(smallWet.mul(.24)).add(clumpDetail.mul(.21))).mul(dry);
  pasture=mix(pasture,heath,heathCov.mul(.60));
  const photoHue=mix(mix(photoMid,photoBroad,.43),photoClump,.36).mul(vec3(.63,.78,.56));
  pasture=mix(pasture,photoHue,.26);
  const grain=clamp(greenLum(photoMid).sub(.22).mul(1.30),-.18,.20);
  naturalPhotoDetail=clamp(clumpDetail.mul(.62).add(fineDetail.mul(.48)),-.24,.24);
  pasture=pasture.mul(float(1).add(grain.mul(.62)).add(clumpDetail.mul(.97)).add(fineDetail.mul(.82)));
  const grazeScuff=n(w.mul(.95).add(vec2(14.2,6.1)));
  naturalScuff=smoothstep(.50,.77,dry.mul(.59).add(grazeScuff.mul(.38)).add(clumpDetail.mul(.28))).mul(.89);
  const exposedSoil=mix(color(new T.Color().setRGB(.48,.393,.271,T.SRGBColorSpace)),phTrack.mul(vec3(.84,.74,.62)),.42);
  pasture=mix(pasture,exposedSoil,naturalScuff.mul(.84));
  const mossClump=smoothstep(.39,.73,smallWet.mul(.66).add(midWet.mul(.34)).add(fineDetail.mul(.31))).mul(damp);
  pasture=mix(pasture,pasture.mul(vec3(.74,.88,.66)),mossClump.mul(.39));
  const grassThatch=smoothstep(.47,.75,clumpDetail.mul(.55).add(smallWet.mul(.45)).add(dry.mul(.21)));
  pasture=mix(pasture,pasture.mul(vec3(1.18,1.06,.82)),grassThatch.mul(.37));
'''
 s=s[:a]+block+s[b:]
 s=once(s,'const fernMoss=tone.mul(vec3(.58,.81,.56));','const fernMoss=tone.mul(vec3(.65,.80,.55));')
 s=once(s,'const rootHumus=mix(litter.mul(vec3(.69,.75,.64)),litter.mul(vec3(1.18,1.03,.79)),decomposed);','const rootHumus=mix(litter.mul(vec3(.65,.69,.52)),litter.mul(vec3(1.19,1.04,.74)),decomposed);')
 s=once(s,'tone=mix(tone,rootHumus,roots.mul(.91));','tone=mix(tone,rootHumus,roots.mul(.96));')
 s=once(s,'actualPhotoWeight:.31,actualR8Landscape:', 'actualPhotoWeight:.26,actualR9Landscape:{actualThreeCoherentUplandMaterials:true,actualAmberHeathAndPatchyGrazing:true,actualContrastNativeLimestoneAndClayCartTracks:true,actualShelteredWoodlandLitter:true,actualSixValueNoiseCallsInNaturalMeadow:true,actualNoExtraSampler:true,actualNativeCurrentMasksRetained:true,noWorldDisplacement:true},actualR8Landscape:')
 return s

# Roadside blossoms are understated, organically arranged, and part of the
# same existing decorative geometry/authority. Vegetation height variation
# changes no X/Z cell footprints, gate, collision, or draw batches.
BLOSSOM=r'''
 function blossom(anchor,yaw,h,petal){
  const s=Math.sin(yaw),c=Math.cos(yaw),q=(d,y,u)=>[anchor[0]+s*d+c*u,y,anchor[1]+c*d-s*u];
  const st=vertex(q(0,.008,-.009),shades[0]);vertex(q(0,.008,.009),shades[0]);vertex(q(.030,h,0),shades[1]);tri.push(st,st+1,st+2);
  for(let k=0;k<5;k++){
   const a=k*1.2566373,ca=Math.cos(a),sa=Math.sin(a),r=.033;
   const b=vertex(q(.030,h,0),shades[4]);
   vertex(q(.030+ca*r-.010*sa,h+.005,sa*r+.010*ca),shades[petal]);
   vertex(q(.030+ca*r+.010*sa,h+.005,sa*r-.010*ca),shades[petal]);
   tri.push(b,b+1,b+2);
  }
 }
'''
def overlay(p):
 s=(Path(p)/'runtime/compatibility-terrain-meadow-r8.mjs').read_text()
 s=once(s,'0x6f6a5a,0xb1a58f]', '0x6f6a5a,0xb1a58f,0xdacf98,0xc3ad6c]')
 s=once(s,' function stone(x,z,r,h){',BLOSSOM+' function stone(x,z,r,h){')
 s=once(s,'fern([-.055,-.025],.68,.37);','fern([-.055,-.025],.68,.37);blossom([-.064,.025],2.27,.31,8);blossom([.051,.069],.71,.36,9);')
 # Keep clear ordinary areas and make dark damp pockets lush while preserving
 # previously verified candidate-cell constraints.
 s=once(s,'const patch=.5+.5*Math.sin(cx*.31+Math.sin(cz*.41)*1.6)*Math.cos(cz*.29+Math.cos(cx*.19)*1.2),chance=side?.88:(.07+.20*lush+.40*Math.pow(Math.max(0,(patch-.31)/.69),1.45));','const patch=.5+.5*Math.sin(cx*.26+Math.sin(cz*.38)*1.8)*Math.cos(cz*.23+Math.cos(cx*.19)*1.4),chance=side?.88:(.025+.18*lush+.56*Math.pow(Math.max(0,(patch-.35)/.65),1.65));')
 s=once(s,'list.push({cx,cz,side,score});','list.push({cx,cz,side,score,lush,patch});')
 s=once(s,'M=new T.Matrix4().compose(p,q,new T.Vector3(scale,scale,scale));','M=new T.Matrix4().compose(p,q,new T.Vector3(scale,scale*(.66+.55*c.lush+.31*c.patch),scale));')
 s=once(s,'actualR8FernAndOpenMeadowBroadleaf:true,','actualR9DecorativeRoadsideBlossoms:true,actualR9ClusteredMeadowHeight:true,actualR8FernAndOpenMeadowBroadleaf:true,')
 return {'runtime/compatibility-terrain-meadow-r9.mjs':s.encode()}
