"""R10 tactile Crown pasture and worn cartway, no terrain authority changes.

Use existing pinned meadow/track colour and PBR normals at three detail
scales. Short interlocking grass/straw patches replace R9's 6-15m smooth
colour lobes; dry grass retains green vegetation underneath, with small
naturally irregular bare-earth scuffs. Rebalance bright road rims so the
admitted wheel abrasion reads as weathered dirt, not white parallel lines.
Two current-only foliage batches remain, with conservative geometry bounds.
"""
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1: raise ValueError("R10 terrain exact anchor "+a[:130])
    return s.replace(a,b,1)

def transform_scene(s):
    return once(s,'from "./compatibility-terrain-meadow-r9.mjs"','from "./compatibility-terrain-meadow-r10.mjs"')

def transform_terrain(s):
    # Natural compacted soil/gravel coloration. Actual road R/G/B/A,
    # reserved, current and collision semantics are entirely unchanged.
    replacements=[
      ('const ochre=color(new T.Color().setRGB(.59,.501,.379,T.SRGBColorSpace));',
       'const ochre=color(new T.Color().setRGB(.52,.448,.339,T.SRGBColorSpace));'),
      ('const pale=color(new T.Color().setRGB(.794,.739,.625,T.SRGBColorSpace));',
       'const pale=color(new T.Color().setRGB(.687,.623,.508,T.SRGBColorSpace));'),
      ('const packed=color(new T.Color().setRGB(.211,.171,.126,T.SRGBColorSpace));',
       'const packed=color(new T.Color().setRGB(.315,.260,.187,T.SRGBColorSpace));'),
      ('const roadSurface=mix(ochre,pale,broadDust.mul(.81));',
       'const roadSurface=mix(ochre,pale,broadDust.mul(.58));'),
      ('const dustyRim=mix(wornCenter,pale,.32);',
       'const dustyRim=mix(wornCenter,pale,.18);'),
      ('const wheelSoil=mix(rutSoil,wornCenter,.085);',
       'const wheelSoil=mix(rutSoil,wornCenter,.24);'),
      ('const dryTurf=mix(field.mul(vec3(.94,.91,.70)),wornCenter,.42);',
       'const dryTurf=mix(field.mul(vec3(.96,.95,.83)),wornCenter,.33);'),
      ('const packedGravel=mix(wornCenter,phTrack.mul(vec3(1.03,.98,.87)),.24);',
       'const packedGravel=mix(wornCenter,phTrack.mul(vec3(1.04,.98,.87)),.39);'),
      ('tone=mix(tone,mix(pale,wornCenter,.24),gravelCrown.mul(gritPatch).mul(.63));',
       'tone=mix(tone,mix(pale,wornCenter,.51),gravelCrown.mul(gritPatch).mul(.41));'),
      ('const aggregate=clamp(trackLum.sub(roadLum).mul(1.24).add(shoulderLum.sub(trackLum).mul(.75)),-.20,.23);',
       'const aggregate=clamp(trackLum.sub(roadLum).mul(1.47).add(shoulderLum.sub(trackLum).mul(.96)),-.23,.26);'),
      ('const lightGrit=smoothstep(.045,.21,aggregate).mul(gravelCov).mul(.44);',
       'const lightGrit=smoothstep(.055,.245,aggregate).mul(gravelCov).mul(.32);'),
      ('const darkGrit=smoothstep(.045,.20,float(0).sub(aggregate)).mul(gravelCov).mul(.25);',
       'const darkGrit=smoothstep(.045,.23,float(0).sub(aggregate)).mul(gravelCov).mul(.30);'),
    ]
    for a,b in replacements:s=once(s,a,b)
    start='  // Broad Crown upland: subdued moss in native damp pockets, bright'
    end='  // Blend continuously into *unpainted* portions of native road/paid/gate'
    a=s.index(start);b=s.index(end,a)
    block=r'''  // Low upland pasture: close irregular green swards, straw nap, brown
  // roots and bruised grazing soil at metre-to-submetre scales. Avoid vast
  // solid ochre lobes: retain native wet/fallow signal but sharpen edges
  // with the same pinned photo's real luminance/chroma structure.
  // Six deterministic value-noise fields and four original-path texture
  // reads as before; no additional samplers, new cells or route painting.
  const h=p=>fract(sin(dot(p,vec2(127.1,311.7))).mul(43758.5453123));
  const n=p=>{const i=floor(p),f=fract(p),u=f.mul(f).mul(vec2(3).sub(f.mul(2)));return mix(mix(h(i),h(i.add(vec2(1,0))),u.x),mix(h(i.add(vec2(0,1))),h(i.add(vec2(1,1))),u.x),u.y);};
  const warp=vec2(n(q.mul(.118).add(vec2(7.2,3.1))),n(q.mul(.137).add(vec2(2.3,15.7)))).sub(.5).mul(3.85);
  const w=q.add(warp);
  const broadWet=n(w.mul(.17).add(vec2(8.9,1.7)));
  const midWet=n(w.mul(.47).add(vec2(3.3,9.1)));
  const smallWet=n(w.mul(1.08).add(vec2(13.7,8.2)));
  const moisture=clamp(broadWet.mul(.40).add(midWet.mul(.41)).add(smallWet.mul(.19)).add(D.b.mul(.31)).sub(D.a.mul(.20)),0,1);
  // Tilted and transposed tiled source coordinates decorrelate repetitive
  // colour patterns while hardware filtering handles distant grass.
  const photoMid=texture(meadow,rot.mul(.31).add(warp.mul(.047))).rgb,photoBroad=texture(meadow,q.mul(.123).add(warp.mul(.035))).rgb;
  const photoClump=texture(meadow,q.mul(.61).add(warp.mul(.030))).rgb,photoFine=texture(meadow,rot.mul(1.24).add(warp.mul(.020))).rgb;
  const greenLum=c=>dot(c,vec3(.23,.68,.09));
  const clumpDetail=clamp(greenLum(photoClump).sub(greenLum(photoBroad)).mul(3.25),-.30,.30),fineDetail=clamp(greenLum(photoFine).sub(greenLum(photoClump)).mul(2.70),-.25,.26);
  const detail=clumpDetail.mul(.62).add(fineDetail.mul(.38));
  const edge=smallWet.sub(.5).mul(.17).add(detail.mul(.31));
  const damp=smoothstep(.36,.66,moisture.add(edge));
  const dry=smoothstep(.36,.68,float(1).sub(moisture).add(edge).add(D.a.mul(.10))).mul(float(1).sub(damp.mul(.82)));
  const moss=color(new T.Color().setRGB(.277,.370,.202,T.SRGBColorSpace));
  const graze=color(new T.Color().setRGB(.397,.469,.274,T.SRGBColorSpace));
  const straw=color(new T.Color().setRGB(.527,.485,.300,T.SRGBColorSpace));
  const heath=color(new T.Color().setRGB(.414,.373,.234,T.SRGBColorSpace));
  let pasture=mix(mix(graze,moss,damp.mul(.82)),straw,dry.mul(.72));
  const heathCov=smoothstep(.45,.73,midWet.mul(.45).add(smallWet.mul(.55)).add(detail.mul(.31))).mul(dry);
  pasture=mix(pasture,heath,heathCov.mul(.52));
  const photoHue=mix(mix(photoMid,photoBroad,.24),mix(photoClump,photoFine,.31),.46).mul(vec3(.72,.85,.62));
  pasture=mix(pasture,photoHue,.38);
  const grain=clamp(greenLum(photoMid).sub(.22).mul(1.65),-.22,.22);
  naturalPhotoDetail=clamp(clumpDetail.mul(.75).add(fineDetail.mul(.64)),-.31,.31);
  pasture=pasture.mul(float(1).add(grain.mul(.56)).add(clumpDetail.mul(1.22)).add(fineDetail.mul(.94)));
  // Small scuffs between living swards: bare ground appears in ragged
  // intermittent root pockets instead of painting entire brown fields.
  const grazeScuff=n(w.mul(1.59).add(vec2(14.2,6.1)));
  naturalScuff=smoothstep(.54,.80,dry.mul(.43).add(grazeScuff.mul(.44)).add(smallWet.mul(.12)).add(clumpDetail.mul(.25))).mul(.86);
  const exposedSoil=mix(color(new T.Color().setRGB(.438,.371,.251,T.SRGBColorSpace)),phTrack.mul(vec3(.91,.80,.65)),.50);
  pasture=mix(pasture,exposedSoil,naturalScuff.mul(.74));
  const mossClump=smoothstep(.40,.74,smallWet.mul(.73).add(midWet.mul(.27)).add(fineDetail.mul(.34))).mul(damp);
  pasture=mix(pasture,pasture.mul(vec3(.72,.85,.58)),mossClump.mul(.37));
  // Fine straw nap catches light over underlying green meadow while dark
  // root contrast gives grass clumps a less blurry texture at game zoom.
  const grassThatch=smoothstep(.42,.70,clumpDetail.mul(.55).add(smallWet.mul(.45)).add(dry.mul(.23)));
  pasture=mix(pasture,pasture.mul(vec3(1.28,1.12,.79)),grassThatch.mul(.42));
'''
    s=s[:a]+block+s[b:]
    s=once(s,'const grassN=texture(grassNorm,P.mul(.36)).xyz,earthN=texture(earthNorm,P.mul(.83)).xyz,interiorN=mix(grassN,earthN,soilWeight);',
             'const grassN=texture(grassNorm,P.mul(candidateNaturalCurrentMeadow ? .67 : .36)).xyz,earthN=texture(earthNorm,P.mul(.83)).xyz,interiorN=mix(grassN,earthN,soilWeight);')
    s=once(s,'naturalGate.mul(float(.23).add(naturalPhotoDetail.mul(.17)))',
             'naturalGate.mul(float(.29).add(naturalPhotoDetail.mul(.22)))')
    s=once(s,'actualPhotoWeight:.26,actualR9Landscape:',
             'actualPhotoWeight:.38,actualR10Landscape:{actualPinnedPhotoTactileRootAndStraw:true,actualFineInterlockingSwards:true,actualReducedSolidOchreFields:true,actualMutedRoadRimsAndEarthPhotoDetail:true,actualExistingSixNoiseEvaluationsAndFourMeadowReads:true,actualCurrentMasksRetained:true,actualNoExtraSampler:true,noWorldDisplacement:true},actualR9Landscape:')
    return s

def overlay(p):
    s=(Path(p)/'runtime/compatibility-terrain-meadow-r9.mjs').read_text()
    # Grass is less rigid and broad, distributed across heterogeneous
    # metre-scale microgroves. The same merged 41-triangle meadow mesh,
    # two batch maximum, cell support and hard instance ceilings remain.
    s=once(s,'for(let i=0;i<10;i++){const a=i*2.399963+.21,r=.045+.014*(i%4);blade([Math.sin(a)*r,Math.cos(a)*r],a,.17+.044*(i%5),.025+.006*(i%2),.036+.015*(i%3),i%4===0?3:i%2?1:2);}',
      'for(let i=0;i<10;i++){const a=i*2.399963+.21,r=.032+.020*(i%4);blade([Math.sin(a)*r,Math.cos(a)*r],a+.39*Math.sin(i*1.78),.13+.047*(i%5),.019+.006*(i%3),.042+.021*(i%3),i%5===0?3:i%3?1:2);}')
    s=once(s,'seed([.013,-.035],1.21,.31);seed([-.052,.058],2.69,.27);',
      'seed([.013,-.035],1.21,.26);seed([-.052,.058],2.69,.22);')
    s=once(s,'const patch=.5+.5*Math.sin(cx*.26+Math.sin(cz*.38)*1.8)*Math.cos(cz*.23+Math.cos(cx*.19)*1.4),chance=side?.88:(.025+.18*lush+.56*Math.pow(Math.max(0,(patch-.35)/.65),1.65));',
      'const coarse=.5+.5*Math.sin(cx*.46+Math.sin(cz*.74)*1.25)*Math.cos(cz*.42+Math.cos(cx*.57)*.92),grain=.5+.5*Math.sin(cx*.89+cz*.57+Math.sin(cz*.77)*1.5),patch=.66*coarse+.34*grain,chance=side?.88:(.055+.17*lush+.64*Math.pow(Math.max(0,(patch-.27)/.73),1.52));')
    s=once(s,'scale*(.66+.55*c.lush+.31*c.patch)',
      'scale*(.48+.46*c.lush+.32*c.patch+.17*rnd(h^0xf0f2a917))')
    s=once(s,'actualR9DecorativeRoadsideBlossoms:true,',
      'actualR10FinerMixedSwardAndVariableBladeWind:true,actualR10SameMeshAndInstanceCeilings:true,actualR9DecorativeRoadsideBlossoms:true,')
    return {'runtime/compatibility-terrain-meadow-r10.mjs':s.encode()}
