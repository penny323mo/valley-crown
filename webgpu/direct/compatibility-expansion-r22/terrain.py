"""R22: landscape material relief, fitted asymmetrical native timber stands,
and visibly angular stratified ironstone. Exact R21 source only; no terrain
displacement, new resources, visibility changes, additional draw or texture.
"""
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1:raise ValueError('R22 terrain anchor '+repr(a[:120])+' count '+str(s.count(a)))
    return s.replace(a,b,1)

def transform_scene(s):
    for old,new in [
        ('./compatibility-r20-woodland-cached.mjs','./compatibility-r22-woodland-cached.mjs'),
        ('./compatibility-r18-resource-pilot.mjs','./compatibility-r22-resource-pilot.mjs'),
    ]:
        s=once(s,old,new)
    return s

def transform_terrain(s):
    s=once(s,'let naturalScuff=float(0),naturalGate=float(0),naturalPhotoDetail=float(0),naturalRoughness=float(.97),ridgeToePastureField=field;',
        'let naturalScuff=float(0),naturalGate=float(0),naturalPhotoDetail=float(0),naturalRoughness=float(.97),ridgeToePastureField=field,landSlopeX=float(0),landSlopeZ=float(0);')
    s=once(s,'pasture=pasture.mul(float(1).add(grain.mul(.62)).add(clumpDetail.mul(.88)).add(fineDetail.mul(.69)));',
        '''// R22: retain photo detail but de-emphasize noisy fine speckle at
  // ordinary RTS zoom. Form a coherent low-profile weathered sward instead.
  pasture=pasture.mul(float(1).add(grain.mul(.67)).add(clumpDetail.mul(.71)).add(fineDetail.mul(.38)));
  // Exact analytic derivatives of a shallow asymmetric turf surface:
  // h = A*sin(kx*x+kz*z)+B*cos(lx*x+lz*z)*sin(mx*x+mz*z).
  // Represent only surface slope (no displacement or navigation elevation).
  // Blend derivative amplitudes from the exact native wet/fallow descriptor,
  // and never run on authored road, court, gate or contact surfaces.
  const reliefAmp=float(.12).add(nativeWet.mul(.11)).add(nativeFallow.mul(.035));
  const ridgePhase=P.x.mul(.37).add(P.y.mul(.26));
  const crossPhase=P.x.mul(-.68).add(P.y.mul(.47));
  const tuftPhase=P.x.mul(1.31).add(P.y.mul(.91));
  const cR=cos(ridgePhase),sC=sin(crossPhase),cC=cos(crossPhase),sT=sin(tuftPhase),cT=cos(tuftPhase);
  landSlopeX=cR.mul(.37).add(sC.mul(sT).mul(.68).add(cC.mul(cT).mul(1.31)).mul(.35)).mul(reliefAmp);
  landSlopeZ=cR.mul(.26).add(sC.mul(sT).mul(-.47).add(cC.mul(cT).mul(.91)).mul(.35)).mul(reliefAmp);
  // Shallow hummocks catch painterly direct light, leaves and straw retain
  // the original source photo chroma. This low-frequency value term is
  // deliberately subtle; light response also uses the relief normal below.
  const surfaceAspect=clamp(landSlopeX.mul(-.62).add(landSlopeZ.mul(.42)),-.18,.18);
  pasture=pasture.mul(float(1).add(surfaceAspect.mul(.78)));''')
    # nativeWet/nativeFallow are declared later by R21; move their exact
    # definitions above the first R22 derivative use, preserving all reads.
    d='''  const nativeWet=smoothstep(.20,.68,D.b);
  const nativeFallow=smoothstep(.26,.72,D.a).mul(float(1).sub(nativeWet.mul(.72)));'''
    if s.count(d)!=1:raise ValueError('R22 exact design channels absent')
    s=s.replace(d,'',1)
    s=once(s,'  const reliefAmp=float(.12)',d+'\n  const reliefAmp=float(.12)')
    s=once(s,'const finalN=mix(shapedN,texture(norm,sUV).xyz,stoneWeight);',
        '''// Confine virtual relief to admitted unpainted known current grass.
 const pastureRelief=naturalGate.mul(float(1).sub(woodlandRoots.mul(.65))).mul(float(1).sub(saturatedBank.mul(.62)));
 const reliefN=vec3(clamp(shapedN.x.sub(landSlopeX.mul(pastureRelief).mul(.48)),0,1),clamp(shapedN.y.sub(landSlopeZ.mul(pastureRelief).mul(.48)),0,1),shapedN.z);
 const finalN=mix(reliefN,texture(norm,sUV).xyz,stoneWeight);''')
    s=once(s,'actualR21NativeWetFallowDistricts:true,','actualR22AnalyticTurfSlope:true,actualR22RootAndWetBankReliefGuard:true,actualR22NoTerrainDisplacementOrAddedSampler:true,actualR22LessFinePhotoSpeckle:true,actualR21NativeWetFallowDistricts:true,')
    return s

GROVE=r'''
// Deterministic irregular native tree layout; any shift must pass the exact
// previously admitted occupied mask, including every original source part.
// This is decorative geometry position, never a moved stock or cell.
export function fitR22GroveOffset({matrix,stockId,treeIndex,fits}){
 const h=(Math.imul(stockId+193,1664525)^Math.imul(treeIndex+41,2246822519))>>>0;
 const phase=(h%32749)/32749*Math.PI*2;
 const reach=.08+((h>>>15)%257)/256*.15;
 for(const scale of [1,.5]){
  const dx=Math.cos(phase)*reach*scale,dz=Math.sin(phase)*reach*scale,M=matrix.clone();
  M.elements[12]+=dx;M.elements[14]+=dz;
  if(fits(M))return {matrix:M,dx,dz};
 }
 return {matrix:matrix.clone(),dx:0,dz:0};
}
'''
def woodland(s):
    s=once(s,'const MAX=24,key=',GROVE+'\nconst MAX=24,key=')
    # Separate age and variation before final existing wide/tall fit.
    s=once(s,'const u=out[i],lo=u.o.p[4][0],prior=u.M.clone(),base=u.height;',
        '''const u=out[i],lo=u.o.p[4][0],base=u.height;
      const fit=M=>maskFits(new T.Box3(new T.Vector3(...u.o.p[4][0]),new T.Vector3(...u.o.p[4][1])).applyMatrix4(M),mask,m)&&u.o.pieces.every(piece=>maskFits(piece.box.clone().applyMatrix4(new T.Matrix4().multiplyMatrices(M,piece.matrix)),mask,m));
      const jitter=fitR22GroveOffset({matrix:u.M,stockId:row.id,treeIndex:i,fits:fit});
      u.M=jitter.matrix;u.actualR22VisualRootOffset=[jitter.dx,jitter.dz];const prior=u.M.clone();''')
    s=once(s,'source_sha256:t.o.p[2],triangles:t.o.p[3],matrix:t.M.toArray()',
        'source_sha256:t.o.p[2],triangles:t.o.p[3],matrix:t.M.toArray(),...(t.actualR22VisualRootOffset?{actualR22WithinMaskRootOffset:t.actualR22VisualRootOffset}:{} )')
    # More natural crown directional lighting with restrained emissive.
    s=once(s,'const leafLight=scatter.mul(float(.83).add(top.mul(.30)));',
        '''// R22: canopy base subdued and crown softly backlit, preserving
 // the original source leaf alpha, diffuse map, UV and roughness.
 const shade=smoothstep(.12,.74,drift.mul(.47).add(incidence.mul(.53)));
 const leafLight=scatter.mul(float(.53).add(top.mul(.39))).mul(float(.77).add(shade.mul(.23)));''')
    s=once(s,'const canopyTint=mix(vec3(.64,.98,.66),vec3(...p.tint),top.mul(.72).add(drift.mul(.28)));',
        'const canopyTint=mix(vec3(.58,.81,.53),vec3(...p.tint),top.mul(.78).add(drift.mul(.22)));')
    s=once(s,'actualR20FamilyLeafDaylightAndCoolUnderstory:true,','actualR22CanopyCrownShadowContrast:true,actualR20FamilyLeafDaylightAndCoolUnderstory:true,')
    s=once(s,'actualR12SameFiveTreesMixedAgeSilhouettes:true','actualR12SameFiveTreesMixedAgeSilhouettes:true,actualR22FitCheckedIrregularGroveRoots:true')
    return s

def lode(s):
    # Main rock has a slanted angular cleft, low shoulders and exposed ledges.
    # Preserve native extent and exact triangle count; preserve lode grouping.
    s=once(s,'{x:-.19,z:-.15,rx:.81,rz:.42,h:1.26,n:15,yaw:.33,phase:.82,tilt:[.46,-.24],lean:[.13,-.10]',
        '{x:-.21,z:-.18,rx:.80,rz:.40,h:1.25,n:15,yaw:.24,phase:.82,tilt:[.54,-.18],lean:[.18,-.11]')
    s=once(s,'{x:.48,z:.22,rx:.49,rz:.31,h:.85,n:13,yaw:.55,phase:2.13,tilt:[.42,-.15],lean:[-.13,-.07]',
        '{x:.47,z:.24,rx:.48,rz:.35,h:.93,n:13,yaw:.68,phase:2.13,tilt:[.44,-.22],lean:[-.18,-.09]')
    s=once(s,'{x:-.48,z:.42,rx:.37,rz:.30,h:.57,n:11,yaw:.24,phase:4.10,tilt:[.38,-.19],lean:[.04,-.08]',
        '{x:-.47,z:.41,rx:.36,rz:.29,h:.50,n:11,yaw:-.18,phase:4.10,tilt:[.35,-.19],lean:[.07,-.08]')
    s=once(s,'envelope=[.95,1,.99,.90,.99,.86,.93,.79,.75,.63]',
        'envelope=[.95,1,.94,.84,1,.88,.96,.70,.77,.55]')
    s=once(s,'const shear=1-.18*Math.pow(Math.max(0,Math.cos(a0*2+.5)),6);',
        'const shear=1-.26*Math.pow(Math.max(0,Math.cos(a0*2+.5+s.phase*.31)),5);')
    s=once(s,'const scallop=shear*(1+.018*Math.sin(i*1.7+k*.88+s.phase));',
        '''// Asymmetric cleft descends through the face; the abrupt ledge
    // planes make the specimen read geologic rather than stacked discs.
    const plane=1-.11*Math.pow(Math.max(0,Math.cos(a0*3+s.phase)),4)*Math.sin(t*Math.PI);
    const scallop=shear*plane*(1+.018*Math.sin(i*1.7+k*.88+s.phase));''')
    s=once(s,'actualR18WeatheredAngularFaultPlanes:true,','actualR22AsymmetricCleftAndMineralLedges:true,actualR18WeatheredAngularFaultPlanes:true,')
    return s

def mineral(s):
    s=once(s,'./compatibility-r18-exposed-lode.mjs','./compatibility-r22-exposed-lode.mjs')
    # Same licensed three-texture atlas, original alpha/normal/A-R-M maps.
    # Distinct rock, rust and exposed smoky tool-metal grey across actual facets.
    s=once(s,'const down=.91+.09*Math.max(0,n[1]),side=.95+.05*Math.sin(p[i*3]*5.2+p[i*3+2]*3.7);',
        'const down=.85+.15*Math.max(0,n[1]),side=.92+.08*Math.sin(p[i*3]*5.2+p[i*3+2]*3.7);')
    s=once(s,'[.79*down,.81*down,.78*down]:t===1?[1.13*side,.84*side,.62*side]:[.95*down,1.08*down,1.18*down]',
        '[.74*down,.79*down,.80*down]:t===1?[1.03*side,.85*side,.70*side]:[1.10*down,1.15*down,1.23*down]')
    s=once(s,'actualR18AngularFaultPlanes:true,','actualR22AsymmetricCleftAndMineralLedges:true,actualR22MutedOxideAndCoolMetalFaceColors:true,actualR18AngularFaultPlanes:true,')
    return s

def resources(s):
    return once(s,'./compatibility-r18-mineral-atlas.mjs','./compatibility-r22-mineral-atlas.mjs')

def overlay(p):
    d=Path(p)/'runtime'
    return {
        'runtime/compatibility-r22-woodland-cached.mjs':woodland((d/'compatibility-r20-woodland-cached.mjs').read_text()).encode(),
        'runtime/compatibility-r22-exposed-lode.mjs':lode((d/'compatibility-r18-exposed-lode.mjs').read_text()).encode(),
        'runtime/compatibility-r22-mineral-atlas.mjs':mineral((d/'compatibility-r18-mineral-atlas.mjs').read_text()).encode(),
        'runtime/compatibility-r22-resource-pilot.mjs':resources((d/'compatibility-r18-resource-pilot.mjs').read_text()).encode()
    }
