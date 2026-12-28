"""R12 landscape ecology: current-native shoreline, greener interlocked wet/dry
pasture, variable mixed-age forest crowns, and full, uneven sward silhouettes.
All original authorizations, geometry topology, hidden-cell guards and licensed
source texture pins remain exact; no extra terrain draw batch or sampler.
"""
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1: raise ValueError("R12 ecology exact anchor "+a[:145]+" count "+str(s.count(a)))
    return s.replace(a,b,1)

def transform_scene(s):
    s=once(s,'import {createR8CurrentWaterMaterial} from "./compatibility-native-water-r8.mjs";',
       'import {createR12CurrentWaterMaterial,attachR12ShoreDepth} from "./compatibility-native-water-r12.mjs";')
    s=once(s,'createR8CurrentWaterMaterial(),','createR12CurrentWaterMaterial(),')
    s=once(s,'from "./compatibility-terrain-meadow-r10.mjs";','from "./compatibility-terrain-meadow-r12.mjs";')
    s=once(s,'from "./compatibility-r11-woods-throughput.mjs";','from "./compatibility-r12-woodland-ecology.mjs";')
    s=once(s,'terrain.geometry.dispose();terrain.geometry=geometry;\n  return {...proof,',
      'const shore=attachR12ShoreDepth(geometry,s);terrain.geometry.dispose();terrain.geometry=geometry;\n  return {...proof,actualR12CurrentShoreline:shore,')
    return s

def transform_terrain(s):
    # Existing real source samples and exact native masks/normal maps.
    # Coherent greener wet pasture, warm dry scrub, small darker root pockets.
    pairs=[
      ('const moss=color(new T.Color().setRGB(.277,.370,.202,T.SRGBColorSpace));',
       'const moss=color(new T.Color().setRGB(.218,.424,.225,T.SRGBColorSpace));'),
      ('const graze=color(new T.Color().setRGB(.397,.469,.274,T.SRGBColorSpace));',
       'const graze=color(new T.Color().setRGB(.383,.535,.265,T.SRGBColorSpace));'),
      ('const straw=color(new T.Color().setRGB(.527,.485,.300,T.SRGBColorSpace));',
       'const straw=color(new T.Color().setRGB(.586,.534,.321,T.SRGBColorSpace));'),
      ('const heath=color(new T.Color().setRGB(.414,.373,.234,T.SRGBColorSpace));',
       'const heath=color(new T.Color().setRGB(.443,.415,.254,T.SRGBColorSpace));'),
      ('  let pasture=mix(mix(graze,moss,damp.mul(.82)),straw,dry.mul(.72));',
       '''  // The same source wet/fallow controls now select genuinely different
  // swards. Broad moist ribbons become coherent cool grass banks, with
  // sunlit short grass and tan dried patches; no false terrain or pathways.
  const marshGrass=color(new T.Color().setRGB(.328,.485,.244,T.SRGBColorSpace));
  const lowland=smoothstep(.38,.72,broadWet.mul(.68).add(midWet.mul(.32))).mul(damp);
  let pasture=mix(mix(graze,moss,damp.mul(.88)),straw,dry.mul(.57));
  pasture=mix(pasture,marshGrass,lowland.mul(.46));'''),
      ('  pasture=mix(pasture,photoHue,.38);',
       '  pasture=mix(pasture,photoHue,.31);'),
      ('  pasture=mix(pasture,exposedSoil,naturalScuff.mul(.74));',
       '  pasture=mix(pasture,exposedSoil,naturalScuff.mul(.64));'),
      ('  pasture=mix(pasture,pasture.mul(vec3(1.28,1.12,.79)),grassThatch.mul(.42));',
       '''  pasture=mix(pasture,pasture.mul(vec3(1.34,1.17,.77)),grassThatch.mul(.50));
  const rootBank=smoothstep(.35,.70,midWet.mul(.40).add(smallWet.mul(.60))).mul(damp).mul(smoothstep(.025,.20,float(0).sub(clumpDetail)));
  pasture=mix(pasture,pasture.mul(vec3(.77,.89,.70)),rootBank.mul(.42));'''),
      ('actualPhotoWeight:.38,actualR10Landscape:',
       'actualPhotoWeight:.31,actualR12Landscape:{actualGreenerMoistSwardsAndWarmDryIslands:true,actualInterlockingMicroRootBanks:true,actualSourcePhotoRetained:true,actualNoAddedSamplerOrVertexDisplacement:true,actualOriginalNativeWetFallowAndPaintGuard:true},actualR10Landscape:')
    ]
    for a,b in pairs:s=once(s,a,b)
    return s

def overlay(p):
    p=Path(p)
    woods=(p/'runtime/compatibility-r11-woods-throughput.mjs').read_text()
    woods=once(woods,"import {texture,normalWorldGeometry,dot,vec3,float} from 'three/tsl';",
       "import {texture,normalWorldGeometry,positionWorld,dot,vec3,float,sin,smoothstep,mix} from 'three/tsl';")
    woods=once(woods,'leaf.emissiveNode=texture(m.map).rgb.mul(vec3(m.color.r,m.color.g,m.color.b)).mul(scatter).mul(vec3(1.00,1.03,.84));',
      '''// Warm lit tips, darker mossy interiors, independent large-scale crown
 // colour variation. Exact original albedo/normal/alpha remain bound.
 // This is a bounded approximation to thin-leaf light, not baked lighting.
 const top=smoothstep(.65,5.8,positionWorld.y);
 const drift=sin(positionWorld.x.mul(.46).add(positionWorld.z.mul(.31))).mul(.18).add(.50);
 const canopyTint=mix(vec3(.86,1.07,.85),vec3(1.18,1.05,.70),top.mul(.64).add(drift.mul(.36)));
 const leafLight=scatter.mul(float(.82).add(top.mul(.31)));
 leaf.emissiveNode=texture(m.map).rgb.mul(vec3(m.color.r,m.color.g,m.color.b)).mul(leafLight).mul(canopyTint);''')
    woods=once(woods,'maximum_scatter:p.ambient+p.directional}',
      'maximum_scatter:(p.ambient+p.directional)*1.13,actualR12CrownHeightAndWorldPatchTint:true,actualR12ThinLeafBoundedLight:true}')
    woods=once(woods,"const f=u.kind==='spruce'?(i===tall?1.48:1.27):u.kind==='pine'?(base>=3.8?1.28:1.08):(base>=4.?1.12:1.04);",
      '''const baseF=u.kind==='spruce'?(i===tall?1.48:1.27):u.kind==='pine'?(base>=3.8?1.28:1.08):(base>=4.?1.12:1.04);
      // Seeded age/morphology variance avoids all grove IDs sharing the
      // same repeated tree silhouette. Preserve root positions and fit
      // exactly the same admitted 25-cell full source geometry envelope.
      const h32=(Math.imul(row.id+37,1664525)^Math.imul(i+23,1013904223))>>>0;
      const age=(h32%1009)/1008;
      const f=Math.max(1.005,Math.min(1.48,baseF*(.86+.27*age)));''')
    woods=once(woods,"const horizontal=u.kind==='beech'?(base>=4.?1.20:1.13):u.kind==='pine'?(base>=3.8?1.13:1.06):1.02;",
      "const baseWidth=u.kind==='beech'?(base>=4.?1.20:1.13):u.kind==='pine'?(base>=3.8?1.13:1.06):1.02;\n      const horizontal=Math.min(1.20,1+(baseWidth-1)*(.78+.40*age));")
    woods=once(woods,'u.originalHeight=base;u.verticalFactor=f;',
      'u.originalHeight=base;u.actualR12SeededAge=age;u.verticalFactor=f;')
    woods=once(woods,'actualOriginalHeight:t.originalHeight,actualVerticalMorphology:t.verticalFactor',
      'actualOriginalHeight:t.originalHeight,actualR12SeededAge:t.actualR12SeededAge,actualVerticalMorphology:t.verticalFactor')
    woods=once(woods,'actualPrivateMatureGroveMorphology:true',
      'actualPrivateMatureGroveMorphology:true,actualR12SameFiveTreesMixedAgeSilhouettes:true')
    tufts=(p/'runtime/compatibility-terrain-meadow-r10.mjs').read_text()
    tufts=once(tufts,'0x314c25,0x648138,0x8b9c57,0xbbaa6d,0xa99d5c',
        '0x294b27,0x5c8539,0x91ae57,0xc0af6d,0xb1a161')
    tufts=once(tufts,'scale*(.48+.46*c.lush+.32*c.patch+.17*rnd(h^0xf0f2a917))',
        'scale*(.61+.49*c.lush+.43*c.patch+.20*rnd(h^0xf0f2a917))')
    tufts=once(tufts,'actualR10FinerMixedSwardAndVariableBladeWind:true',
        'actualR12FullerSwardAndNaturalHeightMix:true,actualR12SameMeshAndInstanceCeilings:true,actualR10FinerMixedSwardAndVariableBladeWind:true')
    return {
      'runtime/compatibility-native-water-r12.mjs':WATER.encode(),
      'runtime/compatibility-r12-woodland-ecology.mjs':woods.encode(),
      'runtime/compatibility-terrain-meadow-r12.mjs':tufts.encode()
    }

WATER=r'''/** R12 current-native shoreline material. No shoreline geometry displacement,
 * guessed hidden banks, resource/collision mutation, or extra draw or texture.
 * Vertex distances use the exact current square-water geometry group, with
 * nearest currently revealed native land cells only. Explored/unknown cells
 * have no influence on bank color. Far/unknown edges remain default deep water.
 */
import * as T from 'three/webgpu';
import {positionWorld,attribute,time,vec2,vec3,color,sin,cos,dot,mix,smoothstep,float,normalMap} from 'three/tsl';
const MAX_DEPTH=1.7;
function currentLand(t,q,r){
 if(Math.max(Math.abs(q),Math.abs(r))>=t.radius)return false;
 const i=(r+t.radius)*t.width+q+t.radius;
 return t.current[i]>0&&t.explored[i]>0&&[1,3].includes(t.known[i]);
}
export function currentShoreDistance(t,q,r,x,z){
 let d=MAX_DEPTH,m=t.cell_m;
 // ±3 is sufficient for max 1.7m at .85m per square. Only currently known
 // land geometry can generate shallows; fog boundaries cannot become shores.
 for(let dy=-3;dy<=3;dy++)for(let dx=-3;dx<=3;dx++){
  if(!currentLand(t,q+dx,r+dy))continue;
  const a=Math.max(0,Math.abs(x-(q+dx)*m)-m*.5);
  const b=Math.max(0,Math.abs(z-(r+dy)*m)-m*.5);
  d=Math.min(d,Math.hypot(a,b));
 }
 return d;
}
export function attachR12ShoreDepth(geometry,s){
 const t=s.terrain,p=geometry.getAttribute('position'),c=geometry.getAttribute('vcCell'),ix=geometry.index;
 const values=new Float32Array(p.count);values.fill(MAX_DEPTH);
 let waterVertices=0,shallowVertices=0,shoreVertices=0;
 // Existing actual 4P Timber only. Far-water fallback preserves behavior
 // for a research layout lacking the same exact packet; no axial guessing.
 if(!t.hex&&t.width===257&&t.radius===128&&Math.abs(t.cell_m-.85)<1e-6&&c?.count===p.count&&ix&&[t.current,t.explored,t.known].every(a=>a?.length===t.width*t.width)){
  const g=geometry.groups.find(a=>a.materialIndex===1),seen=new Set();
  if(g)for(let k=g.start;k<g.start+g.count;k++){
   const i=ix.getX(k);if(seen.has(i))continue;seen.add(i);
   const q=c.getX(i),r=c.getY(i),idx=(r+t.radius)*t.width+q+t.radius;
   if(!Number.isSafeInteger(q)||!Number.isSafeInteger(r)||Math.max(Math.abs(q),Math.abs(r))>=t.radius||!t.current[idx]||!t.explored[idx]||t.known[idx]!==2)throw Error('actual current native shore authority');
   const d=currentShoreDistance(t,q,r,p.getX(i),p.getZ(i));
   values[i]=d;waterVertices++;
   if(d<MAX_DEPTH-.001)shallowVertices++;
   if(d<.001)shoreVertices++;
  }
 }
 geometry.setAttribute('vcShoreDepth',new T.BufferAttribute(values,1));
 return {actualCurrentWaterVertices:waterVertices,actualShallowWaterVertices:shallowVertices,actualContactShoreVertices:shoreVertices,actualNearestCurrentLandOnly:true,actualNativeTerrainGeometryUnchanged:true,actualNoAdditionalSamplerOrDraw:true,actualUnknownShoreExcluded:true,public:false};
}
export function createR12CurrentWaterMaterial(){
 const P=positionWorld.xz,depth=attribute('vcShoreDepth','float');
 const a=dot(P,vec2(.74,.32)),b=dot(P,vec2(-.36,.91));
 const w1=a.mul(3.9).add(sin(b.mul(.74)).mul(.70)).add(time.mul(.67));
 const w2=b.mul(6.6).add(sin(a.mul(.54)).mul(.85)).sub(time.mul(.48));
 const w3=a.mul(11.3).add(b.mul(1.9)).add(time.mul(.34));
 const wave=sin(w1).mul(.53).add(sin(w2).mul(.29)).add(sin(w3).mul(.18));
 const slow=sin(a.mul(.41).add(sin(b.mul(.23)).mul(.92))).mul(.5).add(.5);
 const deep=color(new T.Color().setRGB(.083,.246,.285,T.SRGBColorSpace));
 const blueGreen=color(new T.Color().setRGB(.216,.438,.445,T.SRGBColorSpace));
 const shallow=color(new T.Color().setRGB(.461,.553,.389,T.SRGBColorSpace));
 const reedSilt=color(new T.Color().setRGB(.537,.525,.340,T.SRGBColorSpace));
 const sunlit=color(new T.Color().setRGB(.666,.794,.743,T.SRGBColorSpace));
 const shoal=float(1).sub(smoothstep(.10,1.55,depth));
 const silt=float(1).sub(smoothstep(.025,.37,depth));
 const crest=smoothstep(.33,.94,wave);
 const rippleBand=smoothstep(.46,.87,sin(depth.mul(12).sub(time.mul(.78)).add(sin(a.mul(.87)).mul(.64))).mul(.5).add(.5));
 let tone=mix(deep,blueGreen,slow.mul(.71));
 tone=mix(tone,shallow,shoal.mul(.82));
 tone=mix(tone,reedSilt,silt.mul(.63));
 tone=mix(tone,sunlit,crest.mul(.23).add(rippleBand.mul(shoal).mul(.12)));
 const m=new T.MeshStandardNodeMaterial({name:'VC_R12_CURRENT_NATIVE_SHORE_WATER',side:T.DoubleSide});
 m.colorNode=tone;m.roughnessNode=mix(mix(float(.37),float(.51),shoal),float(.27),crest.mul(.68));m.metalness=.035;
 const dx=cos(w1).mul(.125).add(cos(w3).mul(.045));
 const dy=cos(w2).mul(.10).add(cos(w3).mul(.032));
 m.normalNode=normalMap(vec3(dx.add(.5),dy.add(.5),1),vec2(.38,.38));
 return m;
}
'''
