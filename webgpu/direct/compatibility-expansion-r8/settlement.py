"""R8 current Warden keep: replace decorative stall and courtyard plane with original
working service wing and physical flagstone paving, within the exact old envelope."""
from pathlib import Path

def once(s,a,b):
 if s.count(a)!=1:raise ValueError('R8 courtyard anchor '+a[:120])
 return s.replace(a,b,1)

MODULE=r'''
import * as T from "three/webgpu";
const F=(b,m)=>{if(!b)throw Error("R8 actual medieval courtyard: "+m)};
const NAMES={stone:"actual-original-warden-stone",dressed:"actual-original-warden-dressed",timber:"actual-original-warden-timber",daub:"actual-original-warden-daub",roof:"actual-original-warden-roof",lead:"actual-original-warden-lead",recess:"actual-original-warden-recess"};
const rand=(a,b,c=0)=>{let h=Math.imul(a+91,73856093)^Math.imul(b+37,19349663)^Math.imul(c+113,83492791);h^=h>>>13;return (h>>>0)/4294967295};
function builder(transform=(p=>p)){
 const rows=new Map();
 function tri(k,a,b,c,out,tint=[1,1,1]){
  a=transform(a);b=transform(b);c=transform(c);
  const A=new T.Vector3(...a),B=new T.Vector3(...b),C=new T.Vector3(...c),n=B.clone().sub(A).cross(C.clone().sub(A));F(n.lengthSq()>1e-13,"nondegenerate new facet");
  if(n.dot(new T.Vector3(...out))<0){[b,c]=[c,b];n.negate()}n.normalize();
  let d=rows.get(k);if(!d){d={p:[],n:[],uv:[],col:[]};rows.set(k,d)}
  const t=n.toArray().map(Math.abs),axis=t.indexOf(Math.max(...t)),scale=k==="roof"?1.1:k==="timber"?.83:k==="dressed"?1.35:k==="stone"?2.65:k==="pavers"?2.4:1.2;
  for(const p of [a,b,c]){F(p.every(Number.isFinite)&&Math.abs(p[0])<3.78001&&Math.abs(p[2])<3.78001&&p[1]>=0,"inside exact prior keep envelope");d.p.push(...p);d.n.push(...n.toArray());d.uv.push(...(axis===1?[p[0]/scale,p[2]/scale]:axis===0?[(n.x>0?-p[2]:p[2])/scale,p[1]/scale]:[(n.z>0?p[0]:-p[0])/scale,p[1]/scale]));d.col.push(...tint)}
 }
 function quad(k,a,b,c,d,o,t){tri(k,a,b,c,o,t);tri(k,a,c,d,o,t)}
 function box(k,x0,x1,y0,y1,z0,z1,t){F(x1>x0&&y1>y0&&z1>z0,"positive authored solid");
  const a=[x0,y0,z0],b=[x1,y0,z0],c=[x1,y0,z1],d=[x0,y0,z1],e=[x0,y1,z0],f=[x1,y1,z0],g=[x1,y1,z1],h=[x0,y1,z1];
  quad(k,a,b,f,e,[0,0,-1],t);quad(k,b,c,g,f,[1,0,0],t);quad(k,c,d,h,g,[0,0,1],t);quad(k,d,a,e,h,[-1,0,0],t);quad(k,e,f,g,h,[0,1,0],t);quad(k,d,c,b,a,[0,-1,0],t)
 }
 function beam(k,a,b,w,depth,t){
  // Oriented x/y joinery with real physical thickness, not flat overlay.
  const dx=b[0]-a[0],dy=b[1]-a[1],l=Math.hypot(dx,dy),ux=-dy/l*w/2,uy=dx/l*w/2;
  const q=(v,s,d)=>[v[0]+ux*s,v[1]+uy*s,v[2]+d*depth/2],p=[q(a,-1,-1),q(a,1,-1),q(b,1,-1),q(b,-1,-1),q(a,-1,1),q(a,1,1),q(b,1,1),q(b,-1,1)];
  quad(k,p[0],p[1],p[2],p[3],[0,0,-1],t);quad(k,p[4],p[7],p[6],p[5],[0,0,1],t);
  for(const [i,j,o]of [[0,1,[-dx,-dy,0]],[1,2,[ux,uy,0]],[2,3,[dx,dy,0]],[3,0,[-ux,-uy,0]]])quad(k,p[i],p[j],p[j+4],p[i+4],o,t);
 }
 return {rows,tri,quad,box,beam,triangles:()=>[...rows.values()].reduce((n,r)=>n+r.p.length/9,0)};
}

export function buildServiceWing(lo,hi){
 F(lo.length===3&&hi.length===3&&hi.every((x,i)=>x>lo[i]),"exact previous service volume");
 const center=[(lo[0]+hi[0])/2,0,(lo[2]+hi[2])/2],hx=(hi[0]-lo[0])/2-.025,hz=(hi[2]-lo[2])/2-.025,h=hi[1]-.025;
 F(hx>.8&&hz>.36&&h>1.6&&lo[1]>-.005&&center[0]>1.9&&center[2]>2.3,"actual service donor extent");
 // Compose physical quartermaster wing in smaller footprint than the existing
 // striped decorative stall. Ground is flat, joins are anchored and live
 // native entity/footprint remain untouched.
 const B=builder(p=>[center[0]+p[0]*hx,Math.max(0,lo[1])+p[1]*(h-Math.max(0,lo[1])),center[2]+p[2]*hz]),{box,quad,tri,beam}=B;
 const stone=[.77,.74,.65],lintel=[.9,.86,.76],oak=[.80,.69,.57],wall=[.98,.90,.72],roof=[.64,.62,.57],lead=[.49,.47,.42];
 box("stone",-.96,.96,0,.08,-.87,.87,stone);
 // Primary three-sided masonry sill and weatherboard partition. The front
 // remains genuinely open across the loading bay, dark interior, no decal.
 box("stone",-.91,-.78,.08,.27,-.82,.76,stone);
 box("stone",.78,.91,.08,.27,-.82,.76,stone);
 box("stone",-.78,.78,.08,.27,-.82,-.69,stone);
 // Wooden-plastered rear wall and partly closed side walls. Central face is
 // open so the visible service bay reads as shelter rather than a market cube.
 box("daub",-.78,.78,.27,.69,-.8,-.71,wall);
 for(const sign of [-1,1]){const a=sign<0?-.87:.78,b=a+.09;box("daub",a,b,.27,.69,-.71,.21,wall)}
 const xs=[-.87,0,.87],zs=[-.75,.69];
 for(const x of xs)for(const z of zs){box("dressed",x-.055,x+.055,.08,.20,z-.07,z+.07,lintel);box("timber",x-.042,x+.042,.20,.745,z-.055,z+.055,oak)}
 for(const z of zs)box("timber",-.92,.92,.68,.755,z-.055,z+.055,oak);
 for(const x of[-.87,.87])box("timber",x-.047,x+.047,.68,.755,-.78,.72,oak);
 // Sill course is visible on both rear and front of the masonry foundation;
 // physical floorboards cross the bay rather than floating stock pieces.
 for(let i=0;i<12;i++){const x=-.77+i*.129;box("timber",x,x+.117,.082,.104,-.71,.72,[.66+i%3*.035,.60+i%3*.035,.50+i%3*.035])}
 for(const z of zs){beam("timber",[-.87,.45,z],[-.56,.715,z],.058,.095,oak);beam("timber",[.87,.45,z],[.56,.715,z],.058,.095,oak)}
 for(const x of [-.46,.46])box("timber",x-.031,x+.031,.28,.7,-.83,-.70,oak);
 // Gable-roof ends are closed timber panels on the two side elevations.
 for(const x of[-.92,.92]){const s=Math.sign(x);tri("daub",[x,.745,-.76],[x,.745,.76],[x,.965,0],[s,0,0],wall)}
 // Solid paired pitched slate roof with thick eaves and staggered raised
 // roof plates. The projected ridge is broad enough to read from RTS camera.
 const E=.754,R=.98,Z=.98,X=.97,at=(x,z,up=0)=>[x,R-(R-E)*Math.abs(z)/Z+up,z];
 let tiles=0;
 for(const s of[-1,1]){
  const n=[0,1,s],z=s*Z;quad("roof",at(-X,z),at(X,z),at(X,0),at(-X,0),n,roof);
  quad("timber",[-X,E-.045,z],[X,E-.045,z],at(X,z),at(-X,z),[0,0,s],oak);
  for(let row=0;row<5;row++){
   const z0=s*Z*(1-row/5),z1=s*Z*Math.max(0,1-(row+1.11)/5);
   for(let j=0;j<8;j++){
    const x0=Math.max(-X,-X+j*.275-(row%2?.13:0)),x1=Math.min(X,-X+(j+1)*.275-(row%2?.13:0)-.012);if(x1-x0<.045)continue;
    const shade=.68+rand(row,j,s+1)*.18,col=[shade*.98,shade*.98,shade*.92];
    quad("roof",at(x0,z0,.015),at(x1,z0,.015),at(x1,z1,.006),at(x0,z1,.006),n,col);
    quad("roof",at(x0,z0,.001),at(x1,z0,.001),at(x1,z0,.015),at(x0,z0,.015),[0,0,s],col.map(x=>x*.83));tiles++;
   }
  }
 }
 for(let i=0;i<8;i++){const x=-X+i*(2*X/8);box("lead",x+.005,x+(2*X/8)-.005,.976,.994,-.035,.035,[.64,.61,.56])}
 // Visible physical casks: coopered bulging shape, independent dark hoops
 // and top faces. No gameplay stock claimed. Sit within floor, not gate.
 let casks=0;
 for(const [cx,cz,r,hh]of [[-.60,.30,.14,.24],[-.30,-.38,.13,.27],[.64,.32,.14,.25]]){
  const levels=[[.106,.87],[.106+hh*.17,.96],[.106+hh*.50,1],[.106+hh*.84,.96],[.106+hh,.82]],points=(i,j)=>{const [y,v]=levels[i],a=j*Math.PI/6;return[cx+Math.cos(a)*r*v,y,cz+Math.sin(a)*r*v]};
  for(let i=0;i<levels.length-1;i++)for(let j=0;j<12;j++){const a=(j+.5)*Math.PI/6,shade=.68+rand(i,j,casks)*.18;quad("timber",points(i,j),points(i,j+1),points(i+1,j+1),points(i+1,j),[Math.cos(a),0,Math.sin(a)],[shade,shade*.84,shade*.63])}
  const top=levels.at(-1)[0];for(let j=0;j<12;j++)tri("timber",[cx,top,cz],points(4,j),points(4,j+1),[0,1,0],oak);
  for(const y of [.106+hh*.16,.106+hh*.81])for(let j=0;j<12;j++){const at=(a,y)=>[cx+Math.cos(a)*r*.98,y,cz+Math.sin(a)*r*.98],a=j*Math.PI/6,b=(j+1)*Math.PI/6;quad("lead",at(a,y),at(b,y),at(b,y+.012),at(a,y+.012),[Math.cos((a+b)/2),0,Math.sin((a+b)/2)],lead)}
  casks++;
 }
 // Carpenter-made little storage chests in the loaded rear alcove; bar
 // straps and separate frame instead of plain boxes.
 for(const [x,z]of [[.21,-.43],[.53,-.43]]){
  box("timber",x-.12,x+.12,.106,.29,z-.12,z+.12,oak);
  for(const y of[.124,.266])box("timber",x-.125,x+.125,y,y+.024,z+.121,z+.139,[.63,.54,.44]);
 }
 return {...B,tiles,casks,bounds:[lo,hi]};
}

export function buildFlagstones(){
 const B=builder(),{quad,tri}=B;let flagstones=0,drainEdgings=0;
 // Same exact footprint as the previous two horizontal paving rectangles:
 // 5.75 by 2.77 court + native gateway threshold width 1.98. Mortar underlay
 // retains the old silhouette. Uneven beveled stone surfaces rise just 1-4cm
 // and do not relocate or visually narrow the passage.
 const mat=(x,z,base=1)=>{const v=base*(.80+rand(x,z)*.20);return[v,v*.98,v*.91]};
 function plane(k,x0,x1,z0,z1,y,col){quad(k,[x0,y,z0],[x0,y,z1],[x1,y,z1],[x1,y,z0],[0,1,0],col)}
 plane("pavers",-2.875,2.875,.645,3.415,.011,[.43,.42,.38]);plane("pavers",-.99,.99,3.415,3.72,.011,[.43,.42,.38]);
 function slab(x0,x1,z0,z1,i,j,central,edging=false){
  const w=x1-x0,l=z1-z0;if(w<.035||l<.035)return;
  const clip=Math.min(.025,w*.18,l*.18),cx=(x0+x1)/2,cz=(z0+z1)/2,g=.006;
  x0+=g;x1-=g;z0+=g;z1-=g;const ring=[[x0+clip,z0],[x1-clip,z0],[x1,z0+clip],[x1,z1-clip],[x1-clip,z1],[x0+clip,z1],[x0,z1-clip],[x0,z0+clip]];
  const y=.027+rand(i,j)*.013,col=mat(i,j,central?1.10:edging?.90:.79);
  for(let k=0;k<8;k++){
   const a=ring[k],b=ring[(k+1)%8],P=[a[0],y,a[1]],Q=[b[0],y,b[1]],AP=[a[0]+(cx-a[0])*.04,.015,a[1]+(cz-a[1])*.04],AQ=[b[0]+(cx-b[0])*.04,.015,b[1]+(cz-b[1])*.04];
   tri("pavers",[cx,y+.003,cz],P,Q,[0,1,0],col);
   quad("pavers",AP,AQ,Q,P,[(a[0]+b[0])/2-cx,0,(a[1]+b[1])/2-cz],col.map(t=>t*.66));
  }
  flagstones++;if(edging)drainEdgings++;
 }
 // A bright, worn central carriageway; narrower drainage setts along its
 // flanks, and broader court stone courses laid separately to avoid a tiled
 // grid look. Narrow dark mortar separates individual surfaces.
 for(const [x0,x1,z0,z1,w,l,central,edging,code]of [
  [-2.875,-1.11,.645,3.415,.38,.34,false,false,1],[-1.11,-.88,.645,3.415,.23,.27,false,true,2],
  [-.88,.88,.645,3.415,.33,.38,true,false,3],[.88,1.11,.645,3.415,.23,.27,false,true,4],
  [1.11,2.875,.645,3.415,.38,.34,false,false,5],[-.99,.99,3.415,3.72,.28,.31,true,false,6]
 ]){
  let z=z0,row=0;while(z<z1-.035){const Z=Math.min(z1,z+l*(.85+.30*rand(row,code))),shift=edging?0:(row%2?w*.45:0);let x=x0-shift,col=0;
   while(x<x1-.03){const X=Math.min(x1,x+w*(.84+.32*rand(col,row,code)));const xx=Math.max(x0,x);if(X-xx>.04)slab(xx,X,z,Z,row+code*100,col,central,edging);x=X;col++;}row++;z=Z;
  }
 }
 return {...B,flagstones,drainEdgings};
}

function localBounds(root,node){
 root.updateMatrixWorld(true);const inv=root.matrixWorld.clone().invert(),box=new T.Box3(),p=new T.Vector3();
 node.traverse(n=>{if(!n.isMesh)return;const a=n.geometry.getAttribute("position");for(let i=0;i<a.count;i++)box.expandByPoint(p.fromBufferAttribute(a,i).applyMatrix4(n.matrixWorld).applyMatrix4(inv))});
 return [box.min.toArray(),box.max.toArray()];
}
const count=node=>{let n=0;node.traverse(x=>{if(x.isMesh)n+=(x.geometry.index?.count??x.geometry.getAttribute("position").count)/3});return n};
export function createR8Courtyard(){
 let cache=null,geometries=[],materials=[];
 return {
 augment(root,authority){
  F(authority?.actualR7QualifiedTotalTriangles===12956&&authority.actualR7TownDetail?.actualAddedTriangles===948,"exact R7 performed keep source");
  const service=root.getObjectByName("keep-court-art:service"),pave=root.getObjectByName("keep-court-art:paving");
  F(service?.parent===root&&count(service)===1160&&pave?.parent===root&&count(pave)===4,"exact old decorative service and paving geometry");
  const bounds=localBounds(root,service),pm=pave.material;
  F(pm?.isMeshStandardMaterial&&pm.name==="VC_ACTUAL_MATURE_COURT_DIFFUSE_BOUNCE"&&pm.map&&pm.normalMap&&pm.roughnessMap&&pm.aoMap&&!pm.transparent,"same existing licensed paving material");
  if(!cache){
   const wing=buildServiceWing(...bounds),flag=buildFlagstones();
   const templates=[];
   for(const [k,d] of [...wing.rows,...flag.rows]){
    let m;
    if(k==="pavers"){m=pm.clone();m.name="R8 weathered flagstones and mortar";m.vertexColors=true;materials.push(m)}
    else {m=root.getObjectByName(NAMES[k])?.material;F(m?.isMeshStandardMaterial&&m.vertexColors&&!m.transparent,"exact original licensed PBR donor "+k)}
    const g=new T.BufferGeometry();g.setAttribute("position",new T.Float32BufferAttribute(d.p,3));g.setAttribute("normal",new T.Float32BufferAttribute(d.n,3));g.setAttribute("uv",new T.Float32BufferAttribute(d.uv,2));g.setAttribute("color",new T.Float32BufferAttribute(d.col,3));
    if(k==="pavers")g.setAttribute("uv1",new T.Float32BufferAttribute(d.uv,2));g.computeBoundingBox();g.computeBoundingSphere();geometries.push(g);templates.push({k,g,m});
   }
   cache={bounds,templates,wingTriangles:wing.triangles(),pavingTriangles:flag.triangles(),flags:flag.flagstones,drains:flag.drainEdgings,tiles:wing.tiles,casks:wing.casks};
  }
  F(JSON.stringify(cache.bounds)===JSON.stringify(bounds),"same precise donor bounds");
  const group=new T.Group();group.name="r8-current-keep-quartermaster-yard";
  for(const {k,g,m} of cache.templates){const n=new T.Mesh(g,m);n.name="r8-courtyard:"+k;n.castShadow=k!=="pavers";n.receiveShadow=true;n.userData.keepCourtDecoration=true;group.add(n)}
  // Verify replacement service vertices stay inside the precise old local
  // envelope before the unchanged existing full native current-cell SAT.
  const wingGroup=group.children.filter(n=>!n.name.endsWith(":pavers"));for(const n of wingGroup){const b=n.geometry.boundingBox;F(b.min.toArray().every((v,i)=>v>=bounds[0][i]-1e-5)&&b.max.toArray().every((v,i)=>v<=bounds[1][i]+1e-5),"service wing exact prior donor AABB");}
  service.removeFromParent();pave.removeFromParent();root.add(group);
  const added=cache.wingTriangles+cache.pavingTriangles-1164;
  return {actualPriorServiceTriangles:1160,actualPriorPavingTriangles:4,actualReplacementServiceTriangles:cache.wingTriangles,actualReplacementPavingTriangles:cache.pavingTriangles,actualNetAddedTriangles:added,actualStaggeredPhysicalFlagstones:cache.flags,actualDrainEdgeSetts:cache.drains,actualSlateRoofTiles:cache.tiles,actualStavedCasks:cache.casks,actualPriorServiceEnvelope:bounds,actualGateClearM:1.98,actualSourcePBRMaterialObjectsRetained:true,actualRetainedNativeKeepEntityAndFootprint:true,actualNoNativeEntitiesAdded:true,actualMaterialBatches:cache.templates.length};
 },
 dispose(){for(const g of geometries)g.dispose();for(const m of materials)m.dispose();cache=null;geometries=[];materials=[]}
 }
}
'''

def transform_scene(s):
 return once(s,'./compatibility-r7-town-pilot.mjs','./compatibility-r8-town-pilot.mjs')

def town(s):
 s=once(s,"import {createR7TownDetail} from './compatibility-r7-town-detail.mjs';","import {createR7TownDetail} from './compatibility-r7-town-detail.mjs';\nimport {createR8Courtyard} from './compatibility-r8-courtyard.mjs';")
 s=once(s,'const precinct=createTownPrecinct(),r7Detail=createR7TownDetail();','const precinct=createTownPrecinct(),r7Detail=createR7TownDetail(),r8Courtyard=createR8Courtyard();')
 s=once(s,'composed.evidence={...composed.evidence,actualR7TownDetail:r7,actualR7QualifiedTotalTriangles:composed.qualified_total_triangles};','''composed.evidence={...composed.evidence,actualR7TownDetail:r7,actualR7QualifiedTotalTriangles:composed.qualified_total_triangles};
       const r8=r8Courtyard.augment(composed.node,composed.evidence);
       composed.qualified_total_triangles+=r8.actualNetAddedTriangles;
       composed.evidence={...composed.evidence,actualR8Courtyard:r8,actualR8QualifiedTotalTriangles:composed.qualified_total_triangles};''')
 s=once(s,'o.court.actualR7QualifiedTotalTriangles??','o.court.actualR8QualifiedTotalTriangles??o.court.actualR7QualifiedTotalTriangles??')
 s=once(s,'reset();precinct.dispose();r7Detail.dispose();','reset();precinct.dispose();r7Detail.dispose();r8Courtyard.dispose();')
 return s

def overlay(p):
 p=Path(p)
 return {'runtime/compatibility-r8-town-pilot.mjs':town((p/'runtime/compatibility-r7-town-pilot.mjs').read_text()).encode(),
         'runtime/compatibility-r8-courtyard.mjs':MODULE.encode()}
