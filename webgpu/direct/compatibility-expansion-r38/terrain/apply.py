"""R38 naturalistic grove contact, root shade, and larger contiguous meadow drifts.
Only exact R37 materials and already-authorized current vegetation cells.
"""
from pathlib import Path
import hashlib
HERE=Path(__file__).parent
OLD='compatibility-expansion-r37-valley-terrain.mjs';NEW='compatibility-expansion-r38-grove-terrain.mjs'
OLD_FLOOR='compatibility-forest-floor-r36.mjs';NEW_FLOOR='compatibility-forest-floor-r38.mjs'
OLD_VERGE='compatibility-ecological-verges-r36.mjs';NEW_VERGE='compatibility-ecological-verges-r38.mjs'
SWARD='sward-bank-r38.mjs'
PINS={OLD:'d64967c84999e391ef130d9fa8701bec5f84502faa284aaef6cdd25284312de4',OLD_FLOOR:'2e3292bc1eaf6f8107c80fbd5157ff4e597980b2ef5f369d570f9e7b9b4ad40e',OLD_VERGE:'d78951b373f9f51b9d7eb3707ac09d2dcf683591310af09c750d9e8a32a45b6f'}
def one(s,a,b):
 if s.count(a)!=1:raise ValueError(f'R38 source anchor {s.count(a)}: {a[:120]}')
 return s.replace(a,b,1)
def exact(src,n):
 b=(Path(src)/'runtime'/n).read_bytes()
 if hashlib.sha256(b).hexdigest()!=PINS[n]:raise ValueError('R38 exact source pin '+n)
 return b.decode()
def transform_scene(s):
 return one(one(s,'./'+OLD,'./'+NEW),'./'+OLD_VERGE,'./'+NEW_VERGE)
def terrain(s):
 for a,b in [
 ('./'+OLD_FLOOR,'./'+NEW_FLOOR),
 # Cooler shadow contrast in the same approved mask. No extra source fetch.
 ('const dryLeaf=color(new T.Color().setRGB(.58,.405,.218,T.SRGBColorSpace));','const dryLeaf=color(new T.Color().setRGB(.61,.435,.259,T.SRGBColorSpace));'),
 ('const humus=color(new T.Color().setRGB(.205,.164,.106,T.SRGBColorSpace));','const humus=color(new T.Color().setRGB(.16,.13,.085,T.SRGBColorSpace));'),
 ('const fernMoss=tone.mul(vec3(.43,.73,.39));','const fernMoss=tone.mul(vec3(.47,.76,.49));'),
 ('tone=tone.mul(float(1).sub(woodlandShade.mul(.42).mul(dapple))).mul(float(1).sub(rootCov.mul(.17)));','tone=mix(tone,tone.mul(vec3(.46,.58,.50)),woodlandShade.mul(dapple).mul(.89)).mul(float(1).sub(rootCov.mul(.17)));'),
 ('actualR37ValleyTerrain:{','actualR38GroveMaterial:{actualProjectedSourceCrownShade:true,actualPhysicalSunDirection:[28,-19],actualTwoSoftCanopyLobesAndCoolRootShade:true,actualNearestCurrentGrassAndNativePaintRetained:true,actualSameLicensedGroundAndForestPhotos:true,actualNoNewTextureSamplerGeometryOrDraw:true,actualRealLightShadowNotClaimed:true},actualR37ValleyTerrain:{')
 ]:s=one(s,a,b)
 return s
def woodland(s):
 # Directional projection from measured native-rendered source crown and
 # existing directional light [-28,45,19]. No synthetic geometry.
 a='''  const shift=Math.min(.44,a.height*.075),ox=dx-.82*shift,oz=dz+.56*shift;
  const su=(ox*M[0]+oz*M[2])/(sx*sx),sv=(ox*M[8]+oz*M[10])/(sz*sz);
  const sc=Math.hypot((su-cx)/rx,(sv-cz)/rz);
  const leaf=a.species==='beech',pine=a.species==='pine';
  const shade=(1-smooth(.20,leaf?1.89:pine?1.72:1.56,sc+wind*.67))*(leaf?.88:.80);'''
 b='''  // Soft crown-light contact proxy derived from the exact measured
  // source transform and the existing sun elevation/heading. Two physical
  // height bands overlap: crown bottom joins the trunk contact while the
  // crown top stretches away from the light. No replacement light shadow
  // or geometry: every texel still requires revealed ordinary grass.
  const leaf=a.species==='beech',pine=a.species==='pine';
  const projected=(h)=>{const shift=Math.min(3.25,a.height*h),ox=dx-(28/45)*shift,oz=dz+(19/45)*shift;
    const u=(ox*M[0]+oz*M[2])/(sx*sx),v=(ox*M[8]+oz*M[10])/(sz*sz);
    return Math.hypot((u-cx)/rx,(v-cz)/rz);
  };
  const scLow=projected(.31),scHigh=projected(.81);
  const loShade=(1-smooth(.19,leaf?1.63:1.46,scLow+wind*.74))*.75;
  const hiShade=(1-smooth(.21,leaf?1.51:1.34,scHigh+wind*.62))*.82;
  const footShade=(1-smooth(.08,1.15,c+wind*.42))*.35;
  const shade=1-(1-loShade)*(1-hiShade)*(1-footShade);'''
 s=one(s,a,b)
 # More room only in the actual directional shadow quadrant, bounded clip.
 s=one(s,'const loX=Math.min(...a.cells.map(c=>c[0]))-3,hiX=Math.max(...a.cells.map(c=>c[0]))+3;','const loX=Math.min(...a.cells.map(c=>c[0]))-3,hiX=Math.max(...a.cells.map(c=>c[0]))+6;')
 s=one(s,'const loZ=Math.min(...a.cells.map(c=>c[1]))-3,hiZ=Math.max(...a.cells.map(c=>c[1]))+3;','const loZ=Math.min(...a.cells.map(c=>c[1]))-5,hiZ=Math.max(...a.cells.map(c=>c[1]))+3;')
 s=one(s,'actualR36ContinuousLeafBedWithinSameCurrentSupport:true,','actualR36ContinuousLeafBedWithinSameCurrentSupport:true,actualR38ProjectedGroveContact:{actualSunHorizontalOverVertical:[28/45,-19/45],actualHeightFractions:[.31,.81],actualHeightCap:3.25,actualTwoMergedSoftSourceCrownLobes:true,actualExpandedOnlyCurrentSurfaceClip:true,actualNoRealShadowClaim:true},')
 return s
def verges(s):
 for a,b in [
 ("import {buildR34Sward,r34SwardChance} from './sward-bank-r34.mjs';","import {buildR38Sward,r38SwardChance} from './sward-bank-r38.mjs';"),
 ('const {chance,family}=r34SwardChance(patch,wet,fallow);','const {chance,family}=r38SwardChance(patch,wet,fallow);'),
 ('function geom(){return buildR34Sward();}','function geom(){return buildR38Sward();}'),
 # Stronger connected patches of larger live grass, retain existing native
 # interior, all current cell fit and 5 mesh batches.
 ('const a=.5+.5*Math.sin(cx*.185+Math.sin(cz*.155)*1.9)*Math.cos(cz*.195+Math.sin(cx*.11)*1.72);','const a=.5+.5*Math.sin(cx*.232+Math.sin(cz*.196)*1.42)*Math.cos(cz*.218+Math.sin(cx*.157)*1.31);'),
 ('const b=.5+.5*Math.sin(cx*.39+cz*.24+Math.sin(cz*.28)*1.30);','const b=.5+.5*Math.sin(cx*.51+cz*.34+Math.sin(cz*.31)*1.70);'),
 ('const patch=.76*a+.24*b;','const patch=.70*a+.30*b;'),
 ('actualR34LowCoherentSward:{','actualR38LayeredMeadowDrifts:{actualThreeConnectedFans:true,actualSixLowSkirtBladesAndFifteenTallArchedBlades:true,actualTemplateTriangles:g.index.count/3,actualMaximumLiveGrassHeight:g.boundingBox.max.y,actualUnchangedNativeCurrentInteriorAndInstanceFit:true,actualSameFiveMeshCeiling:true,actualNoNewGameplayObjects:true},actualR34LowCoherentSward:{')
 ]:s=one(s,a,b)
 return s
def overlay(src):
 return {'runtime/'+NEW:terrain(exact(src,OLD)).encode(),'runtime/'+NEW_FLOOR:woodland(exact(src,OLD_FLOOR)).encode(),'runtime/'+NEW_VERGE:verges(exact(src,OLD_VERGE)).encode(),'runtime/'+SWARD:(HERE/SWARD).read_bytes()}
