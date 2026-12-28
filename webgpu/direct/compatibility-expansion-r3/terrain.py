"""R3 exact named-copy terrain overlay (private actual four-seat WebGL2).
No native, hidden, placement, terrain mesh, or atlas interpretation changes.
The two modules are linked by a new path; callers preserve R2 unchanged.
"""
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1: raise ValueError('unexpected R2 terrain source: '+a[:120])
    return s.replace(a,b,1)

def transform(s):
    s=once(s,"from './compatibility-forest-floor.mjs'","from './compatibility-forest-floor-r3.mjs'")
    # Increase the colour difference between dry, compacted raised shoulders
    # and dark recessed, damp wheel marks. These are native road channels.
    s=once(s,''' const ochre=color(new T.Color().setRGB(.49,.399,.286,T.SRGBColorSpace));
 const pale=color(new T.Color().setRGB(.574,.491,.365,T.SRGBColorSpace));
 const packed=color(new T.Color().setRGB(.317,.264,.196,T.SRGBColorSpace));''',''' const ochre=color(new T.Color().setRGB(.52,.426,.304,T.SRGBColorSpace));
 const pale=color(new T.Color().setRGB(.674,.580,.422,T.SRGBColorSpace));
 const packed=color(new T.Color().setRGB(.287,.234,.169,T.SRGBColorSpace));''')
    s=once(s,''' const scuffedBed=bedCore.mul(float(1).sub(edgeBand.mul(float(1).sub(raggedness)).mul(.36)));
 const turfEdge=sideCov.mul(float(.25).add(vergeGrain.mul(.66))).mul(float(1).sub(scuffedBed.mul(.72)));
 let tone=mix(field,mix(field,wornCenter,.64),turfEdge);
 tone=mix(tone,wornCenter,scuffedBed.mul(.94));tone=mix(tone,dustyRim,rimCov.mul(float(.39).add(raggedness.mul(.22))));
 tone=mix(tone,wheelSoil,wheelCov.mul(.87));''',''' // Use real photo grains as compacted gravel and naturally ragged turf.
 // No coverage extends outside the native measured road-cross-section.
 const scuffedBed=bedCore.mul(float(1).sub(edgeBand.mul(float(1).sub(raggedness)).mul(.58)));
 const turfEdge=sideCov.mul(float(.16).add(vergeGrain.mul(.63))).mul(float(1).sub(scuffedBed.mul(.83)));
 const dryTurf=mix(field.mul(vec3(1.07,1.03,.80)),wornCenter,.27);
 let tone=mix(field,dryTurf,turfEdge);
 const packedGravel=mix(wornCenter,phTrack.mul(vec3(1.02,.94,.79)),.38);
 tone=mix(tone,packedGravel,scuffedBed.mul(.94));
 tone=mix(tone,dustyRim,rimCov.mul(float(.44).add(raggedness.mul(.23))));
 tone=mix(tone,wheelSoil,wheelCov.mul(.91));''')
    s=once(s,'tone=mix(tone,sourceTexture,reserved.mul(.30));','tone=mix(tone,sourceTexture,reserved.mul(.17));')
    s=once(s,''' const aggregate=clamp(trackLum.sub(roadLum).mul(.92).add(shoulderLum.sub(trackLum).mul(.48)),-.16,.16);
 const gravelCov=bedCore.max(sideCov.mul(.52)).mul(reserved).mul(float(1).sub(wheelCov.mul(.38)));
 tone=tone.mul(float(1).add(aggregate.mul(gravelCov)));''',''' const aggregate=clamp(trackLum.sub(roadLum).mul(1.24).add(shoulderLum.sub(trackLum).mul(.75)),-.20,.23);
 const gravelCov=bedCore.max(sideCov.mul(.52)).mul(reserved).mul(float(1).sub(wheelCov.mul(.48)));
 tone=tone.mul(float(1).add(aggregate.mul(gravelCov)));
 // Photo-sourced high-frequency flecks: brighten sparse exposed grit and
 // deepen compacted fines instead of making a smooth monochrome dirt strip.
 const lightGrit=smoothstep(.06,.23,aggregate).mul(gravelCov).mul(.34);
 const darkGrit=smoothstep(.045,.20,float(0).sub(aggregate)).mul(gravelCov).mul(.19);
 tone=mix(tone,mix(pale,packedGravel,.34),lightGrit);
 tone=tone.mul(float(1).sub(darkGrit));''')
    # The previous pasture branch was completely disabled in every reserved
    # cell, even where the official road atlas had zero coverage. Apply the
    # same exact meadow appearance to these unused, visibly current margins,
    # without changing the road/collision reservation or touching a court.
    s=once(s,'''  tone=mix(tone,pasture,naturalGate.mul(.93));
  ridgeToePastureField=mix(field,pasture,naturalGate.mul(.93));''','''  tone=mix(tone,pasture,naturalGate.mul(.93));
  const routeSignal=bed.max(rut).max(verge).max(wheel);
  const marginGate=valid.mul(reserved).mul(float(1).sub(paid.max(gate)))
    .mul(float(1).sub(step(.000001,contactAmount)))
    .mul(float(1).sub(smoothstep(.015,.48,routeSignal)));
  // Remove the tell-tale broad rectangular road reservation edge. The
  // current-only meadow appearance now blends into unused native margins,
  // leaving the actual rut/bed/verge/footprint/court data unchanged.
  tone=mix(tone,pasture,marginGate.mul(.97));
  ridgeToePastureField=mix(field,pasture,naturalGate.mul(.93));''')
    s=once(s,''' pasture=pasture.mul(float(1).add(grain.mul(.35)).add(clumpDetail.mul(.52)).add(fineDetail.mul(.35)));''',''' pasture=pasture.mul(float(1).add(grain.mul(.42)).add(clumpDetail.mul(.70)).add(fineDetail.mul(.44)));''')
    s=once(s,''' const humus=mix(litter,ridgeToePastureField,float(.29).add(float(1).sub(woodlandWeight).mul(.22)));
  tone=mix(tone,humus,woodlandWeight.mul(.96));''','''  // Dappled litter is strongest just below real roots. At the sparse edge
  // mix back to exact local color, not a green/brown stock-cell rectangle.
  const humus=mix(litter,tone,float(.18).add(float(1).sub(woodlandWeight).mul(.42)));
  tone=mix(tone,humus,woodlandWeight.mul(.91));''')
    s=once(s,"source_shader_sha:SOURCE,art_revalidated:!reuse","source_shader_sha:SOURCE,actualR3NativeRoadMaterial:{photoGranularity:true,nativeReservedUnusedMarginBlending:true,nativeBedRutVergeWheelOnly:true,preserveNativeAuthorityAndCollision:true,noAddedSampler:true},art_revalidated:!reuse")
    return s

def overlay(package):
    p=Path(package)
    s=(p/'runtime/compatibility-forest-floor.mjs').read_text()
    # Reduce stock-mask-shaped tinting. Only a genuinely occupied root/crown
    # core receives humus, with an irregular compact exponential-style fade.
    s=once(s,'''  return Math.max((1-smooth(.45,1.15,c))*.91,(1-smooth(.18,.89,tr))*.98);''','''  return Math.max((1-smooth(.19,.86,c))*.78,(1-smooth(.13,.69,tr))*.98);''')
    s=once(s,'''    const edgeWidth=.80+.18*drift+.075*scatter;
    const clump=.79+.14*drift+.065*scatter;
    const w=Math.round(255*shade*smooth(0,edgeWidth,border)*clump),o=((Z*F+dz)*cap*F+X*F+dx)*4;''','''    const edgeWidth=1.02+.18*drift+.095*scatter;
    const clump=.79+.17*drift+.075*scatter;
    const taper=smooth(.12,.92,shade);
    const w=Math.round(255*shade*smooth(0,edgeWidth,border)*clump*taper),o=((Z*F+dz)*cap*F+X*F+dx)*4;''')
    s=once(s,"actualIrregularInwardBoundary:true,public:false","actualIrregularInwardBoundary:true,actualRootCentricR3Humus:true,public:false")
    return {'runtime/compatibility-forest-floor-r3.mjs':s.encode()}
