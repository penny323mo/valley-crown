import fs from 'node:fs';
import assert from 'node:assert/strict';
import crypto from 'node:crypto';
import {pathToFileURL} from 'node:url';
import {createR37WoodlandViewCull} from './compatibility-r37-woodland-view-cull.mjs';
const base=process.argv[2],receipt=JSON.parse(fs.readFileSync(process.argv[3],'utf8')),v=receipt.opening.camera;
const T=await import(pathToFileURL(base+'/vendor/three/build/three.webgpu.js'));
const cam=new T.OrthographicCamera(),scene=new T.Scene(),group=new T.Group();scene.add(group);
function setCamera(delta=[0,0,0]){
 const [,,ww,hh]=v.logical_rect,ratio=ww/hh,height=v.keep_aspect===1?v.orthographic_size:v.orthographic_size/ratio;
 cam.left=-height*ratio/2;cam.right=-cam.left;cam.top=height/2;cam.bottom=-cam.top;cam.near=v.near;cam.far=v.far;cam.matrixAutoUpdate=false;
 cam.matrix.fromArray([...v.basis[0],0,...v.basis[1],0,...v.basis[2],0,...v.position.map((x,i)=>x+delta[i]),1]);cam.matrixWorldNeedsUpdate=true;cam.updateProjectionMatrix();cam.updateMatrixWorld(true);
}
setCamera();
const trees=receipt.opening.woods.rendered.flatMap(x=>x.trees),parts=[];
const assets={pine:'scots-pine-lod2.glb',spruce:'norway-spruce-lod2.glb',beech:'european-beech-lod2.glb'};
for(const [species,file] of Object.entries(assets)){
 const b=fs.readFileSync(base+'/assets/woodland/'+file),hash=crypto.createHash('sha256').update(b).digest('hex');
 const rows=trees.filter(t=>t.species===species);assert(rows.length>0);assert(rows.every(t=>t.source_sha256===hash));
 const gl=JSON.parse(b.toString('utf8',20,20+b.readUInt32LE(12))),root=gl.scenes[gl.scene??0];assert.equal(root.nodes.length,gl.nodes.length);
 for(const [j,node] of gl.nodes.entries()){
  assert(!node.children);assert.equal(gl.meshes[node.mesh].primitives.length,1);const prim=gl.meshes[node.mesh].primitives[0],a=gl.accessors[prim.attributes.POSITION],ia=gl.accessors[prim.indices];
  assert.equal(a.componentType,5122);assert.equal(a.normalized,true);
  const lo=a.min.map(x=>Math.max(-1,x/32767)),hi=a.max.map(x=>Math.max(-1,x/32767)),g=new T.BufferGeometry();
  // Detached bound-only fixture, exact indexed triangle count and accessor
  // min/max are source metadata. No texture/GLB renderer or screenshot claim.
  g.boundingBox=new T.Box3(new T.Vector3(...lo),new T.Vector3(...hi));g.setAttribute('position',new T.Float32BufferAttribute([...lo,...hi],3));g.setIndex(new T.BufferAttribute(new Uint32Array(ia.count),1));
  const mat=j===1?new T.MeshStandardNodeMaterial():new T.MeshStandardMaterial(),mesh=new T.InstancedMesh(g,mat,120);mesh.name='actual-stock-'+species+'-'+j;mesh.frustumCulled=false;mesh.castShadow=true;mesh.receiveShadow=true;group.add(mesh);
  const nodeMatrix=new T.Matrix4().compose(new T.Vector3(...(node.translation??[0,0,0])),new T.Quaternion(...(node.rotation??[0,0,0,1])),new T.Vector3(...(node.scale??[1,1,1])));
  const matrices=rows.map(row=>new T.Matrix4().multiplyMatrices(new T.Matrix4().fromArray(row.matrix),nodeMatrix));
  mesh.count=matrices.length;matrices.forEach((m,i)=>mesh.setMatrixAt(i,m));mesh.instanceMatrix.needsUpdate=true;
  parts.push({mesh,source:mesh.instanceMatrix.array.slice(0,mesh.count*16),n:mesh.count,tri:ia.count/3});
 }
}
const expectedTotal=receipt.opening.woods.canopySourceTriangles,actualTotal=parts.reduce((n,p)=>n+p.n*p.tri,0);assert.equal(actualTotal,expectedTotal);assert.equal(parts.length,8);
const status={status:'PRIVATE_CURRENT_WOODS',held:[],canopyBudgetFallback:[],actualR11StaticWoodsCache:{actualMatrixUpload:true}},cached={...status,actualR11StaticWoodsCache:{actualMatrixUpload:false}},shadowMap={enabled:false};
const cull=createR37WoodlandViewCull(T,parts.map(p=>p.mesh),true,shadowMap),proof=[];
function restore(){
 cull.beforeUpdate();
 for(const {mesh,source,n} of parts){assert.equal(mesh.count,n);assert.deepEqual(mesh.instanceMatrix.array.slice(0,n*16),source);}
}
function compare(label,upstream){
 const counter=cull.afterUpdate(cam,upstream),pr=new T.Matrix4().multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse);
 let off=0,offTri=0;
 for(const {mesh,source,n,tri} of parts){
  const expected=[];
  for(let i=0;i<n;i++){
   const matrix=new T.Matrix4().fromArray(source,i*16).premultiply(mesh.matrixWorld),b=mesh.geometry.boundingBox.clone().applyMatrix4(matrix).expandByScalar(.15),pts=[];
   for(const x of [b.min.x,b.max.x])for(const y of [b.min.y,b.max.y])for(const z of [b.min.z,b.max.z])pts.push(new T.Vector3(x,y,z).applyMatrix4(pr));
   const cut=['x','y','z'].some(axis=>pts.every(p=>p[axis]<-1)||pts.every(p=>p[axis]>1));
   if(cut){off++;offTri+=tri;}else expected.push(...source.slice(i*16,i*16+16));
  }
  assert.deepEqual(Array.from(mesh.instanceMatrix.array.slice(0,mesh.count*16)),expected);
 }
 assert.equal(counter.actualOffClipPartInstances,off);assert.equal(counter.actualOffClipTriangles,offTri);
 proof.push({label,...counter});return counter;
}
const first=compare('actual R36 opening camera and admitted source matrices',status);assert(first.actualOffClipTriangles>=0);
const ratios=parts.map(p=>p.mesh.instanceMatrix.version);restore();
const repeat=compare('same exact source + camera',cached);assert.equal(repeat.actualReusedClassificationBatches,8);assert.deepEqual(parts.map(p=>p.mesh.instanceMatrix.version),ratios);
restore();setCamera([-.81117,0,-13.2218]);compare('detached pan delta',cached);
restore();setCamera();compare('pan return',cached);restore();setCamera([20,0,-20]);const edge=compare('detached narrow edge pan',cached);assert(edge.actualOffClipTriangles>0);
restore();shadowMap.enabled=true;
const shadow=cull.afterUpdate(cam,cached);assert.equal(shadow.actualOffClipTriangles,0);assert.equal(shadow.actualSubmittedSourceTriangles,actualTotal);assert(shadow.actualAdditionalMatrixUploads>0);
for(const r of parts)assert.deepEqual(r.mesh.instanceMatrix.array.slice(0,r.source.length),r.source);
shadowMap.enabled=false;
compare('shadow configuration restored',cached);restore();
const invalid=cull.afterUpdate(cam,{...cached,status:'HOLD_SOME_WOODS'});assert.equal(invalid.actualOffClipTriangles,0);assert(invalid.actualAdditionalMatrixUploads>0);
for(const r of parts)assert.deepEqual(r.mesh.instanceMatrix.array.slice(0,r.source.length),r.source);
const hw=createR37WoodlandViewCull(T,parts.map(p=>p.mesh),false,{enabled:true});assert.equal(hw.afterUpdate(cam,status).eligibleSourceBatches,0);
compare('following authority HOLD',cached);restore();
const one=parts[0];one.mesh.material.positionNode={test:true};const skipped=cull.afterUpdate(cam,cached);assert.equal(skipped.actualSkippedBatches,1);assert.equal(one.mesh.count,one.n);restore();
one.mesh.material.positionNode=null;
const replaced=parts[1];replaced.mesh.instanceMatrix.array[12]+=20;replaced.source=replaced.mesh.instanceMatrix.array.slice(0,replaced.n*16);compare('changed source despite unchanged version',cached);restore();
console.log(JSON.stringify({scope:'detached exact R36 native camera and admitted 30 source tree matrices, actual GLB normalized position accessor bounds and indexed triangle counts; no actual GPU or iPhone performance claim',actualAdmittedTrees:trees.length,actualSourceGlbPieceBatches:parts.length,actualSourceTriangleTotal:actualTotal,openingTriangleSavings:first.actualOffClipTriangles,openingTriangleSavingsPct:Math.round(first.actualOffClipTriangles/actualTotal*10000)/100,openingPieceInstanceSavings:first.actualOffClipPartInstances,proof,guardChecks:{shadowedHardwareUncompacted:true,holdRestoresExactGpuUpload:true,unsupportedShaderRetained:true,sourceByteMutationDetected:true,sameCameraSourceCacheNoUpload:true}},null,2));
