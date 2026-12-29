"""R25 original ashlar facing and gallery stringcourse on exact admitted R23/R24 keep."""
from pathlib import Path
def once(s,a,b):
 if s.count(a)!=1:raise ValueError('R25 architecture exact anchor '+a[:98]+': '+str(s.count(a)))
 return s.replace(a,b,1)
DETAIL=r'''
import * as T from 'three/webgpu';
const ck=(ok,m)=>{if(!ok)throw Error('R25 actual ashlar facing '+m)};
const name='actual-r270-connected-crenellated-curtain-and-arched-gatehouse';
const attrs=['position','normal','uv','color'];
const WALLS=[['rear','x',-1,-3.232,3.232],['left','z',-1,-3.232,3.232],['right','z',1,-3.232,3.232],['front-left','x',1,-3.232,-1.425],['front-right','x',1,1.425,3.232]];
const sub=(a,b)=>a.map((v,i)=>v-b[i]),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],dot=(a,b)=>a.reduce((v,x,i)=>v+x*b[i],0);
const tint=(a,f)=>a.map(v=>Math.min(1,v*f));
export function buildAshlarFacing(){
 const row={position:[],normal:[],uv:[],color:[],index:[]},stats={actualFacingWalls:0,actualStaggeredAshlarBlocks:0,actualGalleryStringcourseSegments:0,actualRecessedMortarGapMetres:.022,actualMaxFacingReliefMetres:.036,actualUnchangedNativeGateMetres:1.98,actualAllArrowlightOpeningsPreserved:true};
 function tri(a,b,c,out,col){
  let n=cross(sub(b,a),sub(c,a)),l=Math.hypot(...n);ck(l>1e-9,'finite beveled stone');
  if(dot(n,out)<0){[b,c]=[c,b];n=n.map(x=>-x)}n=n.map(x=>x/l);
  const ax=n.map(Math.abs).indexOf(Math.max(...n.map(Math.abs)));
  for(const p of [a,b,c]){ck(p.every(Number.isFinite)&&Math.abs(p[0])<=3.78&&Math.abs(p[2])<=3.78&&p[1]>.29&&p[1]<1.85,'in exact native wall envelope');row.index.push(row.position.length/3);row.position.push(...p);row.normal.push(...n);row.uv.push(...(ax===1?[p[0]*.8,p[2]*.8]:ax===0?[p[2]*.8,p[1]*.8]:[p[0]*.8,p[1]*.8]));row.color.push(...col);}
 }
 const quad=(a,b,c,d,n,t)=>{tri(a,b,c,n,t);tri(a,c,d,n,t)};
 for(let wi=0;wi<WALLS.length;wi++){
  const [label,axis,sign,start,end]=WALLS[wi],N=axis==='x'?[0,0,sign]:[sign,0,0],A=axis==='x'?[1,0,0]:[0,0,1],P=(u,y,v)=>axis==='x'?[u,y,sign*v]:[sign*v,y,u];
  // Physical ashlar faces sit just over actual continuous R19 lower
  // curtain (outer 3.64 m), below all 1.10m arrowlight sills. Mortar
  // gaps expose the original licensed weathered masonry underneath.
  // Chipped narrow bevels produce actual relief and preserve UV scale.
  function block(a,b,y,Y,back,front,bev,col){
   const base=[P(a,y,back),P(b,y,back),P(b,Y,back),P(a,Y,back)];
   const outer=[P(a+bev,y+bev,front),P(b-bev,y+bev,front),P(b-bev,Y-bev,front),P(a+bev,Y-bev,front)];
   quad(...outer,N,col);
   const dirs=[[0,-1,0],A,[0,1,0],A.map(v=>-v)],shades=[.70,.88,1.04,.85];
   for(let k=0;k<4;k++){const j=(k+1)%4;quad(base[k],base[j],outer[j],outer[k],dirs[k],tint(col,shades[k]))}
  }
  const width=end-start,baseCount=Math.round(width/.57),d=width/baseCount;
  for(let level=0;level<3;level++){
   const y=.325+level*.25,Y=y+.218,shift=level%2===0?0:d*.5;
   for(let i=-1;i<=baseCount;i++){
    const a=Math.max(start+.014,start+i*d+shift+.011),b=Math.min(end-.014,start+(i+1)*d+shift-.011);
    if(b-a<.095)continue;
    const h=((wi*71+level*29+(i+2)*47)%31)/30,shade=.90+.10*h,weather=level===0?.86:level===1?.95:1;
    const col=[shade*weather,shade*weather*.97,shade*weather*.89],relief=.022+.014*h;
    ck(Y<1.10&&a>=start&&b<=end,'facing below arrowlight and inside exact wing');
    block(a,b,y,Y,3.639,3.640+relief,.008,col);
    stats.actualStaggeredAshlarBlocks++;
   }
  }
  // Gallery-level dressed stone projecting band. Original R19 wall
  // gallery has outer v=.216 (3.696m) from 1.74 to 1.85. Segment at
  // stone joints, leaving the native gate and all parapet apertures open.
  for(let i=0;i<baseCount;i++){
   const a=start+i*d+.009,b=start+(i+1)*d-.009,h=((wi*19+i*13)%11)/10,shade=.88+.12*h;
   block(a,b,1.758,1.834,3.695,3.728,.007,[shade,shade*.97,shade*.91]);
   stats.actualGalleryStringcourseSegments++;
  }
  stats.actualFacingWalls++;
 }
 const added=row.index.length/3;ck(stats.actualFacingWalls===5&&stats.actualStaggeredAshlarBlocks>100&&stats.actualGalleryStringcourseSegments>=35&&added<2200,'bounded actual masonry facing');return {row,stats,added};
}
export function appendAshlarFacing(g,r){
 ck(g.index&&attrs.every(k=>g.getAttribute(k)?.isBufferAttribute)&&Object.keys(g.attributes).length===4&&!Object.keys(g.morphAttributes).length,'exact R22 indexed curtain geometry');
 const ng=new T.BufferGeometry(),base=g.getAttribute('position').count;
 for(const k of attrs){const a=g.getAttribute(k),extra=r[k],buf=new Float32Array(a.array.length+extra.length);buf.set(a.array);buf.set(extra,a.array.length);ng.setAttribute(k,new T.BufferAttribute(buf,a.itemSize,a.normalized));}
 const idx=Array.from(g.index.array);for(const i of r.index)idx.push(base+i);ng.setIndex(idx);ng.computeBoundingBox();ng.computeBoundingSphere();return ng;
}
export function createR25AshlarFacing(){let cache=null;return{
 augment(root,e){
  ck(e?.actualR23QualifiedTotalTriangles===32709&&e?.actualR19CurtainWorks?.actualRecessedArrowLights===34&&e?.actualR23CourtColours?.actualCurtainMountedBanners===8,'exact admitted R23 keep and actual openings');
  const m=root.getObjectByName(name);ck(m?.isMesh&&m.material?.isMeshStandardMaterial&&m.material.vertexColors&&m.material.map&&m.material.normalMap&&m.material.roughnessMap,'exact current licensed curtain PBR');
  if(!cache){const b=buildAshlarFacing(),next=appendAshlarFacing(m.geometry,b.row);cache={old:m.geometry,mat:m.material,next,report:{...b.stats,actualAddedTriangles:b.added,actualNativeFootprintUnchanged:true,actualOriginalTrianglesAndAttributesUnchanged:true,actualOriginalPBRMaterialAndMapsUnchanged:true,actualNoNewMaterialDraws:0,actualNoNativeEntityAdded:true}};}
  ck(m.geometry===cache.old&&m.material===cache.mat,'immutable exact source reuse');m.geometry=cache.next;return cache.report;
 },dispose(){cache?.next.dispose();cache=null;}
}}
'''
def transform_scene(s):
 return once(s,'./compatibility-r24-town-pilot.mjs','./compatibility-r25-town-pilot.mjs')
def overlay(p):
 d=Path(p)/'runtime'
 town=(d/'compatibility-r24-town-pilot.mjs').read_text()
 town=once(town,"import {createR23CourtColours} from './compatibility-r23-court-colours.mjs';","import {createR23CourtColours} from './compatibility-r23-court-colours.mjs';\nimport {createR25AshlarFacing} from './compatibility-r25-ashlar-facing.mjs';")
 town=once(town,'r23Colours=createR23CourtColours();','r23Colours=createR23CourtColours(),r25Facing=createR25AshlarFacing();')
 town=once(town,'actualR23QualifiedTotalTriangles:composed.qualified_total_triangles};','''actualR23QualifiedTotalTriangles:composed.qualified_total_triangles};
       const r25=r25Facing.augment(composed.node,composed.evidence);
       composed.qualified_total_triangles+=r25.actualAddedTriangles;
       composed.evidence={...composed.evidence,actualR25AshlarFacing:r25,actualR25QualifiedTotalTriangles:composed.qualified_total_triangles};''')
 town=once(town,'o.court.actualR23QualifiedTotalTriangles??','o.court.actualR25QualifiedTotalTriangles??o.court.actualR23QualifiedTotalTriangles??')
 town=once(town,'r23Colours.dispose();court?.dispose()','r23Colours.dispose();r25Facing.dispose();court?.dispose()')
 return {'runtime/compatibility-r25-ashlar-facing.mjs':DETAIL.encode(),'runtime/compatibility-r25-town-pilot.mjs':town.encode()}
