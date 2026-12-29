"""R23: coherent wild meadow drifts, irregular mineral cartway, and
current-only native wood-edge transition. No gameplay/authority edit."""
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1:raise ValueError('R23 landscape anchor '+repr(a[:115])+' count '+str(s.count(a)))
    return s.replace(a,b,1)

def transform_scene(s):
    return once(s,'./compatibility-terrain-meadow-r21.mjs','./compatibility-terrain-meadow-r23.mjs')

def transform_terrain(s):
    s=once(s,'import {nativeRoadMaterialR20} from \'./compatibility-native-road-material-r20.mjs\';',
       "import {nativeRoadMaterialR20} from './compatibility-native-road-material-r23.mjs';")
    # Replace broad green/tan wallpaper-like bands with adjacent rooted
    # swards whose natural hue changes are subtler and more coherent.
    s=once(s,'const moisture=clamp(broadWet.mul(.68).add(midWet.mul(.22)).add(smallWet.mul(.10)).add(D.b.mul(.28)).sub(D.a.mul(.18)),0,1);',
       '''// R23: an actual native wet/fallow district is the primary broad
  // texture family, but grass forms interlocking swards with soft boundaries.
  // Preserve native rainfall bands rather than abrupt yellow photo islands.
  const moisture=clamp(broadWet.mul(.58).add(midWet.mul(.28)).add(smallWet.mul(.14)).add(D.b.mul(.31)).sub(D.a.mul(.15)),0,1);''')
    s=once(s,'const moss=color(new T.Color().setRGB(.184,.362,.180,T.SRGBColorSpace));','const moss=color(new T.Color().setRGB(.225,.382,.218,T.SRGBColorSpace));')
    s=once(s,'const graze=color(new T.Color().setRGB(.372,.510,.246,T.SRGBColorSpace));','const graze=color(new T.Color().setRGB(.319,.453,.247,T.SRGBColorSpace));')
    s=once(s,'const straw=color(new T.Color().setRGB(.635,.584,.350,T.SRGBColorSpace));','const straw=color(new T.Color().setRGB(.532,.513,.326,T.SRGBColorSpace));')
    s=once(s,'const heath=color(new T.Color().setRGB(.486,.451,.280,T.SRGBColorSpace));','const heath=color(new T.Color().setRGB(.403,.422,.262,T.SRGBColorSpace));')
    s=once(s,'pasture=mix(pasture,photoHue,.38);','pasture=mix(pasture,photoHue,.48);')
    s=once(s,'pasture=pasture.mul(float(1).add(grain.mul(.67)).add(clumpDetail.mul(.71)).add(fineDetail.mul(.38)));',
       '''pasture=pasture.mul(float(1).add(grain.mul(.49)).add(clumpDetail.mul(.92)).add(fineDetail.mul(.25)));
  // Contrasting grass bases vs sunlit grass tops, using already sampled real
  // meadow textures. Damp root clusters stay cool while sunlight catches
  // short straw at their margins: no extra terrain class or texture sample.
  const leafBase=smoothstep(.040,.24,float(0).sub(clumpDetail)).mul(damp);
  const leafHead=smoothstep(.02,.24,clumpDetail).mul(float(1).sub(damp.mul(.62)));
  pasture=mix(pasture,pasture.mul(vec3(.76,.88,.75)),leafBase.mul(.53));
  pasture=mix(pasture,pasture.mul(vec3(1.16,1.12,.89)),leafHead.mul(.45));''')
    s=once(s,'const shortGold=mix(color(new T.Color().setRGB(.60,.54,.31,T.SRGBColorSpace)),photoHue.mul(vec3(1.22,1.05,.71)),.40);',
       'const shortGold=mix(color(new T.Color().setRGB(.53,.51,.32,T.SRGBColorSpace)),photoHue.mul(vec3(1.16,1.05,.78)),.50);')
    s=once(s,'pasture=mix(pasture,shortGold,nativeFallow.mul(.56).mul(float(.78).add(weathered.mul(.22))));',
       'pasture=mix(pasture,shortGold,nativeFallow.mul(.40).mul(float(.65).add(weathered.mul(.35))));')
    s=once(s,'pasture=mix(pasture,exposedSoil,naturalScuff.mul(.56));','pasture=mix(pasture,exposedSoil,naturalScuff.mul(.44));')
    # Replace repetitive dark rings at root edges with irregular canopy
    # leaf floors and diffuse remaining shade. Exact woodland authority.
    s=once(s,'const litterCov=smoothstep(.08,.91,woodlandWeight).mul(.84).mul(smoothstep(.028,.25,lum(W)).mul(.39).add(.61));',
       'const litterCov=smoothstep(.09,.91,woodlandWeight).mul(.78).mul(smoothstep(.028,.25,lum(W)).mul(.47).add(.53));')
    s=once(s,'tone=mix(tone,litter,litterCov);','tone=mix(tone,litter,litterCov.mul(float(.76).add(smoothstep(-.06,.18,leafDetail).mul(.24))));')
    s=once(s,'actualR22AnalyticTurfSlope:true,','actualR23InterlockedMutedMeadowDrifts:true,actualR23LicensedPhotoDrivenLeafRootContrast:true,actualR23IrregularForestFloorLitter:true,actualR22AnalyticTurfSlope:true,')
    s=once(s,'actualR20GravelClayStrata:true,','actualR23RoadWashedAggregateAndClayCrown:true,actualR20GravelClayStrata:true,')
    return s

# Use existing real source samples and same exact native cross-section.
ROAD = """// R23: weathered cartways avoid painted white border/tread effect.
// Everything is inside the original bed/rut/verge/wheel/current footprint.
import {color,vec3,float,mix,smoothstep,clamp} from 'three/tsl';
import * as T from 'three/webgpu';
export function nativeRoadMaterialR20({tone,bedCore,scuffedBed,sideCov,rutCov,wheelCov,reserved,valid,trackLum,roadLum,shoulderLum,roadBroad,phTrack,laneWeather}){
 const tint=(r,g,b)=>color(new T.Color().setRGB(r,g,b,T.SRGBColorSpace));
 const earth=tint(.485,.406,.296),sand=tint(.643,.570,.435),clay=tint(.345,.281,.208),damp=tint(.281,.235,.177);
 const aggregate=clamp(trackLum.sub(roadLum).mul(1.75).add(shoulderLum.sub(trackLum).mul(.62)),-.23,.23);
 const coating=smoothstep(.075,.30,roadLum);
 const grain=aggregate;
 const photo=mix(roadBroad,phTrack,.66).mul(vec3(1.08,1.02,.90));
 // Flaked gravel inside sunbaked clay, not smooth pale streaks.
 let body=mix(mix(earth,sand,coating.mul(.55)),photo,.52).mul(float(1).add(aggregate.mul(.88)));
 const tread=wheelCov.max(rutCov.mul(.65));
 const gravel=smoothstep(.045,.18,aggregate).mul(float(1).sub(tread));
 body=mix(body,sand,gravel.mul(.40));
 const fines=smoothstep(.065,.22,float(0).sub(aggregate)).mul(float(1).sub(tread.mul(.5)));
 body=body.mul(float(1).sub(fines.mul(.20)));
 const wetClay=mix(mix(clay,damp,laneWeather.mul(.54)),photo,.43);
 // Less abrupt double stripes while retaining worn narrow wheel cuts.
 body=mix(body,wetClay,tread.mul(.61));
 // Native road shoulders remain intermittent green/gritty, not a new lane.
 const shoulder=scuffedBed.max(sideCov.mul(.30));
 const breakUp=float(.70).add(smoothstep(.055,.31,shoulderLum).mul(.30));
 const coverage=shoulder.mul(reserved).mul(valid);
 return {tone:mix(tone,body,coverage.mul(breakUp).mul(.96)),coverage,tread,grain};
}
export function coverageScalar(bed,verge,reserved,valid){
 for(const x of [bed,verge,reserved,valid])if(!Number.isFinite(x)||x<0||x>1)throw Error('native coverage domain');
 return Math.max(bed,verge*.30)*reserved*valid;
}
"""

DRIFT = """
// R23: coherent meadow drifts, rather than uniform individual golden dots.
// Two-scale smoothly coupled lobes. A purely visual density field does not
// add authority or classify new land/water/resources; caller still requires
// actual adjacent current ordinary unpainted grass and exact cell bounds.
export function actualR23MeadowDrift(cx,cz,wet,fallow){
 if(![cx,cz].every(Number.isSafeInteger)||![wet,fallow].every(x=>Number.isFinite(x)&&x>=0&&x<=1))throw Error('native sward descriptor');
 const a=.5+.5*Math.sin(cx*.25+Math.sin(cz*.16)*1.7)*Math.cos(cz*.25+Math.sin(cx*.17)*1.35);
 const b=.5+.5*Math.sin(cx*.43+cz*.27+Math.sin(cz*.31)*1.12);
 const patch=.70*a+.30*b;
 const coverage=Math.max(0,Math.min(1,(patch-.22)/.65));
 // Almost sparse open grazed lawn, broad dense living grass ridges.
 const chance=.025+.10*wet+.82*Math.pow(coverage,1.65);
 // Dry seed heads concentrate within native fallow, rather than random dots.
 const dryness=fallow*.81+(1-wet)*.19+(.5-patch)*.12;
 return {patch,chance,family:dryness>.65?'dry-seedhead':'living-green'};
}
"""
def foliage(s):
    s=once(s,'function geom(){return foliageGeometry(false);}',DRIFT+'\nfunction geom(){return foliageGeometry(false);}')
    # Low lush fan-shaped real blade mass and fallen skirt at each grass point,
    # instead of miniature thin yellow seed heads with no green footprint.
    s=once(s,'for(let i=0;i<12;i++){const a=i*2.399963+.21,r=.026+.018*(i%4);blade([Math.sin(a)*r,Math.cos(a)*r],a+.39*Math.sin(i*1.78),.20+.052*(i%5),.020+.005*(i%3),.047+.017*(i%3),i%6===0?3:i%3?1:2);}',
       '''for(let i=0;i<12;i++){const a=i*2.399963+.21,r=.031+.022*(i%4);blade([Math.sin(a)*r,Math.cos(a)*r],a+.39*Math.sin(i*1.78),.20+.049*(i%5),.027+.006*(i%3),.065+.016*(i%3),i%9===0?3:i%3?1:2);}
  // Broad compact root skirt catches actual sidelight and reads as a
  // connected low grass bank, while the original blades remain upright.
  for(let i=0;i<7;i++){const a=i*2.399963+.63,r=.077+.014*(i%3);blade([Math.sin(a)*r,Math.cos(a)*r],a+.22,.09+.013*(i%4),.036+.003*(i%2),.061+.009*(i%3),i%3?1:2);}''')
    s=once(s,'seed([.013,-.035],1.21,.40);seed([-.052,.058],2.69,.33);broadleaf([.025,.026],1.31,.31,1);',
       'seed([.013,-.035],1.21,.35);seed([-.052,.058],2.69,.31);broadleaf([.025,.026],1.31,.29,1);')
    # Roadside mineral chips have varied proportions & more realistic
    # compact low stone profile; no additional triangles/draws.
    s=once(s,'stone(.13,.04,.047,.033);stone(-.115,-.074,.035,.025);stone(.045,.119,.031,.022);',
       'stone(.13,.04,.066,.029);stone(-.115,-.074,.057,.021);stone(.045,.119,.046,.018);')
    s=once(s,'const coarse=.5+.5*Math.sin(cx*.46+Math.sin(cz*.74)*1.25)*Math.cos(cz*.42+Math.cos(cx*.57)*.92),grain=.5+.5*Math.sin(cx*.89+cz*.57+Math.sin(cz*.77)*1.5),patch=.66*coarse+.34*grain,chance=side?.91:(.025+.12*lush+.77*Math.pow(Math.max(0,(patch-.20)/.80),1.22));',
       'const drift=actualR23MeadowDrift(cx,cz,lush,D[i+3]/255),patch=drift.patch,chance=side?.91:drift.chance;')
    s=once(s,'const family=side?"living-green":actualR21SwardFamily(lush,D[i+3]/255,patch);',
       'const family=side?"living-green":drift.family;')
    # Bigger grass footprint needs deterministic bounds fit. Only reduce
    # size or fall back exactly; NEVER extend geometry past admitted cell.
    s=once(s,'const b=shape.boundingBox.clone().applyMatrix4(M);if(b.min.x<c.cx*m-m*.5+1e-5||b.max.x>c.cx*m+m*.5-1e-5||b.min.z<c.cz*m-m*.5+1e-5||b.max.z>c.cz*m+m*.5-1e-5)throw Error(\'actual decorative geometry outside current cell\');target.setMatrixAt(target.count++,M);',
       '''const fits=box=>box.min.x>=c.cx*m-m*.5+1e-5&&box.max.x<=c.cx*m+m*.5-1e-5&&box.min.z>=c.cz*m-m*.5+1e-5&&box.max.z<=c.cz*m+m*.5-1e-5;
  if(!fits(shape.boundingBox.clone().applyMatrix4(M)))M.scale(new T.Vector3(.82,1,.82));
  if(!fits(shape.boundingBox.clone().applyMatrix4(M)))M.scale(new T.Vector3(.82,1,.82));
  if(!fits(shape.boundingBox.clone().applyMatrix4(M)))throw Error('actual decorative geometry outside current cell');
  target.setMatrixAt(target.count++,M);''')
    s=once(s,'actualR21NativeWetFallowSwardClassifier:true,','actualR21NativeWetFallowSwardClassifier:true,actualR23CoherentNativeCurrentMeadowDrifts:true,actualR23SevenBladeRootSkirt:true,actualR23NativeFallowSeedheadConcentration:true,actualR23ExactBoundsAdaptiveFit:true,')
    return s

def overlay(p):
    d=Path(p)/'runtime'
    return {
        'runtime/compatibility-terrain-meadow-r23.mjs':foliage((d/'compatibility-terrain-meadow-r21.mjs').read_text()).encode(),
        'runtime/compatibility-native-road-material-r23.mjs':ROAD.encode(),
    }
