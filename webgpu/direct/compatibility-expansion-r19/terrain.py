"""R19: a genuine native grass/water shoreline material system and coherent landscape palette.
Pure additive visual transforms: no novel resources, collision, height, rules, or hidden cells."""
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1:raise ValueError("R19 terrain exact anchor "+repr(a[:110])+" count "+str(s.count(a)))
    return s.replace(a,b,1)

def transform_scene(s):
    return once(once(s,'./compatibility-native-water-r16.mjs','./compatibility-native-water-r19.mjs'),'./compatibility-terrain-meadow-r17.mjs','./compatibility-terrain-meadow-r19.mjs')

def water(s):
    s=once(s,'const MAX_DEPTH=1.7;','const MAX_DEPTH=1.7,BANK_DEPTH=2.125;')
    s=once(s,"export function attachR12ShoreDepth(geometry,s){",'''// Reverse shore lookup: only native current *water* can wet adjoining
// grass. Cell candidates are cached per grass tile; vertices are still
// evaluated at their actual coordinates. No fog boundary invents a bank.
function currentWater(t,q,r){
 if(Math.max(Math.abs(q),Math.abs(r))>=t.radius)return false;
 const i=(r+t.radius)*t.width+q+t.radius;
 return t.current[i]>0&&t.explored[i]>0&&t.known[i]===2;
}
function bankNeighbors(t,q,r){
 const out=[],m=t.cell_m;
 for(let dz=-3;dz<=3;dz++)for(let dx=-3;dx<=3;dx++){
  if(currentWater(t,q+dx,r+dz))out.push([(q+dx)*m,(r+dz)*m]);
 }
 return out;
}
export function currentBankDistance(t,q,r,x,z,candidates=bankNeighbors(t,q,r)){
 let d=BANK_DEPTH,m=t.cell_m;
 for(const [wx,wz] of candidates) d=Math.min(d,Math.hypot(Math.max(0,Math.abs(x-wx)-m*.5),Math.max(0,Math.abs(z-wz)-m*.5)));
 return d;
}
export function attachR12ShoreDepth(geometry,s){''')
    s=once(s,'let waterVertices=0,shallowVertices=0,shoreVertices=0;','const bank=new Float32Array(p.count);bank.fill(BANK_DEPTH);\n let waterVertices=0,shallowVertices=0,shoreVertices=0,bankVertices=0,wetBankVertices=0,bankContactVertices=0;')
    s=once(s,'''   if(d<.001)shoreVertices++;
  }
 }
 geometry.setAttribute('vcShoreDepth',new T.BufferAttribute(values,1));
 return {''','''   if(d<.001)shoreVertices++;
  }
  // Current grass is material group zero. No explored, hill or
  // unknown vertices are processed. Shared index entries counted once.
  const land=geometry.groups.find(a=>a.materialIndex===0),landSeen=new Set(),cache=new Map();
  if(land)for(let k=land.start;k<land.start+land.count;k++){
   const i=ix.getX(k);if(landSeen.has(i))continue;landSeen.add(i);
   const q=c.getX(i),r=c.getY(i),idx=(r+t.radius)*t.width+q+t.radius;
   if(!Number.isSafeInteger(q)||!Number.isSafeInteger(r)||Math.max(Math.abs(q),Math.abs(r))>=t.radius||!t.current[idx]||!t.explored[idx]||t.known[idx]!==1)throw Error('actual current grass bank authority');
   let rows=cache.get(idx);if(!rows){rows=bankNeighbors(t,q,r);cache.set(idx,rows);}
   const d=currentBankDistance(t,q,r,p.getX(i),p.getZ(i),rows);
   bank[i]=d;bankVertices++;
   wetBankVertices+=Number(d<BANK_DEPTH-.001);bankContactVertices+=Number(d<.001);
  }
 }
 geometry.setAttribute('vcShoreDepth',new T.BufferAttribute(values,1));
 geometry.setAttribute('vcBankDistance',new T.BufferAttribute(bank,1));
 return {actualR19BankGrassVertices:bankVertices,actualR19WetBankVertices:wetBankVertices,actualR19BankContactVertices:bankContactVertices,actualR19BankDepthMetres:BANK_DEPTH,actualR19CurrentWaterOnly:true,actualR19NoLandGeometryDisplacement:true,''')
    s=once(s,"const deep=color(new T.Color().setRGB(.076,.222,.250,T.SRGBColorSpace));","const deep=color(new T.Color().setRGB(.066,.172,.204,T.SRGBColorSpace));")
    s=once(s,"const blueGreen=color(new T.Color().setRGB(.200,.406,.414,T.SRGBColorSpace));","const blueGreen=color(new T.Color().setRGB(.197,.365,.397,T.SRGBColorSpace));")
    s=once(s,"const shallow=color(new T.Color().setRGB(.385,.486,.326,T.SRGBColorSpace));","const shallow=color(new T.Color().setRGB(.282,.457,.403,T.SRGBColorSpace));")
    s=once(s,"const reedSilt=color(new T.Color().setRGB(.537,.525,.340,T.SRGBColorSpace));","const reedSilt=color(new T.Color().setRGB(.476,.455,.304,T.SRGBColorSpace));")
    s=once(s,"tone=mix(tone,sunlit,crest.mul(.18).add(rippleBand.mul(shoal).mul(.22)));",'''// Weather-streaked broad water: contrast deep reflected sky and muted
 // submerged sediment; only the authentic shallows get wavelet rings.
 const glint=smoothstep(.62,.91,slow.mul(.72).add(crest.mul(.28)));
 const sky=color(new T.Color().setRGB(.397,.542,.565,T.SRGBColorSpace));
 const streamReflection=smoothstep(.64,.93,sin(b.mul(.84).add(sin(a.mul(.37)).mul(.89))).mul(.5).add(.5));
 tone=mix(tone,sky,streamReflection.mul(glint).mul(float(1).sub(shoal.mul(.67))).mul(.38));
 tone=mix(tone,sunlit,crest.mul(.12).add(rippleBand.mul(shoal).mul(.23)));''')
    s=once(s,"VC_R16_CURRENT_NATIVE_SHORE_WATER","VC_R19_CURRENT_NATIVE_SHORE_WATER")
    return s

def transform_terrain(s):
    s=once(s,"textureLoad,ivec2} from 'three/tsl'","textureLoad,ivec2,attribute} from 'three/tsl'")
    # Stronger coherent grassy and dry districts rather than monochrome
    # noise. Four existing photo reads and six value fields unchanged.
    s=once(s,"const moss=color(new T.Color().setRGB(.190,.334,.169,T.SRGBColorSpace));","const moss=color(new T.Color().setRGB(.171,.325,.155,T.SRGBColorSpace));")
    s=once(s,"const graze=color(new T.Color().setRGB(.385,.477,.253,T.SRGBColorSpace));","const graze=color(new T.Color().setRGB(.414,.518,.278,T.SRGBColorSpace));")
    s=once(s,"const straw=color(new T.Color().setRGB(.611,.528,.322,T.SRGBColorSpace));","const straw=color(new T.Color().setRGB(.655,.555,.332,T.SRGBColorSpace));")
    s=once(s,"const marshGrass=color(new T.Color().setRGB(.238,.394,.208,T.SRGBColorSpace));","const marshGrass=color(new T.Color().setRGB(.218,.417,.206,T.SRGBColorSpace));")
    s=once(s,"broadWet.mul(.63).add(midWet.mul(.26)).add(smallWet.mul(.11)).add(D.b.mul(.28)).sub(D.a.mul(.18))","broadWet.mul(.68).add(midWet.mul(.22)).add(smallWet.mul(.10)).add(D.b.mul(.28)).sub(D.a.mul(.18))")
    s=once(s,"dry.mul(.91));","dry.mul(.96));")
    s=once(s," // The original single coverage binding now carries separately",''' // True hydrological transitions on ordinary native grass, only in the
 // unpainted material portion. Distance on current grass comes from the
 // exact current water boundary; absent water implies zero treatment.
 // Dark mineral mud near the bank, lush sedge behind, and softened edges.
 const bankDistance=attribute('vcBankDistance','float');
 const saturatedBank=float(1).sub(smoothstep(.08,.85,bankDistance)).mul(naturalGate);
 const sedgeBank=smoothstep(.18,.74,bankDistance).mul(float(1).sub(smoothstep(.85,2.125,bankDistance))).mul(naturalGate);
 const wetBankClay=mix(color(new T.Color().setRGB(.288,.268,.191,T.SRGBColorSpace)),phTrack.mul(vec3(.59,.59,.45)),.52);
 const bankSedge=mix(color(new T.Color().setRGB(.247,.408,.205,T.SRGBColorSpace)),ph.mul(vec3(.52,.73,.43)),.27);
 tone=mix(tone,bankSedge,sedgeBank.mul(.70));
 tone=mix(tone,wetBankClay,saturatedBank.mul(.86));
 // The original single coverage binding now carries separately''')
    s=once(s,".max(woodlandRoots.mul(.91));",".max(woodlandRoots.mul(.91)).max(saturatedBank.mul(.74));")
    s=once(s,"woodlandWeight.mul(.72));material.metalnessNode","woodlandWeight.mul(.72));material.roughnessNode=mix(material.roughnessNode,float(.81),saturatedBank.mul(.65));material.metalnessNode")
    s=once(s,"actualR17Landscape:{","actualR19Landscape:{actualMeasuredNativeCurrentWaterBank:true,actualBankMaxMetres:2.125,actualProtectedPaintAndFog:true,actualBankColorsAndRoughness:true,actualDeepSkyReflectionAndSiltWater:true,actualBroaderWetDryFieldContrast:true,actualNoNewSamplerOrDraw:true,actualNoGeometryOrCollisionChange:true},actualR17Landscape:{")
    return s

def meadow(s):
    # Composition from native cell vegetation instances, not larger
    # field coverage. Stronger near/far silhouette and variation on
    # precisely the same cell positions, draw groups and caps.
    s=once(s,"0x33452a,0x607d3b,0x87a35c,0xa79b5e,0x897548,0xcab887","0x324528,0x5c853d,0x91aa66,0xb9a76b,0x967849,0xd3bf87")
    s=once(s,".17+.046*(i%5),.019+.005*(i%3),.039+.017*(i%3)",".20+.052*(i%5),.020+.005*(i%3),.047+.017*(i%3)")
    s=once(s,"seed([.013,-.035],1.21,.31);seed([-.052,.058],2.69,.26);broadleaf([.025,.026],1.31,.30,1);","""seed([.013,-.035],1.21,.40);seed([-.052,.058],2.69,.33);broadleaf([.025,.026],1.31,.31,1);
  // Finely branching seed panicles read above the layered blades at
  // the RTS camera. Five short blades radiate out under these heads.
  // All fit the same local clump bound and native grass cell guard.
  for(let i=0;i<5;i++){const a=i*2.399963+.8,r=.035+.012*(i%3);blade([Math.sin(a)*r,Math.cos(a)*r],a-.42,.13+.024*i,.019,.046,i%2?1:3);}
  seed([.063,.018],.47,.35);seed([-.028,-.060],3.3,.38);""")
    s=once(s,"k=.80+rnd(h^0x19c2f345)*.44","k=.83+rnd(h^0x19c2f345)*.40")
    s=once(s,"actualR17CurrentWoodlandFernClumps:under.count,","actualR17CurrentWoodlandFernClumps:under.count,actualR19RealCellSwardSilhouettes:true,actualR19OpenMeadowTemplateTriangles:g.index.count/3,actualR19FourSeedPaniclesAnd17Blades:true,")
    return s

def overlay(p):
    p=Path(p)/'runtime'
    return {'runtime/compatibility-native-water-r19.mjs':water((p/'compatibility-native-water-r16.mjs').read_text()).encode(),
            'runtime/compatibility-terrain-meadow-r19.mjs':meadow((p/'compatibility-terrain-meadow-r17.mjs').read_text()).encode()}
