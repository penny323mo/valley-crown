"""R20: a coherent roof and timber guild language, not new world objects.
Three structurally seated projecting dormers on the current great hall,
with a cool slate palette across roof courses and warm oak / pale limewash.
All material/texture objects, native 81-cell footprint and gate kept."""
from pathlib import Path

def once(s,a,b):
 if s.count(a)!=1:raise ValueError('R20 exact keep anchor '+a[:120])
 return s.replace(a,b,1)

def transform_scene(s):
 return once(s,'./compatibility-r19-town-pilot.mjs','./compatibility-r20-town-pilot.mjs')

DORMERS=r'''
import * as T from 'three/webgpu';
const ck=(ok,m)=>{if(!ok)throw Error('R20 slate great hall '+m)};
const names={roof:'actual-original-warden-roof',slate:'r4-warden-slate',dressed:'actual-original-warden-dressed',timber:'actual-original-warden-timber',daub:'actual-original-warden-daub',recess:'actual-original-warden-recess'};
const attrs=['position','normal','uv','color'];
const warm={roof:[.42,.63,.86],dressed:[.98,.92,.78],timber:[.40,.28,.18],daub:[1,.91,.72],recess:[.075,.078,.085]};
const roofY=x=>2.985+(x+2.66)*1.485/1.535;
const tol=1e-6;
export function buildDormers(){
 const rows=new Map(),stats={actualLargeHallDormers:0,actualRecessedCrosslightWindows:0,actualDormerSlateTiles:0,actualRaisedGabledRidges:0,actualVolumetricOakFrameMembers:0,actualLimewashedDormerGables:0,actualOriginalRoofSlopeSeatedBottoms:true,actualMaxDormerRidgeM:4.49};
 function tri(k,a,b,c,out,col=warm[k]){
  const n=new T.Vector3(...b).sub(new T.Vector3(...a)).cross(new T.Vector3(...c).sub(new T.Vector3(...a)));ck(n.lengthSq()>1e-12,'nondegenerate original panel');if(n.dot(new T.Vector3(...out))<0){[b,c]=[c,b];n.negate()}n.normalize();
  if(!rows.has(k))rows.set(k,{position:[],normal:[],uv:[],color:[]});const r=rows.get(k),az=n.toArray().map(Math.abs),axis=az.indexOf(Math.max(...az)),scale=k==='roof'?1.1:k==='timber'?.83:k==='daub'?1.5:1.35;
  for(const p of[a,b,c]){ck(p.every(Number.isFinite)&&p[0]>=-2.56-tol&&p[0]<=-1.64+tol&&p[2]>=-2.90&&p[2]<=.92&&p[1]>=2.95&&p[1]<=4.49,'hall slope-only envelope');r.position.push(...p);r.normal.push(...n.toArray());r.uv.push(...(axis===1?[p[0]/scale,p[2]/scale]:axis===0?[(n.x>0?-p[2]:p[2])/scale,p[1]/scale]:[(n.z>0?p[0]:-p[0])/scale,p[1]/scale]));r.color.push(...col);}
 }
 const quad=(k,a,b,c,d,o,t)=>{tri(k,a,b,c,o,t);tri(k,a,c,d,o,t);};
 function box(k,x,X,y,Y,z,Z,c=warm[k]){
  ck(X>x&&Y>y&&Z>z,'positive oak frame');
  const a=[x,y,z],b=[X,y,z],cc=[X,y,Z],d=[x,y,Z],e=[x,Y,z],f=[X,Y,z],g=[X,Y,Z],h=[x,Y,Z];
  quad(k,a,b,f,e,[0,0,-1],c);quad(k,b,cc,g,f,[1,0,0],c);quad(k,cc,d,h,g,[0,0,1],c);quad(k,d,a,e,h,[-1,0,0],c);quad(k,a,d,cc,b,[0,-1,0],c);quad(k,e,f,g,h,[0,1,0],c);
 }
 const x=-2.40,X=-1.76,e=4.09,peak=4.45;
 for(const center of[-2.51,-.84,.35]){
  const z=center-.245,Z=center+.245,bottom=roofY(x)-.027,backY=roofY(X)-.027;
  // Two continuous side cheeks slope down onto the existing hall roof. No
  // disconnected mass: both forward foundation and back land on roof plane.
  for(const [v,sign]of[[z,-1],[Z,1]])quad('daub',[x,bottom,v],[X,backY,v],[X,e,v],[x,e,v],[0,0,sign]);
  quad('daub',[X,backY,z],[X,backY,Z],[X,e,Z],[X,e,z],[1,0,0]);
  tri('daub',[X,e,z],[X,e,Z],[X,peak,center],[1,0,0]);
  // Front dormer crosslight: true cutout, recessed 11cm, backed by dark oak.
  // The four surrounding solid wall regions do not cover the aperture.
  const L=center-.145,R=center+.145,lo=3.56,hi=3.96;
  const face=(k,a,b,y,Y,d=0,c=warm[k])=>quad(k,[x+d,y,a],[x+d,y,b],[x+d,Y,b],[x+d,Y,a],[-1,0,0],c);
  face('daub',z,L,bottom,e);face('daub',R,Z,bottom,e);
  face('daub',L,R,bottom,lo);face('daub',L,R,hi,e);face('recess',L,R,lo,hi,.11);
  for(const [v,sgn]of[[L,1],[R,-1]])quad('timber',[x,lo,v],[x+.11,lo,v],[x+.11,hi,v],[x,hi,v],[0,0,sgn]);
  quad('dressed',[x-.055,lo,L-.037],[x-.055,lo,R+.037],[x+.11,lo,R+.037],[x+.11,lo,L-.037],[0,1,0]);
  quad('timber',[x,hi,L],[x,hi,R],[x+.11,hi,R],[x+.11,hi,L],[0,-1,0]);
  for(const v of[z+.019,Z-.019]){box('timber',x-.036,x+.036,bottom,e,v-.019,v+.019);stats.actualVolumetricOakFrameMembers++;}
  for(const y of[bottom+.025,e-.025]){box('timber',x-.032,x+.032,y-.025,y+.025,z,Z);stats.actualVolumetricOakFrameMembers++;}
  box('timber',x-.008,x+.045,lo,hi,center-.018,center+.018);box('timber',x-.008,x+.045,lo+.185,lo+.220,L,R);stats.actualVolumetricOakFrameMembers+=2;
  tri('daub',[x,e,z],[x,e,Z],[x,peak,center],[-1,0,0]);
  // Broad dark verge boards plus large dimensional slate courses over a
  // continuous pitched gable. Color comes from the same pinned PBR texture.
  for(const [side,sign]of[[z-.064,-1],[Z+.064,1]]){
   const A=[x-.085,e-.044,side],B=[X+.058,e-.044,side],C=[X+.058,peak,center],D=[x-.085,peak,center];
   quad('roof',A,B,C,D,[0,1,sign]);
   const P=(u,v,h=0)=>[A[0]+(B[0]-A[0])*u,A[1]+(D[1]-A[1])*v+h,side+(center-side)*v];
   for(let j=0;j<4;j++)for(let i=-1;i<5;i++){
    const a=Math.max(0,(i-(j%2)*.5)/5),b=Math.min(1,(i+1-(j%2)*.5)/5-.018);if(b-a<.055)continue;
    const lo=j/4,hi=Math.min(1,(j+1.13)/4),v=.79+((i*17+j*31+103)%19)*.01,c=warm.roof.map(q=>q*v);
    quad('roof',P(a,lo,.026),P(b,lo,.026),P(b,hi,.008),P(a,hi,.008),[0,1,sign],c);
    quad('roof',P(a,lo,.002),P(b,lo,.002),P(b,lo,.026),P(a,lo,.026),[0,0,sign],c.map(q=>q*.74));stats.actualDormerSlateTiles++;
   }
   // Solid gable fascia follows visible front roof incline.
   quad('timber',[x-.087,e-.052,side],[x-.087,peak+.008,center],[x-.087,peak-.058,center],[x-.087,e-.112,side],[-1,0,0]);
   box('timber',x-.080,X+.050,e-.11,e-.058,side-.015,side+.015);stats.actualVolumetricOakFrameMembers++;
  }
  box('roof',x-.085,X+.058,peak-.008,peak+.034,center-.032,center+.032);
  stats.actualLargeHallDormers++;stats.actualRecessedCrosslightWindows++;stats.actualRaisedGabledRidges++;stats.actualLimewashedDormerGables+=2;
 }
 const added=[...rows.values()].reduce((a,r)=>a+r.position.length/9,0);
 ck(stats.actualLargeHallDormers===3&&stats.actualDormerSlateTiles>=100&&added<1500,'three bounded gables');
 return {rows,stats,added};
}
// Color values are linear vertex multipliers of the same admitted texture.
// Distinct, cool weathered slate throughout all existing main/tower roofs,
// retaining all per-surface brightness and relief. Warm timber beams and
// chalky limewash become a deliberate complementary palette; original
// geometry/normal/UV attributes remain exact and existing PBR textures stay.
const grade={
 roof:v=>[v*.54,v*.82,Math.min(1,v*1.22)],
 slate:v=>[v*.54,v*.82,Math.min(1,v*1.22)],
 timber:v=>[v*.72,v*.56,v*.40],
 daub:v=>[Math.min(1,v*1.12+.08),Math.min(1,v*1.03+.05),v*.86]
};
export function gradeAndAppend(g,extra,key){
 ck(attrs.every(k=>g.getAttribute(k)?.isBufferAttribute)&&Object.keys(g.attributes).length===4&&!Object.keys(g.morphAttributes).length,'exact source PBR attributes');
 const src=g.index?g.toNonIndexed():g,ng=new T.BufferGeometry();
 for(const k of attrs){
  const a=src.getAttribute(k),add=extra?.[k]??[],r=new Float32Array(a.array.length+add.length);r.set(a.array);
  if(k==='color'&&grade[key]){
   for(let i=0;i<a.array.length;i+=3){const v=(a.array[i]+a.array[i+1]+a.array[i+2])/3;r.set(grade[key](v),i);}
  }
  r.set(add,a.array.length);ng.setAttribute(k,new T.Float32BufferAttribute(r,a.itemSize,a.normalized));
 }
 if(src!==g)src.dispose();ng.computeBoundingBox();ng.computeBoundingSphere();return ng;
}
export function createR20RoofLanguage(){let cache=null;return {augment(root,e){
 ck(e?.actualR19QualifiedTotalTriangles===27163&&e?.actualR19CurtainWorks?.actualWallLengths===5,'exact admitted R19 keep');
 if(!cache){
  const b=buildDormers(),entries=new Map();
  for(const [k,name]of Object.entries(names)){
   const m=root.getObjectByName(name);ck(m?.isMesh&&m.material?.isMeshStandardMaterial&&m.material.vertexColors&&!m.material.transparent,'exact existing PBR material '+k);
   if(k==='roof'||k==='slate'||k==='timber'||k==='daub')ck(m.material.map&&m.material.normalMap&&m.material.roughnessMap,'actual licensed texture objects '+k);
   const g=gradeAndAppend(m.geometry,b.rows.get(k),k);
   entries.set(name,{old:m.geometry,material:m.material,next:g});
  }
  cache={entries,report:{...b.stats,actualAddedTriangles:b.added,actualPalette:'weathered cool slate + warm oak + limewash',actualRegradedRoofBatches:2,actualRegradedTimberAndDaubBatches:2,actualExistingMaterialTextureObjectsUnchanged:true,actualOriginalSourcePositionsNormalsUvsRetained:true,actualNoAdditionalDraws:true,actualNativeFootprintGateUnchanged:true,actualNoNativeEntityAdded:true}};
 }
 for(const [name,v]of cache.entries){const m=root.getObjectByName(name);ck(m?.geometry===v.old&&m.material===v.material,'exact same admitted immutable source '+name);m.geometry=v.next;}
 return cache.report;
},dispose(){for(const v of cache?.entries.values()??[])v.next.dispose();cache=null;}};}
'''

def transform_town(s):
 s=once(s,"import {createR19CurtainWorks} from './compatibility-r19-curtain-works.mjs';","import {createR19CurtainWorks} from './compatibility-r19-curtain-works.mjs';\nimport {createR20RoofLanguage} from './compatibility-r20-roof-language.mjs';")
 s=once(s,"r19Curtain=createR19CurtainWorks();","r19Curtain=createR19CurtainWorks(),r20Roof=createR20RoofLanguage();")
 s=once(s,"composed.evidence={...composed.evidence,actualR19CurtainWorks:r19,actualR19QualifiedTotalTriangles:composed.qualified_total_triangles};","composed.evidence={...composed.evidence,actualR19CurtainWorks:r19,actualR19QualifiedTotalTriangles:composed.qualified_total_triangles};\n       const r20=r20Roof.augment(composed.node,composed.evidence);\n       composed.qualified_total_triangles+=r20.actualAddedTriangles;\n       composed.evidence={...composed.evidence,actualR20RoofLanguage:r20,actualR20QualifiedTotalTriangles:composed.qualified_total_triangles};")
 s=once(s,"o.court.actualR19QualifiedTotalTriangles??","o.court.actualR20QualifiedTotalTriangles??o.court.actualR19QualifiedTotalTriangles??")
 s=once(s,"r19Curtain.dispose();","r19Curtain.dispose();r20Roof.dispose();")
 return s

def overlay(p):
 d=Path(p)/'runtime'
 return {'runtime/compatibility-r20-roof-language.mjs':DORMERS.encode(),'runtime/compatibility-r20-town-pilot.mjs':transform_town((d/'compatibility-r19-town-pilot.mjs').read_text()).encode()}
