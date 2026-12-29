"""R24 native grove ecology; exact native stock mask, no new resource or geometry.
Stagger crown positions/yaw through original source full bounds + per-piece checks;
layer species-specific stand height and actual-tree-cast contact field.
"""
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1:raise ValueError('R24 woodland source mismatch '+repr(a[:110])+' count='+str(s.count(a)))
    return s.replace(a,b,1)

def transform_scene(s):
    return once(s,'./compatibility-r22-woodland-cached.mjs','./compatibility-r24-woodland-cached.mjs')

def transform_terrain(s):
    s=once(s,'./compatibility-forest-floor-r20.mjs','./compatibility-forest-floor-r24.mjs')
    s=once(s,'const fernMoss=tone.mul(vec3(.58,.86,.51));','const fernMoss=tone.mul(vec3(.54,.80,.47));')
    s=once(s,'const rootHumus=mix(litter.mul(vec3(.64,.67,.57)),litter.mul(vec3(1.10,.99,.76)),decomposed);','const rootHumus=mix(litter.mul(vec3(.54,.60,.48)),litter.mul(vec3(.99,.92,.71)),decomposed);')
    s=once(s,'tone=tone.mul(float(1).sub(woodlandShade.mul(.26).mul(dapple)));','''// R24: stronger but bounded localized actual crown contact, not a painted stock circle.
  tone=tone.mul(float(1).sub(woodlandShade.mul(.36).mul(dapple))).mul(float(1).sub(rootCov.mul(.12)));''')
    s=once(s,'woodlandShade.mul(.11).add(woodlandRoots.mul(.06))','woodlandShade.mul(.17).add(woodlandRoots.mul(.10))')
    return once(s,'actualR23IrregularForestFloorLitter:true,','actualR24LayeredActualGroveContact:true,actualR23IrregularForestFloorLitter:true,')

# This starts from one already admitted actual source tree transform. Rotate only
# the existing upright X/Z basis and move its visual root; never change native objects.
GROVE = '''export function fitR24GroveStructure({matrix,stockId,treeIndex,fits}){
 const h=(Math.imul(stockId+719,1664525)^Math.imul(treeIndex+149,2246822519))>>>0;
 const angle=(h%65521)/65521*Math.PI*2,reach=.18+((h>>>16)%241)/240*.23;
 const yaw=((h>>>8)%121-60)*Math.PI/180;
 for(const [amount,turn] of [[1,1],[.72,1],[.48,.66],[.26,.33],[0,1],[.48,0],[0,0]]){
  const M=matrix.clone(),q=M.elements,old=matrix.elements,c=Math.cos(yaw*turn),s=Math.sin(yaw*turn);
  // World-vertical rotation around exactly the existing visual tree root.
  q[0]=old[0]*c+old[2]*s;q[2]=old[2]*c-old[0]*s;
  q[8]=old[8]*c+old[10]*s;q[10]=old[10]*c-old[8]*s;
  const dx=Math.cos(angle)*reach*amount,dz=Math.sin(angle)*reach*amount;
  q[12]+=dx;q[14]+=dz;
  if(fits(M))return {matrix:M,dx,dz,yaw:yaw*turn};
 }
 return {matrix:matrix.clone(),dx:0,dz:0,yaw:0};
}
// Stronger layered stand structure, with a dominant specimen and understory
// rather than five uniformly enlarged tree models. Same source count.
export function r24StandMorphology(kind,base,age,index,dominant){
 const upper=index===dominant,under=index===4&&!upper;
 const vertical=upper?(kind==='spruce'?1.48:1.43):
   under?1.015+age*.13:
   kind==='spruce'?1.16+age*.27:
   kind==='pine'?1.10+age*.24:1.06+age*.23;
 const width=kind==='beech'?(upper?1.20:under?1.04:1.12+age*.08):
   kind==='pine'?(upper?1.16:under?1.02:1.08+age*.06):1.03+age*.04;
 return {vertical:Math.min(1.48,Math.max(1.005,vertical)),horizontal:Math.min(1.20,Math.max(1,width))};
}'''

def woodland(s):
    # Keep existing helper available; introduce R24 layout helper for actual mature stands.
    s=once(s,'const MAX=24,key=',GROVE+'\n\nconst MAX=24,key=')
    s=once(s,"const tall=out.reduce((j,u,i)=>u.kind==='spruce'&&(j<0||u.height>out[j].height)?i:j,-1);",
      """// Deterministic native stock ID picks a different dominant tree, while
    // preserving original source recipes and occupied masks.
    const tall=out.reduce((j,u,i)=>i===4?j:j<0||u.height+(u.kind==='spruce'?.25:0)+((row.id+i*3)%7)*.13>out[j].height+(out[j].kind==='spruce'?.25:0)+((row.id+j*3)%7)*.13?i:j,-1);""")
    s=once(s,'const jitter=fitR22GroveOffset({matrix:u.M,stockId:row.id,treeIndex:i,fits:fit});',
      'const jitter=fitR24GroveStructure({matrix:u.M,stockId:row.id,treeIndex:i,fits:fit});')
    s=once(s,'u.M=jitter.matrix;u.actualR22VisualRootOffset=[jitter.dx,jitter.dz];const prior=u.M.clone();',
      'u.M=jitter.matrix;u.actualR22VisualRootOffset=[jitter.dx,jitter.dz];u.actualR24RootYaw=jitter.yaw;const prior=u.M.clone();')
    s=once(s,"const baseF=u.kind==='spruce'?(i===tall?1.48:1.27):u.kind==='pine'?(base>=3.8?1.28:1.08):(base>=4.?1.12:1.04);","")
    s=once(s,'const f=Math.max(1.005,Math.min(1.48,baseF*(.86+.27*age)));',
      'const morphology=r24StandMorphology(u.kind,base,age,i,tall),f=morphology.vertical;')
    s=once(s,"const baseWidth=u.kind==='beech'?(base>=4.?1.20:1.13):u.kind==='pine'?(base>=3.8?1.13:1.06):1.02;\n      const horizontal=Math.min(1.20,1+(baseWidth-1)*(.78+.40*age));",
      'const horizontal=morphology.horizontal;')
    s=once(s,'actualR22WithinMaskRootOffset:t.actualR22VisualRootOffset}:{} )','actualR22WithinMaskRootOffset:t.actualR22VisualRootOffset,actualR24FitCheckedRootYaw:t.actualR24RootYaw}:{} )')
    s=once(s,'actualR22FitCheckedIrregularGroveRoots:true','actualR22FitCheckedIrregularGroveRoots:true,actualR24DominantAndUnderstoryAgeStructure:true,actualR24FitCheckedRootAndYawVariation:true')
    # Mixed foliage still uses original PBR map, alpha, normal and same draw.
    s=once(s,'const canopyTint=mix(vec3(.58,.81,.53),vec3(...p.tint),top.mul(.78).add(drift.mul(.22)));',
      'const canopyTint=mix(vec3(.48,.72,.47),vec3(...p.tint),top.mul(.86).add(drift.mul(.14)));')
    s=once(s,'const leafLight=scatter.mul(float(.53).add(top.mul(.39))).mul(float(.77).add(shade.mul(.23)));',
      'const leafLight=scatter.mul(float(.42).add(top.mul(.48))).mul(float(.72).add(shade.mul(.28)));')
    return once(s,'actualR22CanopyCrownShadowContrast:true,','actualR24DeepCrownInteriorAndBrightTips:true,actualR22CanopyCrownShadowContrast:true,')

def floor(s):
    s=once(s,'const shade=(1-smooth(.18,1.96,c+wind))*.78;\n  const roots=(1-smooth(.12,1.08,tr+wind*.48))*.94;\n  const fall=(1-smooth(.28,2.17,c-wind*1.80))*.86;\n  const litter=Math.max(fall,roots*.91);',
      '''// Physical canopy ellipse of actual species and confirmed transform,
  // with a modest directional shadow-contact drift away from existing sun.
  // It remains only a bounded decorative occlusion proxy, never the actual light shadow.
  const shift=Math.min(.44,a.height*.075),ox=dx-.82*shift,oz=dz+.56*shift;
  const su=(ox*M[0]+oz*M[2])/(sx*sx),sv=(ox*M[8]+oz*M[10])/(sz*sz);
  const sc=Math.hypot((su-cx)/rx,(sv-cz)/rz);
  const leaf=a.species==='beech',pine=a.species==='pine';
  const shade=(1-smooth(.20,leaf?1.89:pine?1.72:1.56,sc+wind*.67))*(leaf?.88:.80);
  const roots=(1-smooth(.10,leaf?1.10:pine?.88:.74,tr+wind*.30))*.97;
  const fall=(1-smooth(.28,leaf?2.10:pine?1.83:1.66,c-wind*1.45))*(leaf?.90:.76);
  const litter=Math.max(fall,roots*.92);''')
    # Layer overlapping crowns via bounded transmittance combination, not additive darkening.
    s=once(s,'shade=Math.max(shade,value[1]);','shade=1-(1-shade)*(1-value[1]);')
    return once(s,'actualR20OrganicWarmLitterDrift:true,','actualR24SourceSpeciesDirectionalCrownContact:true,actualR24BoundedLayeredCanopyOverlap:true,actualR24SpeciesSpecificRootCollars:true,actualR20OrganicWarmLitterDrift:true,')

def overlay(p):
    d=Path(p)/'runtime'
    return {'runtime/compatibility-r24-woodland-cached.mjs':woodland((d/'compatibility-r22-woodland-cached.mjs').read_text()).encode(),
        'runtime/compatibility-forest-floor-r24.mjs':floor((d/'compatibility-forest-floor-r20.mjs').read_text()).encode()}
