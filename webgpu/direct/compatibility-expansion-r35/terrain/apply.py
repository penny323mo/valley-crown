"""R35 weathered limestone cartway + real photo/material-root pasture + verge shale.

Source exact R34. Additive only; original terrain mesh, routes, masks, stock
and fog authority untouched. Existing native paint, woodland and contact gates
remain exact. No new sampler, geometry batch, PCK or draw; original 72-triangle
verge template replaced in-place on the new additive route only.
"""
from pathlib import Path
import hashlib
HERE=Path(__file__).parent
TERRAIN='compatibility-expansion-r34-forest-terrain.mjs'
NEW_TERRAIN='compatibility-expansion-r35-weathered-terrain.mjs'
ROAD='compatibility-cartway-mineral-r33.mjs'
NEW_ROAD='compatibility-earthwork-r35.mjs'
ECO='compatibility-ecological-verges-r34.mjs'
NEW_ECO='compatibility-ecological-verges-r35.mjs'
VERGE='compatibility-verge-bank-r33.mjs'
NEW_VERGE='verge-weathered-r35.mjs'
PINS={TERRAIN:'c1247fd79c90a6fe57ee5a6107c96d11bc1b4f84b8699cc6e8f60ae3c6a69bb6',
      ROAD:'e407a7067d2645c3562b9a58e5bb337f7bf4d9623a42eb01227c650c3f01c8b8',
      ECO:'a3c38b15de840ab730f3c66fb3f512df1839be5c64b7ed565e63a4862c87cd74',
      VERGE:'3681ddfe67888e3086e13e0ca0878bbf5240eff192b58a9a6a71b1a5a9726ccd'}
def one(s,a,b):
    if s.count(a)!=1: raise ValueError(f'R35 source anchor: {s.count(a)} {a[:90]}')
    return s.replace(a,b,1)
def exact(src,n):
    b=(Path(src)/'runtime'/n).read_bytes()
    if hashlib.sha256(b).hexdigest()!=PINS[n]:raise ValueError('R35 exact source pin '+n)
    return b.decode()
def transform_scene(s):
    return one(one(s,'./'+ECO,'./'+NEW_ECO),'./'+TERRAIN,'./'+NEW_TERRAIN)
def terrain(s):
    s=one(s,'./'+ROAD,'./'+NEW_ROAD)
    # Keep exact 3x native channel source; weathered and less edge-painted.
    s=one(s,'const dustyRim=mix(wornCenter,pale,.18);','const dustyRim=mix(wornCenter,roadBroad.mul(vec3(.93,.87,.75)),.55);')
    s=one(s,'const pale=color(new T.Color().setRGB(.727,.669,.537,T.SRGBColorSpace));','const pale=color(new T.Color().setRGB(.628,.574,.455,T.SRGBColorSpace));')
    s=one(s,'const wheelSoil=mix(rutSoil,wornCenter,.075);','const wheelSoil=mix(rutSoil,wornCenter,.29);')
    s=one(s,'const dryTurf=mix(field.mul(vec3(.96,.95,.83)),wornCenter,.33);','const dryTurf=mix(field.mul(vec3(.89,.96,.85)),wornCenter,.22);')
    s=one(s,'const vergeLoam=mix(field.mul(vec3(1.03,.96,.81)),mix(wornCenter,phTrack.mul(vec3(.84,.78,.65)),.42),smoothstep(.12,.39,shoulderLum));','const vergeLoam=mix(field.mul(vec3(.95,1.01,.83)),mix(wornCenter,phTrack.mul(vec3(.94,.87,.75)),.57),smoothstep(.07,.45,shoulderLum));')
    # Native wet/fallow is primary, with shorter irregular grazed-scale
    # texture fields instead of oversized painted patches dominating zoom.
    s=one(s,'const broadWet=n(vec2(w.x.mul(.075),w.y.mul(.115)).add(vec2(8.9,1.7)));','const broadWet=n(vec2(w.x.mul(.138),w.y.mul(.178)).add(vec2(8.9,1.7)));')
    s=one(s,'const midWet=n(w.mul(.265).add(vec2(3.3,9.1)));','const midWet=n(w.mul(.412).add(vec2(3.3,9.1)));')
    s=one(s,'const moisture=clamp(broadWet.mul(.58).add(midWet.mul(.28)).add(smallWet.mul(.14)).add(D.b.mul(.31)).sub(D.a.mul(.15)),0,1);','const moisture=clamp(broadWet.mul(.30).add(midWet.mul(.30)).add(smallWet.mul(.17)).add(D.b.mul(.54)).sub(D.a.mul(.17)),0,1);')
    s=one(s,'const moss=color(new T.Color().setRGB(.175,.344,.205,T.SRGBColorSpace));','const moss=color(new T.Color().setRGB(.238,.373,.207,T.SRGBColorSpace));')
    s=one(s,'const graze=color(new T.Color().setRGB(.365,.465,.255,T.SRGBColorSpace));','const graze=color(new T.Color().setRGB(.377,.489,.280,T.SRGBColorSpace));')
    s=one(s,'const straw=color(new T.Color().setRGB(.571,.505,.300,T.SRGBColorSpace));','const straw=color(new T.Color().setRGB(.526,.515,.323,T.SRGBColorSpace));')
    s=one(s,'const marshGrass=color(new T.Color().setRGB(.214,.420,.230,T.SRGBColorSpace));','const marshGrass=color(new T.Color().setRGB(.25,.415,.24,T.SRGBColorSpace));')
    s=one(s,'const photoHue=mix(mix(photoMid,photoBroad,.24),mix(photoClump,photoFine,.31),.46).mul(vec3(.72,.85,.62));','''// R35: use real source chroma as body material rather than washing it
  // into macro tint. Coarser body variation and original detailed root/leaf
  // color at complementary scales; all samples are the original photo.
  const photoHue=mix(mix(photoMid,photoBroad,.19),mix(photoClump,photoFine,.26),.58).mul(vec3(.73,1.03,.60));''')
    s=one(s,'basin.mul(.48));','basin.mul(.28));')
    s=one(s,'dryCrest.mul(.54));','dryCrest.mul(.32));')
    s=one(s,'pasture=mix(pasture,photoHue,.32);','pasture=mix(pasture,photoHue,.61);')
    s=one(s,'pasture=pasture.mul(float(1).add(grain.mul(.42)).add(clumpDetail.mul(.78)).add(fineDetail.mul(.18)));','pasture=pasture.mul(float(1).add(grain.mul(.63)).add(clumpDetail.mul(1.08)).add(fineDetail.mul(.24)));')
    s=one(s,'pasture=mix(pasture,exposedSoil,naturalScuff.mul(.44));','pasture=mix(pasture,exposedSoil,naturalScuff.mul(.52));')
    s=one(s,'const actualRidgeToePastureSource=Object.freeze','const actualRidgeToePastureSource=Object.freeze') # same authority path, explicit anchor
    # Replace historical receipt constant that ceased to describe current hue.
    s=one(s,'actualR33NativeMineralCartway:true,actualR33HighContrastExistingNativeTreadAndAggregate:true,actualR33SoftActualAuthorityEdge:true,','actualR35WeatheredLimestoneAndClay:{actualPhotoBodyWeight:.67,actualPhotoTreadWeight:.49,actualMutedPaleRims:true,actualGranularExistingNativeBedAndTread:true,actualSameNativeCurrentReservedMask:true,actualSameExactLicensedPhotoBindings:true},actualR33NativeMineralCartway:true,actualR33HighContrastExistingNativeTreadAndAggregate:false,actualR33SoftActualAuthorityEdge:true,')
    s=one(s,'actualPhotoWeight:.38,actualR23InterlockedMutedMeadowDrifts:true,','actualPhotoWeight:.61,actualR35NativeGrazingPasture:{actualNativeWetWeight:.54,actualPhotoBodyWeight:.61,actualShorterIrregularSwardFields:[.138,.178,.412],actualOriginalPhotoSamplesAndNormalBindings:true,actualNativePaintCurrentGateUnchanged:true,actualNoNewGeometrySamplerOrDraw:true},actualR23InterlockedMutedMeadowDrifts:true,')
    return s
def ecology(s):
    s=one(s,'./'+VERGE,'./'+NEW_VERGE)
    # Existing geometry sits on the proven neighbor of measured native road,
    # fit and exclusions retained. Taller glint reduced by 4 shale pieces.
    s=one(s,'actualTangentAligned:true,actualBroadLeavesAndShale:true,','actualTangentAligned:true,actualBroadLeavesAndShale:true,actualR35FourFlatToppedShaleAndFiveRootLeaves:true,actualR35NoNewDrawOrTerrainObject:true,')
    return s
def overlay(src):
    # Check immutable source identity even for the two completely new modules.
    exact(src,ROAD);exact(src,VERGE)
    return {'runtime/'+NEW_TERRAIN:terrain(exact(src,TERRAIN)).encode(),
            'runtime/'+NEW_ECO:ecology(exact(src,ECO)).encode(),
            'runtime/'+NEW_ROAD:(HERE/NEW_ROAD).read_bytes(),
            'runtime/'+NEW_VERGE:(HERE/NEW_VERGE).read_bytes()}
