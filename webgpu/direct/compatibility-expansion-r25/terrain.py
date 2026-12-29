"""R25 terrain presentation: irregular broad turf relief and actual fitted softer daylight.
No vertices, coordinates, navigation, visibility, masks, textures or resources altered.
"""
from pathlib import Path
def once(s,a,b):
    n=s.count(a)
    if n!=1:raise ValueError('R25 terrain anchor '+repr(a[:100])+' count='+str(n))
    return s.replace(a,b,1)

# This module carries both exact derivative nodes and the corresponding scalar
# reference used by the lightweight finite difference fixture. The apparent
# profile is a material slope only; it is not native height.
RELIEF="""import {float,sin,cos,clamp} from 'three/tsl';
export const R25_RELIEF=Object.freeze({
  broad:[.24,.17],bend:[-.095,.19],bendAmp:.90,
  cross:[-.51,.37],crossBend:[.155,.068],crossBendAmp:.45,
  detail:[1.15,.82],crossWeight:.37,plateau:[.086,-.21],
  plateauWeight:.22,baseAmplitude:.31,wetAmplitude:.10,fallowAmplitude:.11,
  sunAspect:[.82,-.56],maxAspect:.26
});
export function r25ReliefNodes(P,wet,fallow){
 const k=R25_RELIEF,a=float(k.baseAmplitude).add(wet.mul(k.wetAmplitude)).add(fallow.mul(k.fallowAmplitude));
 const dot=(q)=>P.x.mul(q[0]).add(P.y.mul(q[1]));
 // Curved broad shelves separated by softly intersecting small ridges.
 // Four exact analytic phases avoid regular linear stripe appearance.
 const b=dot(k.bend),bb=dot(k.crossBend),u=dot(k.broad).add(sin(b).mul(k.bendAmp)),
    v=dot(k.cross).add(sin(bb).mul(k.crossBendAmp)),w=dot(k.detail),p=dot(k.plateau);
 const cu=cos(u),sv=sin(v),cv=cos(v),sw=sin(w),cw=cos(w),cb=cos(b),cbb=cos(bb),cp=cos(p);
 const deriv=(i)=>cu.mul(cb.mul(k.bendAmp*k.bend[i]).add(k.broad[i]))
   .add(cv.mul(cw).mul(k.detail[i]).sub(sv.mul(sw).mul(cbb.mul(k.crossBendAmp*k.crossBend[i]).add(k.cross[i]))).mul(k.crossWeight))
   .add(cp.mul(k.plateauWeight*k.plateau[i])).mul(a);
 const dx=deriv(0),dz=deriv(1);
 const aspect=clamp(dx.mul(k.sunAspect[0]).add(dz.mul(k.sunAspect[1])),-k.maxAspect,k.maxAspect);
 const broadProfile=sin(u).add(sin(p).mul(k.plateauWeight));
 return {dx,dz,aspect,broadProfile};
}
export function r25ReliefScalar(x,z,wet,fallow){
 const k=R25_RELIEF,a=k.baseAmplitude+wet*k.wetAmplitude+fallow*k.fallowAmplitude,
 dot=q=>x*q[0]+z*q[1],b=dot(k.bend),bb=dot(k.crossBend),
 u=dot(k.broad)+Math.sin(b)*k.bendAmp,v=dot(k.cross)+Math.sin(bb)*k.crossBendAmp,
 w=dot(k.detail),p=dot(k.plateau);
 const derivative=i=>a*(Math.cos(u)*(k.broad[i]+Math.cos(b)*k.bendAmp*k.bend[i])+
 k.crossWeight*(Math.cos(v)*Math.cos(w)*k.detail[i]-Math.sin(v)*Math.sin(w)*(k.cross[i]+Math.cos(bb)*k.crossBendAmp*k.crossBend[i]))+
 Math.cos(p)*k.plateauWeight*k.plateau[i]);
 const dx=derivative(0),dz=derivative(1),aspect=Math.max(-k.maxAspect,Math.min(k.maxAspect,dx*k.sunAspect[0]+dz*k.sunAspect[1]));
 return {height:a*(Math.sin(u)+k.crossWeight*Math.cos(v)*Math.sin(w)+k.plateauWeight*Math.sin(p)),dx,dz,aspect};
}
"""
def transform_scene(s):
    return once(s,'./compatibility-daylight-r15.mjs','./compatibility-daylight-r25.mjs')

def transform_terrain(s):
    s=once(s,"import {nativeRoadMaterialR20} from './compatibility-native-road-material-r23.mjs';","import {nativeRoadMaterialR20} from './compatibility-native-road-material-r23.mjs';\nimport {r25ReliefNodes} from './compatibility-land-relief-r25.mjs';")
    a=s.index('  // Exact analytic derivatives of a shallow asymmetric turf surface:')
    b=s.index('  // Small scuffs between living swards:',a)
    s=s[:a]+'''  // R25: curved low shelves and crossing short natural turf ridges.
  // Only the material normal/colour changes, not native geometry/height.
  // Existing native wet/fallow channels select amplitude and hue; ordinary
  // current grass alone is admitted by the exact old paint and fog gate.
  const nativeWet=smoothstep(.20,.68,D.b);
  const nativeFallow=smoothstep(.26,.72,D.a).mul(float(1).sub(nativeWet.mul(.72)));
  const relief=r25ReliefNodes(P,nativeWet,nativeFallow);
  landSlopeX=relief.dx;landSlopeZ=relief.dz;
  const shadySlope=smoothstep(.015,.24,float(0).sub(relief.aspect));
  const sunSlope=smoothstep(.015,.24,relief.aspect);
  const lowerShelf=smoothstep(.16,1.03,float(0).sub(relief.broadProfile));
  // Direction matches actual rig horizontal direction (-28,+19).
  // Damp low banks retain cool root humus; sun-facing grass reveals nap.
  pasture=mix(pasture,pasture.mul(vec3(.78,.83,.76)),shadySlope.mul(.66));
  pasture=mix(pasture,pasture.mul(vec3(1.15,1.12,.98)),sunSlope.mul(.63));
  pasture=mix(pasture,pasture.mul(vec3(.83,.92,.82)),lowerShelf.mul(damp).mul(.46));
'''+s[b:]
    s=once(s,'const reliefN=vec3(clamp(shapedN.x.sub(landSlopeX.mul(pastureRelief).mul(.48)),0,1),clamp(shapedN.y.sub(landSlopeZ.mul(pastureRelief).mul(.48)),0,1),shapedN.z);',
      'const reliefN=vec3(clamp(shapedN.x.sub(landSlopeX.mul(pastureRelief).mul(.62)),.06,.94),clamp(shapedN.y.sub(landSlopeZ.mul(pastureRelief).mul(.62)),.06,.94),shapedN.z);')
    # The clamps above on shapedN when gate zero could modify protected road;
    # instead clamp the signed slope delta and retain the original final clamp.
    s=once(s,'const reliefN=vec3(clamp(shapedN.x.sub(landSlopeX.mul(pastureRelief).mul(.62)),.06,.94),clamp(shapedN.y.sub(landSlopeZ.mul(pastureRelief).mul(.62)),.06,.94),shapedN.z);',
      'const reliefN=vec3(clamp(shapedN.x.sub(clamp(landSlopeX.mul(.62),-.25,.25).mul(pastureRelief)),0,1),clamp(shapedN.y.sub(clamp(landSlopeZ.mul(.62),-.25,.25).mul(pastureRelief)),0,1),shapedN.z);')
    return once(s,'actualR24LayeredActualGroveContact:true,','actualR25CurvedCrossRidgeMaterialRelief:true,actualR25SunAspectAndWetShelfContrast:true,actualR25NoNativeHeightChange:true,actualR24LayeredActualGroveContact:true,')

def daylight(s):
    # Actual single light source, same resolution, same 5-sample vendor PCF.
    # Lower midday angle, modest warm sunlight and neutral sky/ground bounce.
    s=once(s,'const canopy=quality==="tevy-current-canopy";renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=canopy?1.045:1.055;',
      'const canopy=quality==="tevy-current-canopy",solarAltitude=36;renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=canopy?1.025:1.035;')
    s=once(s,'sun.color.setRGB(1,.925,.80,T.SRGBColorSpace);sun.intensity=canopy?2.95:3.05;',
      'sun.color.setRGB(1,.945,.86,T.SRGBColorSpace);sun.intensity=canopy?3.14:3.20;')
    s=once(s,'hemisphere.color.setRGB(.80,.90,1,T.SRGBColorSpace);hemisphere.groundColor.setRGB(.58,.49,.38,T.SRGBColorSpace);hemisphere.intensity=canopy?1.43:1.32;',
      'hemisphere.color.setRGB(.83,.91,1,T.SRGBColorSpace);hemisphere.groundColor.setRGB(.60,.56,.47,T.SRGBColorSpace);hemisphere.intensity=canopy?1.31:1.27;')
    s=once(s,'if(canopy){hemisphere.color.setRGB(.83,.91,1,T.SRGBColorSpace);hemisphere.groundColor.setRGB(.62,.53,.41,T.SRGBColorSpace);}',
      'if(canopy){hemisphere.color.setRGB(.84,.92,1,T.SRGBColorSpace);hemisphere.groundColor.setRGB(.61,.57,.48,T.SRGBColorSpace);}')
    s=once(s,'sun.shadow.radius=2;','sun.shadow.radius=3;')
    s=once(s,'// Preserve old live azimuth (-28,45,19) but lower altitude to 42°\n  // for readable shadows across real roofs/trees and current terrain.\n  const h=new T.Vector3(-28,0,19).normalize(),e=T.MathUtils.degToRad(42);',
      '// R25 keeps the existing light azimuth and lowers solar altitude,\n  // making real casters longer silhouettes against the continuous ground.\n  const h=new T.Vector3(-28,0,19).normalize(),e=T.MathUtils.degToRad(solarAltitude);')
    s=once(s,'lc.updateProjectionMatrix();sun.shadow.needsUpdate=true;',
      '''// Same vendor PCF five sample count and map resolution; filter
  // width follows existing measured texel scale instead of zoom-dependent
  // pixel-only softness. Finite cap preserves crisp architectural contacts.
  sun.shadow.radius=T.MathUtils.clamp(.112/texel,2.4,3.25);
  lc.updateProjectionMatrix();sun.shadow.needsUpdate=true;''')
    s=once(s,'shadowResolutionAndFilterUnchanged:true','shadowResolutionAndFilterUnchanged:false,actualR25FilterAlgorithmUnchanged:true,actualR25ShadowResolutionUnchanged:true')
    s=once(s,'solar_altitude_deg:42,actualR5SunSkyContrast:true,actualShadowFitPreserved:true',
      'solar_altitude_deg:solarAltitude,actualR25SofterFittedPCF:true,actualR25PCFRadius:sun.shadow.radius,actualR25PCFWorldRadius:sun.shadow.radius*texel,actualR25SingleShadowMapSize:2048,actualR5SunSkyContrast:true,actualShadowFitPreserved:true')
    return s
def overlay(p):
    d=Path(p)/'runtime'
    return {'runtime/compatibility-land-relief-r25.mjs':RELIEF.encode(),'runtime/compatibility-daylight-r25.mjs':daylight((d/'compatibility-daylight-r15.mjs').read_text()).encode()}
