"""R11 actual woodland transition with separately authored litter, canopy and roots.

Keep the exact source photo, native current/grass support, road/court/gate
withholds, source tree transforms, mutable terrain topology and draw budgets
unchanged. Use RGB of one already admitted floor texture to distinguish
woodland leaf-litter drift from canopy shading and true tree-root humus;
alpha is still nearest-cell authority. No new assets, samplers or geometry.
"""
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1: raise ValueError("R11 woodland exact anchor "+a[:130])
    return s.replace(a,b,1)

def transform_scene(s):
    # The meadow attachment and scene geometry are intentionally unchanged.
    return s

def transform_terrain(s):
    s=once(s,"from './compatibility-forest-floor-r4-host-r6.mjs'","from './compatibility-forest-floor-r11.mjs'")
    start=" const woodlandWeight=woodland?"
    end=" const stoneData=texture(orm,sUV)"
    a=s.index(start);b=s.index(end,a)
    block=r''' // The original single coverage binding now carries separately
 // authored litter drift, canopy shade, and trunk/root humus. Every
 // channel is multiplied by the same nearest native current/grass
 // authority and the native painted-surface protection as before.
 const woodlandChannels=woodland?texture(woodland.coverage,uv).rgb:vec3(0);
 const woodlandAuthority=woodland?textureLoad(woodland.coverage,ivec2(clamp(uv.mul(336),0,335)),0).a.mul(valid).mul(float(1).sub(step(.000001,stoneCoverage.max(earthCoverage).max(contactAmount)))).mul(float(1).sub(reserved.max(gate))):float(0);
 const woodlandWeight=woodlandChannels.r.mul(woodlandAuthority);
 const woodlandShade=woodlandChannels.g.mul(woodlandAuthority);
 const woodlandRoots=woodlandChannels.b.mul(woodlandAuthority);
 if(woodland){
  // Two existing reads of the licensed forest-ground photograph. Coarse
  // leaf forms and fine root grain are independent from the canopy field;
  // leaf ochre/decomposed needles emerge from their measured photo values.
  const W=texture(woodland.photo,P.div(2.25)).rgb,WB=texture(woodland.photo,rot.div(4.85).add(vec2(.31,.63))).rgb;
  const lum=c=>dot(c,vec3(.27,.64,.09));
  const leafDetail=clamp(lum(W).sub(lum(WB)).mul(2.75),-.25,.33);
  const photoLitter=mix(W,WB,.28);
  const dryLeaf=color(new T.Color().setRGB(.52,.367,.196,T.SRGBColorSpace));
  const humus=color(new T.Color().setRGB(.29,.238,.159,T.SRGBColorSpace));
  const decomposed=smoothstep(.065,.29,lum(WB));
  const ochre=smoothstep(.035,.24,leafDetail).mul(decomposed);
  const coarseLitter=mix(photoLitter.mul(vec3(1.03,.99,.78)),humus,.22);
  let litter=mix(coarseLitter,dryLeaf,ochre.mul(.46));
  litter=litter.mul(float(1).add(leafDetail.mul(.86)));
  // Canopy fringes remain green and diffuse, while dry leaf drifts
  // occupy small patches down to darker soil and true root collars.
  // This avoids uniform circular "mud disks" below every grove.
  const mossFringe=woodlandShade.mul(float(1).sub(woodlandRoots)).mul(smoothstep(.05,.62,woodlandWeight));
  const fernMoss=tone.mul(vec3(.76,.87,.61));
  const litterCov=smoothstep(.085,.73,woodlandWeight).mul(.81);
  const rootCov=smoothstep(.11,.83,woodlandRoots);
  const rootHumus=mix(litter.mul(vec3(.64,.67,.57)),litter.mul(vec3(1.10,.99,.76)),decomposed);
  const dapple=smoothstep(.075,.28,lum(W)).mul(.33).add(.67);
  tone=mix(tone,fernMoss,mossFringe.mul(.64));
  tone=mix(tone,litter,litterCov);
  tone=mix(tone,rootHumus,rootCov.mul(.91));
  tone=tone.mul(float(1).sub(woodlandShade.mul(.17).mul(dapple)));
 }
'''
    s=s[:a]+block+s[b:]
    s=once(s,'.max(woodlandWeight.mul(.82));','.max(woodlandWeight.mul(.62)).max(woodlandRoots.mul(.91));')
    s=once(s,'material.roughnessNode=mix(mix(mix(mix(float(.97),mix(float(.94),float(.76),wheelCov),soilWeight),mix(float(.89),mix(float(.76),float(.58),laneWeather),wheelCov),reliefWeight.mul(.72)),stoneData.g,stoneWeight.mul(valid)),naturalRoughness,naturalGate.mul(.75));',
      'material.roughnessNode=mix(mix(mix(mix(mix(float(.97),mix(float(.94),float(.76),wheelCov),soilWeight),mix(float(.89),mix(float(.76),float(.58),laneWeather),wheelCov),reliefWeight.mul(.72)),stoneData.g,stoneWeight.mul(valid)),naturalRoughness,naturalGate.mul(.75)),mix(float(.98),float(.87),woodlandRoots),woodlandWeight.mul(.72));')
    s=once(s,'.mul(float(1).sub(rutCov.mul(reliefWeight).mul(.09)));const normalStrength=',
      '.mul(float(1).sub(rutCov.mul(reliefWeight).mul(.09))).mul(float(1).sub(woodlandShade.mul(.11).add(woodlandRoots.mul(.06))));const normalStrength=')
    return s

def overlay(p):
    s=(Path(p)/'runtime/compatibility-forest-floor-r4-host-r6.mjs').read_text()
    s=once(s,'''  const wind=.08*Math.sin(dx*4.1+dz*2.9)+.09*Math.cos(dx*1.7-dz*3.1);
  const shade=(1-smooth(.29,1.57,c+wind))*.57;
  const roots=(1-smooth(.14,1.06,tr+wind*.48))*.92;
  return Math.max(shade,roots);''','''  const wind=.08*Math.sin(dx*4.1+dz*2.9)+.09*Math.cos(dx*1.7-dz*3.1);
  // One existing crown ellipse, now separate fields: canopy contact,
  // actual trunk-root collar and irregular deposited leaves. Root humus
  // must stay much tighter than the leaves drifting under its canopy.
  const shade=(1-smooth(.24,1.49,c+wind))*.77;
  const roots=(1-smooth(.12,1.08,tr+wind*.48))*.94;
  const fall=(1-smooth(.36,1.68,c-wind*.86))*.79;
  const litter=Math.max(fall,roots*.91);
  return [litter,shade,roots];''')
    s=once(s,'let occupiedSubpixels=0,nonzeroSubpixels=0,maxCoverage=0,roadCourtWithheld=0;',
      'let occupiedSubpixels=0,nonzeroSubpixels=0,maxCoverage=0,maxCanopy=0,maxRoots=0,canopySubpixels=0,rootSubpixels=0,roadCourtWithheld=0;')
    s=once(s,'''    const shade=Math.max(...trees.map(t=>t(wx,wz)));
    const drift=Math.sin(wx*1.71+wz*.81)*Math.sin(wz*1.92-wx*.47),scatter=Math.sin(wx*4.6-wz*3.1)*Math.cos(wz*3.8+wx*1.7);
    const weight=Math.round(255*shade*smooth(0,.70,border)*(.88+.09*drift+.03*scatter));
    values.push(weight);any=any||weight>0;''','''    let litter=0,shade=0,roots=0;
    for(const tree of trees){const value=tree(wx,wz);litter=Math.max(litter,value[0]);shade=Math.max(shade,value[1]);roots=Math.max(roots,value[2]);}
    const drift=Math.sin(wx*1.71+wz*.81)*Math.sin(wz*1.92-wx*.47),scatter=Math.sin(wx*4.6-wz*3.1)*Math.cos(wz*3.8+wx*1.7);
    const protect=smooth(0,.70,border),grain=.78+.16*drift+.06*scatter;
    const red=Math.round(255*litter*protect*grain);
    const green=Math.round(255*shade*protect*(.92+.08*scatter));
    const blue=Math.round(255*roots*protect);
    values.push([red,green,blue]);any=any||red>0||green>0||blue>0;''')
    s=once(s,'''    const o=((Z*F+dz)*cap*F+X*F+dx)*4,w=values[dz*F+dx];if(w&&!coverage[o])nonzeroSubpixels++;
    coverage[o]=Math.max(coverage[o],w);coverage[o+3]=255;maxCoverage=Math.max(maxCoverage,coverage[o]);''','''    const o=((Z*F+dz)*cap*F+X*F+dx)*4,[r,g,b]=values[dz*F+dx];
    if(r&&!coverage[o])nonzeroSubpixels++;if(g&&!coverage[o+1])canopySubpixels++;if(b&&!coverage[o+2])rootSubpixels++;
    coverage[o]=Math.max(coverage[o],r);coverage[o+1]=Math.max(coverage[o+1],g);coverage[o+2]=Math.max(coverage[o+2],b);coverage[o+3]=255;
    maxCoverage=Math.max(maxCoverage,coverage[o]);maxCanopy=Math.max(maxCanopy,coverage[o+1]);maxRoots=Math.max(maxRoots,coverage[o+2]);''')
    s=once(s,'actualMaxCoverage:maxCoverage,roadCourtWithheld',
      'actualMaxCoverage:maxCoverage,actualR11WoodlandStratifiedSupport:{channelR:"source canopy leaf drift",channelG:"source canopy shading",channelB:"source trunk root humus",actualCanopySubpixels:canopySubpixels,actualRootSubpixels:rootSubpixels,actualMaxCanopy:maxCanopy,actualMaxRoots:maxRoots,actualSharedNearestAuthority:true,actualNoNewSamplersOrGeometry:true},roadCourtWithheld')
    return {'runtime/compatibility-forest-floor-r11.mjs':s.encode()}
