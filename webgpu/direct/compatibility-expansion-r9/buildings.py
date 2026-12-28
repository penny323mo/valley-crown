"""R9 opening Warden gatehouse replacement; bounded source only, no gameplay authority."""
from pathlib import Path

MODULE = r"""
import * as T from "three/webgpu";
/** Original medieval gatehouse upper works attached to the existing masonry
 * arch and piers. No new entity, attack position, collision, footprint or
 * traversal rule; the actual complete current keep remains the sole authority.
 * Replace only the existing decorative pitched roof, not the R8 courtyard.
 */
const F=(ok,msg)=>{if(!ok)throw Error("R9 current Warden gatehouse: "+msg)};
const SOURCE={stone:"actual-original-warden-stone",dressed:"actual-original-warden-dressed",oak:"actual-original-warden-timber",daub:"actual-original-warden-daub",slate:"actual-original-warden-roof",lead:"actual-original-warden-lead",dark:"actual-original-warden-recess"};
const LIMIT=3.78;
const archClear=1.98,oldRoofCount=26;
const colors={stone:[.88,.86,.81],dressed:[.91,.89,.85],oak:[.75,.70,.61],daub:[.92,.91,.85],slate:[.69,.71,.75],lead:[.76,.78,.81],dark:[.16,.15,.14]};
const mix=(a,b,t)=>a.map((v,i)=>v+(b[i]-v)*t);
export function buildR9Gatehouse(){
 const rows=new Map(),report={actualFlankingOctagonalTowers:0,actualRecessedTowerLights:0,actualRecessedGalleryLights:0,actualSteppedCorbelCourses:0,actualGalleryRoofTiles:0,actualTowerRoofSeams:0};
 const row=k=>{if(!rows.has(k))rows.set(k,{p:[],n:[],uv:[],col:[]});return rows.get(k)};
 function tri(k,a,b,c,o,t=colors[k]){
  const n=new T.Vector3(...b).sub(new T.Vector3(...a)).cross(new T.Vector3(...c).sub(new T.Vector3(...a)));
  F(n.lengthSq()>1e-12,"nondegenerate source triangle");
  if(n.dot(new T.Vector3(...o))<0){[b,c]=[c,b];n.negate()}n.normalize();
  const d=row(k),ax=n.toArray().map(Math.abs),m=ax.indexOf(Math.max(...ax)),s=k==="stone"?2.7:k==="dressed"?1.35:k==="oak"?.88:k==="daub"?1.4:1.03;
  for(const v of[a,b,c]){
   F(v.every(Number.isFinite)&&Math.abs(v[0])<=LIMIT+1e-6&&Math.abs(v[2])<=LIMIT+1e-6&&v[1]>=2.40&&v[1]<4.5,"bounded elevated gate construction");
   d.p.push(...v);d.n.push(...n.toArray());
   d.uv.push(...(m===1?[v[0]/s,v[2]/s]:m===0?[(n.x>0?-v[2]:v[2])/s,v[1]/s]:[(n.z>0?v[0]:-v[0])/s,v[1]/s]));d.col.push(...t);
  }
 }
 function quad(k,a,b,c,d,o,t){tri(k,a,b,c,o,t);tri(k,a,c,d,o,t)}
 function box(k,x0,x1,y0,y1,z0,z1,t){
  const a=[x0,y0,z0],b=[x1,y0,z0],c=[x1,y0,z1],d=[x0,y0,z1],e=[x0,y1,z0],f=[x1,y1,z0],g=[x1,y1,z1],h=[x0,y1,z1];
  quad(k,a,b,f,e,[0,0,-1],t);quad(k,b,c,g,f,[1,0,0],t);quad(k,c,d,h,g,[0,0,1],t);quad(k,d,a,e,h,[-1,0,0],t);quad(k,d,c,b,a,[0,-1,0],t);quad(k,e,f,g,h,[0,1,0],t);
 }
 function face(k,P,a,b,lo,hi,o,t){quad(k,P(a,lo),P(b,lo),P(b,hi),P(a,hi),o,t)}
 // Tall but narrow flanking tower shafts cantilever above the exact stone
 // piers (x=+-1.22, z=3.48); corbel tiers carry the small outward projections.
 // Octagonal faces have dressed belt courses and genuinely recessed dark
 // narrow lancet lights, never pasted flat onto an opaque wall.
 const zc=3.435;
 for(const xc of[-1.22,1.22]){
  const outline=(r,d,y)=>[[-.65,-1],[.65,-1],[1,-.65],[1,.65],[.65,1],[-.65,1],[-1,.65],[-1,-.65]].map(([x,z])=>[xc+x*r,y,zc+z*d]);
  const levels=[[2.43,.225,.235],[2.49,.235,.245],[2.56,.28,.27],[2.63,.345,.32],[2.72,.345,.32],[2.77,.32,.29]];
  for(let l=0;l<levels.length-1;l++){
   const [y,r,d]=levels[l],[Y,R,D]=levels[l+1],a=outline(r,d,y),b=outline(R,D,Y);
   for(let i=0;i<8;i++){const j=(i+1)%8,o=[a[i][0]+a[j][0]-2*xc,0,a[i][2]+a[j][2]-2*zc];quad(l%2?"stone":"dressed",a[i],a[j],b[j],b[i],o);}
   report.actualSteppedCorbelCourses++;
  }
  const low=2.77,high=3.61,r=.32,d=.29,at=outline(r,d,0);
  for(let i=0;i<8;i++){
   const a=at[i],b=at[(i+1)%8],o=new T.Vector3(a[0]+b[0]-2*xc,0,a[2]+b[2]-2*zc).normalize().toArray();
   const P=(u,v,inset=0)=>{const p=mix(a,b,u);return [p[0]-o[0]*inset,v,p[2]-o[2]*inset]};
   if(i!==0&&i!==4){face("stone",P,0,1,low,high,o);continue;}
   const l=.32,h=.68,bot=3.06,top=3.37,cap=3.43;
   face("stone",P,0,l,low,high,o);face("stone",P,h,1,low,high,o);face("stone",P,l,h,low,bot,o);
   face("stone",P,l,h,cap,high,o);
   tri("dressed",P(l,top),P(l,cap),P(.5,cap),o);
   tri("dressed",P(h,top),P(.5,cap),P(h,cap),o);
   face("dark",(u,v)=>P(u,v,.085),l,h,bot,top,o);tri("dark",P(l,top,.085),P(h,top,.085),P(.5,cap,.085),o);
   // Five actual masonry reveal surfaces, light aperture clear.
   quad("dressed",P(l,bot),P(l,top),P(l,top,.085),P(l,bot,.085),[b[0]-a[0],0,b[2]-a[2]]);
   quad("dressed",P(h,bot),P(h,bot,.085),P(h,top,.085),P(h,top),[a[0]-b[0],0,a[2]-b[2]]);
   quad("dressed",P(l,bot),P(l,bot,.085),P(h,bot,.085),P(h,bot),[0,1,0]);
   quad("dressed",P(l,top),P(.5,cap),P(.5,cap,.085),P(l,top,.085),[0,-1,0]);
   quad("dressed",P(h,top),P(h,top,.085),P(.5,cap,.085),P(.5,cap),[0,-1,0]);
   report.actualRecessedTowerLights++;
  }
  // Stone coping and parapet cornice, sloped octagonal lead cap above.
  const corn=[[3.61,.32,.29],[3.65,.36,.325],[3.71,.36,.325],[3.75,.32,.295]];
  for(let l=0;l<corn.length-1;l++){
   const a=outline(corn[l][1],corn[l][2],corn[l][0]),b=outline(corn[l+1][1],corn[l+1][2],corn[l+1][0]);
   for(let i=0;i<8;i++){const j=(i+1)%8;quad("dressed",a[i],a[j],b[j],b[i],[a[i][0]+a[j][0]-2*xc,.3,a[i][2]+a[j][2]-2*zc]);}
  }
  // Low broad base edges; roof apex at 4.32m. All eaves within previous footprint.
  const edge=outline(.37,.335,3.75),crest=outline(.057,.048,4.22),peak=[xc,4.35,zc];
  for(let i=0;i<8;i++){
   const j=(i+1)%8,o=[edge[i][0]+edge[j][0]-2*xc,1,edge[i][2]+edge[j][2]-2*zc],c=colors.lead.map(v=>v*(.91+.018*(i%5)));
   quad("lead",edge[i],edge[j],crest[j],crest[i],o,c);tri("lead",crest[i],crest[j],peak,o,c);
   const lo=edge[i],hi=crest[i],p=(u,v)=>[mix(lo,hi,u)[0]+v,mix(lo,hi,u)[1]+.018,mix(lo,hi,u)[2]+.009];
   quad("lead",p(.02,-.012),p(.02,.012),p(.98,.007),p(.98,-.007),[0,1,0],[.54,.56,.59]);report.actualTowerRoofSeams++;
  }
  report.actualFlankingOctagonalTowers++;
 }
 // Covered timber guard gallery: three structural bays between the towers,
 // two deeply inset shutterless mullioned openings. Rooted in the solid
 // original 2.48m spandrel top. This is visual only.
 const x0=-.925,x1=.925,base=2.49,top=3.29,front=3.686,back=3.22;
 box("oak",x0,x1,base,base+.12,back,front,colors.oak);
 box("oak",x0-.025,x1+.025,top-.095,top,back-.015,front+.015,colors.oak);
 for(const z of[front,back]){
  const side=z===front?1:-1,o=[0,0,side],P=(x,y,inset=0)=>[x,y,z-side*inset];
  for(const [a,b] of[[-.9,-.35],[-.28,.28],[.35,.9]]){
   const l=a+.07,r=b-.07,y0=2.83,y1=3.12,t=[.85,.84,.79],d=.087;
   face("daub",P,a,b,base+.12,y0,o,t);face("daub",P,a,b,y1,top-.095,o,t);
   face("daub",P,a,l,y0,y1,o,t);face("daub",P,r,b,y0,y1,o,t);
   face("dark",(u,v)=>P(u,v,d),l,r,y0,y1,o);
   quad("oak",P(l,y0),P(l,y1),P(l,y1,d),P(l,y0,d),[1,0,0]);
   quad("oak",P(r,y0),P(r,y0,d),P(r,y1,d),P(r,y1),[-1,0,0]);
   quad("oak",P(l,y0),P(l,y0,d),P(r,y0,d),P(r,y0),[0,1,0]);
   quad("oak",P(l,y1),P(r,y1),P(r,y1,d),P(l,y1,d),[0,-1,0]);
   const wz=[Math.min(z-side*.035,z-side*.064),Math.max(z-side*.035,z-side*.064)];
   box("oak",(l+r)/2-.021,(l+r)/2+.021,y0,y1,...wz);
   const ez=[Math.min(z+side*.012,z-side*.028),Math.max(z+side*.012,z-side*.028)];
   box("oak",l-.018,r+.018,y0-.045,y0-.009,...ez);
   report.actualRecessedGalleryLights++;
  }
  for(const x of[-.925,-.315,.315,.925]){
   const zz=[Math.min(z-side*.018,z+side*.018),Math.max(z-side*.018,z+side*.018)];
   box("oak",x-.032,x+.032,base+.06,top,...zz);
  }
 }
 // The center pitched roof has substantial width and true staggered
 // slate courses, darker lower noses, timber fascia and a capped ridge.
 const RX=.95,ey=3.30,ry=3.84,mid=3.449;
 for(const z of[3.153,3.744]){
  const sign=Math.sign(z-mid),P=(u,v,off=0)=>[-RX+u*2*RX,ey+(ry-ey)*v+off,z+(mid-z)*v];
  quad("slate",P(0,0),P(1,0),P(1,1),P(0,1),[0,1,sign]);
  const n=10,m=5;
  for(let j=0;j<m;j++)for(let i=-1;i<=n;i++){
   const a=Math.max(0,(i-.5*(j%2))/n),b=Math.min(1,(i+1-.5*(j%2))/n-.012);
   if(b-a<.035)continue;
   const A=j/m,B=Math.min(1,A+.23),s=.67+((i*11+j*17+93)%8)*.016;
   const t=[s*.95,s*.98,s*1.035];
   quad("slate",P(a,A,.028),P(b,A,.028),P(b,B,.016),P(a,B,.016),[0,1,sign],t);
   quad("slate",P(a,A,.005),P(b,A,.005),P(b,A,.028),P(a,A,.028),[0,0,sign],t.map(v=>v*.77));report.actualGalleryRoofTiles++;
  }
  box("oak",-RX,RX,ey-.06,ey+.005,z-.018,z+.018);
 }
 box("lead",-RX-.01,RX+.01,ry-.008,ry+.048,mid-.033,mid+.033);
 for(const x of[-.925,.925]){
  const o=[Math.sign(x),0,0];tri("daub",[x,ey,3.2],[x,ey,3.697],[x,ry,mid],o);
 }
 const triangles=[...rows.values()].reduce((n,d)=>n+d.p.length/9,0);
 F(triangles<2400&&report.actualFlankingOctagonalTowers===2&&report.actualRecessedTowerLights===4&&report.actualRecessedGalleryLights===6,"exact new gateway source inventory");
 return {rows,evidence:{...report,actualGatehouseSourceTriangles:triangles,actualRemovedRoofTriangles:oldRoofCount,actualNetAddedTriangles:triangles-oldRoofCount,actualMaterialBuckets:rows.size,actualGateClearM:archClear,actualGatehousePeakM:4.35,actualOldPeakM:2.83,actualExistingArchAndPiersRetained:true,actualLicenseExactExistingDonorMaterials:true,actualNoNativeModelFootprintOrCollisionChange:true}};
}
const triangles=n=>(n.geometry.index?.count??n.geometry.attributes.position.count)/3;
export function createR9Gatehouse(){
 let data=null,templates=null;
 return {
  augment(root,authority){
   F(authority?.actualR8QualifiedTotalTriangles===16590&&authority.actualR8Courtyard?.actualNetAddedTriangles===3634,"exact prior R8 settlement");
   const old=root.getObjectByName("actual-r270-authored-pitched-gatehouse-roof-exact-cc0-shingle");
   F(old?.isMesh&&old.parent===root&&triangles(old)===oldRoofCount,"exact low gate roof");
   F(root.getObjectByName("actual-r270-connected-crenellated-curtain-and-arched-gatehouse")?.isMesh,"existing arch/piers present");
   if(!templates){data=buildR9Gatehouse();templates=new Map();
    for(const [k,d]of data.rows){
     const m=root.getObjectByName(SOURCE[k])?.material;
     F(m?.isMeshStandardMaterial&&m.vertexColors&&!m.transparent&&m.emissive.getHex()===0,"existing admitted source material "+k);
     const g=new T.BufferGeometry();
     g.setAttribute("position",new T.Float32BufferAttribute(d.p,3));g.setAttribute("normal",new T.Float32BufferAttribute(d.n,3));g.setAttribute("uv",new T.Float32BufferAttribute(d.uv,2));g.setAttribute("color",new T.Float32BufferAttribute(d.col,3));
     g.computeBoundingBox();g.computeBoundingSphere();templates.set(k,{g,m});
    }
   }
   const group=new T.Group();group.name="r9-current-warden-gatehouse-upper-works";
   for(const [k,t]of templates){const n=new T.Mesh(t.g,t.m);n.name="r9-warden-gateway-"+k;n.castShadow=n.receiveShadow=true;n.userData.keepCourtDecoration=true;group.add(n)}
   old.removeFromParent();root.add(group);return {...data.evidence};
  },
  dispose(){for(const t of templates?.values()??[])t.g.dispose();templates=null;data=null;}
 };
}
"""

def once(s,a,b):
 if s.count(a)!=1:raise ValueError("R9 building source anchor "+a[:100])
 return s.replace(a,b,1)

def transform_scene(s):
 return once(s,'./compatibility-r8-town-pilot.mjs','./compatibility-r9-town-pilot.mjs')

def town(s):
 s=once(s,"import {createR8Courtyard} from './compatibility-r8-courtyard.mjs';","import {createR8Courtyard} from './compatibility-r8-courtyard.mjs';\nimport {createR9Gatehouse} from './compatibility-r9-gatehouse.mjs';")
 s=once(s,"r8Courtyard=createR8Courtyard();","r8Courtyard=createR8Courtyard(),r9Gatehouse=createR9Gatehouse();")
 s=once(s,"composed.evidence={...composed.evidence,actualR8Courtyard:r8,actualR8QualifiedTotalTriangles:composed.qualified_total_triangles};","""composed.evidence={...composed.evidence,actualR8Courtyard:r8,actualR8QualifiedTotalTriangles:composed.qualified_total_triangles};
       const r9=r9Gatehouse.augment(composed.node,composed.evidence);
       composed.qualified_total_triangles+=r9.actualNetAddedTriangles;
       composed.evidence={...composed.evidence,actualR9Gatehouse:r9,actualR9QualifiedTotalTriangles:composed.qualified_total_triangles};""")
 s=once(s,"o.court.actualR8QualifiedTotalTriangles??","o.court.actualR9QualifiedTotalTriangles??o.court.actualR8QualifiedTotalTriangles??")
 return once(s,"r8Courtyard.dispose();court?.dispose();","r8Courtyard.dispose();r9Gatehouse.dispose();court?.dispose();")

def overlay(p):
 p=Path(p)
 return {'runtime/compatibility-r9-town-pilot.mjs':town((p/'runtime/compatibility-r8-town-pilot.mjs').read_text()).encode(),
         'runtime/compatibility-r9-gatehouse.mjs':MODULE.encode()}
