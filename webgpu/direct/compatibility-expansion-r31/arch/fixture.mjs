import assert from 'node:assert/strict';
import * as T from 'three/webgpu';
import {createR31CivicMaterials,gradeMineral} from './compatibility-r31-civic-materials.mjs';
import {finishGarrisonR31} from './compatibility-r31-garrison-emblems.mjs';
import {matureGarrisonGeometry} from '/tmp/vc-r30-candidate-v3/package/runtime/compatibility-r24-garrison-geometry.mjs';
import {triangleSupported} from '/tmp/vc-r30-candidate-v3/package/runtime/actual-footprint-fit.mjs';
const prior=matureGarrisonGeometry(),sizes=Object.fromEntries(Object.entries(prior.rows).map(([k,r])=>[k,r.positions.length]));
const newArt=finishGarrisonR31(matureGarrisonGeometry());
assert.equal(prior.triangles,6678);
assert.equal(newArt.triangles,prior.triangles+newArt.actualGatehousePrecinct.actualR31MilitaryEmblems.actualAddedTriangles);
assert.equal(newArt.actualGatehousePrecinct.actualR31MilitaryEmblems.actualAttachedPaintedShieldSigns,3);
const mask=new Set();
for(let x=-2;x<=2;x++)for(let z=-2;z<=2;z++)if(!(Math.abs(x)===2&&Math.abs(z)===2))mask.add(x+','+z);
const t={cell_m:.85,radius:128,width:257,hex:false};
for(const [k,r] of Object.entries(newArt.rows)){
  const o=prior.rows[k];
  for(const name of ['positions','normals','uv','indices'])assert.deepEqual(r[name].slice(0,o[name].length),o[name]);
  if(r.colors)assert.equal(r.positions.length,r.colors.length);
  // Geometry is present within the existing 21-cell native support
  // profile, all quarter-turns; test only new triangles, not expensive
  // full previous asset repeatedly.
  for(let i=o.indices.length;i<r.indices.length;i+=3)for(let a=0;a<4;a++){
   const pts=r.indices.slice(i,i+3).map(j=>{const x=r.positions[j*3],z=r.positions[j*3+2];return [[x,z],[-z,x],[-x,-z],[z,-x]][a]});
   assert(triangleSupported(t,mask,pts),JSON.stringify({k,pts,a}));
  }
}
const roof=gradeMineral([.75,.75,.75],[0,2.6,0],[0,1,0],'slate','barracks');
assert(roof[0]>roof[1]&&roof[1]>roof[2]);
const slate=gradeMineral([.75,.75,.75],[0,2.6,0],[0,1,0],'slate');
assert(slate[0]<slate[1]&&slate[1]<slate[2]);
const mk=(shade)=>{
 const root=new T.Group(),g=new T.BoxGeometry();
 const a=new Float32Array(g.attributes.position.count*3).fill(shade);g.setAttribute('color',new T.Float32BufferAttribute(a,3));
 const material=new T.MeshStandardMaterial({map:new T.Texture(),normalMap:new T.Texture(),vertexColors:true});
 const m=new T.Mesh(g,material);m.name='actual-original-warden-roof';root.add(m);return {root,m,g,material};
};
const art=createR31CivicMaterials(),proof={actualR26EntranceArchitecture:{actualDonjonEntryPorches:1}},a=mk(.45),b=mk(.8);
let qa=art.augment(a.root,proof),qb=art.augment(b.root,proof);
assert.equal(qa.actualGradedMeshBuckets,1);assert.equal(qa.omitted.length,6);assert.equal(qb.actualGradedMeshBuckets,1);
assert.notEqual(a.m.geometry,b.m.geometry);assert.notEqual(a.g,a.m.geometry);assert.equal(a.m.material,a.material);
for(const k of ['position','normal','uv'])assert.deepEqual(a.g.attributes[k].array,a.m.geometry.attributes[k].array);
assert.deepEqual(a.g.index.array,a.m.geometry.index.array);assert.notDeepEqual(a.g.attributes.color.array,a.m.geometry.attributes.color.array);
const next=a.m.geometry,clone=new T.Mesh(a.g,a.material);clone.name=a.m.name;const root=new T.Group();root.add(clone);art.augment(root,proof);assert.equal(clone.geometry,next);
art.dispose();
console.log(JSON.stringify({before:prior.triangles,after:newArt.triangles,proof:newArt.actualGatehousePrecinct.actualR31MilitaryEmblems,civicVariantCache:true,allAddedQuarterTurnTriangleSupport:true,originalGeometryExact:true,omittedVariantDoesNotThrow:true},null,2));
