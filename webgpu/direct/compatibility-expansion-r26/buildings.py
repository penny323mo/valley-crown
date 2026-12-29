"""R26 medieval front entrance/craft architecture on exact R25 keep."""
from pathlib import Path
def once(s,a,b):
 if s.count(a)!=1:raise ValueError('R26 architecture exact anchor '+a[:98]+': '+str(s.count(a)))
 return s.replace(a,b,1)
DETAIL=r"""
import * as T from 'three/webgpu';
const ck=(q,m)=>{if(!q)throw Error('R26 donjon entrance architecture '+m)};
const attrs=['position','normal','uv','color'];
const sub=(a,b)=>a.map((v,i)=>v-b[i]),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],dot=(a,b)=>a.reduce((n,v,i)=>n+v*b[i],0);
const scale={stone:1.35,dressed:1.35,timber:.83,lead:.90,roof:1.10};
const pigment={stone:[.92,.84,.68],dressed:[.99,.92,.77],timber:[.66,.43,.24],lead:[.76,.70,.54],roof:[.45,.86,1.00]};
const tint=(k,v=1)=>pigment[k].map(x=>Math.min(1,x*v));
export function buildEntranceAndQuoins(){
 const rows=new Map(),stats={actualDonjonEntryPorches:0,actualPortalShingleTiles:0,actualPorchOakPosts:0,actualPorchDiagonalBraces:0,actualDonjonCornerQuoins:0,actualHallRainChannelMetres:0,actualHallRafterBrackets:0,actualDoorClearMetres:.58,actualUpperWindowSillM:1.94,actualUpperWindowPreserved:true,actualAttachedRoof:true};
 function tri(k,a,b,c,out,col=tint(k)){
  let n=cross(sub(b,a),sub(c,a)),l=Math.hypot(...n);ck(l>1e-9,'nondegenerate original face');
  if(dot(n,out)<0){[b,c]=[c,b];n=n.map(x=>-x)}n=n.map(x=>x/l);
  if(!rows.has(k))rows.set(k,{position:[],normal:[],uv:[],color:[]});const r=rows.get(k),axis=n.map(Math.abs).indexOf(Math.max(...n.map(Math.abs))),s=scale[k];
  for(const p of [a,b,c]){ck(p.every(Number.isFinite)&&Math.abs(p[0])<=3.78&&Math.abs(p[2])<=3.78&&p[1]>=0&&p[1]<=4.24,'native keep envelope');r.position.push(...p);r.normal.push(...n);r.uv.push(...(axis===1?[p[0]/s,p[2]/s]:axis===0?[(n[0]>0?-p[2]:p[2])/s,p[1]/s]:[(n[2]>0?p[0]:-p[0])/s,p[1]/s]));r.color.push(...col)}
 }
 const quad=(k,a,b,c,d,n,t)=>{tri(k,a,b,c,n,t);tri(k,a,c,d,n,t)};
 function solid(k,p,col=tint(k)){
  const mid=p.reduce((m,v)=>m.map((q,i)=>q+v[i]/8),[0,0,0]);
  for(const ids of [[0,1,2,3],[4,7,6,5],[0,4,5,1],[1,5,6,2],[2,6,7,3],[3,7,4,0]]){const q=ids.map(i=>p[i]),m=q.reduce((a,b)=>a.map((v,i)=>v+b[i]/4),[0,0,0]);quad(k,...q,sub(m,mid),col)}
 }
 function box(k,x,X,y,Y,z,Z,col=tint(k)){ck(X>x&&Y>y&&Z>z,'positive solid');solid(k,[[x,y,z],[X,y,z],[X,y,Z],[x,y,Z],[x,Y,z],[X,Y,z],[X,Y,Z],[x,Y,Z]],col)}
 function beam(k,a,b,w,d,col=tint(k)){
  const line=sub(b,a),l=Math.hypot(...line),dir=line.map(v=>v/l),ref=Math.abs(dir[1])>.9?[1,0,0]:[0,1,0],u0=cross(dir,ref),u=u0.map(v=>v/Math.hypot(...u0)),v=cross(dir,u);
  const at=(p,s,t)=>p.map((q,i)=>q+s*w/2*u[i]+t*d/2*v[i]);solid(k,[at(a,-1,-1),at(a,1,-1),at(a,1,1),at(a,-1,1),at(b,-1,-1),at(b,1,-1),at(b,1,1),at(b,-1,1)],col);
 }
 // Exact native hall: the central donjon front wall sits at z=.61 and has
 // an original recessed doorway x=1.34 +/- .29 from y=.30 to 1.37;
 // the nearest upper front lancet begins at 1.94. Make a genuine oak
 // gabled entrance with carved bracket joinery, not a solid facade box.
 // The old arch stays wholly open. No playable additional building or
 // passability changes; all geometry lies inside the existing keep court.
 const cx=1.34,wall=.61,tip=1.50,back=.60,eave=1.49,peak=1.88,half=.60;
 for(const s of [-1,1]){
  const x=cx+s*.48;
  box('dressed',x-.105,x+.105,.034,.19,1.29,1.48);
  box('stone',x-.083,x+.083,.19,.27,1.31,1.46);
  box('timber',x-.060,x+.060,.27,eave,1.332,1.452);
  // Collar and splayed solid support above the clear approach.
  box('timber',x-.092,x+.092,1.36,1.47,1.30,1.485,tint('timber',.84));
  beam('timber',[x,1.19,1.38],[x-s*.18,1.46,1.38],.065,.075);
  beam('timber',[x,1.18,1.39],[x,1.47,1.14],.066,.073);
  stats.actualPorchOakPosts++;stats.actualPorchDiagonalBraces+=2;
 }
 box('timber',cx-.52,cx+.52,eave-.09,eave,1.33,1.46,tint('timber',.85));
 box('timber',cx-.52,cx+.52,eave-.09,eave,.60,.69);
 // Raised stepped dressed apron, extends the closed existing door threshold,
 // leaving clear passage between post footings (0.75 m).
 box('stone',cx-.39,cx+.39,.032,.076,.61,1.27,tint('stone',.92));
 box('dressed',cx-.36,cx+.36,.076,.117,.61,1.08,tint('dressed',.88));
 box('stone',cx-.32,cx+.32,.117,.22,.61,.81,tint('stone',.90));
 for(const s of [-1,1]){
  const edge=cx+s*half,n=[s,.9,0],P=(u,v,h=0)=>[edge+(cx-edge)*v,eave+(peak-eave)*v+h,back+(tip-back)*u];
  quad('roof',P(0,0),P(1,0),P(1,1),P(0,1),n,tint('roof',.86));
  quad('timber',P(0,0,-.085),P(0,1,-.085),P(1,1,-.085),P(1,0,-.085),[0,-1,0]);
  quad('timber',P(0,0),P(1,0),P(1,0,-.085),P(0,0,-.085),[s,0,0],tint('timber',.82));
  for(let j=0;j<6;j++)for(let i=-1;i<6;i++){
   const a=Math.max(0,(i+(j%2*.5))/6+.007),b=Math.min(1,(i+1+(j%2*.5))/6-.007);
   if(b-a<.042)continue;const A=j/6,B=Math.min(1,(j+1.12)/6),q=.78+.13*((i*17+j*29+103)%13)/12;
   quad('roof',P(a,A,.026),P(b,A,.026),P(b,B,.009),P(a,B,.009),n,tint('roof',q));
   quad('roof',P(a,A,.003),P(b,A,.003),P(b,A,.026),P(a,A,.026),[s,0,0],tint('roof',q*.76));
   stats.actualPortalShingleTiles++;
  }
  beam('timber',[edge,eave-.022,tip+.012],[cx,peak-.01,tip+.012],.083,.055);
 }
 beam('timber',[cx,eave+.012,tip+.011],[cx,peak-.026,tip+.011],.080,.048);
 beam('timber',[cx-.33,eave+.015,tip+.011],[cx,peak-.065,tip+.011],.046,.048);
 beam('timber',[cx+.33,eave+.015,tip+.011],[cx,peak-.065,tip+.011],.046,.048);
 box('lead',cx-.037,cx+.037,peak-.01,peak+.025,back,tip,tint('lead'));
 stats.actualDonjonEntryPorches++;
 // Solid dressed corner chains on the two original exposed front piers.
 // Known aperture centre x=1.34 +/- .22; every ashlar is at x<.55 or
 // x>2.14. Tiers deliberately end before the existing belt mouldings.
 // Alternating physical courses and relief are highly readable at RTS zoom,
 // with existing texture objects/UV scale and independent tone variation.
 for(const [side,x] of [[-1,.25],[1,2.43]])for(const [y,Y,N]of [[.32,1.61,5],[1.84,2.90,4],[3.12,4.20,4]]){
  const d=(Y-y)/N;
  for(let j=0;j<N;j++){
   const w=(j%2?.16:.26),a=side===-1?x-.012:x-w,b=side===-1?x+w:x+.012;
   const bottom=y+j*d+.009,top=y+(j+1)*d-.009;
   const q=.83+.15*((j*17+Math.round(y*100)+side*9+101)%11)/10;
   box('dressed',a,b,bottom,top,.608,.654+(j%2)*.013,tint('dressed',q));
   stats.actualDonjonCornerQuoins++;
  }
 }
 // Original great-hall western eave x=-2.66 at y2.985. Add exposed oak
 // rain channel and shaped bracket supports entirely below its slate
 // projection. Ten distributed supports attach directly to wall x=-2.5;
 // no window holes are bridged at their height (<2.72 vs brackets >2.74).
 const A=-2.88,B=.89;
 box('timber',-2.70,-2.594,2.83,2.862,A,B,tint('timber',.78));
 box('timber',-2.70,-2.676,2.862,2.925,A,B,tint('timber',.86));
 box('timber',-2.618,-2.594,2.862,2.916,A,B,tint('timber',.83));
 stats.actualHallRainChannelMetres=B-A;
 for(let i=0;i<11;i++){
  const z=A+.14+i*(B-A-.28)/10;
  beam('timber',[-2.52,2.735,z],[-2.65,2.847,z],.066,.062,tint('timber',.85));
  box('timber',-2.66,-2.49,2.815,2.85,z-.035,z+.035,tint('timber',.80));
  stats.actualHallRafterBrackets++;
 }
 const added=[...rows.values()].reduce((q,r)=>q+r.position.length/9,0);
 ck(stats.actualDonjonEntryPorches===1&&stats.actualPortalShingleTiles>=70&&stats.actualDonjonCornerQuoins===26&&added<1300,'bounded entrance and ashlar addition');
 return {rows,stats,added};
}
export function appendEntrance(g,r){
 ck(attrs.every(k=>g.getAttribute(k)?.isBufferAttribute)&&Object.keys(g.attributes).length===4&&!Object.keys(g.morphAttributes).length,'exact prior PBR channels');
 const src=g.index?g.toNonIndexed():g,ng=new T.BufferGeometry();
 for(const k of attrs){const a=src.getAttribute(k),v=new Float32Array(a.array.length+r[k].length);v.set(a.array);v.set(r[k],a.array.length);ng.setAttribute(k,new T.BufferAttribute(v,a.itemSize,a.normalized))}
 if(src!==g)src.dispose();ng.computeBoundingBox();ng.computeBoundingSphere();return ng;
}
export function createR26EntranceArchitecture(){let cache=null;return {
 augment(root,e){
  ck(e?.actualR25QualifiedTotalTriangles===34319&&e?.actualR25AshlarFacing?.actualFacingWalls===5,'exact R25 Warden keep provenance');
  if(!cache){
   const b=buildEntranceAndQuoins(),entries=new Map();
   for(const [k,r]of b.rows){
    const name='actual-original-warden-'+k,m=root.getObjectByName(name);
    ck(m?.isMesh&&m.material?.isMeshStandardMaterial&&m.material.vertexColors&&!m.material.transparent,'exact authored donor '+name);
    if(k==='roof'||k==='timber'||k==='stone')ck(m.material.map&&m.material.normalMap&&m.material.roughnessMap,'licensed PBR objects '+name);
    entries.set(name,{old:m.geometry,mat:m.material,next:appendEntrance(m.geometry,r)});
   }
   cache={entries,report:{...b.stats,actualAddedTriangles:b.added,actualSourcePositionsNormalsUvsColorsRetained:true,actualNoNewMaterialDraws:0,actualNativeFootprintUnchanged:true,actualExistingMaterialObjectsUnchanged:true,actualNoNativeEntityAdded:true}};
  }
  for(const [name,r]of cache.entries){const m=root.getObjectByName(name);ck(m?.geometry===r.old&&m.material===r.mat,'immutable exact donor reuse '+name);m.geometry=r.next}
  return cache.report;
 },dispose(){for(const r of cache?.entries.values()??[])r.next.dispose();cache=null;}
}}
"""
def transform_scene(s):
 return once(s,'./compatibility-r25-town-pilot.mjs','./compatibility-r26-town-pilot.mjs')
def overlay(p):
 d=Path(p)/'runtime'
 town=(d/'compatibility-r25-town-pilot.mjs').read_text()
 town=once(town,"import {createR25AshlarFacing} from './compatibility-r25-ashlar-facing.mjs';","import {createR25AshlarFacing} from './compatibility-r25-ashlar-facing.mjs';\nimport {createR26EntranceArchitecture} from './compatibility-r26-entrance-architecture.mjs';")
 town=once(town,'r25Facing=createR25AshlarFacing();','r25Facing=createR25AshlarFacing(),r26Entrance=createR26EntranceArchitecture();')
 town=once(town,'actualR25QualifiedTotalTriangles:composed.qualified_total_triangles};','''actualR25QualifiedTotalTriangles:composed.qualified_total_triangles};
       const r26=r26Entrance.augment(composed.node,composed.evidence);
       composed.qualified_total_triangles+=r26.actualAddedTriangles;
       composed.evidence={...composed.evidence,actualR26EntranceArchitecture:r26,actualR26QualifiedTotalTriangles:composed.qualified_total_triangles};''')
 town=once(town,'o.court.actualR25QualifiedTotalTriangles??','o.court.actualR26QualifiedTotalTriangles??o.court.actualR25QualifiedTotalTriangles??')
 town=once(town,'r25Facing.dispose();court?.dispose()','r25Facing.dispose();r26Entrance.dispose();court?.dispose()')
 return {'runtime/compatibility-r26-entrance-architecture.mjs':DETAIL.encode(),'runtime/compatibility-r26-town-pilot.mjs':town.encode()}
