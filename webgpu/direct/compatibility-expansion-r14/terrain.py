"""R14 broad ecological landscape and material contrast.
Make coherent wet meadow ribbons, warm grazed field shoulders, and woodland
understoreys distinguishable at tactical zoom. Reuse existing pinned photos,
same noise/read/texture budgets, source tree geometry and current authority.
"""
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1: raise ValueError("R14 terrain exact anchor "+a[:145]+" count "+str(s.count(a)))
    return s.replace(a,b,1)

def transform_scene(s):
    return once(s,'./compatibility-r12-woodland-ecology.mjs','./compatibility-r14-woodland-ecology.mjs')

def transform_terrain(s):
    s=once(s,"./compatibility-forest-floor-r11.mjs","./compatibility-forest-floor-r14.mjs")
    # Build broad coherent, irregular damp and fallow patches rather than
    # assigning visually equivalent green-brown noise to every metre.
    s=once(s,"const broadWet=n(w.mul(.17).add(vec2(8.9,1.7)));",
        "const broadWet=n(w.mul(.102).add(vec2(8.9,1.7)));")
    s=once(s,"const midWet=n(w.mul(.47).add(vec2(3.3,9.1)));",
        "const midWet=n(w.mul(.31).add(vec2(3.3,9.1)));")
    s=once(s,"const moisture=clamp(broadWet.mul(.40).add(midWet.mul(.41)).add(smallWet.mul(.19)).add(D.b.mul(.31)).sub(D.a.mul(.20)),0,1);",
        "const moisture=clamp(broadWet.mul(.64).add(midWet.mul(.27)).add(smallWet.mul(.09)).add(D.b.mul(.34)).sub(D.a.mul(.23)),0,1);")
    s=once(s,"const edge=smallWet.sub(.5).mul(.17).add(detail.mul(.31));",
        "const edge=smallWet.sub(.5).mul(.095).add(detail.mul(.22));")
    s=once(s,"const damp=smoothstep(.36,.66,moisture.add(edge));",
        "const damp=smoothstep(.34,.65,moisture.add(edge));")
    s=once(s,"const dry=smoothstep(.36,.68,float(1).sub(moisture).add(edge).add(D.a.mul(.10))).mul(float(1).sub(damp.mul(.82)));",
        "const dry=smoothstep(.35,.71,float(1).sub(moisture).add(edge).add(D.a.mul(.10))).mul(float(1).sub(damp.mul(.88)));")
    s=once(s,"const moss=color(new T.Color().setRGB(.218,.424,.225,T.SRGBColorSpace));","const moss=color(new T.Color().setRGB(.145,.345,.203,T.SRGBColorSpace));")
    s=once(s,"const graze=color(new T.Color().setRGB(.383,.535,.265,T.SRGBColorSpace));","const graze=color(new T.Color().setRGB(.415,.555,.268,T.SRGBColorSpace));")
    s=once(s,"const straw=color(new T.Color().setRGB(.586,.534,.321,T.SRGBColorSpace));","const straw=color(new T.Color().setRGB(.655,.561,.326,T.SRGBColorSpace));")
    s=once(s,"const heath=color(new T.Color().setRGB(.443,.415,.254,T.SRGBColorSpace));","const heath=color(new T.Color().setRGB(.513,.431,.257,T.SRGBColorSpace));")
    s=once(s,"const marshGrass=color(new T.Color().setRGB(.328,.485,.244,T.SRGBColorSpace));","const marshGrass=color(new T.Color().setRGB(.235,.445,.245,T.SRGBColorSpace));")
    s=once(s,"let pasture=mix(mix(graze,moss,damp.mul(.88)),straw,dry.mul(.57));",
        "let pasture=mix(mix(graze,moss,damp.mul(.95)),straw,dry.mul(.82));")
    s=once(s,"pasture=mix(pasture,marshGrass,lowland.mul(.46));","pasture=mix(pasture,marshGrass,lowland.mul(.31));")
    s=once(s,"pasture=mix(pasture,heath,heathCov.mul(.52));","pasture=mix(pasture,heath,heathCov.mul(.35));")
    s=once(s,"pasture=mix(pasture,photoHue,.31);","pasture=mix(pasture,photoHue,.24);")
    s=once(s,"pasture=pasture.mul(float(1).add(grain.mul(.56)).add(clumpDetail.mul(1.22)).add(fineDetail.mul(.94)));",
        "pasture=pasture.mul(float(1).add(grain.mul(.48)).add(clumpDetail.mul(.92)).add(fineDetail.mul(.69)));")
    s=once(s,"pasture=mix(pasture,exposedSoil,naturalScuff.mul(.64));","pasture=mix(pasture,exposedSoil,naturalScuff.mul(.46));")
    # Keep existing licensed forest image and exact woodland mask; let the
    # soil and needles read as a shaded brown mat, moss at canopy perimeter.
    s=once(s,"const dryLeaf=color(new T.Color().setRGB(.52,.367,.196,T.SRGBColorSpace));",
        "const dryLeaf=color(new T.Color().setRGB(.575,.374,.185,T.SRGBColorSpace));")
    s=once(s,"const humus=color(new T.Color().setRGB(.29,.238,.159,T.SRGBColorSpace));",
        "const humus=color(new T.Color().setRGB(.247,.197,.134,T.SRGBColorSpace));")
    s=once(s,"const coarseLitter=mix(photoLitter.mul(vec3(1.03,.99,.78)),humus,.22);",
        "const coarseLitter=mix(photoLitter.mul(vec3(1.09,.92,.68)),humus,.26);")
    s=once(s,"const fernMoss=tone.mul(vec3(.76,.87,.61));","const fernMoss=mix(tone.mul(vec3(.66,.88,.55)),color(new T.Color().setRGB(.230,.340,.147,T.SRGBColorSpace)),.28);")
    s=once(s,"const litterCov=smoothstep(.085,.73,woodlandWeight).mul(.81);",
        "const litterCov=smoothstep(.06,.64,woodlandWeight).mul(.91);")
    s=once(s,"tone=tone.mul(float(1).sub(woodlandShade.mul(.17).mul(dapple)));",
        "tone=tone.mul(float(1).sub(woodlandShade.mul(.26).mul(dapple)));")
    s=once(s,"actualPhotoWeight:.31,actualR12Landscape:",
        "actualPhotoWeight:.24,actualR14Landscape:{actualConnectedWetGreenAndGoldenDrySward:true,actualBroadAndIntermediateFieldScales:[.102,.31],actualWarmWoodlandLitterAndCoolMossEdge:true,actualSameFourMeadowReadsAndSixValueNoiseFields:true,actualNoNewTextureOrGeometry:true,actualNativePaintAndFogGatesRetained:true},actualR12Landscape:")
    return s

def floor(s):
    s=once(s,"const shade=(1-smooth(.24,1.49,c+wind))*.77;",
        "const shade=(1-smooth(.20,1.63,c+wind))*.88;")
    s=once(s,"const fall=(1-smooth(.36,1.68,c-wind*.86))*.79;",
        "const fall=(1-smooth(.40,1.84,c-wind*.96))*.88;")
    s=once(s,"const protect=smooth(0,.70,border),grain=.78+.16*drift+.06*scatter;",
        "const protect=smooth(0,.70,border),grain=.84+.12*drift+.04*scatter;")
    s=once(s,"actualContinuousWorldCanopyDrift:true,","actualContinuousWorldCanopyDrift:true,actualR14BroaderConnectedUnderstorey:true,actualR14SameCurrentSupportClip:true,")
    return s

def woods(s):
    # Source leaf card data stays pinned. Distinguish the actual native
    # deciduous canopy vs Scots pine and darker Norway spruce at game zoom.
    s=once(s,"pine_needles_lod2:{ambient:.34,directional:.48,",
        "pine_needles_lod2:{ambient:.34,directional:.48,tint:[1.09,1.04,.70],")
    s=once(s,"spruce_needles_lod2:{ambient:.43,directional:.56,",
        "spruce_needles_lod2:{ambient:.43,directional:.56,tint:[.76,1.04,.89],")
    s=once(s,"beech_leaves_lod2:{ambient:.28,directional:.39,",
        "beech_leaves_lod2:{ambient:.28,directional:.39,tint:[1.25,1.12,.72],")
    s=once(s,"const canopyTint=mix(vec3(.86,1.07,.85),vec3(1.18,1.05,.70),top.mul(.64).add(drift.mul(.36)));",
        "const canopyTint=mix(vec3(.76,.98,.76),vec3(...p.tint),top.mul(.72).add(drift.mul(.28)));")
    s=once(s,"actualR12ThinLeafBoundedLight:true","actualR12ThinLeafBoundedLight:true,actualR14SpeciesSpecificLeafLight:p.tint")
    return s

def overlay(p):
    p=Path(p)/"runtime"
    return {"runtime/compatibility-forest-floor-r14.mjs":floor((p/"compatibility-forest-floor-r11.mjs").read_text()).encode(),
            "runtime/compatibility-r14-woodland-ecology.mjs":woods((p/"compatibility-r12-woodland-ecology.mjs").read_text()).encode()}
