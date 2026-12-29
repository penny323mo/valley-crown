import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import * as T from 'three/webgpu';
import {buildRoofLantern,createR34HallLantern} from './compatibility-r34-hall-lantern.mjs';
const source=process.argv[2]??'/tmp/vc-r33-candidate/package',receipt=process.argv[3]??'/tmp/vc-r33-smoke/receipt.json';
const m=await import(pathToFileURL(path.join(source,'runtime/original-warden-great-hall-geometry-bartizan.mjs')).href);
const sat=await import(pathToFileURL(path.join(source,'runtime/actual-footprint-fit-r33.mjs')).href);
const topo=await import(pathToFileURL(path.join(source,'runtime/actual-topology.mjs')).href);
const prior=JSON.parse(fs.readFileSync(receipt)).opening.settlement.rendered.find(x=>x.id==='keep:0');
assert.equal(prior.triangles,35531);assert.equal(prior.actual_current_occupied_cells,81);assert.equal(prior.actual_full_triangle_sat,true);
const geometry=m.buildWardenHall(),built=buildRoofLantern();
assert.equal(geometry.triangles,4158);assert.equal(built.added,882);
const root=new T.Group(),sourceGeometries=new Map(),sourceMaterials=new Map();
for(const [k,r]of Object.entries(geometry.materials)){
 const g=new T.BufferGeometry();
 g.setAttribute('position',new T.Float32BufferAttribute(r.positions,3));g.setAttribute('normal',new T.Float32BufferAttribute(r.normals,3));g.setAttribute('uv',new T.Float32BufferAttribute(r.uv,2));g.setAttribute('color',new T.Float32BufferAttribute(r.color,3));g.setIndex(r.indices);
 const mat=new T.MeshStandardMaterial({vertexColors:true,map:new T.Texture(),normalMap:new T.Texture(),roughnessMap:new T.Texture()});
 const n=new T.Mesh(g,mat);n.name='actual-original-warden-'+k;root.add(n);sourceGeometries.set(k,g);sourceMaterials.set(k,mat);
}
const before=root.children.length;
const augmenter=createR34HallLantern(),stats=augmenter.augment(root,prior.actual_keep_court);
assert.equal(root.children.length,before,'no new mesh / draw bucket');assert.equal(stats.actualAddedTriangles,882);
let added=0,oldValues=0,verts=0,triangleChecks=0;
const t={...topo.MAPS[4],cell_m:.85},x=Math.round(prior.world[0]/.85),z=Math.round(prior.world[2]/.85);
const mask=new Set(Array.from({length:81},(_,i)=>[x+i%9-4,z+Math.floor(i/9)-4].join(',')));
for(const n of root.children){
 const k=n.name.replace('actual-original-warden-',''),old=sourceGeometries.get(k),a=old.toNonIndexed(),rows=built.rows.get(k);
 assert.equal(n.material,sourceMaterials.get(k),'same exact donor object');
 if(!rows){assert.equal(n.geometry,old);a.dispose();continue;}
 const g=n.geometry;const oldCount=a.getAttribute('position').count;
 for(const key of ['position','normal','uv','color']){
  const before=a.getAttribute(key).array,after=g.getAttribute(key).array;
  assert.deepEqual(after.slice(0,before.length),before,'all exact old attrs retained');
  oldValues+=before.length;
 }
 const p=g.getAttribute('position'),normal=g.getAttribute('normal');
 added+=(p.count-oldCount)/3;
 for(let i=oldCount;i<p.count;i+=3){
   const v=[0,1,2].map(j=>new T.Vector3().fromBufferAttribute(p,i+j));
   const n0=new T.Vector3().fromBufferAttribute(normal,i);
   const nn=v[1].clone().sub(v[0]).cross(v[2].clone().sub(v[0]));
   assert.ok(nn.lengthSq()>1e-12&&nn.normalize().dot(n0)>.999,'winding and unit normal');
   const pts=v.map(q=>q.applyAxisAngle(new T.Vector3(0,1,0),prior.yaw).add(new T.Vector3(...prior.world))).map(q=>[q.x,q.z]);
   assert.equal(sat.triangleSupported(t,mask,pts),true,'all actual authored facets fit reconstructed exact 9x9 square at actual R33 keep pose');triangleChecks++;
   verts+=3;
 }
 a.dispose();
}
assert.equal(added,882);assert.equal(triangleChecks,882);
assert.throws(()=>augmenter.augment(root.clone(true),{...prior.actual_keep_court,actualR26QualifiedTotalTriangles:0}),/exact admitted/);
console.log(JSON.stringify({scope:'real Three geometry and actual R33 keep prior pose/81 cells; reconstructed full 9x9 current mask only, not new game raster proof',oldAuthoredHallTriangles:4158,actualR33PriorFullKeepTriangles:prior.triangles,addedTriangles:added,expectedIntegratedKeepTriangles:prior.triangles+added,triangleChecks,verticesChecked:verts,unchangedAttributeValues:oldValues,drawBuckets:before,stats,wrongPriorRejected:true},null,2));
augmenter.dispose();for(const g of sourceGeometries.values())g.dispose();
