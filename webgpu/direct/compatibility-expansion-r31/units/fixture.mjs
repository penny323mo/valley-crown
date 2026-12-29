import assert from 'node:assert/strict';
import {fieldAtelier,disposeFieldAtelier} from './compatibility-role-livery-r31.mjs';
import {fieldAtelier as oldAtelier} from './compatibility-role-atelier-r26.mjs';
const results=[];
for(const team of [0,1])for(const role of ['worker','spear','bow']){
 const old=oldAtelier(role,team),next=fieldAtelier(role,team),a=old.mesh.geometry,b=next.mesh.geometry;
 const keys=['position','normal','uv'];
 for(const k of keys)assert.deepEqual(Array.from(b.getAttribute(k).array.slice(0,a.getAttribute(k).array.length)),Array.from(a.getAttribute(k).array),role+' '+team+' '+k);
 assert.deepEqual(Array.from(b.index.array.slice(0,a.index.count)),Array.from(a.index.array));
 assert.equal(b.getAttribute('position').count,b.getAttribute('normal').count);
 assert.equal(b.getAttribute('position').count,b.getAttribute('uv').count);
 assert.ok(Array.from(b.getAttribute('position').array).every(Number.isFinite));
 assert.ok(Array.from(b.getAttribute('normal').array).every(Number.isFinite));
 assert.ok(Math.max(...Array.from(b.index.array))<b.getAttribute('position').count);
 if(role==='worker')assert.deepEqual(Array.from(b.attributes.color.array),Array.from(a.attributes.color.array));
 else{
  assert.equal(next.r31Livery.additional_draws,0);assert.ok(next.r31Livery.contrast_vertices>3);
  assert.equal(b.index.count-a.index.count,next.r31Livery.added_triangles*3);
  assert.ok(next.r31Livery.added_triangles<=160);
  for(let i=0;i<3;i++){
   assert.ok(b.boundingBox.min.getComponent(i)>=a.boundingBox.min.getComponent(i)-.13);
   assert.ok(b.boundingBox.max.getComponent(i)<=a.boundingBox.max.getComponent(i)+(i===2?.16:.03));
  }
 }
 results.push({team,role,oldTriangles:old.triangles,newTriangles:next.triangles,oldBounds:old.extent,newBounds:next.extent,r31:next.r31Livery??null});
}
console.log(JSON.stringify(results,null,2));
disposeFieldAtelier();
