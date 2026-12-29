"""R23: readable royal civic roof palette and physically mounted broad
heraldic court textiles. Existing native keep only, all occupied mask gates
stay in place. Shared PBR source materials and textures are never mutated."""
from pathlib import Path

def once(s,a,b):
    if s.count(a)!=1: raise ValueError('R23 architecture exact anchor '+a[:150]+' count '+str(s.count(a)))
    return s.replace(a,b,1)

DETAIL=r"""
import * as T from 'three/webgpu';
const ck=(ok,m)=>{if(!ok) throw Error('R23 physically mounted court colours '+m)};
const attrs=['position','normal','uv','color'];
const sub=(a,b)=>a.map((v,i)=>v-b[i]),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0);
const norm=a=>{const l=Math.hypot(...a);ck(l>1e-8,'nondegenerate surface');return a.map(x=>x/l)};
const mix=(a,b,t)=>a.map((v,i)=>v+(b[i]-v)*t);
const teal=[.048,.30,.32],gold=[.88,.58,.165],dark=[.046,.15,.145],oak=[.55,.39,.24],bronze=[.72,.49,.235];
const clamp=(x,a,b)=>Math.min(b,Math.max(a,x));
export function buildCourtColours(){
 const rows=new Map();
 const stats={actualCornerStandardMasts:0,actualRoyalSwallowtailPennants:0,actualCurtainMountedBanners:0,actualClothFieldPanels:0,actualMountedBannerBrackets:0,actualNoGateOrArrowlightBlock:true,actualNewRooflineHeightM:5.85};
 function tri(k,a,b,c,o,col){
  let n=norm(cross(sub(b,a),sub(c,a)));if(dot(n,o)<0){[b,c]=[c,b];n=n.map(v=>-v)}
  if(!rows.has(k))rows.set(k,{position:[],normal:[],uv:[],color:[]});const q=rows.get(k);
  const ax=n.map(Math.abs).indexOf(Math.max(...n.map(Math.abs))),scale=k==='cloth'?.75:k==='wood'?.83:1;
  for(const p of [a,b,c]){
   ck(p.every(Number.isFinite)&&Math.abs(p[0])<=3.78&&Math.abs(p[2])<=3.78&&p[1]>.65&&p[1]<=5.85,'native 81-cell footprint and physical vertical envelope');
   q.position.push(...p);q.normal.push(...n);q.uv.push(...(ax===0?[p[2]/scale,p[1]/scale]:ax===1?[p[0]/scale,p[2]/scale]:[p[0]/scale,p[1]/scale]));q.color.push(...col);
  }
 }
 const quad=(k,a,b,c,d,o,col)=>{tri(k,a,b,c,o,col);tri(k,a,c,d,o,col)};
 function rod(k,a,b,r,col){
  const axis=norm(sub(b,a)),u=norm(cross(axis,Math.abs(axis[1])>.9?[1,0,0]:[0,1,0])),v=cross(axis,u),ring=(p,i)=>p.map((x,j)=>x+r*(Math.cos(i*Math.PI/3)*u[j]+Math.sin(i*Math.PI/3)*v[j]));
  for(let i=0;i<6;i++){const j=(i+1)%6,A=ring(a,i),B=ring(a,j),C=ring(b,j),D=ring(b,i),p=ring(a,i+.5);quad(k,A,B,C,D,sub(p,a),col);tri(k,a,B,A,axis.map(x=>-x),col);tri(k,b,D,C,axis,col)}
 }
 // Warden's banners use dimensional gold borders and a deliberately simple
 // original three-point crown motif, legible at normal RTS zoom. No text or
 // sprite overlaid on the world. Tessellated cloth seats on its crossed rod.
 function colour(u,v,wave){
  const border=u<.115||u>.885||v<.09||v>.88;
  const edge=u<.045||u>.955||v<.045||v>.95;
  const crownBase=v>.56&&v<.68&&u>.22&&u<.78;
  const crownProng=v>.27&&v<=.56&&[-.24,0,.24].some(x=>Math.abs(u-.5-x)<(v-.22)*.29+.025);
  return (edge?dark:border||crownBase||crownProng?gold:teal).map(x=>x*wave);
 }
 // Horizontal continuous flag inwards from the four genuine R16 corner roof
 // peaks. Masts bed into its existing lead cap; wings finish inside the
 // existing tower/keep occupied XZ mask. Corner flags deliberately adopt the
 // same medieval cloth treatment, not glowing faction UI markers.
 for(const sx of[-1,1])for(const sz of[-1,1]){
  const cx=sx*3.48,cz=sz*3.48,base=4.31,top=5.73,dir=-sx;
  rod('wood',[cx,base,cz],[cx,top,cz],.031,oak);
  for(const y of[base+.055,top-.13,top])rod('metal',[cx,y-.016,cz],[cx,y+.026,cz],.045,bronze);
  rod('metal',[cx,top+.022,cz],[cx,top+.115,cz],.022,gold);
  // 1.17m x .61m, sewn swallow-tail as part of actual mesh bottom edge.
  const N=12,M=6,w=1.17,h=.61;
  const at=(i,j)=>{const u=i/N,v=j/M,notch=.27*Math.pow(u,8)*(1-Math.pow(Math.abs(v-.5)*2,.72)),span=.03+w*u-notch,z=cz+(.075*Math.sin(u*Math.PI*2.4+v*1.7)+.028*Math.sin(u*11)*v)*Math.sin(u*Math.PI*.75);
   return [cx+dir*span,top-.105-h*v+.055*Math.sin(u*4.8)*Math.sin(v*Math.PI),z];
  };
  for(let j=0;j<M;j++)for(let i=0;i<N;i++){
   const u=(i+.5)/N,v=(j+.5)/M;quad('cloth',at(i,j),at(i+1,j),at(i+1,j+1),at(i,j+1),[0,0,1],colour(u,v,.95+.09*Math.sin(u*15+v*1.2)));stats.actualClothFieldPanels++;
  }
  for(const y of[top-.12,top-.69])rod('metal',[cx,y,cz],[cx+dir*.065,y,cz],.018,bronze);
  stats.actualCornerStandardMasts++;stats.actualRoyalSwallowtailPennants++;
 }
 // Each flank hangs between two exact R19 arrowlight bay centers. The rail
 // bolts into the actual stone outer parapet at 3.68 and sits proud at 3.74.
 // Front banners use the two short gate-side wings, never the open passage.
 const walls=[['rear','x',-1,-3.232,3.232],['left','z',-1,-3.232,3.232],['right','z',1,-3.232,3.232],['frontLeft','x',1,-3.232,-1.425],['frontRight','x',1,1.425,3.232]];
 for(const [name,axis,sign,start,end]of walls){
  const d=(end-start)/Math.floor((end-start)/.63),long=end-start>3.5,centres=long?[start+2*d,start+8*d]:[start+d];
  const o=axis==='x'?[0,0,sign]:[sign,0,0];
  for(const centre of centres){
   const w=long?.45:.54,h=1.19,top=1.987,N=8,M=14;
   ck(w/2+.072<d/2&&Math.abs(centre)>=(long?0:1.425+w/2),'between actual defensive arrowlight apertures and outside native gate');
   const P=(u,y,depth)=>axis==='x'?[centre+u,y,sign*depth]:[sign*depth,y,centre+u];
   const at=(i,j)=>{const u=i/N-.5,v=j/M,fold=.006*Math.sin(u*7*Math.PI)*Math.sin(v*Math.PI)+.004*v,notch=.13*(1-Math.abs(u)*2)*Math.pow(v,8);return P(u*w,top-h*v+notch,3.751+fold)};
   for(let i=0;i<N;i++)for(let j=0;j<M;j++){
    const u=(i+.5)/N,v=(j+.5)/M;quad('cloth',at(i,j),at(i+1,j),at(i+1,j+1),at(i,j+1),o,colour(u,v,1-.09*Math.sin(u*Math.PI*5)));stats.actualClothFieldPanels++;
   }
   rod('metal',P(-w/2-.036,top+.014,3.745),P(w/2+.036,top+.014,3.745),.016,bronze);
   for(const u of[-w*.39,w*.39]){rod('wood',P(u,top+.014,3.676),P(u,top+.014,3.745),.022,oak);stats.actualMountedBannerBrackets++}
   for(const u of[-w/2-.034,w/2+.034])rod('metal',P(u-.022,top+.014,3.745),P(u+.022,top+.014,3.745),.022,gold);
   stats.actualCurtainMountedBanners++;
  }
 }
 const added=[...rows.values()].reduce((n,q)=>n+q.position.length/9,0);
 ck(stats.actualCornerStandardMasts===4&&stats.actualCurtainMountedBanners===8&&stats.actualMountedBannerBrackets===16&&added<4400,'bounded exact cloth and mounts');
 return {rows,stats,added};
}
function append(g,q){
 ck(!g.index&&attrs.every(k=>g.getAttribute(k)?.isBufferAttribute)&&Object.keys(g.attributes).length===4&&!Object.keys(g.morphAttributes).length,'exact R22 source cloth/metal/wood attribute closure');
 const ng=new T.BufferGeometry();
 for(const k of attrs){const a=g.getAttribute(k),v=new Float32Array(a.array.length+q[k].length);v.set(a.array);v.set(q[k],a.array.length);ng.setAttribute(k,new T.BufferAttribute(v,a.itemSize,a.normalized))}
 ng.computeBoundingBox();ng.computeBoundingSphere();return ng;
}
// Distinct colour identity over a large visual surface, not metallic/glowing
// paint. Use the original textured slate, normal and roughness maps at the
// original UVs and geometry, with a restrained sky-blue glazed slate grade.
// Original per-tile light variation is retained, varied by the actual source
// vertex level. Contrasting worn warm stone trim remains nonemissive.
function gradeRoof(g){
 ck(attrs.every(k=>g.getAttribute(k)?.isBufferAttribute)&&g.getAttribute('color').itemSize===3&&!Object.keys(g.morphAttributes).length,'actual textured roof vertex channels');
 const next=g.clone(),a=next.getAttribute('color'),p=next.getAttribute('position'),normal=next.getAttribute('normal');
 for(let i=0;i<a.count;i++){
  const v=clamp((a.getX(i)+a.getY(i)+a.getZ(i))/3,0,1),grain=.94+.042*Math.cos(p.getX(i)*2.9+p.getZ(i)*4.1)+.018*Math.sin(p.getY(i)*5.6),edge=Math.max(.73,.82+.18*Math.max(0,normal.getY(i)));
  const light=(.20+.78*v)*grain*edge;
  a.setXYZ(i,light*.62,light*1.53,light*1.84);
 }
 return next;
}
export function createR23CourtColours(){let cache=null;return {
 augment(root,e){
  ck(e?.actualR22QualifiedTotalTriangles===28709&&e?.actualR22TownRegalia?.actualRaisedHallShields===2&&e?.actualR19CurtainWorks?.actualWallLengths===5&&e?.actualR16CornerTowers?.actualCornerTowers===4,'exact R22 native Warden keep');
  if(!cache){
   const art=buildCourtColours(),entries=new Map();
   for(const [k,row]of art.rows){
    const name='r4-warden-'+k,node=root.getObjectByName(name);
    ck(node?.isMesh&&node.material?.isMeshStandardMaterial&&node.material.vertexColors&&!node.material.transparent,'exact existing authored donor '+name);
    entries.set(name,{old:node.geometry,mat:node.material,next:append(node.geometry,row)});
   }
   for(const name of ['actual-original-warden-roof','r4-warden-slate','r9-warden-gateway-slate']){
    const n=root.getObjectByName(name);
    ck(n?.isMesh&&n.material?.isMeshStandardMaterial&&n.material.vertexColors&&n.material.map&&n.material.normalMap&&n.material.roughnessMap&&!n.material.transparent&&n.material.emissive.getHex()===0,'exact licensed physical roof '+name);
    entries.set(name,{old:n.geometry,mat:n.material,next:gradeRoof(n.geometry)});
   }
   cache={entries,report:{...art.stats,actualAddedTriangles:art.added,actualRoyalSlateRegradedBatches:3,actualNewMaterialDraws:0,actualNativeFootprintAndGateUnchanged:true,actualLicensedPbrTextureObjectsUnchanged:true,actualRoofPositionsNormalsUvsIndicesUnchanged:true,actualNoNativeEntityAdded:true}};
  }
  for(const [name,v]of cache.entries){const n=root.getObjectByName(name);ck(n?.geometry===v.old&&n.material===v.mat,'immutable exact source reuse '+name);n.geometry=v.next}
  return cache.report;
 },
 dispose(){for(const v of cache?.entries.values()??[])v.next.dispose();cache=null;}
}}
"""

def transform_scene(s):
    return once(s,'./compatibility-r22-town-pilot.mjs','./compatibility-r23-town-pilot.mjs')

def overlay(p):
    d=Path(p)/'runtime'
    town=(d/'compatibility-r22-town-pilot.mjs').read_text()
    town=once(town,"import {createR22TownRegalia} from './compatibility-r22-regalia-and-guild.mjs';","import {createR22TownRegalia} from './compatibility-r22-regalia-and-guild.mjs';\nimport {createR23CourtColours} from './compatibility-r23-court-colours.mjs';")
    town=once(town,'r22Regalia=createR22TownRegalia();','r22Regalia=createR22TownRegalia(),r23Colours=createR23CourtColours();')
    town=once(town,'actualR22QualifiedTotalTriangles:composed.qualified_total_triangles};','''actualR22QualifiedTotalTriangles:composed.qualified_total_triangles};
       const r23=r23Colours.augment(composed.node,composed.evidence);
       composed.qualified_total_triangles+=r23.actualAddedTriangles;
       composed.evidence={...composed.evidence,actualR23CourtColours:r23,actualR23QualifiedTotalTriangles:composed.qualified_total_triangles};''')
    town=once(town,'o.court.actualR22QualifiedTotalTriangles??','o.court.actualR23QualifiedTotalTriangles??o.court.actualR22QualifiedTotalTriangles??')
    town=once(town,'r22Regalia.dispose();court?.dispose()','r22Regalia.dispose();r23Colours.dispose();court?.dispose()')
    return {'runtime/compatibility-r23-court-colours.mjs':DETAIL.encode(),'runtime/compatibility-r23-town-pilot.mjs':town.encode()}
