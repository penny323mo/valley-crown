"""R36 habitat/material and shader reduction, exact immutable R35 input.

No added shader sampler/geometry batch/asset, no native authority changes.
Existing source filters, visibility gates, collision and bank support unchanged.
"""
from pathlib import Path
import hashlib
HERE=Path(__file__).parent
OLD='compatibility-expansion-r35-weathered-terrain.mjs'
NEW='compatibility-expansion-r36-habitat-terrain.mjs'
ECO='compatibility-ecological-verges-r35.mjs'
NEW_ECO='compatibility-ecological-verges-r36.mjs'
FLOOR='compatibility-forest-floor-r34.mjs'
NEW_FLOOR='compatibility-forest-floor-r36.mjs'
FIELDS='landscape-fields-r36.mjs'
HABITAT='habitat-bank-r36.mjs'
PINS={OLD:'199e55c59a08dcc0c823675e024c51f0b1fe0d52758484a51ddb124640e49b3e',ECO:'a708c0938ad2ade6604b0a469c0fed86b06849de815ed05f787af1ef89469e7a',FLOOR:'0c0359ac2c61349462716858d83260cd0496a52c7548c66e72a4399270604fad'}
def one(s,a,b):
    if s.count(a)!=1: raise ValueError(f'R36 source anchor {s.count(a)}: {a[:150]}')
    return s.replace(a,b,1)
def exact(src,n):
    b=(Path(src)/'runtime'/n).read_bytes()
    if hashlib.sha256(b).hexdigest()!=PINS[n]:raise ValueError('R36 exact source pin '+n)
    return b.decode()
def transform_scene(s):
    return one(one(s,'./'+OLD,'./'+NEW),'./'+ECO,'./'+NEW_ECO)
def terrain(s):
    s=one(s,'./'+FLOOR,'./'+NEW_FLOOR)
    s=one(s,"import {r25ReliefNodes} from './compatibility-land-relief-r25.mjs';","import {r25ReliefNodes} from './compatibility-land-relief-r25.mjs';\nimport {landscapeFields} from './"+FIELDS+"';")
    # Retain derivative-driven mip selection, broaden only low-pass photo
    # nodes. Existing detailed samples and native authority reads unchanged.
    s=one(s,'const ph=texture(meadow,midUv.add(vec2(.041,.027))).rgb.add(texture(meadow,midUv.sub(vec2(.041,.027))).rgb).mul(.5);','const ph=texture(meadow,midUv).bias(float(1.4)).rgb;')
    before='''const broad=texture(meadow,macroUv.add(vec2(.075,.041))).rgb
    .add(texture(meadow,macroUv.add(vec2(-.061,.079))).rgb)
    .add(texture(meadow,macroUv.add(vec2(.047,-.073))).rgb)
    .add(texture(meadow,macroUv.add(vec2(-.086,-.052))).rgb).mul(.25);'''
    s=one(s,before,'const broad=texture(meadow,macroUv).bias(float(2.6)).rgb;')
    before='''const roadBroad=texture(track,roadBroadUv.add(vec2(.071,.034))).rgb
    .add(texture(track,roadBroadUv.add(vec2(-.063,.076))).rgb)
    .add(texture(track,roadBroadUv.add(vec2(.052,-.078))).rgb)
    .add(texture(track,roadBroadUv.add(vec2(-.083,-.048))).rgb).mul(.25);'''
    s=one(s,before,'const roadBroad=texture(track,roadBroadUv).bias(float(2.6)).rgb;')
    before='''const h=p=>fract(sin(dot(p,vec2(127.1,311.7))).mul(43758.5453123));
  const n=p=>{const i=floor(p),f=fract(p),u=f.mul(f).mul(vec2(3).sub(f.mul(2)));return mix(mix(h(i),h(i.add(vec2(1,0))),u.x),mix(h(i.add(vec2(0,1))),h(i.add(vec2(1,1))),u.x),u.y);};
  const warp=vec2(n(q.mul(.083).add(vec2(7.2,3.1))),n(q.mul(.097).add(vec2(2.3,15.7)))).sub(.5).mul(5.10);
  const w=q.add(warp);
  const broadWet=n(vec2(w.x.mul(.138),w.y.mul(.178)).add(vec2(8.9,1.7)));
  const midWet=n(w.mul(.412).add(vec2(3.3,9.1)));
  const smallWet=n(w.mul(1.08).add(vec2(13.7,8.2)));'''
    s=one(s,before,'const {warp,broadWet,midWet,smallWet,grazeScuff}=landscapeFields(q);')
    s=one(s,'const grazeScuff=n(w.mul(1.59).add(vec2(14.2,6.1)));','// R36 grazed-pocket field comes from the shared phases above.')
    # Less grid-like mottling. More coherent reeds and olive pasture,
    # with real photo grain in damp grass and naturally dry upland.
    s=one(s,'broadWet.mul(.30).add(midWet.mul(.30)).add(smallWet.mul(.17)).add(D.b.mul(.54)).sub(D.a.mul(.17))','broadWet.mul(.39).add(midWet.mul(.21)).add(smallWet.mul(.11)).add(D.b.mul(.54)).sub(D.a.mul(.20))')
    s=one(s,'const moss=color(new T.Color().setRGB(.238,.373,.207,T.SRGBColorSpace));','const moss=color(new T.Color().setRGB(.19,.335,.18,T.SRGBColorSpace));')
    s=one(s,'const graze=color(new T.Color().setRGB(.377,.489,.280,T.SRGBColorSpace));','const graze=color(new T.Color().setRGB(.356,.464,.225,T.SRGBColorSpace));')
    s=one(s,'const straw=color(new T.Color().setRGB(.526,.515,.323,T.SRGBColorSpace));','const straw=color(new T.Color().setRGB(.585,.539,.315,T.SRGBColorSpace));')
    s=one(s,'pasture=mix(pasture,photoHue,.61);','pasture=mix(pasture,photoHue,.56);')
    # Bank remains limited to the exact native original distance and
    # valid unpainted current mask. Earth lip and dense sedge ribbon.
    s=one(s,'const wetBankClay=mix(color(new T.Color().setRGB(.288,.268,.191,T.SRGBColorSpace)),phTrack.mul(vec3(.59,.59,.45)),.52);','const wetBankClay=mix(color(new T.Color().setRGB(.24,.205,.138,T.SRGBColorSpace)),phTrack.mul(vec3(.65,.58,.44)),.61);')
    s=one(s,'const bankSedge=mix(color(new T.Color().setRGB(.247,.408,.205,T.SRGBColorSpace)),ph.mul(vec3(.52,.73,.43)),.27);','const bankSedge=mix(color(new T.Color().setRGB(.23,.39,.16,T.SRGBColorSpace)),ph.mul(vec3(.72,.84,.52)),.43);')
    s=one(s,'tone=mix(tone,bankSedge,sedgeBank.mul(.70));','tone=mix(tone,bankSedge,sedgeBank.mul(.85));')
    s=one(s,'tone=mix(tone,wetBankClay,saturatedBank.mul(.86));','tone=mix(tone,wetBankClay,saturatedBank.mul(.94));')
    # More grounded forest: articulated humus/root collars, irregular
    # cool moss fringes, ochre fallen leaves and real photo dapple.
    # Never applies beyond original exact nearest support, or onto roads.
    s=one(s,'const dryLeaf=color(new T.Color().setRGB(.545,.386,.230,T.SRGBColorSpace));','const dryLeaf=color(new T.Color().setRGB(.58,.405,.218,T.SRGBColorSpace));')
    s=one(s,'const humus=color(new T.Color().setRGB(.246,.209,.149,T.SRGBColorSpace));','const humus=color(new T.Color().setRGB(.205,.164,.106,T.SRGBColorSpace));')
    s=one(s,'const coarseLitter=mix(photoLitter.mul(vec3(.99,.96,.78)),humus,.34);','const coarseLitter=mix(photoLitter.mul(vec3(1.08,.95,.73)),humus,.38);')
    s=one(s,'const fernMoss=tone.mul(vec3(.54,.80,.47));','const fernMoss=tone.mul(vec3(.43,.73,.39));')
    s=one(s,'const litterCov=smoothstep(.09,.91,woodlandWeight).mul(.78).mul(smoothstep(.028,.25,lum(W)).mul(.47).add(.53));','const litterCov=smoothstep(.08,.84,woodlandWeight).mul(.89).mul(smoothstep(.028,.25,lum(W)).mul(.43).add(.57));')
    s=one(s,'const rootHumus=mix(litter.mul(vec3(.54,.60,.48)),litter.mul(vec3(.99,.92,.71)),decomposed);','const rootHumus=mix(litter.mul(vec3(.43,.49,.39)),litter.mul(vec3(.97,.83,.60)),decomposed);')
    s=one(s,'tone=tone.mul(float(1).sub(woodlandShade.mul(.36).mul(dapple))).mul(float(1).sub(rootCov.mul(.12)));','tone=tone.mul(float(1).sub(woodlandShade.mul(.42).mul(dapple))).mul(float(1).sub(rootCov.mul(.17)));')
    # Record actual current shader choices without claiming FPS.
    s=one(s,'actualR35NativeGrazingPasture:{actualNativeWetWeight:.54,actualPhotoBodyWeight:.61,actualShorterIrregularSwardFields:[.138,.178,.412],actualOriginalPhotoSamplesAndNormalBindings:true,actualNativePaintCurrentGateUnchanged:true,actualNoNewGeometrySamplerOrDraw:true},','actualR36HabitatTerrain:{actualNativeWetWeight:.54,actualPhotoBodyWeight:.56,actualSourceExplicitBiasFilteredPhotoNodes:[1.4,2.6,2.6],actualLowPassImageReadsBefore:10,actualLowPassImageReadsAfter:3,actualSixValueNoiseHashesBefore:24,actualSharedTrigonometricPhasesAfter:10,actualAnalyticFieldsOnlyDecorative:true,actualDarkerHumusAndSedgeBank:true,actualSourcePhotoNormalsAndNativePaintGateUnchanged:true,actualNoNewGeometrySamplerOrDraw:true,actualPerformanceUnmeasured:true},')
    s=one(s,'actualPhotoWeight:.61,actualR36HabitatTerrain','actualPhotoWeight:.56,actualR36HabitatTerrain')
    # The older source receipt labels must not claim superseded noise/read
    # counts on the current branch. Unchanged authority claims remain.
    for flag in ('actualSamePhotoReadsNoiseFieldsGeometryAndAuthority','actualSameFourMeadowReadsAndSixValueNoiseFields','actualExistingSixNoiseEvaluationsAndFourMeadowReads','actualSixValueNoiseCallsInNaturalMeadow'):
        s=one(s,flag+':true',flag+':false')
    return s
def floor(s):
    # Keep exact crown transforms, strict mask tests and photo/packed
    # raster support. Within the same footprint, weight leaf litter and
    # canopied soil more strongly to blend grove edge into real pasture.
    s=one(s,'grain=.69+.23*drift+.08*scatter;','grain=.74+.18*drift+.08*scatter;')
    s=one(s,'actualR24SpeciesSpecificRootCollars:true,','actualR24SpeciesSpecificRootCollars:true,actualR36ContinuousLeafBedWithinSameCurrentSupport:true,')
    return s
def eco(s):
    s=one(s,"import {buildR34Sward,r34SwardChance} from './sward-bank-r34.mjs';","import {buildR34Sward,r34SwardChance} from './sward-bank-r34.mjs';\nimport {buildR36Shore,buildR36Understory} from './"+HABITAT+"';")
    a=s.index('function shoreGeom(){'); b=s.index('function currentKnownLandOrWater',a)
    s=s[:a]+'function shoreGeom(){return buildR36Shore();}\nfunction understoryGeom(){return buildR36Understory();}\n'+s[b:]
    s=one(s,'actualBrackenFronds:6,actualBrackenLeafletPairsPerFrond:4,','actualBrackenFronds:5,actualBrackenLeafletPairsPerFrond:3,actualR36BroadRootFoliageAndFallenLeaves:true,actualR36ShoreGrassAndCattailTriangles:sg.index.count/3,actualR36PriorShoreTemplateTriangles:129,')
    s=one(s,'actualWoodlandTriangleCeiling:99*132,','actualWoodlandTriangleCeiling:99*100,')
    return s
def overlay(src):
    return {'runtime/'+NEW:terrain(exact(src,OLD)).encode(),'runtime/'+NEW_FLOOR:floor(exact(src,FLOOR)).encode(),'runtime/'+NEW_ECO:eco(exact(src,ECO)).encode(),'runtime/'+FIELDS:(HERE/FIELDS).read_bytes(),'runtime/'+HABITAT:(HERE/HABITAT).read_bytes()}
