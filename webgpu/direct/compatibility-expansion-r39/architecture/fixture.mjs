import assert from 'node:assert/strict';
import {registerHooks} from 'node:module';
import {createHash} from 'node:crypto';
import {pathToFileURL} from 'node:url';
import path from 'node:path';
const root=process.argv[2]??'/tmp/vc-r38-candidate/package',threeURL=import.meta.resolve('three/webgpu');
registerHooks({resolve(s,c,n){if(s==='three/webgpu')return {url:threeURL,shortCircuit:true};if(s==='./compatibility-r34-hall-lantern.mjs'&&c.parentURL?.includes('r39-great-hall-gallery'))return {url:pathToFileURL(path.join(root,'runtime',s.slice(2))).href,shortCircuit:true};return n(s,c)}});
const {buildHallGalleryR39,createR39HallGallery}=await import('./compatibility-r39-great-hall-gallery.mjs');
const {triangleSupported,authorizedMask}=await import(pathToFileURL(path.join(root,'runtime','actual-footprint-fit.mjs')).href);
const T=await import('three/webgpu');
const b=buildHallGalleryR39(),again=buildHallGalleryR39(),toText=b=>JSON.stringify([b.stats,b.added,[...b.rows]]);
assert.equal(toText(b),toText(again));const sha=createHash('sha256').update(toText(b)).digest('hex');
const terrain={hex:false,radius:128,width:257,cell_m:.85,current:new Uint8Array(257*257).fill(1),explored:new Uint8Array(257*257).fill(1),known:new Uint8Array(257*257).fill(1)};
const cells=[];for(let z=-4;z<=4;z++)for(let x=-4;x<=4;x++)cells.push([x+7,z-4]);
const mask=authorizedMask(terrain,cells);assert.equal(cells.length,81);
let checks=0,n=0,maxY=0;
const group=new T.Group(),old=[];
for(const [k,r] of b.rows){
 assert.equal(r.position.length,r.normal.length);assert.equal(r.position.length,r.color.length);assert.equal(r.uv.length*3,r.position.length*2);
 for(let i=0;i<r.position.length;i+=9){
  const pos=[0,3,6].map(j=>r.position.slice(i+j,i+j+3));
  for(const p of pos)maxY=Math.max(maxY,p[1]);
  for(let t=0;t<4;t++){
   const a=t*Math.PI/2,c=Math.cos(a),s=Math.sin(a);const p=pos.map(([x,y,z])=>[7*.85+x*c+z*s,-4*.85-x*s+z*c]);
   assert.ok(triangleSupported(terrain,mask,p),k+' '+i+' '+t);checks++;
  }
  n++;
 }
 const g=new T.BufferGeometry();
 g.setAttribute('position',new T.Float32BufferAttribute([0,0,0,.10,0,0,0,0,.10],3));g.setAttribute('normal',new T.Float32BufferAttribute([0,1,0,0,1,0,0,1,0],3));g.setAttribute('uv',new T.Float32BufferAttribute([0,0,1,0,0,1],2));g.setAttribute('color',new T.Float32BufferAttribute(Array(9).fill(.8),3));
 const m=new T.Mesh(g,new T.MeshStandardMaterial({vertexColors:true}));m.name='actual-original-warden-'+k;group.add(m);old.push([m,g,m.material,r]);
}
assert.equal(n,b.added);assert.ok(maxY<=4.45);
const api=createR39HallGallery(),beforeDraw=group.children.length,e=api.augment(group,{actualR34QualifiedTotalTriangles:36413,actualR36CraftedMasonry:{actualRoofBatches:4}});
assert.equal(group.children.length,beforeDraw);assert.equal(e.actualAddedTriangles,n);
for(const [m,g,mat,r]of old){assert.equal(m.material,mat);for(const k of['position','normal','uv','color']){const a=g.attributes[k].array,c=m.geometry.attributes[k].array;assert.deepEqual(c.slice(0,a.length),a);assert.equal(c.length,a.length+r[k].length);}}
const group2=new T.Group();for(const [m,g,mat] of old){const x=new T.Mesh(g,mat);x.name=m.name;group2.add(x);}
assert.deepEqual(api.augment(group2,{actualR34QualifiedTotalTriangles:36413,actualR36CraftedMasonry:{actualRoofBatches:4}}),e);
for(const [m]of old)assert.equal(m.geometry,group2.getObjectByName(m.name).geometry);
api.dispose();
console.log(JSON.stringify({scope:'detached original mesh; 81-cell synthetic exact square footprint, same geometry/material bucket preservation, no gameplay screenshot',beforeTriangles:36413,afterTriangles:36413+n,added:n,addedTriangleSupportChecks:checks,maxY,materialBucketsTouched:old.length,sha256:sha,stats:e},null,2));
