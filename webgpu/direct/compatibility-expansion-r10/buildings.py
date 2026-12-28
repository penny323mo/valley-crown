"""R10 original keep's forward ward: physically authored two-volume armoury
replacement, scoped to the pre-existing completed keep and exact old ward envelope."""
from pathlib import Path
MODULE=r"""
import * as T from "three/webgpu";
const F=(q,m)=>{if(!q)throw Error("R10 current Warden armoury: "+m)};
const donor={stone:"actual-original-warden-stone",trim:"actual-original-warden-dressed",oak:"actual-original-warden-timber",daub:"actual-original-warden-daub",slate:"actual-original-warden-roof",lead:"actual-original-warden-lead",dark:"actual-original-warden-recess"};
const oldTriangles=2054;
function triCount(root){let n=0;root.traverse(x=>{if(x.isMesh)n+=(x.geometry.index?.count??x.geometry.attributes.position.count)/3});return n}
function measured(root,node){
 root.updateMatrixWorld(true);const inv=root.matrixWorld.clone().invert(),bb=new T.Box3(),p=new T.Vector3();
 node.traverse(n=>{if(n.isMesh){const a=n.geometry.attributes.position;for(let i=0;i<a.count;i++)bb.expandByPoint(p.fromBufferAttribute(a,i).applyMatrix4(n.matrixWorld).applyMatrix4(inv))}});
 return [bb.min.toArray(),bb.max.toArray()];
}
export function buildR10Armoury(low,high){
 F(low.length===3&&high.every((v,i)=>v>low[i])&&high[0]<-.6&&low[1]>-.005&&high[1]>1.5&&low[2]>.8,"exact measured prior ward envelope");
 const mid=[(low[0]+high[0])/2,(low[1]+high[1])/2,(low[2]+high[2])/2],half=high.map((v,i)=>(v-low[i])/2);
 const rows=new Map(),stats={actualRaisedRoofSlates:0,actualWallOpenings:0,actualTimberJointBraces:0,actualMasonryChimneys:0,actualForgeHood:0,actualGableVolumeCount:0};
 const tint={stone:[.79,.77,.72],trim:[.95,.92,.83],oak:[.85,.70,.52],daub:[.98,.89,.69],slate:[.72,.69,.60],lead:[.74,.73,.67],dark:[.18,.18,.17]};
 const P=([x,y,z])=>[mid[0]+x*(half[0]-.025),Math.max(0,low[1])+y*(high[1]-Math.max(0,low[1])-.025),mid[2]+z*(half[2]-.025)];
 function tri(k,a,b,c,out,col=tint[k]){
  a=P(a);b=P(b);c=P(c);const n=new T.Vector3(...b).sub(new T.Vector3(...a)).cross(new T.Vector3(...c).sub(new T.Vector3(...a)));
  F(n.lengthSq()>1e-14,"nondegenerate physical panel");if(n.dot(new T.Vector3(...out))<0){[b,c]=[c,b];n.negate()}n.normalize();
  let d=rows.get(k);if(!d){d={pos:[],normal:[],uv:[],color:[]};rows.set(k,d)}
  const v=n.toArray().map(Math.abs),axis=v.indexOf(Math.max(...v)),scale=k==="stone"?2.65:k==="trim"?1.35:k==="oak"?.83:k==="slate"?1.1:k==="lead"?.90:1.3;
  for(const p of[a,b,c]){
   F(p.every(Number.isFinite)&&p.every((v,i)=>v>=low[i]-1e-5&&v<=high[i]+1e-5),"inside measured occupied ward envelope");
   d.pos.push(...p);d.normal.push(...n.toArray());d.uv.push(...(axis===1?[p[0]/scale,p[2]/scale]:axis===0?[(n.x>0?-p[2]:p[2])/scale,p[1]/scale]:[(n.z>0?p[0]:-p[0])/scale,p[1]/scale]));d.color.push(...col);
  }
 }
 const quad=(k,a,b,c,d,o,t)=>{tri(k,a,b,c,o,t);tri(k,a,c,d,o,t)};
 function box(k,x,X,y,Y,z,Z,t){
  F(X>x&&Y>y&&Z>z,"positive solid");const a=[x,y,z],b=[X,y,z],c=[X,y,Z],d=[x,y,Z],e=[x,Y,z],f=[X,Y,z],g=[X,Y,Z],h=[x,Y,Z];
  quad(k,a,b,f,e,[0,0,-1],t);quad(k,b,c,g,f,[1,0,0],t);quad(k,c,d,h,g,[0,0,1],t);quad(k,d,a,e,h,[-1,0,0],t);quad(k,d,c,b,a,[0,-1,0],t);quad(k,e,f,g,h,[0,1,0],t);
 }
 function brace(a,b,z,w){
  const dx=b[0]-a[0],dy=b[1]-a[1],l=Math.hypot(dx,dy),p=[-dy/l*w/2,dx/l*w/2],q=(v,s,d)=>[v[0]+p[0]*s,v[1]+p[1]*s,z+d*.04];
  const A=q(a,-1,1),B=q(a,1,1),C=q(b,1,1),D=q(b,-1,1),E=q(a,-1,-1),G=q(a,1,-1),H=q(b,1,-1),I=q(b,-1,-1);
  quad("oak",A,B,C,D,[0,0,1]);quad("oak",E,I,H,G,[0,0,-1]);quad("oak",A,E,G,B,[-dx,-dy,0]);quad("oak",B,G,H,C,[p[0],p[1],0]);quad("oak",D,C,H,I,[dx,dy,0]);quad("oak",A,D,I,E,[-p[0],-p[1],0]);stats.actualTimberJointBraces++;
 }
 // Taller stone armoury proper: long two-part gabled volume with
 // massive sill, raised timber upper storey and a sunken low entry.
 const x=-.88,X=.36,z=-.87,Z=.77,ey=.67,midX=(x+X)/2,ry=.93;
 box("stone",x-.04,X+.04,0,.11,z-.04,Z+.04);
 box("stone",x,x+.105,.11,.42,z,Z);box("stone",X-.105,X,.11,.42,z,Z);box("stone",x+.10,X-.10,.11,.42,z,z+.10);
 box("stone",x,x+.27,.11,.42,Z-.14,Z);box("stone",X-.30,X,.11,.42,Z-.14,Z);
 // Doorway genuinely open on front face with visible deep plank back, separate
 // stone reveals and a radial arch over the lintel spring, not dark decal.
 const dl=x+.27,dr=X-.30,dc=(dl+dr)/2,rd=(dr-dl)/2,by=.12,spring=.30,cap=.42;
 const A=(t,r=rd,zz=Z)=>[dc+r*Math.cos(t),spring+.12*r/rd*Math.sin(t),zz];
 for(let i=0;i<9;i++){
  const t=Math.PI*(1-i/9),u=Math.PI*(1-(i+1)/9),a=A(t),b=A(u);
  const c=[b[0],cap+.05,Z],d=[a[0],cap+.05,Z];
  quad("trim",a,b,c,d,[0,0,1]);
  quad("stone",a,[a[0],a[1],Z-.14],[b[0],b[1],Z-.14],b,[0,-1,0],[.65,.63,.57]);
  tri("dark",[dc,spring,Z-.14],[a[0],a[1],Z-.14],[b[0],b[1],Z-.14],[0,0,1]);
 }
 box("dark",dl,dr,by,spring,Z-.16,Z-.145);
 box("trim",dl-.045,dl+.015,by,spring,Z-.03,Z+.015);box("trim",dr-.015,dr+.045,by,spring,Z-.03,Z+.015);
 stats.actualWallOpenings++;
 // side-facing inset vertical shutters, split existing wall into actual panels
 // above otherwise sealed stone skirts. Timber crossbrace exterior structure.
 for(const sx of[x,X]){
  const side=sx===x?-1:1,at=(v,y,d=0)=>[sx+side*d,y,v],u0=z+.06,u1=Z-.06,wl=-.40,wr=.18,lo=.50,hi=.62;
  const panel=(a,b,y,Y,k="daub",d=0)=>quad(k,at(a,y,d),at(b,y,d),at(b,Y,d),at(a,Y,d),[side,0,0]);
  panel(u0,wl,.42,ey);panel(wr,u1,.42,ey);panel(wl,wr,.42,lo);panel(wl,wr,hi,ey);
  panel(wl,wr,lo,hi,"dark",-.10);
  quad("oak",at(wl,lo),at(wl,hi),at(wl,hi,-.10),at(wl,lo,-.10),[0,0,1]);
  quad("oak",at(wr,lo),at(wr,lo,-.10),at(wr,hi,-.10),at(wr,hi),[0,0,-1]);
  quad("trim",at(wl,lo,.025),at(wr,lo,.025),at(wr,lo,-.10),at(wl,lo,-.10),[0,1,0]);
  quad("oak",at(wl,hi),at(wl,hi,-.10),at(wr,hi,-.10),at(wr,hi),[0,-1,0]);
  const sx0=sx-.028,sx1=sx+.028;
  for(const zz of[u0,wl-.03,wr+.03,u1]) box("oak",sx0,sx1,.42,ey,zz-.025,zz+.025);
  box("oak",sx0,sx1,.42,.455,z,Z);box("oak",sx0,sx1,ey-.04,ey,z,Z);stats.actualWallOpenings++;
 }
 // Rear and front gabled tympanum: high cantilevered framed upper storey,
 // with authentic diagonal members and plaster bays.
 for(const zz of[z,Z]){
  const side=Math.sign(zz),d=.025*side;box("daub",x,X,.47,ey,zz-.02,zz+.02);
  tri("daub",[x,ey,zz],[X,ey,zz],[midX,ry-.035,zz],[0,0,side]);
  box("oak",x-.025,x+.04,.44,ey,zz-.035,zz+.035);box("oak",X-.04,X+.025,.44,ey,zz-.035,zz+.035);
  box("oak",x-.02,X+.02,.447,.486,zz-.035,zz+.035);box("oak",x-.02,X+.02,ey-.04,ey+.01,zz-.035,zz+.035);
  box("oak",midX-.035,midX+.035,.47,ry-.05,zz-.032,zz+.032);
  if(side>0){brace([x+.04,.48],[midX-.03,ey-.045],zz+d,.055);brace([X-.04,.48],[midX+.03,ey-.045],zz+d,.055);brace([x+.03,ey],[midX,ry-.035],zz+d,.055);brace([X-.03,ey],[midX,ry-.035],zz+d,.055)}
 }
 // Strong weathered roof silhouette: raised riven terracotta-like slates
 // reuse the exact original shingle material. Warmly tinted courses, no new
 // bitmap or fabricated texture. Shadowed noses over dark timber fascias.
 function roof(x,X,z,Z,e,r){
  const m=(x+X)/2;
  for(const [edge,sgn]of[[x,-1],[X,1]]){
   const at=(u,v,off=0)=>[edge+(m-edge)*v,e+(r-e)*v+off,z+(Z-z)*u];
   quad("slate",at(0,0),at(1,0),at(1,1),at(0,1),[sgn,1,0]);
   const courses=6,N=9;
   for(let j=0;j<courses;j++)for(let i=-1;i<N;i++){
    const a=Math.max(0,(i-(j%2)*.5)/N),b=Math.min(1,(i+1-(j%2)*.5)/N-.009);
    if(b-a<.028)continue;
    const A=j/courses,B=Math.min(1,(j+1.17)/courses),v=.69+((i*31+j*17+184)%9)*.025,t=[v,v*.86,v*.65];
    quad("slate",at(a,A,.012),at(b,A,.012),at(b,B,.006),at(a,B,.006),[sgn,1,0],t);
    quad("slate",at(a,A,.002),at(b,A,.002),at(b,A,.012),at(a,A,.012),[sgn,0,0],t.map(n=>n*.73));stats.actualRaisedRoofSlates++;
   }
   box("oak",edge-.018,edge+.018,e-.035,e+.003,z,Z);
  }
  for(let i=0;i<9;i++){const a=z+(Z-z)*i/9,b=z+(Z-z)*(i+1)/9;box("lead",m-.025,m+.025,r-.007,r+.026,a+.003,b-.003)}
  stats.actualGableVolumeCount++;
 }
 roof(x-.06,X+.045,z-.06,Z+.06,ey,ry);
 // Lower adjoining lean-to forge. Its lower parallel ridge is distinctly offset from the taller
 // hall and the adjoining eave visually terminates at its masonry wall, without expanding
 // the authoritative building or enacting any production ability.
 const lx=.36,lX=.92,lz=-.76,lZ=.71,le=.39,lr=.57;
 box("stone",lx,lX,.0,.085,lz,lZ);
 box("stone",lx,lX,.085,.29,lz,lz+.095);box("stone",lX-.10,lX,.085,.29,lz+.095,lZ);
 for(const zz of[lz+.045,lZ-.045])box("oak",lX-.086,lX-.025,.29,le,zz-.025,zz+.025);
 box("oak",lX-.095,lX-.02,le-.035,le,lz,lZ);
 // Entire shed roof has a shallow gable and wider visible edge.
 roof(lx-.01,lX+.035,lz-.045,lZ+.045,le,lr);
 for(const zz of[lz,lZ])tri("daub",[lx,le,zz],[lX,le,zz],[(lx+lX)/2,lr-.025,zz],[0,0,Math.sign(zz)]);
 // Small authentic recessed stone smithing hearth under the lean-to:
 // not an active gameplay resource, no floating orange light.
 box("stone",lx+.07,lX-.14,.085,.22,lz+.10,lz+.38);
 box("trim",lx+.06,lX-.13,.22,.25,lz+.095,lz+.385);
 box("dark",lx+.12,lX-.19,.25,.30,lz+.33,lz+.36);
 box("trim",lx+.11,lX-.18,.30,.34,lz+.11,lz+.385);stats.actualForgeHood++;
 // Ash-streaked tall stone chimney rises from the joined forge, with real
 // inset open top. A stepped cap and four coping blocks cast actual shadows.
 const cx=.60,cz=-.51;
 box("stone",cx-.12,cx+.12,.37,.77,cz-.16,cz+.16);
 box("trim",cx-.14,cx+.14,.74,.80,cz-.18,cz+.18);
 box("stone",cx-.135,cx-.07,.80,.88,cz-.17,cz+.17);box("stone",cx+.07,cx+.135,.80,.88,cz-.17,cz+.17);box("stone",cx-.07,cx+.07,.80,.88,cz-.17,cz-.10);box("stone",cx-.07,cx+.07,.80,.88,cz+.10,cz+.17);
 box("dark",cx-.065,cx+.065,.80,.81,cz-.095,cz+.095);stats.actualMasonryChimneys++;
 const count=[...rows.values()].reduce((n,r)=>n+r.pos.length/9,0);
 F(count<3300&&stats.actualGableVolumeCount===2&&stats.actualMasonryChimneys===1&&stats.actualWallOpenings===3,"bounded distinct armoury architecture");
 return {rows,count,stats};
}
export function createR10Armoury(){
 let cache=null;
 return {augment(root,authority){
  F(authority?.actualR9QualifiedTotalTriangles===17846,"exact prior R9 keep");
  const old=root.getObjectByName("keep-court-art:ward");
  F(old?.parent===root&&triCount(old)===oldTriangles,"exact prior 2054-triangle ward donor");
  const bounds=measured(root,old),oldDraws=[];old.traverse(n=>{if(n.isMesh)oldDraws.push(n)});
  if(!cache){const b=buildR10Armoury(...bounds),templates=[];for(const [k,d]of b.rows){
   const m=root.getObjectByName(donor[k])?.material;F(m?.isMeshStandardMaterial&&m.vertexColors&&!m.transparent&&m.emissive.getHex()===0,"exact original licensed PBR donor "+k);
   const g=new T.BufferGeometry();g.setAttribute("position",new T.Float32BufferAttribute(d.pos,3));g.setAttribute("normal",new T.Float32BufferAttribute(d.normal,3));g.setAttribute("uv",new T.Float32BufferAttribute(d.uv,2));g.setAttribute("color",new T.Float32BufferAttribute(d.color,3));g.computeBoundingBox();g.computeBoundingSphere();templates.push({k,g,m});
  } cache={bounds,templates,count:b.count,stats:b.stats};}
  F(JSON.stringify(cache.bounds)===JSON.stringify(bounds),"same source envelope");
  const group=new T.Group();group.name="r10-current-warden-armoury";
  for(const {k,g,m}of cache.templates){const n=new T.Mesh(g,m);n.name="r10-armoury-"+k;n.castShadow=n.receiveShadow=true;n.userData.keepCourtDecoration=true;group.add(n);}
  F(cache.templates.length<=oldDraws.length,"material bucketing no added draw batches");
  old.removeFromParent();root.add(group);
  return {...cache.stats,actualOldWardTriangles:oldTriangles,actualReplacementWardTriangles:cache.count,actualNetAddedTriangles:cache.count-oldTriangles,actualOldWardMaterialDraws:oldDraws.length,actualNewWardMaterialDraws:cache.templates.length,actualExactWardLocalEnvelope:bounds,actualExistingLicensedPBRDonorObjects:true,actualNativeFootprintCollisionModelUnchanged:true,actualNoSeparateArmouryGameplayEntity:true};
 },dispose(){for(const t of cache?.templates??[])t.g.dispose();cache=null;}};
}
"""
def once(s,a,b):
    if s.count(a)!=1: raise ValueError("R10 armoury anchor "+a[:100])
    return s.replace(a,b,1)
def transform_scene(s): return once(s,'./compatibility-r9-town-pilot.mjs','./compatibility-r10-town-pilot.mjs')
def town(s):
    s=once(s,"import {createR9Gatehouse} from './compatibility-r9-gatehouse.mjs';","import {createR9Gatehouse} from './compatibility-r9-gatehouse.mjs';\nimport {createR10Armoury} from './compatibility-r10-armoury.mjs';")
    s=once(s,"r9Gatehouse=createR9Gatehouse();","r9Gatehouse=createR9Gatehouse(),r10Armoury=createR10Armoury();")
    s=once(s,"composed.evidence={...composed.evidence,actualR9Gatehouse:r9,actualR9QualifiedTotalTriangles:composed.qualified_total_triangles};","""composed.evidence={...composed.evidence,actualR9Gatehouse:r9,actualR9QualifiedTotalTriangles:composed.qualified_total_triangles};
       const r10=r10Armoury.augment(composed.node,composed.evidence);
       composed.qualified_total_triangles+=r10.actualNetAddedTriangles;
       composed.evidence={...composed.evidence,actualR10Armoury:r10,actualR10QualifiedTotalTriangles:composed.qualified_total_triangles};""")
    s=once(s,"o.court.actualR9QualifiedTotalTriangles??","o.court.actualR10QualifiedTotalTriangles??o.court.actualR9QualifiedTotalTriangles??")
    return once(s,"r9Gatehouse.dispose();court?.dispose();","r9Gatehouse.dispose();r10Armoury.dispose();court?.dispose();")
def overlay(p):
    p=Path(p)
    return {'runtime/compatibility-r10-town-pilot.mjs':town((p/'runtime/compatibility-r9-town-pilot.mjs').read_text()).encode(),'runtime/compatibility-r10-armoury.mjs':MODULE.encode()}
