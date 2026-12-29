"""R27 original stone double-flue chimneystacks + roof weathering, exact R26 Warden keep."""
from pathlib import Path
def once(s,a,b):
 if s.count(a)!=1:raise ValueError('R27 exact architecture anchor '+a[:100]+' x'+str(s.count(a)))
 return s.replace(a,b,1)
DETAIL=r"""
import * as T from 'three/webgpu';
const ck=(q,m)=>{if(!q)throw Error('R27 Warden chimney craft '+m)};
const attrs=['position','normal','uv','color'];
const sub=(a,b)=>a.map((v,i)=>v-b[i]),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],dot=(a,b)=>a.reduce((n,v,i)=>n+v*b[i],0);
const scale={stone:1.35,dressed:1.35,lead:.9,recess:1};
const tint={stone:[.92,.77,.58],dressed:[1,.87,.66],lead:[.76,.72,.60],recess:[.14,.12,.10]};
const shade=(k,v=1)=>tint[k].map(x=>Math.min(1,x*v));
export function buildHallChimneys(){
 const rows=new Map(),stats={actualHallDoubleFlueStacks:0,actualOpenFlueMouths:0,actualMasonryShaftCourses:0,actualEngagedDressedCornerPiers:0,actualStackCorbelCourses:0,actualSplayedLeadFlashings:0,actualRoofGableLanternPreserved:true,actualMaxStackElevation:0};
 function tri(k,a,b,c,out,col=shade(k)){
  let n=cross(sub(b,a),sub(c,a)),l=Math.hypot(...n);ck(l>1e-9,'nondegenerate face');
  if(dot(n,out)<0){[b,c]=[c,b];n=n.map(x=>-x)}n=n.map(x=>x/l);
  if(!rows.has(k))rows.set(k,{position:[],normal:[],uv:[],color:[]});const r=rows.get(k),axis=n.map(Math.abs).indexOf(Math.max(...n.map(Math.abs))),s=scale[k];
  for(const p of [a,b,c]){ck(p.every(Number.isFinite)&&p[0]>=-1.63&&p[0]<=-.62&&p[2]>=-2.84&&p[2]<=.87&&p[1]>=3.87&&p[1]<=5.99,'inside old hall roof footprint');r.position.push(...p);r.normal.push(...n);r.uv.push(...(axis===1?[p[0]/s,p[2]/s]:axis===0?[(n[0]>0?-p[2]:p[2])/s,p[1]/s]:[(n[2]>0?p[0]:-p[0])/s,p[1]/s]));r.color.push(...col)}
 }
 const quad=(k,a,b,c,d,n,t)=>{tri(k,a,b,c,n,t);tri(k,a,c,d,n,t)};
 function box(k,x,X,y,Y,z,Z,col=shade(k),top=true){
  ck(X>x&&Y>y&&Z>z,'positive solid');
  const a=[x,y,z],b=[X,y,z],c=[X,y,Z],d=[x,y,Z],e=[x,Y,z],f=[X,Y,z],g=[X,Y,Z],h=[x,Y,Z];
  quad(k,a,b,f,e,[0,0,-1],col);quad(k,b,c,g,f,[1,0,0],col);quad(k,c,d,h,g,[0,0,1],col);quad(k,d,a,e,h,[-1,0,0],col);quad(k,a,d,c,b,[0,-1,0],col);
  if(top)quad(k,e,f,g,h,[0,1,0],col);
 }
 const cornerRing=(x,X,z,Z,y)=>[[x,y,z],[X,y,z],[X,y,Z],[x,y,Z]];
 function flare(k,A,B,col){
  // profile around all four faces; open at roof and flue connection
  for(let i=0;i<4;i++){const j=(i+1)%4;quad(k,A[i],A[j],B[j],B[i],[[0,0,-1],[1,0,0],[0,0,1],[-1,0,0]][i],col)}
 }
 const ridge=-1.125,roofY=x=>4.47-1.485*(x<ridge?(ridge-x)/1.535:(x-ridge)/1.37);
 // Lantern extends z=-1.71..+.14, main ridge ends -2.93..+.94.
 // Each double-flue vertical shaft is seated through the pitched roof
 // immediately outside the clerestory, with a distinct crown. No suspended prop.
 for(const [z,Z,top]of[[-2.67,-1.87,5.72],[.31,.70,5.91]]){
  const x=-1.45,X=-.80,base=4.02,topShaft=top-.43,midZ=(z+Z)/2;
  // Open-width strip of splayed lead flashing hugs both existing slopes.
  const bx=x-.12,bX=X+.12,bz=z-.10,bZ=Z+.10;
  for(const [a,b]of[[bx,ridge],[ridge,bX]]){
   quad('lead',[a,roofY(a)+.033,bz],[b,roofY(b)+.033,bz],[b,roofY(b)+.033,bZ],[a,roofY(a)+.033,bZ],[0,1,0],shade('lead',.83));stats.actualSplayedLeadFlashings++;
  }
  box('stone',x,X,base,topShaft,z,Z,shade('stone',.91),false);
  // 5 staggered physical masonry courses above the existing ridge with
  // visibly chamfered dressed corner piers. Broken warm stone complements slate.
  const lo=4.50,course=(topShaft-lo)/5;
  for(let j=0;j<5;j++){
   const y=lo+j*course,Y=lo+(j+1)*course-.014;
   if(Y<=y)continue;
   box('dressed',x-.018,x+.110,y,Y,z-.014,z+.10,shade('dressed',.85+(j%3)*.055),true);
   box('dressed',X-.11,X+.018,y,Y,Z-.10,Z+.014,shade('dressed',.93-(j%3)*.04),true);
   box('stone',x-.012,x+.009,y,Y,z+.11,Z-.11,shade('stone',.82+(j%3)*.055),true);
   box('stone',X-.009,X+.012,y,Y,z+.11,Z-.11,shade('stone',.94-(j%3)*.055),true);
   stats.actualEngagedDressedCornerPiers+=2;stats.actualMasonryShaftCourses++;
  }
  // Two massive corbel transitions and free-standing flue crown separated
  // into two actual voids. The top is never covered with an opaque lid.
  const q=.045,Q=.086;
  flare('dressed',cornerRing(x,X,z,Z,topShaft-.02),cornerRing(x-q,X+q,z-q,Z+q,topShaft+.09),shade('dressed',.82));
  flare('dressed',cornerRing(x-q,X+q,z-q,Z+q,topShaft+.09),cornerRing(x-Q,X+Q,z-Q,Z+Q,topShaft+.15),shade('dressed',.94));
  stats.actualStackCorbelCourses+=2;
  const e=topShaft+.15,w=.105,p=x-Q,P=X+Q,a=z-Q,A=Z+Q,cx=(p+P)/2;
  box('dressed',p,p+w,e,top,a,A,shade('dressed',.97));
  box('dressed',P-w,P,e,top,a,A,shade('dressed',.92));
  box('dressed',p+w,P-w,e,top,a,a+w,shade('dressed',.93));
  box('dressed',p+w,P-w,e,top,A-w,A,shade('dressed',.90));
  box('stone',cx-.047,cx+.047,e,top,a+w,A-w,shade('stone',.84));
  for(const [L,R]of[[p+w,cx-.047],[cx+.047,P-w]]){
   // dark recessed cavity below an honest open rim, four interior reveals.
   quad('recess',[L,e+.009,a+w],[R,e+.009,a+w],[R,e+.009,A-w],[L,e+.009,A-w],[0,1,0],shade('recess',.65));
   quad('recess',[L,e+.012,a+w],[L,top,a+w],[L,top,A-w],[L,e+.012,A-w],[1,0,0],shade('recess',.81));
   quad('recess',[R,e+.012,A-w],[R,top,A-w],[R,top,a+w],[R,e+.012,a+w],[-1,0,0],shade('recess',.81));
   stats.actualOpenFlueMouths++;
  }
  // Distinct cap lips only on the outer two edges, maintaining both voids.
  box('dressed',p-.025,p+w,top-.015,top+.035,a-.02,A+.02,shade('dressed',.95));
  box('dressed',P-w,P+.025,top-.015,top+.035,a-.02,A+.02,shade('dressed',.95));
  stats.actualHallDoubleFlueStacks++;stats.actualMaxStackElevation=Math.max(stats.actualMaxStackElevation,top+.035);
 }
 const added=[...rows.values()].reduce((n,r)=>n+r.position.length/9,0);
 ck(stats.actualHallDoubleFlueStacks===2&&stats.actualOpenFlueMouths===4&&stats.actualMasonryShaftCourses===10&&added<850,'bounded genuine flue stack architecture');
 return {rows,stats,added};
}
function roofGrade(v,p,n){
 // Existing palette is preserved; broaden subtly weathered bands across
 // the slate surfaces rather than individual high-frequency speckle.
 // No texture/buffer index/normal or UV changes. Exclude vertical fascia.
 if(Math.abs(n[1])<.32)return v;
 const band=.5+.5*Math.sin(.85*p[0]+Math.sin(p[2]*1.1)*1.7);
 const streak=.5+.5*Math.sin(p[2]*3.4+Math.sin(p[0]*1.3)*.75);
 const damp=.57*band+.43*streak;
 return [Math.min(1,v[0]*(.90+.10*damp)),Math.min(1,v[1]*(.87+.13*damp)),Math.min(1,v[2]*(.77+.19*damp))];
}
export function appendHallChimneys(g,r,k){
 ck(attrs.every(a=>g.getAttribute(a)?.isBufferAttribute)&&Object.keys(g.attributes).length===4&&!Object.keys(g.morphAttributes).length,'exact source PBR channels');
 const src=g.index?g.toNonIndexed():g,ng=new T.BufferGeometry();
 for(const a of attrs){const b=src.attributes[a],extra=r?.[a]??[],v=new Float32Array(b.array.length+extra.length);v.set(b.array);
  if(a==='color'&&k==='roof')for(let i=0;i<b.count;i++){const p=src.attributes.position,n=src.attributes.normal;v.set(roofGrade([b.getX(i),b.getY(i),b.getZ(i)],[p.getX(i),p.getY(i),p.getZ(i)],[n.getX(i),n.getY(i),n.getZ(i)]),i*3)}
  v.set(extra,b.array.length);ng.setAttribute(a,new T.BufferAttribute(v,b.itemSize,b.normalized));
 }
 if(src!==g)src.dispose();ng.computeBoundingBox();ng.computeBoundingSphere();return ng;
}
export function createR27HallChimneys(){let cache=null;return {
 augment(root,e){
  ck(e?.actualR26QualifiedTotalTriangles===35531&&e?.actualR26EntranceArchitecture?.actualDonjonEntryPorches===1,'exact R26 admitted Warden keep');
  if(!cache){const b=buildHallChimneys(),entries=new Map();
   for(const [k,r]of [...b.rows,['roof',null]]){const name='actual-original-warden-'+k,m=root.getObjectByName(name);
    ck(m?.isMesh&&m.material?.isMeshStandardMaterial&&m.material.vertexColors&&!m.material.transparent,'exact prior donor '+name);
    if(k==='stone'||k==='roof')ck(m.material.map&&m.material.normalMap&&m.material.roughnessMap,'exact licensed PBR objects '+name);
    entries.set(name,{old:m.geometry,mat:m.material,next:appendHallChimneys(m.geometry,r,k)});
   }
   cache={entries,report:{...b.stats,actualAddedTriangles:b.added,actualRoofWeatheredBands:true,actualPriorPositionsNormalsUvsRetained:true,actualNoAddedDraws:true,actualNativeFootprintUnchanged:true,actualSameLicensedMaterialObjects:true,actualNoNativeEntityAdded:true}};
  }
  for(const [name,r]of cache.entries){const m=root.getObjectByName(name);ck(m?.geometry===r.old&&m.material===r.mat,'immutable donor clone '+name);m.geometry=r.next}
  return cache.report;
 },dispose(){for(const r of cache?.entries.values()??[])r.next.dispose();cache=null;}
}}
"""
def transform_scene(s):
 return once(s,'./compatibility-r26-town-pilot.mjs','./compatibility-r27-town-pilot.mjs')
def overlay(p):
 d=Path(p)/'runtime';s=(d/'compatibility-r26-town-pilot.mjs').read_text()
 s=once(s,"import {createR26EntranceArchitecture} from './compatibility-r26-entrance-architecture.mjs';","import {createR26EntranceArchitecture} from './compatibility-r26-entrance-architecture.mjs';\nimport {createR27HallChimneys} from './compatibility-r27-hall-chimneys.mjs';")
 s=once(s,'r26Entrance=createR26EntranceArchitecture();','r26Entrance=createR26EntranceArchitecture(),r27Chimneys=createR27HallChimneys();')
 s=once(s,'actualR26QualifiedTotalTriangles:composed.qualified_total_triangles};','''actualR26QualifiedTotalTriangles:composed.qualified_total_triangles};
       const r27=r27Chimneys.augment(composed.node,composed.evidence);
       composed.qualified_total_triangles+=r27.actualAddedTriangles;
       composed.evidence={...composed.evidence,actualR27HallChimneys:r27,actualR27QualifiedTotalTriangles:composed.qualified_total_triangles};''')
 s=once(s,'o.court.actualR26QualifiedTotalTriangles??','o.court.actualR27QualifiedTotalTriangles??o.court.actualR26QualifiedTotalTriangles??')
 s=once(s,'r26Entrance.dispose();court?.dispose()','r26Entrance.dispose();r27Chimneys.dispose();court?.dispose()')
 return {'runtime/compatibility-r27-hall-chimneys.mjs':DETAIL.encode(),'runtime/compatibility-r27-town-pilot.mjs':s.encode()}
