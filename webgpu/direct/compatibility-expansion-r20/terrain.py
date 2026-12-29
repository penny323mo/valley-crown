"""R20: material-led road/landscape overhaul, actual native masks and exact
licensed photo texture reads preserved; no geometry, gameplay or hidden cells.
"""
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1:raise ValueError('R20 terrain exact anchor '+repr(a[:140])+' count '+str(s.count(a)))
    return s.replace(a,b,1)

def transform_scene(s):
    return once(s,'./compatibility-r17-woodland-cached.mjs','./compatibility-r20-woodland-cached.mjs')

ROAD = r'''// R20 native road: laminated material strata, not generated lanes.
// All eight coverage inputs come from the existing admitted native crop.
// Actual original track photograph samples are reused; no new sampler,
// extra draw, path, gravel object, terrain height or gameplay authority.
import {color,vec3,float,mix,smoothstep,clamp} from 'three/tsl';
import * as T from 'three/webgpu';
export function nativeRoadMaterialR20({tone,bedCore,scuffedBed,sideCov,rutCov,wheelCov,reserved,valid,trackLum,roadLum,shoulderLum,roadBroad,phTrack,laneWeather}){
 const tint=(r,g,b)=>color(new T.Color().setRGB(r,g,b,T.SRGBColorSpace));
 // Distinct dry ochre gravel, fine compacted earth and darker wet ruts.
 // Use linearized authentic photos for hue and granular structure.
 const ochre=tint(.64,.524,.365),sand=tint(.79,.694,.504),clay=tint(.39,.30,.205),damp=tint(.32,.24,.164);
 const coarse=smoothstep(.09,.31,roadLum);
 const grain=clamp(trackLum.sub(roadLum).mul(1.38).add(shoulderLum.sub(trackLum).mul(.42)),-.18,.20);
 const photo=mix(roadBroad,phTrack,.47).mul(vec3(1.10,1.01,.83));
 let body=mix(mix(ochre,sand,coarse.mul(.72)),photo,.31).mul(float(1).add(grain.mul(1.12)));
 // Different treatment of a native gravel crown and native clay wheels.
 const tread=wheelCov.max(rutCov.mul(.67));
 const dryRim=smoothstep(.04,.44,grain.add(.12)).mul(1.0).mul(float(1).sub(tread));
 body=mix(body,sand,dryRim.mul(.23));
 const wetClay=mix(mix(clay,damp,laneWeather.mul(.49)),photo,.31);
 body=mix(body,wetClay,tread.mul(.72));
 // At the shoulder reuse the original field/road blend; never paint an
 // arbitrary continuation, and leave paid court/gate overlays afterwards.
 const coverage=scuffedBed.max(sideCov.mul(.27)).mul(reserved).mul(valid);
 return {tone:mix(tone,body,coverage.mul(.91)),coverage,tread,grain};
}
// Scalar companion probes document the exact authority gate (no scene data).
export function coverageScalar(bed,verge,reserved,valid){
 for(const x of [bed,verge,reserved,valid])if(!Number.isFinite(x)||x<0||x>1)throw Error('native coverage domain');
 return Math.max(bed,verge*.27)*reserved*valid;
}
'''

def transform_terrain(s):
    s=once(s,"import {createCurrentWoodlandFloor} from './compatibility-forest-floor-r17.mjs';","import {createCurrentWoodlandFloor} from './compatibility-forest-floor-r20.mjs';\nimport {nativeRoadMaterialR20} from './compatibility-native-road-material-r20.mjs';")
    # Strongly visible broad dry crown, two real rut layers, dust shoulders.
    s=once(s," // Finite difference of the exact native road profile, metre-scaled to",''' // R20: recompose the exact native road channel material as a real
 // gravel bed, dry scuffed crown and compacted clays. This is after
 // original edge breakup and before the original paid/gate overlays.
 const r20Road=nativeRoadMaterialR20({tone,bedCore,scuffedBed,sideCov,rutCov,wheelCov,reserved,valid,trackLum,roadLum,shoulderLum,roadBroad,phTrack,laneWeather});
 tone=r20Road.tone;
 // Finite difference of the exact native road profile, metre-scaled to''')
    # Wider, settled color families rather than noisy mottled solid patches.
    s=once(s,'const moss=color(new T.Color().setRGB(.171,.325,.155,T.SRGBColorSpace));','const moss=color(new T.Color().setRGB(.184,.362,.180,T.SRGBColorSpace));')
    s=once(s,'const graze=color(new T.Color().setRGB(.414,.518,.278,T.SRGBColorSpace));','const graze=color(new T.Color().setRGB(.372,.510,.246,T.SRGBColorSpace));')
    s=once(s,'const straw=color(new T.Color().setRGB(.655,.555,.332,T.SRGBColorSpace));','const straw=color(new T.Color().setRGB(.635,.584,.350,T.SRGBColorSpace));')
    s=once(s,'const heath=color(new T.Color().setRGB(.437,.410,.271,T.SRGBColorSpace));','const heath=color(new T.Color().setRGB(.486,.451,.280,T.SRGBColorSpace));')
    s=once(s,'const marshGrass=color(new T.Color().setRGB(.218,.417,.206,T.SRGBColorSpace));','const marshGrass=color(new T.Color().setRGB(.214,.420,.230,T.SRGBColorSpace));')
    s=once(s,'const edge=smallWet.sub(.5).mul(.105).add(detail.mul(.19));','const edge=smallWet.sub(.5).mul(.135).add(detail.mul(.32));')
    s=once(s,'const damp=smoothstep(.27,.67,moisture.add(edge));','const damp=smoothstep(.23,.66,moisture.add(edge));')
    s=once(s,'moisture).add(edge).add(D.a.mul(.07))).mul(float(1).sub(damp.mul(.77)));','moisture).add(edge).add(D.a.mul(.09))).mul(float(1).sub(damp.mul(.88)));')
    s=once(s,'pasture=mix(pasture,photoHue,.30);','pasture=mix(pasture,photoHue,.38);')
    s=once(s,'actualPhotoWeight:.30,actualR19Landscape:', 'actualPhotoWeight:.38,actualR20Landscape:{actualNativeGravelClayRoadStrata:true,actualOnlyValidReservedBedAndVerge:true,actualPaintedCourtyardAndGateStillOverlay:true,actualSourceTrackPhotoAndExistingRoadChannelReads:true,actualConnectedSwardPalette:true,actualWetterGreenAndDryGoldHeath:true,actualNoNewSamplerDrawGeometryOrGameplay:true},actualR19Landscape:')
    s=once(s,'actualR3NativeRoadMaterial:{photoGranularity:true,','actualR3NativeRoadMaterial:{actualR20GravelClayStrata:true,actualR20ExistingLicensedTrackOnly:true,photoGranularity:true,')
    # Add material-grain roughness varying within native road only.
    s=once(s,'material.roughnessNode=mix(material.roughnessNode,float(.81),saturatedBank.mul(.65));', '''material.roughnessNode=mix(material.roughnessNode,float(.81),saturatedBank.mul(.65));material.roughnessNode=mix(material.roughnessNode,clamp(float(.93).sub(r20Road.tread.mul(.24)).add(r20Road.grain.mul(.18)),.62,.99),r20Road.coverage.mul(float(1).sub(stoneWeight.max(earthWeight))).mul(.72));''')
    return s

def forest(s):
    # Native source crown extent preserved; better ground transitions from
    # shaded trunk humus to photo-derived golden leaf drifts.
    s=once(s,'const shade=(1-smooth(.22,1.96,c+wind))*.84;','const shade=(1-smooth(.18,1.96,c+wind))*.78;')
    s=once(s,'const fall=(1-smooth(.23,2.03,c-wind*1.55))*.79;','const fall=(1-smooth(.28,2.17,c-wind*1.80))*.86;')
    s=once(s,'const drift=Math.sin(wx*1.71+wz*.81)*Math.sin(wz*1.92-wx*.47),scatter=Math.sin(wx*4.6-wz*3.1)*Math.cos(wz*3.8+wx*1.7);','const drift=Math.sin(wx*1.37+wz*.91)*Math.sin(wz*1.64-wx*.35),scatter=Math.sin(wx*4.6-wz*3.1)*Math.cos(wz*3.8+wx*1.7);')
    s=once(s,'grain=.68+.19*drift+.13*scatter;','grain=.69+.23*drift+.08*scatter;')
    return once(s,'actualR17ConnectedWoodlandSurface:true,','actualR20OrganicWarmLitterDrift:true,actualR20ExistingCurrentExtentGuard:true,actualR17ConnectedWoodlandSurface:true,')

def woods(s):
    # Preserve exact original PBR alpha/normal and species silhouettes, but
    # distinguish cool under-canopy from brighter sunlit tips by tree family.
    s=once(s,'pine_needles_lod2:{ambient:.34,directional:.48,tint:[1.09,1.04,.70]','pine_needles_lod2:{ambient:.35,directional:.53,tint:[1.13,1.15,.72]')
    s=once(s,'spruce_needles_lod2:{ambient:.43,directional:.56,tint:[.76,1.04,.89]','spruce_needles_lod2:{ambient:.43,directional:.58,tint:[.72,1.14,.88]')
    s=once(s,'beech_leaves_lod2:{ambient:.28,directional:.39,tint:[1.25,1.12,.72]','beech_leaves_lod2:{ambient:.34,directional:.46,tint:[1.34,1.23,.62]')
    s=once(s,'const canopyTint=mix(vec3(.68,.86,.61),vec3(...p.tint),top.mul(.71).add(drift.mul(.29)));','const canopyTint=mix(vec3(.64,.98,.66),vec3(...p.tint),top.mul(.72).add(drift.mul(.28)));')
    s=once(s,'const leafLight=scatter.mul(float(.73).add(top.mul(.40)));','const leafLight=scatter.mul(float(.83).add(top.mul(.30)));')
    return once(s,'actualR16DeepCanopyWarmSunlitTips:true,','actualR20FamilyLeafDaylightAndCoolUnderstory:true,actualR20OriginalPBRAndAlphaPreserved:true,actualR16DeepCanopyWarmSunlitTips:true,')

def overlay(p):
    d=Path(p)/'runtime'
    return {'runtime/compatibility-native-road-material-r20.mjs':ROAD.encode(),'runtime/compatibility-forest-floor-r20.mjs':forest((d/'compatibility-forest-floor-r17.mjs').read_text()).encode(),'runtime/compatibility-r20-woodland-cached.mjs':woods((d/'compatibility-r17-woodland-cached.mjs').read_text()).encode()}
