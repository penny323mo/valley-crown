import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
const geom=process.argv[2]?pathToFileURL(resolve(process.argv[2],'runtime/mature-house-frontage-geometry-dormer.mjs')):new URL('./candidate/package/runtime/mature-house-frontage-geometry-dormer.mjs',import.meta.url);
const {matureHouseFrontageGeometry}=await import(geom);
import assert from 'node:assert/strict';
const g=matureHouseFrontageGeometry(),lim=1.5*.85;
assert.equal(g.triangles,3980);
assert.equal(Object.keys(g.rows).length,6);
let vertices=0,t=0,maxX=0,maxZ=0;
for(const r of Object.values(g.rows)){
 assert.equal(r.indices.length/3,r.triangles);
 assert.equal(r.normals.length,r.positions.length);
 assert.equal(r.uv.length,r.positions.length/3*2);
 assert.ok([...r.positions,...r.normals,...r.uv].every(Number.isFinite));
 for(let i=0;i<r.positions.length;i+=3){
 const [x,y,z]=r.positions.slice(i,i+3);
 maxX=Math.max(maxX,Math.abs(x));maxZ=Math.max(maxZ,Math.abs(z));
 // This exact 3-by-3 rectangle is convex: whole triangle is supported if all vertices are inside.
 for(const yaw of [0,Math.PI/2,Math.PI,3*Math.PI/2]){
  const X=x*Math.cos(yaw)+z*Math.sin(yaw),Z=z*Math.cos(yaw)-x*Math.sin(yaw);
  assert.ok(Math.abs(X)<lim&&Math.abs(Z)<lim);
 }
 vertices++;
 }
 t+=r.triangles;
}
assert.equal(t,3980);
console.log(JSON.stringify({test:'static geometry/attribute and full convex footprint support at 4 cardinal yaws',triangles:t,vertices,materialRows:6,maxX,maxZ,halfFootprint:lim,actualNativePaidConstruction:false,public:false}));
