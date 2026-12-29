import fs from 'node:fs';
import assert from 'node:assert/strict';
import {pathToFileURL} from 'node:url';
import {createR36CurrentVegetationCull} from './compatibility-r36-current-vegetation-cull.mjs';
import {readR36ActionProbe} from './compatibility-r36-action-probe.mjs';
const base=process.argv[2], receipt=JSON.parse(fs.readFileSync(process.argv[3],'utf8'));
const T=await import(pathToFileURL(base+'/vendor/three/build/three.webgpu.js'));
const cam=new T.OrthographicCamera();
function camera(v,delta=[0,0,0]){
 const [, ,w,h]=v.logical_rect,height=v.keep_aspect===1?v.orthographic_size:v.orthographic_size/(w/h),p=v.position.map((x,i)=>x+delta[i]);
 cam.left=-height*(w/h)/2;cam.right=-cam.left;cam.top=height/2;cam.bottom=-cam.top;cam.near=v.near;cam.far=v.far;cam.matrixAutoUpdate=false;
 cam.matrix.fromArray([...v.basis[0],0,...v.basis[1],0,...v.basis[2],0,...p,1]);cam.matrixWorldNeedsUpdate=true;cam.updateProjectionMatrix();cam.updateMatrixWorld(true);
}
const v=receipt.opening.camera;
const g=new T.BoxGeometry(.36,.36,.36);g.computeBoundingBox();
const mat=new T.MeshStandardMaterial();
const scene=new T.Scene();
const mesh=new T.InstancedMesh(g,mat,1000);
mesh.name='fixture-current-only-tufts';mesh.frustumCulled=false;mesh.castShadow=false;scene.add(mesh);
function fill(rows){
 mesh.count=rows.length;
 for(let i=0;i<rows.length;i++){const [x,y,z,a,k]=rows[i],q=new T.Quaternion().setFromAxisAngle(new T.Vector3(0,1,0),a),m=new T.Matrix4().compose(new T.Vector3(x,y,z),q,new T.Vector3(k,k,k));mesh.setMatrixAt(i,m);}
 mesh.instanceMatrix.needsUpdate=true;
}
const rows=[];for(let x=35;x<=95;x+=2)for(let z=-38;z<=18;z+=2)rows.push([x,.2,z,(x+z)%2.5,.82+(x%7)*.07]);
assert(rows.length<1000);
fill(rows);camera(v);scene.updateMatrixWorld(true);
const exactSource=mesh.instanceMatrix.array.slice(0,rows.length*16);
const cull=createR36CurrentVegetationCull(T,[mesh],true);
const proof=[];
const current={status:'PRIVATE_ACTUAL_CURRENT_TUFTS'},cached={...current,reused:true};
function compare(label){
 const before=performance.now();
 const out=cull.afterUpdate(cam,label==='first'?current:cached);
 const wall=performance.now()-before;
 const actual=mesh.instanceMatrix.array.slice(0,16*mesh.count);
 const expected=[];let removed=0;
 // Independent clip test over all eight transformed box corners; a cull is
 // permissible only if all eight corners of the padded box lie outside
 // at least one of six half spaces. All source transforms are exact.
 const p=new T.Matrix4().multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse);
 for(let i=0;i<mesh.instanceMatrix.count&&i<rows.length;i++){
  const m=new T.Matrix4().fromArray(exactSource,i*16),world=new T.Matrix4().multiplyMatrices(mesh.matrixWorld,m),bb=g.boundingBox.clone().applyMatrix4(world).expandByScalar(.12);
  const pts=[];
  for(const x of [bb.min.x,bb.max.x])for(const y of [bb.min.y,bb.max.y])for(const z of [bb.min.z,bb.max.z])pts.push(new T.Vector3(x,y,z).applyMatrix4(p));
  const rejected=[0,1,2].some(axis=>{const key=['x','y','z'][axis];return pts.every(q=>q[key]<-1)||pts.every(q=>q[key]>1);});
  if(!rejected)expected.push(...exactSource.subarray(i*16,i*16+16));else removed++;
 }
 assert.deepEqual(Array.from(actual),expected);
 assert.equal(mesh.count,rows.length-removed);
 assert.equal(out.actualOffFrustumTriangles,removed*g.index.count/3);
 proof.push({label,full:rows.length,submitted:mesh.count,skipped:removed,triangleReduction:out.actualOffFrustumTriangles,classified:out.actualClassificationBatches,reuse:out.actualReusedClassificationBatches,fixtureWallMs:Math.round(wall*1000)/1000});
 return out;
}
const first=compare('first');assert(first.actualOffFrustumInstances>0);
cull.beforeUpdate();assert.deepEqual(Array.from(mesh.instanceMatrix.array.slice(0,exactSource.length)),Array.from(exactSource));assert.equal(mesh.count,rows.length);
const version=mesh.instanceMatrix.version;
const repeat=compare('same-camera');assert.equal(repeat.actualReusedClassificationBatches,1);assert.equal(mesh.instanceMatrix.version,version);
cull.beforeUpdate();camera(v,[-.81117,0,-13.2218]);compare('actual R35 pan delta');
cull.beforeUpdate();camera(v);compare('pan-back');
cull.beforeUpdate();
const fresh=rows.slice(0,132);fill(fresh);const small=cull.afterUpdate(cam,current);assert.equal(small.actualFullSourceInstances,132);
cull.beforeUpdate();assert.equal(mesh.count,132);mesh.count=0;const empty=cull.afterUpdate(cam,{status:'HOLD_CURRENT_TUFTS'});assert.equal(empty.actualDrawInstances,0);cull.beforeUpdate();assert.equal(mesh.count,0);
// Guard exclusions remain fully submitted even on software; hardware mode
// performs no compaction whatsoever.
fill(rows);const off=createR36CurrentVegetationCull(T,[mesh],false);const hw=off.afterUpdate(cam,current);assert.equal(mesh.count,rows.length);assert.equal(hw.eligibleBatches,0);
mesh.castShadow=true;const shadow=createR36CurrentVegetationCull(T,[mesh],true);shadow.afterUpdate(cam,current);assert.equal(mesh.count,rows.length);
// Narrow probe benchmark with actual native packet lengths observed in
// the R35 trace, not actual packet contents. Full readMatch remains unchanged.
const payload={session:1,tick:71,sequence:303,active:true,input_allowed:true,paused:false,view:{focus:v.focus},hud:{selected:[],facility:-1,lifecycle_state:'battle'},terrain:{current_b64:'A'.repeat(373000),explored_b64:'B'.repeat(300000),known_terrain_b64:'C'.repeat(500000),current:new Uint8Array(66049),explored:new Uint8Array(66049),known:new Uint8Array(66049)}};
const input={started:true,loading:false,fatal:false,message:'',actualNativeFallback:false,native:payload,displayed:payload,evidence:{status:'PRIVATE_PLAYABLE_RENDERER_RESEARCH',session:1,sequence:303,missing:[],draws:135},requests:[{request_id:3,type:'resume'}, {request_id:4,type:'camera_pan',cell:[70,-23],pan:[.1,.2],source:'scout'}],replies:[{request_id:4,accepted:true,session:1,tick:72,sequence:304,reason:'fixture'}]};
const narrow=readR36ActionProbe(input,3);assert.deepEqual(narrow.requests,input.requests.slice(1));assert.deepEqual(narrow.replies,input.replies);assert(!narrow.native.terrain);assert.deepEqual(narrow.native.view.focus,v.focus);
narrow.requests[0].cell[0]=0;assert.equal(input.requests[1].cell[0],70);assert.throws(()=>readR36ActionProbe(input,NaN));
const bytes=o=>Buffer.byteLength(JSON.stringify(o,(_,v)=>v instanceof Uint8Array?Array.from(v):v));
const fullBytes=bytes(input),compactBytes=bytes(readR36ActionProbe(input,3));assert(compactBytes*100<fullBytes);
const bench=(fn,n)=>{const t=performance.now();for(let i=0;i<n;i++)fn();return (performance.now()-t)/n;};
const fullMs=bench(()=>structuredClone(input),100),compactMs=bench(()=>readR36ActionProbe(input,3),100);
console.log(JSON.stringify({scope:'detached exact Three camera/culling fixture with R35 actual camera and pan delta, synthetic representative geometry transforms and packet lengths; no live GPU FPS claim',proof,checkedCameraRestorationAndFreshCurrentAndHold:true,hardwareAndShadowGuard:true,narrowProbe:{fullBytes,compactBytes,meanFullCloneMs:fullMs,meanNarrowCloneMs:compactMs,exactRequestReplyRetained:true,independentClone:true}},null,2));
