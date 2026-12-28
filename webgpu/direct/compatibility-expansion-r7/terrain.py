"""R7 additive landscape material/geometry pass. No new asset or game authority.
All photo terms use the already licensed and exact-pinned R6 texture bytes;
all relief is material-only; verge meshes remain entirely in ordinary known
current native cells. The old route and original inputs are never modified.
"""
from pathlib import Path

def once(s,a,b):
 if s.count(a)!=1:raise ValueError('R7 terrain exact anchor '+a[:130])
 return s.replace(a,b,1)

def transform_scene(s):
 return once(s,'from "./compatibility-terrain-meadow-r6.mjs"','from "./compatibility-terrain-meadow-r7.mjs"')

def transform_terrain(s):
 # Road palette is deliberately more mineral and weathered, not the old
 # nearly one-tone ochre strip. Native painted bed/rut/verge/wheel remain exact.
 s=once(s,"const ochre=color(new T.Color().setRGB(.52,.426,.304,T.SRGBColorSpace));\n const pale=color(new T.Color().setRGB(.674,.580,.422,T.SRGBColorSpace));\n const packed=color(new T.Color().setRGB(.287,.234,.169,T.SRGBColorSpace));",
 """const ochre=color(new T.Color().setRGB(.55,.460,.341,T.SRGBColorSpace));
 const pale=color(new T.Color().setRGB(.732,.664,.528,T.SRGBColorSpace));
 const packed=color(new T.Color().setRGB(.241,.199,.143,T.SRGBColorSpace));""")
 s=once(s,"const roadSurface=mix(ochre,pale,broadDust.mul(.62));","const roadSurface=mix(ochre,pale,broadDust.mul(.81));")
 s=once(s,"const packedGravel=mix(wornCenter,phTrack.mul(vec3(1.02,.94,.79)),.38);","const packedGravel=mix(wornCenter,phTrack.mul(vec3(1.03,.98,.87)),.32);")
 s=once(s,"tone=mix(tone,packedGravel,scuffedBed.mul(.94));","""tone=mix(tone,packedGravel,scuffedBed.mul(.97));
 // Cart lanes excavate the existing tread profile, leaving a mineral
 // granular crown and intermittent compacted fines, in the native bed only.
 const gravelCrown=bedCore.mul(float(1).sub(rutCov.max(wheelCov)));
 const gritPatch=smoothstep(.16,.39,trackLum.mul(.46).add(roadLum.mul(.54)));
 tone=mix(tone,mix(pale,wornCenter,.30),gravelCrown.mul(gritPatch).mul(.42));""")
 s=once(s,"tone=mix(tone,wheelSoil,wheelCov.mul(float(.70).add(raggedness.mul(.18))));","tone=mix(tone,wheelSoil,wheelCov.mul(float(.84).add(raggedness.mul(.14))));")
 s=once(s,"const lightGrit=smoothstep(.06,.23,aggregate).mul(gravelCov).mul(.34);\n const darkGrit=smoothstep(.045,.20,float(0).sub(aggregate)).mul(gravelCov).mul(.19);","const lightGrit=smoothstep(.045,.21,aggregate).mul(gravelCov).mul(.44);\n const darkGrit=smoothstep(.045,.20,float(0).sub(aggregate)).mul(gravelCov).mul(.25);")
 # Increase wet/open/fallow distinction over multiple visible grass cells while
 # retaining native source channels and the exact ordinary-surface gate.
 s=once(s,"const warp=vec2(n(q.mul(.067).add(vec2(7.2,3.1))),n(q.mul(.069).add(vec2(2.3,15.7)))).sub(.5).mul(3.0);","const warp=vec2(n(q.mul(.067).add(vec2(7.2,3.1))),n(q.mul(.069).add(vec2(2.3,15.7)))).sub(.5).mul(4.2);")
 s=once(s,"const w=q.add(warp),broadWet=n(w.mul(.118).add(vec2(8.9,1.7))),midWet=n(w.mul(.275).add(vec2(3.3,9.1))),smallWet=n(w.mul(.54).add(vec2(13.7,8.2)));","const w=q.add(warp),broadWet=n(w.mul(.094).add(vec2(8.9,1.7))),midWet=n(w.mul(.245).add(vec2(3.3,9.1))),smallWet=n(w.mul(.54).add(vec2(13.7,8.2)));")
 s=once(s,"const moisture=clamp(broadWet.mul(.58).add(midWet.mul(.29)).add(smallWet.mul(.13)).add(D.b.mul(.32)).sub(D.a.mul(.26)),0,1);","const moisture=clamp(broadWet.mul(.66).add(midWet.mul(.24)).add(smallWet.mul(.10)).add(D.b.mul(.36)).sub(D.a.mul(.26)),0,1);")
 s=once(s,"const darkGrass=color(new T.Color().setRGB(.168,.292,.157,T.SRGBColorSpace)),springGrass=color(new T.Color().setRGB(.330,.464,.237,T.SRGBColorSpace)),sunGrass=color(new T.Color().setRGB(.523,.514,.326,T.SRGBColorSpace));","""const darkGrass=color(new T.Color().setRGB(.126,.305,.145,T.SRGBColorSpace)),springGrass=color(new T.Color().setRGB(.324,.505,.237,T.SRGBColorSpace)),sunGrass=color(new T.Color().setRGB(.548,.524,.307,T.SRGBColorSpace));""")
 s=once(s,"let pasture=mix(mix(springGrass,darkGrass,wetCore.mul(.98)),sunGrass,dryCore.mul(.96));","""// Larger coherent open pasture surrounding distinct deep green wet
  // pockets; dry banks stay gold/straw rather than greying the whole map.
  let pasture=mix(mix(springGrass,darkGrass,wetCore.mul(.96)),sunGrass,dryCore.mul(.87));
  const openCore=float(1).sub(wetCore.max(dryCore));
  pasture=mix(pasture,color(new T.Color().setRGB(.392,.537,.262,T.SRGBColorSpace)),openCore.mul(.44));""")
 s=once(s,"const photoHue=mix(mix(photoMid,photoBroad,.52),photoClump,.27).mul(vec3(.58,.81,.55));","const photoHue=mix(mix(photoMid,photoBroad,.43),photoClump,.36).mul(vec3(.56,.86,.51));")
 s=once(s,"pasture=mix(pasture,photoHue,.46);","pasture=mix(pasture,photoHue,.31);")
 s=once(s,"pasture=mix(pasture,pasture.mul(vec3(.79,.86,.71)),hummockCov.mul(.28));","""pasture=mix(pasture,pasture.mul(vec3(.72,.87,.67)),hummockCov.mul(.38));
  // Reuse exact photo chroma and mid/fine variation, but couple the relief
  // to meadow materials rather than a uniform speckled carpet. Ambient
  // hollows use ordinary-surface color only, not world displacement/shadow.
  const mossHollow=smoothstep(.35,.79,midWet.mul(.58).add(wetCore.mul(.36)).sub(fineDetail.mul(.20)));
  const strawSlope=smoothstep(.39,.79,smallWet.mul(.38).add(dryCore.mul(.57)).add(clumpDetail.mul(.22)));
  pasture=mix(pasture,pasture.mul(vec3(.73,.85,.68)),mossHollow.mul(.38));
  pasture=mix(pasture,pasture.mul(vec3(1.21,1.10,.81)),strawSlope.mul(.27));""")
 s=once(s,"const exposedSoil=mix(color(new T.Color().setRGB(.494,.414,.277,T.SRGBColorSpace)),phTrack.mul(vec3(.78,.72,.58)),.53);","const exposedSoil=mix(color(new T.Color().setRGB(.478,.393,.261,T.SRGBColorSpace)),phTrack.mul(vec3(.76,.70,.57)),.49);")
 # Preserve current-only exact source woodland coverage. Deep transition
 # near roots contrasts the warm road and the open field.
 s=once(s,"const humusColor=color(new T.Color().setRGB(.350,.291,.190,T.SRGBColorSpace));","const humusColor=color(new T.Color().setRGB(.297,.244,.157,T.SRGBColorSpace));")
 s=once(s,"const litter=mix(photoLitter.mul(vec3(.94,.96,.81)),humusColor,.28).mul(float(1).add(leafGrain.mul(.52)));","const litter=mix(photoLitter.mul(vec3(.91,.96,.73)),humusColor,.36).mul(float(1).add(leafGrain.mul(.68)));")
 s=once(s,"tone=mix(tone,fernMoss,fringe.mul(.36));\n  tone=mix(tone,litter,roots.mul(.80));","tone=mix(tone,fernMoss,fringe.mul(.48));\n  tone=mix(tone,litter,roots.mul(.89));")
 s=once(s,"const normalStrength=clamp(mix(float(.46),float(.90),soilWeight.max(stoneWeight)).mul(valid).add(naturalGate.mul(float(.13).add(naturalPhotoDetail.mul(.14)))),0,.90);","const normalStrength=clamp(mix(float(.51),float(.90),soilWeight.max(stoneWeight)).mul(valid).add(naturalGate.mul(float(.23).add(naturalPhotoDetail.mul(.17)))),0,.90);")
 s=once(s,"actualPhotoWeight:.46,actualR6Landscape:","actualPhotoWeight:.31,actualR7Landscape:{actualThreeCoherentPastureMaterials:true,actualMutedPaleMineralCartCrown:true,actualPairedDarkRutsExistingPaint:true,actualDeeperWoodlandHumus:true,actualPbrMaterialReliefOnly:true,actualExactNativeVisibilityAndCollision:true,noAddedSampler:true},actualR6Landscape:")
 return s

# genuine modeled vegetation: compact branching broadleaf weeds with tonal
# variation, stem, triangular leaf surfaces. All sizes are metre scale.
BROADLEAF=r"""
 function broadleaf(anchor,yaw,h,col){
  const s=Math.sin(yaw),c=Math.cos(yaw),q=(d,y,u)=>[anchor[0]+s*d+c*u,y,anchor[1]+c*d-s*u];
  const stem=vertex(q(0,.008,-.009),shades[0]);vertex(q(0,.008,.009),shades[0]);vertex(q(.026,h,.004),shades[col]);tri.push(stem,stem+1,stem+2);
  for(let j=0;j<2;j++){
   const y=h*(.34+j*.30),u=j%2===0?1:-1;
   const a=vertex(q(.014,y,0),shades[0]);vertex(q(.045,y+.035,u*.048),shades[col]);vertex(q(.013,y+.065,u*.089),shades[2]);vertex(q(-.025,y+.025,u*.049),shades[col]);
   tri.push(a,a+1,a+2,a,a+2,a+3);
  }
 }
"""

def overlay(p):
 p=Path(p)
 s=(p/'runtime/compatibility-terrain-meadow-r6.mjs').read_text()
 s=once(s,"function stone(x,z,r,h){",BROADLEAF+"\n function stone(x,z,r,h){")
 s=once(s,"seed([-.065,.025],.61,.30);seed([.057,-.043],2.1,.28);","seed([-.065,.025],.61,.37);seed([.057,-.043],2.1,.34);broadleaf([-.035,.035],.65,.37,1);broadleaf([.038,-.05],2.22,.31,2);")
 s=once(s,"stone(.13,.04,.047,.033);stone(-.115,-.074,.035,.025);","stone(.13,.04,.047,.033);stone(-.115,-.074,.035,.025);stone(.045,.119,.031,.022);")
 s=once(s,"0x354f29,0x687f36,0x7e9250,0xc3b87b,0xa59b58,0xd9d4a0,0x615f53,0x9a9480","0x314c25,0x648138,0x8b9c57,0xbbaa6d,0xa99d5c,0xe3d7ad,0x6f6a5a,0xb1a58f")
 s=once(s,"chance=side?.76:(.09+.18*lush+.36*Math.pow(Math.max(0,(patch-.28)/.72),1.3));","chance=side?.88:(.07+.20*lush+.40*Math.pow(Math.max(0,(patch-.31)/.69),1.45));")
 s=once(s,"if(side&&rnd(H(cx,cz)^0x632be59b)<.47)","if(side&&rnd(H(cx,cz)^0x632be59b)<.65)")
 s=once(s,"actualR6RoadsideActualPaintOnly:true,actualMaxInstances:","actualR6RoadsideActualPaintOnly:true,actualR7BroadleafAndGravelVerge:true,actualR7VergeVegetationTriangles:vg.index.count/3,actualMaxInstances:")
 return {'runtime/compatibility-terrain-meadow-r7.mjs':s.encode()}
