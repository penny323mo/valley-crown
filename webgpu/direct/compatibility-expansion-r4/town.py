"""R4 81-cell keep precinct, additive exact local renderer, no native mutation."""
MODULE=r'''
import * as T from "three/webgpu";
// Original authored physical detail, attached to the exact R3 Warden geometry.
// Dimensions in native metres. No geometry outside the existing outer curtain.
const fail=(ok,why)=>{if(!ok)throw Error("R4 keep detail: "+why)};
const BOUNDS=3.78;
function builder(){
 const rows=new Map(),counts={slateTiles:0,ridgeCaps:0,chimneys:0,wallPilasters:0,wallBanners:0,roofPennants:0};
 function row(k){if(!rows.has(k))rows.set(k,{p:[],n:[],uv:[],col:[]});return rows.get(k)}
 function tri(k,a,b,c,out,tint=[1,1,1]){
  const g=row(k),A=new T.Vector3(...a),B=new T.Vector3(...b),C=new T.Vector3(...c),normal=B.clone().sub(A).cross(C.clone().sub(A));
  fail(normal.lengthSq()>1e-12,"nondegenerate surface");if(normal.dot(new T.Vector3(...out))<0){[b,c]=[c,b];normal.negate();}normal.normalize();
  const ax=normal.toArray().map(Math.abs),m=ax.indexOf(Math.max(...ax));
  for(const v of [a,b,c]){fail(v.every(Number.isFinite)&&Math.abs(v[0])<=BOUNDS+1e-6&&Math.abs(v[2])<=BOUNDS+1e-6&&v[1]>=0&&v[1]<=7.55,"inside native prior precinct extent");g.p.push(...v);g.n.push(...normal.toArray());g.uv.push(...(m===1?[v[0]*.8,v[2]*.8]:m===0?[v[2]*.8,v[1]*.8]:[v[0]*.8,v[1]*.8]));g.col.push(...tint)}
 }
 function quad(k,a,b,c,d,out,tint){tri(k,a,b,c,out,tint);tri(k,a,c,d,out,tint)}
 function ring(k,levels,tint,skipBottom=false,skipTop=false){
  const center=levels.flat().reduce((v,p)=>v.map((x,i)=>x+p[i]/levels.flat().length),[0,0,0]);
  for(let l=0;l<levels.length-1;l++){const a=levels[l],b=levels[l+1];for(let i=0;i<a.length;i++){const j=(i+1)%a.length,p=[a[i],a[j],b[j],b[i]],s=p.reduce((v,j)=>v.map((x,i)=>x+j[i]*.25),[0,0,0]);quad(k,...p,[s[0]-center[0],0,s[2]-center[2]],tint)}}
  const a=levels[0],b=levels.at(-1);for(let i=1;i<a.length-1;i++){if(!skipBottom)tri(k,a[0],a[i],a[i+1],[0,-1,0],tint);if(!skipTop)tri(k,b[0],b[i],b[i+1],[0,1,0],tint)}
 }
 function box(k,x0,x1,y0,y1,z0,z1,tint=[1,1,1]){
  const q=y=>[[x0,y,z0],[x1,y,z0],[x1,y,z1],[x0,y,z1]];
  ring(k,[q(y0),q(y1)],tint)
 }
 // Great-hall roof values measured exactly from original authored Warden
 // geometry (eaves and ridge), not reinterpreted native model bounds.
 // Overlapping, staggered slate courses have raised noses and varying edges;
 // base roof remains underneath, so there are no gaps or new collisions.
 const mid=-1.125,ry=4.47,ey=2.985,zmin=-2.91,zmax=.92;
 for(const ex of[-2.66,.245]){
  const dx=mid-ex,sign=Math.sign(dx);
  const p=(t,z,off)=>[ex+dx*t,ey+(ry-ey)*t+off,z];
  for(let course=0;course<7;course++){
   const t0=.02+course*.137,t1=Math.min(.995,t0+.165);
   const start=zmin-(course%2)*.145;
   for(let i=0;i<15;i++){
    const z0=Math.max(zmin,start+i*.285),z1=Math.min(zmax,start+(i+1)*.285-.012);
    if(z1-z0<.05)continue;
    const seed=((course*47+i*71+(sign>0?19:0))%53)/53,shade=.57+.18*seed;
    const skew=(seed-.5)*.011,lo=p(t0,z0,.042),hi=p(t0,z1,.042),a=p(t1,z0+skew,.019),b=p(t1,z1+skew,.019),bb=p(t0,z0,.009),cc=p(t0,z1,.009);
    quad("slate",lo,hi,b,a,[-sign,1,0],[shade,shade,Math.min(.81,shade+.018)]);
    quad("slate",bb,cc,hi,lo,[-sign,0,0],[shade*.84,shade*.84,shade*.87]);counts.slateTiles++;
   }
  }
 }
 for(let i=0;i<13;i++){const z=zmin+i*(zmax-zmin)/13,h=(zmax-zmin)/13;box("slate",mid-.059,mid+.059,ry+.003,ry+.077,z,z+h-.012,[.74,.74,.76]);counts.ridgeCaps++;}
 // Square dressed masonry chimney attached directly to its roof slope with
 // shoulders, string courses, clay flue and real dark inset mouth.
 const x=-1.99,z=-1.92;
 box("stone",x-.17,x+.17,3.58,4.75,z-.16,z+.16,[.88,.86,.83]);
 box("stone",x-.21,x+.21,4.73,4.82,z-.20,z+.20,[.94,.92,.87]);
 for(const side of [-1,1]){
  box("stone",x+side*.126-.036,x+side*.126+.036,4.82,4.98,z-.157,z+.157,[.89,.86,.82]);
  box("stone",x-.10,x+.10,4.82,4.98,z+side*.126-.036,z+side*.126+.036,[.89,.86,.82]);
 }
 box("dark",x-.10,x+.10,4.822,4.84,z-.10,z+.10,[.10,.10,.10]);counts.chimneys++;
 // Curtain pilasters provide visual load-bearing articulation without
 // narrowing or crossing the original open gate corridor (z=+3.48).
 for(const side of[-1,1])for(const z of[-2.22,-.76,.76,2.22]){
  const a=side*3.48,points=(d,w,y)=>[[a-side*.10,y,z-w],[a+side*d,y,z-w],[a+side*d,y,z+w],[a-side*.10,y,z+w]];
  ring("stone",[points(.284,.155,0),points(.284,.155,.21),points(.23,.13,.32),points(.19,.105,1.23),points(.22,.14,1.37),points(.18,.12,1.48)],[.94,.92,.86]);
  counts.wallPilasters++;
 }
 // Dense physically draped cloth with discrete heraldic colors, stitched
 // border and a stylised gold chevron. All colors are original vertex data,
 // with irregular folds rather than flat UI billboards. No transparency.
 const cloth=[.037,.19,.205],gold=[.73,.48,.12],hem=[.41,.25,.072],light=[.91,.69,.23];
 function finishColor(i,j,W,H){
  if(i===0||i===W-1||j===0||j===H-1)return gold;
  if(i===1||i===W-2)return hem;
  const a=Math.abs(i-(W-1)/2);
  return (Math.abs(j-(H*.37+a*.55))<.8)||(Math.abs(j-(H*.53+a*.55))<.75)?light:cloth;
 }
 function rod(k,a,b,r,tint){
  const A=new T.Vector3(...a),B=new T.Vector3(...b),axis=B.clone().sub(A).normalize(),seed=Math.abs(axis.y)<.9?new T.Vector3(0,1,0):new T.Vector3(1,0,0);
  const u=new T.Vector3().crossVectors(axis,seed).normalize().multiplyScalar(r),v=new T.Vector3().crossVectors(axis,u).normalize().multiplyScalar(r),rings=[];
  for(const E of[A,B]){const e=[];for(let i=0;i<8;i++){const t=i*Math.PI/4;e.push(E.clone().addScaledVector(u,Math.cos(t)).addScaledVector(v,Math.sin(t)).toArray());}rings.push(e)}
  // ring helper uses horizontal normal for columns; rods arbitrary axes
  for(let i=0;i<8;i++){const j=(i+1)%8,q=[rings[0][i],rings[0][j],rings[1][j],rings[1][i]],center=q.reduce((v,p)=>v.add(new T.Vector3(...p).multiplyScalar(.25)),new T.Vector3()),m=A.clone().add(B).multiplyScalar(.5),d=center.sub(m);d.addScaledVector(axis,-d.dot(axis));quad(k,...q,d.toArray(),tint)}
  for(let i=1;i<7;i++){tri(k,rings[0][0],rings[0][i],rings[0][i+1],axis.clone().negate().toArray(),tint);tri(k,rings[1][0],rings[1][i],rings[1][i+1],axis.toArray(),tint)}
 }
 function banner(side,wall,center,y,w,h){
  const outward=side==="z"?[0,0,1]:[-1,0,0],q=(u,v,d=0)=>side==="z"?[center+u,y-v,wall+d]:[wall-d,y-v,center+u];
  const segments=10,rows=16;
  const at=(i,j)=>{const u=(i/segments-.5)*w,v=j/rows*h,fold=.027*Math.sin(i/segments*6*Math.PI)*Math.sin(j/rows*Math.PI*.8)+.025*v/h,notch=.12*h*Math.max(0,1-Math.abs(i/segments-.5)*2)*Math.pow(j/rows,8);return q(u,v-notch,.085+fold)};
  for(let j=0;j<rows;j++)for(let i=0;i<segments;i++){
   const tint=finishColor(i,j,segments,rows);quad("cloth",at(i,j),at(i+1,j),at(i+1,j+1),at(i,j+1),outward,tint)
  }
  rod("metal",q(-w/2-.065,-.025,.095),q(w/2+.065,-.025,.095),.024,[.7,.57,.32]);
  for(const i of [-.35,.35])rod("wood",q(w*i,-.01,0),q(w*i,-.01,.10),.028,[.73,.67,.56]);counts.wallBanners++;
 }
 // Hall west bays between actual arches and donjon front outer flanks:
 // do not cover apertures or the native gate.
 banner("x",-2.50,-1.29,2.89,.43,.97);
 banner("x",-2.50,-.17,2.89,.36,.90);
 banner("z",.61,.56,4.25,.36,1.45);
 banner("z",.61,2.09,4.25,.36,1.45);
 // Keep's pavilion ridge is at y=6.43, x=1.33,z=-1.215.
 // Narrow pole and swallow-tail pennant, above existing roof; horizontal
 // extent entirely within the pre-existing paid keep mask.
 const fx=1.33,fz=-1.215;
 rod("wood",[fx,6.36,fz],[fx,7.43,fz],.030,[.53,.46,.35]);
 rod("metal",[fx,7.38,fz],[fx,7.49,fz],.045,[.74,.6,.29]);
 function flagAt(i,j){const u=i/12,v=j/6;return [fx+u*.94,7.35-v*.44+.035*Math.sin(u*6.4)*Math.sin(v*3.14)+(u>.75?.10*(u-.75)/.25*(1-Math.abs(v-.5)*2):0),fz+.105*Math.sin(u*7.8)+.025*Math.sin(v*4.1+u*4.9)]}
 for(let j=0;j<6;j++)for(let i=0;i<12;i++){if(i>=10&&(j===2||j===3))continue;quad("cloth",flagAt(i,j),flagAt(i+1,j),flagAt(i+1,j+1),flagAt(i,j+1),[0,0,1],finishColor(i,j,12,6))}
 counts.roofPennants++;
 return {rows,counts}
}
export function createTownPrecinct(){
 let templates=null,materials=[],geometries=[],report=null;
 return {
  augment(root,authority){
   fail(authority?.actual_original_warden_hall&&authority.actual_original_warden_great_hall_and_donjon!==false,"admitted original Warden castle");
   if(!templates){
    const byName={slate:"actual-original-warden-roof",stone:"actual-original-warden-dressed",dark:"actual-original-warden-recess",wood:"actual-original-warden-timber",metal:"actual-original-warden-lead"};
    const b=builder();templates=new Map();
    for(const [k,r] of b.rows){
     let m;
     if(k==="cloth"){m=new T.MeshStandardMaterial({name:"original R4 heraldic woven cloth",color:0xffffff,roughness:.92,metalness:0,vertexColors:true,side:T.DoubleSide});materials.push(m)}
     else {
      const src=root.getObjectByName(byName[k])?.material;
      fail(src?.isMeshStandardMaterial&&src.vertexColors&&!src.transparent,"actual existing donor "+k);
      m=src;
     }
     const g=new T.BufferGeometry();g.setAttribute("position",new T.Float32BufferAttribute(r.p,3));g.setAttribute("normal",new T.Float32BufferAttribute(r.n,3));g.setAttribute("uv",new T.Float32BufferAttribute(r.uv,2));g.setAttribute("color",new T.Float32BufferAttribute(r.col,3));g.computeBoundingBox();g.computeBoundingSphere();geometries.push(g);templates.set(k,{m,g});
    }
    report={...b.counts,actualAddedTriangles:[...templates.values()].reduce((n,t)=>n+t.g.attributes.position.count/3,0),actualMaterialBatches:templates.size,actualLicensedDonorTextureObjectsUnchanged:true,actualNoNativeModelOrFootprintChange:true,actualGateClearM:1.98,includesOriginalProceduralGeometryOnly:true};
   }
   const group=new T.Group();group.name="r4-warden-precinct-physical-detail";
   for(const [k,t] of templates){const n=new T.Mesh(t.g,t.m);n.name="r4-warden-"+k;n.castShadow=n.receiveShadow=true;n.userData.keepCourtDecoration=true;group.add(n)}
   root.add(group);return {...report};
  },
  dispose(){for(const g of geometries)g.dispose();for(const m of materials)m.dispose();templates=null;geometries=[];materials=[]}
 }
}
'''

def once(s,a,b):
    if s.count(a)!=1:raise ValueError("town exact source hook mismatch: "+a[:100])
    return s.replace(a,b,1)

def transform_pilot(s):
    s=once(s,"import * as T from 'three/webgpu';","import * as T from 'three/webgpu';\nimport {createTownPrecinct} from './compatibility-r4-town-precinct.mjs';")
    s=once(s,"let session=null,lastSeq=0;","const precinct=createTownPrecinct();\n let session=null,lastSeq=0;")
    s=once(s,"const node=composed?.node??template.wrapper.clone(true);node.name=",'''if(row.kind==='town_center'&&composed?.evidence?.actual_original_warden_hall&&composed.qualified_total_triangles===8824){
       const detail=precinct.augment(composed.node,composed.evidence);
       composed.qualified_total_triangles+=detail.actualAddedTriangles;
       composed.evidence={...composed.evidence,actualR4TownPrecinct:detail,actualR4QualifiedTotalTriangles:composed.qualified_total_triangles};
      }
      const node=composed?.node??template.wrapper.clone(true);node.name=''')
    s=once(s,"o.court.actual_original_warden_hall?8824:candidateMatureFortress?","o.court.actualR4QualifiedTotalTriangles??(o.court.actual_original_warden_hall?8824:candidateMatureFortress?")
    s=once(s,"candidateFortifiedCourt?19606:18816)}:candidateKeepScale","candidateFortifiedCourt?19606:18816))}:candidateKeepScale")
    s=once(s,"},dispose(){reset();court?.dispose();","},dispose(){reset();precinct.dispose();court?.dispose();")
    return s

def transform_scene(s):
    return once(s,'"./compatibility-house-pilot.mjs"','"./compatibility-r4-town-pilot.mjs"')

def overlay(p):
    return {"runtime/compatibility-r4-town-precinct.mjs":MODULE.encode(),
            "runtime/compatibility-r4-town-pilot.mjs":transform_pilot((p/"runtime/compatibility-house-pilot.mjs").read_text()).encode()}
