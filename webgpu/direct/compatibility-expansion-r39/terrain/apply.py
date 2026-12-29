"""R39 shared native habitat and layered meadow/shore presentation.
Exact R38 pins, additive source-only, no authority or topology changes.
"""
from pathlib import Path
import hashlib
HERE=Path(__file__).parent
OLD='compatibility-expansion-r38-grove-terrain.mjs';NEW='compatibility-expansion-r39-habitat-terrain.mjs'
OLD_VERGE='compatibility-ecological-verges-r38.mjs';NEW_VERGE='compatibility-ecological-verges-r39.mjs'
OLD_WATER='compatibility-native-water-r37.mjs';NEW_WATER='compatibility-native-water-r39.mjs'
FIELD='landscape-fields-r39.mjs';TURF='meadow-turf-r39.mjs'
PINS={OLD:'d6850580108469fd34bdc9ab5e5d3d00f7e9c515181fd206e9bd12eba7475412',OLD_VERGE:'56925cfd8caf9ef609f9f1e18066c45ca23b4cb698cc1fdca907a8b8e3df1dfb',OLD_WATER:'a139853b02baca4ebac23085bde477bdcfb0f666900745500bd5de317c241fbf'}
def one(s,a,b):
 if s.count(a)!=1:raise ValueError(f'R39 terrain source anchor {s.count(a)}: {a[:120]}')
 return s.replace(a,b,1)
def exact(src,n):
 b=(Path(src)/'runtime'/n).read_bytes()
 if hashlib.sha256(b).hexdigest()!=PINS[n]:raise ValueError('R39 exact source pin '+n)
 return b.decode()
def transform_scene(s):
 return one(one(one(s,'./'+OLD,'./'+NEW),'./'+OLD_VERGE,'./'+NEW_VERGE),'./'+OLD_WATER,'./'+NEW_WATER)
def terrain(s):
 s=one(s,"import {landscapeFields} from './landscape-fields-r37.mjs';","import {landscapeFields,habitatNodes} from './landscape-fields-r39.mjs';")
 s=one(s,'const {warp,broadWet,midWet,smallWet,grazeScuff}=landscapeFields(q);','const habitatFields=landscapeFields(q),{warp,broadWet,midWet,smallWet,grazeScuff}=habitatFields;\n  const habitat=habitatNodes(habitatFields,D.b,D.a);')
 s=one(s,'const moisture=clamp(broadWet.mul(.43).add(midWet.mul(.19)).add(smallWet.mul(.08)).add(D.b.mul(.54)).sub(D.a.mul(.22)),0,1);','const moisture=habitat.moisture;')
 s=one(s,'const straw=color(new T.Color().setRGB(.65,.54,.275,T.SRGBColorSpace));','const straw=color(new T.Color().setRGB(.49,.48,.32,T.SRGBColorSpace));')
 s=one(s,'pasture=mix(pasture,photoHue,.43);','''// Continuous substrate underneath the same world-scale decorative geometry.
  // Wet sheltered banks and dry grazed shoulders have a coherent texture
  // family; sunlight-facing leaf tops remain green-gold rather than vast
  // solid ochre fields. Native wet/fallow remains part of every blend.
  const greenBank=mix(graze,photoHue.mul(vec3(.74,1.10,.68)),.28);
  const shortPasture=mix(graze,photoHue.mul(vec3(1.03,1.04,.82)),.32);
  pasture=mix(pasture,greenBank,habitat.lush.mul(habitat.drift).mul(.71));
  pasture=mix(pasture,shortPasture,habitat.ridge.mul(.54));
  pasture=mix(pasture,photoHue,.43);''')
 # Material normal and broad directional shading are the visual depth cue.
 s=one(s,'pasture=mix(pasture,pasture.mul(vec3(.78,.83,.76)),shadySlope.mul(.84));','pasture=mix(pasture,pasture.mul(vec3(.71,.81,.72)),shadySlope.mul(.92));')
 s=one(s,'pasture=mix(pasture,pasture.mul(vec3(1.15,1.12,.98)),sunSlope.mul(.79));','pasture=mix(pasture,pasture.mul(vec3(1.23,1.18,.98)),sunSlope.mul(.89));')
 # Enrich actual known bank shading: no shift to distance support.
 s=one(s,'tone=mix(tone,bankSedge,sedgeBank.mul(.85));','tone=mix(tone,bankSedge.mul(vec3(.83,1.07,.76)),sedgeBank.mul(.92));')
 s=one(s,'tone=mix(tone,wetBankClay,saturatedBank.mul(.94));','tone=mix(tone,wetBankClay.mul(vec3(.81,.88,.82)),saturatedBank.mul(.97));')
 s=one(s,'actualR37ValleyTerrain:{actualBroadInterlockedLowlandPhases:[.109,.152],actualNativeWetWeight:.54','actualR39SharedHabitat:{actualMetreSpaceFieldSharedWithDecorativeMeadow:true,actualWetWeight:.58,actualFallowWeight:.23,actualWorldWarpedBroadAndMidHabitat:true,actualConnectedRootAndLeafSubstrate:true,actualObliqueSunAspectWithExistingNormalMap:true,actualCurrentOrdinaryUnpaintedOnly:true,actualNoNewTextureSamplerGeometryOrDraw:true},actualR37ValleyTerrain:{actualBroadInterlockedLowlandPhases:[.081,.126],actualNativeWetWeight:.58')
 return s
def verges(s):
 s=one(s,"import {buildR38Sward,r38SwardChance} from './sward-bank-r38.mjs';","import {buildR39MeadowTurf} from './meadow-turf-r39.mjs';\nimport {habitatScalar} from './landscape-fields-r39.mjs';")
 a=s.index(' // Coherent metre-scale irregular swathes')
 b=s.index('\n\n}',a)
 s=s[:a]+" return habitatScalar(cx,cz,wet,fallow);"+s[b:]
 s=one(s,'function geom(){return buildR38Sward();}','function geom(){return buildR39MeadowTurf();}')
 # Prefer contiguous dominant habitat rather than isolated lowest hash
 # across the whole map. Preserve road precedence and exact native cell fit.
 s=one(s,'list.sort((a,b)=>Number(b.side)-Number(a.side)||a.score-b.score||a.cz-b.cz||a.cx-b.cx);','list.sort((a,b)=>Number(b.side)-Number(a.side)||(a.score-.64*a.patch)-(b.score-.64*b.patch)||a.cz-b.cz||a.cx-b.cx);')
 s=one(s,'actualR38LayeredMeadowDrifts:{actualThreeConnectedFans:true,actualSixLowSkirtBladesAndFifteenTallArchedBlades:true,','actualR39HabitatMeadow:{actualSharedMetreWorldField:true,actualSevenFoldedBasalLeaves:true,actualSevenArchedGrassBlades:true,actualSame63TriangleBudget:g.index.count===189,actualCoherentHabitatPriorityWithinSameCap:true,actualCurrentCellFitChecked:true,actualNoAdditionalDrawTextureOrEntity:true},actualR38LayeredMeadowDrifts:{actualThreeConnectedFans:false,actualSixLowSkirtBladesAndFifteenTallArchedBlades:false,')
 s=one(s,'actualR34LowCoherentSward:{actualLivingBlades:21,','actualR34LowCoherentSward:{actualLivingBlades:7,')
 s=one(s,'actualInterlockingThreeBladeFans:true','actualInterlockingThreeBladeFans:false')
 return s
def water(s):
 # Depth texture unchanged; different broad low-frequency water and
 # thinner shadowed sheen; more natural cool silver sky on deep water.
 s=one(s,'const deep=color(new T.Color().setRGB(.07,.19,.22,T.SRGBColorSpace));','const deep=color(new T.Color().setRGB(.054,.164,.205,T.SRGBColorSpace));')
 s=one(s,'const reflected=color(new T.Color().setRGB(.268,.426,.467,T.SRGBColorSpace));','const reflected=color(new T.Color().setRGB(.36,.49,.54,T.SRGBColorSpace));')
 s=one(s,'const shoalGreen=color(new T.Color().setRGB(.32,.455,.37,T.SRGBColorSpace));','const shoalGreen=color(new T.Color().setRGB(.19,.39,.33,T.SRGBColorSpace));')
 s=one(s,'let tone=mix(sky,shoalGreen,shoal.mul(.81));','''// Long silver reflection streaks over the native deep river. Existing
 // current-only shore depth still controls the warm sediment and foam.
 const reflectedRibbon=smoothstep(.48,.88,cloud).mul(smoothstep(.10,.91,swell.mul(.5).add(.5)));
 let tone=mix(mix(sky,reflected,reflectedRibbon.mul(.43)),shoalGreen,shoal.mul(.88));''')
 s=one(s,'tone=mix(tone,fineLight,openGlint.mul(.18).add(edgeGlint.mul(.29)));','tone=mix(tone,fineLight,openGlint.mul(.31).add(edgeGlint.mul(.30)));')
 s=one(s,"name:'VC_R37_CURRENT_NATIVE_RIVER'","name:'VC_R39_CURRENT_NATIVE_RIVER'")
 s=one(s,'phonePerformanceUnmeasured:true};','phonePerformanceUnmeasured:true,actualR39LayeredWaterReflection:true,actualR39ExactKnownBankDepthUnchanged:true};')
 return s
def overlay(src):
 return {'runtime/'+NEW:terrain(exact(src,OLD)).encode(),'runtime/'+NEW_VERGE:verges(exact(src,OLD_VERGE)).encode(),'runtime/'+NEW_WATER:water(exact(src,OLD_WATER)).encode(),'runtime/'+FIELD:(HERE/FIELD).read_bytes(),'runtime/'+TURF:(HERE/TURF).read_bytes()}
