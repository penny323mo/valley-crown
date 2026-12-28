"""R15 ground art: continuous temperate pasture and irregular leaf litter.

R14 live play exposed abrupt saturated yellow/green islands and near-circular
forest halos. Retune the existing exact native current material blend rather
than changing source terrain/visibility/stock, mesh, textures or sampler count.
"""
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1: raise ValueError("R15 terrain exact anchor "+a[:120]+" count "+str(s.count(a)))
    return s.replace(a,b,1)

def transform_scene(s):
    return s  # exact R14 trees retained, only their existing floor material changes

def transform_terrain(s):
    s=once(s,"./compatibility-forest-floor-r14.mjs","./compatibility-forest-floor-r15.mjs")
    # A linked, multi-scale grass variation rather than two mutually
    # saturated biome bands. Broad native wet/fallow still influences color
    # and scuffs but a wider wet/dry cross-fade keeps their shared soil.
    rules=[
        ("const broadWet=n(w.mul(.102).add(vec2(8.9,1.7)));","const broadWet=n(w.mul(.143).add(vec2(8.9,1.7)));"),
        ("const midWet=n(w.mul(.31).add(vec2(3.3,9.1)));","const midWet=n(w.mul(.40).add(vec2(3.3,9.1)));"),
        ("const moisture=clamp(broadWet.mul(.64).add(midWet.mul(.27)).add(smallWet.mul(.09)).add(D.b.mul(.34)).sub(D.a.mul(.23)),0,1);","const moisture=clamp(broadWet.mul(.46).add(midWet.mul(.36)).add(smallWet.mul(.18)).add(D.b.mul(.28)).sub(D.a.mul(.18)),0,1);"),
        ("const edge=smallWet.sub(.5).mul(.095).add(detail.mul(.22));","const edge=smallWet.sub(.5).mul(.105).add(detail.mul(.19));"),
        ("const damp=smoothstep(.34,.65,moisture.add(edge));","const damp=smoothstep(.18,.82,moisture.add(edge));"),
        ("const dry=smoothstep(.35,.71,float(1).sub(moisture).add(edge).add(D.a.mul(.10))).mul(float(1).sub(damp.mul(.88)));","const dry=smoothstep(.16,.86,float(1).sub(moisture).add(edge).add(D.a.mul(.07))).mul(float(1).sub(damp.mul(.60)));"),
        ("const moss=color(new T.Color().setRGB(.145,.345,.203,T.SRGBColorSpace));","const moss=color(new T.Color().setRGB(.237,.378,.208,T.SRGBColorSpace));"),
        ("const graze=color(new T.Color().setRGB(.415,.555,.268,T.SRGBColorSpace));","const graze=color(new T.Color().setRGB(.376,.493,.272,T.SRGBColorSpace));"),
        ("const straw=color(new T.Color().setRGB(.655,.561,.326,T.SRGBColorSpace));","const straw=color(new T.Color().setRGB(.515,.486,.303,T.SRGBColorSpace));"),
        ("const heath=color(new T.Color().setRGB(.513,.431,.257,T.SRGBColorSpace));","const heath=color(new T.Color().setRGB(.437,.410,.271,T.SRGBColorSpace));"),
        ("const marshGrass=color(new T.Color().setRGB(.235,.445,.245,T.SRGBColorSpace));","const marshGrass=color(new T.Color().setRGB(.282,.419,.244,T.SRGBColorSpace));"),
        ("let pasture=mix(mix(graze,moss,damp.mul(.95)),straw,dry.mul(.82));","let pasture=mix(mix(graze,moss,damp.mul(.77)),straw,dry.mul(.65));"),
        ("pasture=mix(pasture,marshGrass,lowland.mul(.31));","pasture=mix(pasture,marshGrass,lowland.mul(.26));"),
        ("pasture=mix(pasture,heath,heathCov.mul(.35));","pasture=mix(pasture,heath,heathCov.mul(.28));"),
        # Retain source detail rather than flat colored islands. Photo hue
        # is the same exact licensed source already sampled four times.
        ("pasture=mix(pasture,photoHue,.24);","pasture=mix(pasture,photoHue,.38);"),
        ("pasture=pasture.mul(float(1).add(grain.mul(.48)).add(clumpDetail.mul(.92)).add(fineDetail.mul(.69)));","pasture=pasture.mul(float(1).add(grain.mul(.54)).add(clumpDetail.mul(1.04)).add(fineDetail.mul(.76)));"),
        ("pasture=mix(pasture,exposedSoil,naturalScuff.mul(.46));","pasture=mix(pasture,exposedSoil,naturalScuff.mul(.41));"),
        ("pasture=mix(pasture,pasture.mul(vec3(1.34,1.17,.77)),grassThatch.mul(.50));","pasture=mix(pasture,pasture.mul(vec3(1.18,1.12,.86)),grassThatch.mul(.38));"),
        ("const dryLeaf=color(new T.Color().setRGB(.575,.374,.185,T.SRGBColorSpace));","const dryLeaf=color(new T.Color().setRGB(.428,.344,.217,T.SRGBColorSpace));"),
        ("const humus=color(new T.Color().setRGB(.247,.197,.134,T.SRGBColorSpace));","const humus=color(new T.Color().setRGB(.281,.237,.166,T.SRGBColorSpace));"),
        ("const coarseLitter=mix(photoLitter.mul(vec3(1.09,.92,.68)),humus,.26);","const coarseLitter=mix(photoLitter.mul(vec3(.99,.96,.78)),humus,.34);"),
        ("let litter=mix(coarseLitter,dryLeaf,ochre.mul(.46));","let litter=mix(coarseLitter,dryLeaf,ochre.mul(.31));"),
        # Same source luminance creates leaf speckles within a diffuse
        # canopy envelope, not a uniform circular edge. Litter may only
        # darken/blend the actual underlying pasture outside root collars.
        ("const mossFringe=woodlandShade.mul(float(1).sub(woodlandRoots)).mul(smoothstep(.05,.62,woodlandWeight));","const mossFringe=woodlandShade.mul(float(1).sub(woodlandRoots)).mul(smoothstep(.06,.85,woodlandWeight));"),
        ("const fernMoss=mix(tone.mul(vec3(.66,.88,.55)),color(new T.Color().setRGB(.230,.340,.147,T.SRGBColorSpace)),.28);","const fernMoss=tone.mul(vec3(.83,.91,.71));"),
        ("const litterCov=smoothstep(.06,.64,woodlandWeight).mul(.91);","const litterCov=smoothstep(.04,.94,woodlandWeight).mul(.73).mul(smoothstep(.028,.25,lum(W)).mul(.47).add(.53));"),
        ("tone=mix(tone,fernMoss,mossFringe.mul(.64));","tone=mix(tone,fernMoss,mossFringe.mul(.39));"),
        ("tone=tone.mul(float(1).sub(woodlandShade.mul(.26).mul(dapple)));","tone=tone.mul(float(1).sub(woodlandShade.mul(.18).mul(dapple)));"),
        ("actualPhotoWeight:.24,actualR14Landscape:","actualPhotoWeight:.38,actualR15Landscape:{actualSharedMutedPasturePalette:true,actualWetDryBlendWidths:[.64,.70],actualInterlockedFieldScales:[.143,.40,1.08],actualSourceLuminanceModulatesForestLitter:true,actualRelativeMossTintNoPaintedHalo:true,actualSamePhotoReadsNoiseFieldsGeometryAndAuthority:true},actualR14Landscape:"),
    ]
    for a,b in rules: s=once(s,a,b)
    return s

def floor(s):
    # Real source crown remains the centre/size/orientation. Make ground
    # drifts differ naturally by direction; broad shade smooth across the
    # source crown while deposited leaves are less broad/more patchy than
    # R14. Tight root contact is untouched. Avoid changing stock mask.
    s=once(s,"const shade=(1-smooth(.20,1.63,c+wind))*.88;","const shade=(1-smooth(.12,1.56,c+wind))*.78;")
    s=once(s,"const fall=(1-smooth(.40,1.84,c-wind*.96))*.88;","const fall=(1-smooth(.18,1.62,c-wind*1.9))*.76;")
    # Old coverage clipping truncated a nonzero annulus where the existing
    # bounded loop ended. Fade the same sampled extent to zero within its
    # last metre, in addition to authoritative support edge feather.
    s=once(s,"const protect=smooth(0,.70,border),grain=.84+.12*drift+.04*scatter;","const protect=smooth(0,.70,border),extentEdge=Math.min((x+u-loX)*m,(hiX+1-x-u)*m,(z+v-loZ)*m,(hiZ+1-z-v)*m),extentFeather=smooth(0,.94,extentEdge),grain=.72+.18*drift+.10*scatter;")
    s=once(s,"const red=Math.round(255*litter*protect*grain);","const red=Math.round(255*litter*protect*extentFeather*grain);")
    s=once(s,"const green=Math.round(255*shade*protect*(.92+.08*scatter));","const green=Math.round(255*shade*protect*extentFeather*(.88+.12*scatter));")
    s=once(s,"actualR14SameCurrentSupportClip:true,","actualR14SameCurrentSupportClip:true,actualR15DiffuseAsymmetricLeafDrifts:true,actualR15CosmeticExtentFeather:true,actualR15ExactRootAndSupportAuthorityRetained:true,")
    return s

def overlay(p):
    p=Path(p)/"runtime"
    return {"runtime/compatibility-forest-floor-r15.mjs":floor((p/"compatibility-forest-floor-r14.mjs").read_text()).encode()}
