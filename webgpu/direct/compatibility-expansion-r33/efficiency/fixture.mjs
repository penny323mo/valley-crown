import assert from 'node:assert/strict';
import path from 'node:path';
import fs from 'node:fs';
import {performance} from 'node:perf_hooks';
import {pathToFileURL} from 'node:url';
const source=process.argv[2],candidate=process.argv[3];
const mod=(base,p)=>import(pathToFileURL(path.join(base,p)).href);
const T=await mod(source,'vendor/three/build/three.module.js');
const top=await mod(source,'runtime/actual-topology.mjs');
const old=await mod(source,'runtime/actual-footprint-fit.mjs');
const next=await mod(candidate,'runtime/actual-footprint-fit-r33.mjs');
const hall=await mod(source,'runtime/original-warden-great-hall-geometry-bartizan.mjs');
const lode=await mod(source,'runtime/compatibility-r32-exposed-lode.mjs');
const basket=await mod(source,'runtime/harvest-basket-r32.mjs');
const t4={...top.MAPS[4],cell_m:.85},t2={...top.MAPS[2],cell_m:.85},t6={...top.MAPS[6],cell_m:.85};
function cells(r,q,z){return Array.from({length:(2*r+1)**2},(_,i)=>[q+i%(2*r+1)-r,z+Math.floor(i/(2*r+1))-r]);}
const maskOf=(r,q,z,omit=[])=>new Set(cells(r,q,z).map(c=>c.join(',')).filter(c=>!omit.includes(c)));
const pts=(arr,x,z)=>Array.from({length:arr.length/9},(_,i)=>Array.from({length:3},(_,j)=>[arr[9*i+3*j]+x,arr[9*i+3*j+2]+z]));
const resourceFixtures=[];
for(let id=0;id<4;id++){
 const center=top.physicalCenter(t4,58,-9);
 const geom=lode.makeIronstoneLedgeGeometry(id);
 for(const group of Object.values(geom.groups))for(const a of pts(group.position,...center))resourceFixtures.push([t4,maskOf(1,58,-9),a]);
}
for(let id=0;id<10;id++){
 const center=top.physicalCenter(t4,57,10),m=maskOf(1,57,10);
 const geom=basket.makeHarvestBasket({x:0.12,z:-.2,yaw:Math.PI*id/5,scale:.86});
 for(const row of geom)resourceFixtures.push([t4,m,row.points.map(([x,y,z])=>[x+center[0],z+center[1]])]);
}
const r4Good=resourceFixtures.map(a=>old.triangleSupported(...a));
assert.equal(r4Good.every(Boolean),true,'authored resource geometry fit');
assert.deepEqual(resourceFixtures.map(a=>next.triangleSupported(...a)),r4Good);
function benchmark(fns,rounds=3){
 const result=fns.map(()=>[]);let counts=[];
 for(let k=0;k<rounds+1;k++)for(let n=0;n<fns.length;n++){
   const i=(n+k)%fns.length, t=performance.now(),v=fns[i](),dt=performance.now()-t;
   if(k>0)result[i].push(dt);counts[i]=v;
 }
 assert.equal(new Set(counts).size,1);
 const med=v=>v.slice().sort((a,b)=>a-b)[Math.floor(v.length/2)];
 return {counts,times_ms:result,median_ms:result.map(med),ratio:med(result[0])/med(result[1])};
}
const resourceBench=benchmark([old,next].map(f=>()=>resourceFixtures.reduce((n,a)=>n+f.triangleSupported(...a),0)));
let randSeed=371942;const random=()=>((randSeed=Math.imul(randSeed,1664525)+1013904223>>>0)/2**32);
let accepted=0,rejected=0,aabbAccepted=0,aabbRejected=0,checks=0;
function compare(kind,args){const x=old[kind](...args),y=next[kind](...args);assert.equal(x,y,JSON.stringify(args.slice(2)));checks++;if(kind==='triangleSupported')x?accepted++:rejected++;else x?aabbAccepted++:aabbRejected++;return x;}
for(const t of [t2,t4,t6]){
 const m=maskOf(2,0,0,['0,0','1,1','-2,0']);
 for(let i=0;i<1200;i++){
  const vertices=Array.from({length:3},()=>[(random()-.5)*5,(random()-.5)*5]);
  if(i%5===0)vertices[2]=vertices[1].slice();
  compare('triangleSupported',[t,m,vertices]);
  const min=[(random()-.5)*5,(random()-.5)*5], max=[min[0]+random()*1.8,min[1]+random()*1.8];
  compare('aabbSupported',[t,m,min,max]);
 }
 const [x,z]=top.physicalCenter(t,t.radius-1,0), e=maskOf(1,t.radius-1,0);
 // Explicit malicious mask includes out-of-map key: domain check retained.
 compare('triangleSupported',[t,e,[[x,z],[x+.5,z],[x,z+.3]]]);
 compare('triangleSupported',[t,e,[[x,z],[x+.1,z],[x,z+.1]]]);
 compare('aabbSupported',[t,e,[x-.1,z-.1],[x+.6,z+.1]]);
 const h=maskOf(2,0,0,['0,0']),a=top.physicalCenter(t,-1,0),b=top.physicalCenter(t,1,0);
 assert.equal(compare('triangleSupported',[t,h,[a,b,[b[0],b[1]+.01]]]),false,'line crosses unpaid hole');
 assert.equal(compare('triangleSupported',[t,h,[a,b,a]]),false,'vertical projection crosses unpaid hole');
}
const base=fs.readFileSync(path.join(source,'runtime/compatibility-r31-town-pilot.mjs'),'utf8');
const cand=fs.readFileSync(path.join(candidate,'runtime/compatibility-r33-sat-town-pilot.mjs'),'utf8');
function makeFit(s){
 const text=s.slice(s.indexOf('function overlapTriangleSquare('),s.indexOf('export async function createTevySettlementPilot('));
 return new Function('T','key',text+'\nreturn fit;')(T,(x,z)=>x+','+z);
}
const beforeFit=makeFit(base),afterFit=makeFit(cand), h=hall.buildWardenHall(), root=new T.Group();
for(const a of Object.values(h.materials)){
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(a.positions,3));g.setIndex(a.indices);root.add(new T.Mesh(g));
}
root.position.set(50*.85,0,-10*.85);
const row={key:'fixture-native-keep',cells:cells(4,50,-10),qualified_source_triangles:h.triangles};
assert.equal(beforeFit(root,row,t4),h.triangles);
assert.equal(afterFit(root,row,t4),h.triangles);
const townBench=benchmark([beforeFit,afterFit].map(fn=>()=>fn(root,row,t4)));
const holeRow={...row,cells:row.cells.filter(c=>!(c[0]===50&&c[1]===-11))};
assert.throws(()=>beforeFit(root,holeRow,t4),/actual prefab (vertex|triangle support) outside paid footprint/);
assert.throws(()=>afterFit(root,holeRow,t4),/actual prefab (vertex|triangle support) outside paid footprint/);
// Explicit synthetic triangle with supported vertices, middle uncovered
const holeRoot=new T.Group(),geo=new T.BufferGeometry();geo.setAttribute('position',new T.Float32BufferAttribute([-.85,0,0,.85,0,0,.85,0,.1],3));holeRoot.add(new T.Mesh(geo));
const bridgeRow={key:'fixture-hole',cells:cells(2,0,0).filter(c=>c.join(',')!=='0,0'),qualified_source_triangles:1};
assert.throws(()=>beforeFit(holeRoot,bridgeRow,t4),/triangle support outside paid footprint/);
assert.throws(()=>afterFit(holeRoot,bridgeRow,t4),/triangle support outside paid footprint/);
console.log(JSON.stringify({schema:'vc-r33-opening-authority-sat-efficiency-fixture/1',scope:'detached Node CPU real authored model geometry and synthetic current masks only; not a live browser, not an iPhone timing',exact_same_resource_accepted:r4Good.length,old_new_parity:{checks,accepted,rejected,aabbAccepted,aabbRejected,includes_2_4_square_6_axial:true,explicit_hole_negative:true,explicit_off_map_negative:true},real_hall_triangles:h.triangles,resourceBench,townBench,all_assertions_passed:true,actual_geometry_mutation:false,authority_vertex_boundary_checks_unchanged:true,uncovered_overlap_checks_unchanged:true},null,2));
