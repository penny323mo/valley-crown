"""R15 recognizable Warden fortress tower replacement. Exact R14 additive source.
Only own fully visible original keep geometry; native placement/fog and materials untouched.
"""
from pathlib import Path

def once(s,a,b):
 if s.count(a)!=1: raise ValueError('R15 architecture exact source anchor '+a[:80])
 return s.replace(a,b,1)

def transform_scene(s):
 return once(s,'./compatibility-r14-town-pilot.mjs','./compatibility-r15-town-pilot.mjs')

def transform_town(s):
 s=once(s,"import {createR13Gatefront} from './compatibility-r13-gatefront.mjs';", "import {createR13Gatefront} from './compatibility-r13-gatefront.mjs';\nimport {createR15CrownTower} from './compatibility-r15-crown-tower.mjs';")
 s=once(s,'r13Gate=createR13Gatefront();','r13Gate=createR13Gatefront(),r15Tower=createR15CrownTower();')
 s=once(s,'composed.evidence={...composed.evidence,actualR13Gatefront:r13,actualR13QualifiedTotalTriangles:composed.qualified_total_triangles};','''composed.evidence={...composed.evidence,actualR13Gatefront:r13,actualR13QualifiedTotalTriangles:composed.qualified_total_triangles};
       const r15=r15Tower.replace(composed.node,composed.evidence);
       composed.qualified_total_triangles+=r15.actualNetTriangles;
       composed.evidence={...composed.evidence,actualR15CrownTower:r15,actualR15QualifiedTotalTriangles:composed.qualified_total_triangles};''')
 s=once(s,'o.court.actualR13QualifiedTotalTriangles??','o.court.actualR15QualifiedTotalTriangles??o.court.actualR13QualifiedTotalTriangles??')
 s=once(s,'r13Gate.dispose();court?.dispose();','r13Gate.dispose();r15Tower.dispose();court?.dispose();')
 return s

ART=r'''import * as T from 'three/webgpu';
// Original two-storey slate-roofed watch and assembly crown: removes the
// low solid roof pavilion and replaces its mass with architecturally recessed
// windows, actual tiered cornices and distinct roof courses. Original floor
// footprint, lower donjon, licensed texture objects, and native input remain.
const ck=(ok,m)=>{if(!ok)throw Error('R15 actual original Warden crown: '+m)};
const X0=.54,X1=2.12,Z0=-2.10,Z1=-.33,CX=1.33,CZ=-1.215;
const low=4.49,band=5.24,wallTop=6.14,eave=6.22,peak=7.38,flagRise=.99;
const tint={stone:[.91,.88,.81],dressed:[.96,.91,.80],roof:[.78,.88,.99],lead:[.74,.78,.80],recess:[.11,.12,.13]};
const between=(n,a,b)=>n>=a-2e-5&&n<=b+2e-5;
const oldPavilionTriangle=(p,k)=>['stone','lead'].includes(k)&&p.every(([x,y,z])=>between(x,.47,2.19)&&between(z,-2.17,-.26)&&y>=4.49-2e-5);
export function buildCrownTower(){
 const rows=new Map(),stats={actualArchedUpperRecesses:0,actualLowerArrowSlits:0,actualPhysicalRoofTiles:0,actualBeltCourses:0,actualRoofPeakMetres:peak,actualOldRoofPeakMetres:6.43,actualFlagRaisedMetres:flagRise};
 function tri(k,a,b,c,out,col=tint[k]){
  const n=new T.Vector3(...b).sub(new T.Vector3(...a)).cross(new T.Vector3(...c).sub(new T.Vector3(...a)));ck(n.lengthSq()>1e-12,'nondegenerate original face');
  if(n.dot(new T.Vector3(...out))<0){[b,c]=[c,b];n.negate()}n.normalize();
  if(!rows.has(k))rows.set(k,{position:[],normal:[],uv:[],color:[]});const r=rows.get(k),av=n.toArray().map(Math.abs),axis=av.indexOf(Math.max(...av)),s=k==='roof'?1.10:k==='stone'?2.65:k==='dressed'?1.35:.9;
  for(const p of[a,b,c]){ck(p.every(Number.isFinite)&&between(p[0],.45,2.21)&&between(p[2],-2.19,-.24)&&between(p[1],low,peak+.08),'entire new footprint stays inside old pavilion section');r.position.push(...p);r.normal.push(...n.toArray());r.uv.push(...(axis===1?[p[0]/s,p[2]/s]:axis===0?[(n.x>0?-p[2]:p[2])/s,p[1]/s]:[(n.z>0?p[0]:-p[0])/s,p[1]/s]));r.color.push(...col);}
 }
 const quad=(k,a,b,c,d,o,t)=>{tri(k,a,b,c,o,t);tri(k,a,c,d,o,t)};
 function ring(k,A,B,col){const R=([y,d])=>[[X0-d,y,Z0-d],[X1+d,y,Z0-d],[X1+d,y,Z1+d],[X0-d,y,Z1+d]],a=R(A),b=R(B);for(let i=0;i<4;i++){const j=(i+1)%4;quad(k,a[i],a[j],b[j],b[i],[[0,0,-1],[1,0,0],[0,0,1],[-1,0,0]][i],col)}}
 // Attached lower walls retain a real narrow recessed arrow slit on each
 // face. Upper watch floor opens into two arched bays per side.
 for(const [side,v,u0,u1]of [[0,Z1,X0,X1],[1,Z0,X0,X1],[2,X1,Z0,Z1],[3,X0,Z0,Z1]]){
  const o=[[0,0,1],[0,0,-1],[1,0,0],[-1,0,0]][side],at=(u,y,d=0)=>side<2?[u,y,v+o[2]*d]:[v+o[0]*d,y,u],uAxis=side<2?[1,0,0]:[0,0,1],neg=uAxis.map(q=>-q);
  const face=(k,a,b,y,Y,d=0,t=tint[k])=>{if(b-a>1e-6&&Y-y>1e-6)quad(k,at(a,y,d),at(b,y,d),at(b,Y,d),at(a,Y,d),o,t)};
  function aperture(a,b,lo,spring,h,top,from){
   const mid=(a+b)/2,rad=(b-a)/2,depth=.16;
   face('stone',from,a,lo===5.45?band:low,top);face('stone',a,b,lo===5.45?band:low,lo);
   const arc=Array.from({length:9},(_,i)=>{const t=Math.PI*(1-i/8);return [mid+rad*Math.cos(t),spring+h*Math.sin(t),mid+(rad+.055)*Math.cos(t),spring+(h+.055)*Math.sin(t)]});
   for(let i=0;i<8;i++){const [u,y,U,Y]=arc[i],[v,z,V,Z]=arc[i+1];quad('stone',at(u,y),at(v,z),at(v,top),at(u,top),o);quad('dressed',at(u,y,.014),at(v,z,.014),at(V,Z,.014),at(U,Y,.014),o);quad('dressed',at(u,y,.014),at(u,y,-depth),at(v,z,-depth),at(v,z,.014),[0,-1,0],tint.dressed.map(x=>x*.75));tri('recess',at(mid,spring,-depth),at(u,y,-depth),at(v,z,-depth),o)}
   face('recess',a,b,lo,spring,-depth);
   // Recessed jambs, projecting dress-stone sill, no painted windows.
   for(const [x,n,dir]of[[a,uAxis,-1],[b,neg,1]]){quad('dressed',at(x,lo),at(x,spring),at(x,spring,-depth),at(x,lo,-depth),n);face('dressed',Math.min(x,x+dir*.047),Math.max(x,x+dir*.047),lo,spring,.015)}
   quad('dressed',at(a-.038,lo,.027),at(b+.038,lo,.027),at(b+.038,lo,-depth),at(a-.038,lo,-depth),[0,1,0]);face('dressed',a-.038,b+.038,lo-.045,lo,.027);
  }
  const c=(u0+u1)/2;aperture(c-.083,c+.083,4.71,4.99,.095,band,u0);face('stone',c+.083,u1,low,band);stats.actualLowerArrowSlits++;
  let cursor=u0;for(const f of[.27,.73]){const c=u0+(u1-u0)*f,a=c-.173,b=c+.173;aperture(a,b,5.45,5.90,.14,wallTop,cursor);cursor=b;stats.actualArchedUpperRecesses++;}face('stone',cursor,u1,band,wallTop);
 }
 for(const l of[[[4.49,.015],[4.57,.04]],[[5.20,0],[5.24,.054]],[[5.24,.054],[5.30,0]],[[6.09,0],[6.16,.071]],[[6.16,.071],[6.22,.071]]]){ring('dressed',...l);stats.actualBeltCourses++;}
 // Steep slate gables with a long ridge and physically layered overlapping
 // courses. Preserve exact old roof XZ envelope rather than widening it.
 const left=.47,right=2.19,z0=-2.17,z1=-.26;
 for(const z of[z0,z1]){const t=z===z0?-1:1;tri('stone',[X0,wallTop,z===z0?Z0:Z1],[X1,wallTop,z===z0?Z0:Z1],[CX,peak-.09,z===z0?Z0:Z1],[0,0,t]);}
 for(const [edge,sign]of[[left,-1],[right,1]]){
  const P=(u,t,offset=0)=>[edge+(CX-edge)*t,eave+(peak-eave)*t+offset,z0+(z1-z0)*u];
  quad('roof',P(0,0),P(1,0),P(1,1),P(0,1),[sign,1,0]);
  for(let j=0;j<8;j++)for(let i=-1;i<10;i++){
   const a=Math.max(0,(i-(j%2)*.5)/10),b=Math.min(1,(i+1-(j%2)*.5)/10-.012);if(b-a<.025)continue;
   const lo=j/8,hi=Math.min(1,(j+1.14)/8),c=.82+.16*((i*13+j*23+857)%19)/18,tt=tint.roof.map(v=>v*c);
   quad('roof',P(a,lo,.031),P(b,lo,.031),P(b,hi,.014),P(a,hi,.014),[sign,1,0],tt);quad('roof',P(a,lo,.009),P(b,lo,.009),P(b,lo,.031),P(a,lo,.031),[sign,0,0],tt.map(v=>v*.74));stats.actualPhysicalRoofTiles++;
  }
 }
 for(let i=0;i<12;i++){const z=z0+(z1-z0)*i/12,Z=z0+(z1-z0)*(i+1)/12-.009,y=peak+.005,Y=peak+.044,x=CX-.038,X=CX+.038;
  quad('lead',[x,Y,z],[X,Y,z],[X,Y,Z],[x,Y,Z],[0,1,0]);quad('lead',[x,y,z],[x,Y,z],[x,Y,Z],[x,y,Z],[-1,0,0]);quad('lead',[X,y,z],[X,y,Z],[X,Y,Z],[X,Y,z],[1,0,0]);}
 const n=[...rows.values()].reduce((s,r)=>s+r.position.length/9,0);ck(n<1800&&stats.actualArchedUpperRecesses===8&&stats.actualLowerArrowSlits===4&&stats.actualPhysicalRoofTiles>=150,'bounded complete replacement geometry');return {rows,stats,triangles:n};
}
const attrs=['position','normal','uv','color'];
export function replaceCrownBatch(g,extra,k){
 ck(g.index&&attrs.every(n=>g.getAttribute(n)?.isBufferAttribute)&&!Object.keys(g.morphAttributes).length,'exact admitted indexed original '+k);const rows={position:[],normal:[],uv:[],color:[]},pos=g.attributes.position,idx=g.index;let removed=0;
 for(let i=0;i<idx.count;i+=3){const ids=[idx.getX(i),idx.getX(i+1),idx.getX(i+2)],p=ids.map(v=>[pos.getX(v),pos.getY(v),pos.getZ(v)]);if(oldPavilionTriangle(p,k)){removed++;continue;}for(const v of ids)for(const n of attrs){const a=g.attributes[n];for(let j=0;j<a.itemSize;j++)rows[n].push(a.array[v*a.itemSize+j]);}}
 ck(removed===(k==='stone'?8:k==='lead'?24:0),'exact old pavilion replacement cardinality '+k);const out=new T.BufferGeometry();for(const n of attrs){const a=g.attributes[n];rows[n].push(...extra[n]);out.setAttribute(n,new T.Float32BufferAttribute(rows[n],a.itemSize,a.normalized));}out.computeBoundingBox();out.computeBoundingSphere();return {geometry:out,removed,added:extra.position.length/9};
}
function raisedFlag(g){ck(!g.index&&attrs.every(n=>g.getAttribute(n)?.isBufferAttribute),'exact actual R4 flag batch');const out=g.clone(),a=out.attributes.position;let shifted=0;for(let i=0;i<a.count;i++)if(a.getY(i)>=6.30){a.setY(i,a.getY(i)+flagRise);shifted++;}ck(shifted>0,'prior physical flag and pole above 6.3m');out.computeBoundingBox();out.computeBoundingSphere();return {geometry:out,shifted};}
export function createR15CrownTower(){let cache=null;return {replace(root,e){
 ck(e?.actualR13QualifiedTotalTriangles===19159,'exact actual R14 current Warden keep');if(!cache){const b=buildCrownTower(),batch=new Map(),flags=new Map();let removed=0;for(const [k,r]of b.rows){const name='actual-original-warden-'+k,m=root.getObjectByName(name);ck(m?.isMesh&&m.material?.isMeshStandardMaterial&&m.material.vertexColors&&!m.material.transparent,'real PBR original '+k);const d=replaceCrownBatch(m.geometry,r,k);removed+=d.removed;batch.set(name,{old:m.geometry,mat:m.material,next:d.geometry});}
 for(const k of ['wood','metal','cloth']){const name='r4-warden-'+k,m=root.getObjectByName(name);ck(m?.isMesh&&m.material?.isMeshStandardMaterial&&m.material.vertexColors,'real previously admitted flag batch '+k);const n=raisedFlag(m.geometry);flags.set(name,{old:m.geometry,mat:m.material,next:n.geometry,shifted:n.shifted});}
 ck(removed===32,'full old pavilion removed');cache={batch,flags,report:{...b.stats,actualOldPavilionRemovedTriangles:removed,actualNewTowerTriangles:b.triangles,actualNetTriangles:b.triangles-removed,actualExistingDrawBucketsPreserved:true,actualOriginalLicensedPBRMaterialObjectsUnchanged:true,actualNativeFootprintAndGateUnchanged:true,actualNativeModelMutation:false,actualShiftedFlagVertices:[...flags.values()].reduce((s,x)=>s+x.shifted,0)}};
 }
 for(const m of[cache.batch,cache.flags])for(const [name,v]of m){const q=root.getObjectByName(name);ck(q?.geometry===v.old&&q.material===v.mat,'same immutable source '+name);q.geometry=v.next;}return cache.report;
 },dispose(){for(const m of[cache?.batch,cache?.flags])for(const x of m?.values()??[])x.next.dispose();cache=null;}};}
'''

def overlay(p):
 d=Path(p)/'runtime'
 return {'runtime/compatibility-r15-town-pilot.mjs':transform_town((d/'compatibility-r14-town-pilot.mjs').read_text()).encode(),'runtime/compatibility-r15-crown-tower.mjs':ART.encode()}
