/** Detached exact-mask and decoded geometry-only checks. No browser draw. */
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import crypto from 'node:crypto';
import {fitRigidStock,createSixStockFitCache,stockArtPlacement,WOOD_LOCAL_ART_YAW,WOOD_SOURCE_SHA} from './compatibility-six-stock-fit-r42.mjs';
import {createSixAuthority,current} from './compatibility-six-authority-r39.mjs';
import {cellIndex,physicalCenter} from './actual-topology.mjs';
const base=process.argv[2],packetFile=process.argv[3],out=process.argv[4];
assert(base&&packetFile&&out,'base exact R40 package, native opening packet, output');
const T=await import(pathToFileURL(path.join(base,'vendor/three/build/three.module.js')).href);
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const checks={};const test=(n,f)=>{f();checks[n]=true;};
const terrain={hex:true,radius:168,width:337,cell_m:.85,current:new Uint8Array(113569),explored:new Uint8Array(113569),known:new Uint8Array(113569)};
const mask=[[0,0],[1,0],[2,0],[0,1],[0,2]];
function show(t,m){for(const c of m){let i=cellIndex(t,...c);t.current[i]=1;t.explored[i]=1;t.known[i]=1;}}
show(terrain,mask);
function piece(x,z,scale=.08){const m=new T.Mesh(new T.BoxGeometry(scale,scale,scale));m.position.set(x,0,z);return m;}
const root=new T.Group();for(const c of [[0,0],[2,0],[0,2]])root.add(piece(...physicalCenter(terrain,...c)));
test('whole_empty_corner_rejected_pieces_admitted',()=>{let result=fitRigidStock(root,terrain,mask);assert.equal(result.classification,'PIECES_FIT_WITH_WHOLE_GAP');assert.equal(result.pieceCount,3);assert.equal(result.wholeBoundsFits,false);assert.equal(result.ok,true)});
test('disconnected_components_inside_one_primitive',()=>{
 const geo=new T.BufferGeometry(),p=[],idx=[];for(const c of [[0,0],[2,0],[0,2]]){const [x,z]=physicalCenter(terrain,...c),o=p.length/3;p.push(x-.03,0,z-.03,x+.03,0,z-.03,x,0,z+.03);idx.push(o,o+1,o+2);}
 geo.setAttribute('position',new T.Float32BufferAttribute(p,3));geo.setIndex(idx);
 const m=new T.Mesh(geo),r=fitRigidStock(m,terrain,mask);assert.equal(r.pieceCount,3);assert.equal(r.classification,'PIECES_FIT_WITH_WHOLE_GAP');
});
test('edge_crossing_connected_triangle_rejected',()=>{
 const [x,z]=physicalCenter(terrain,2,0),[X,Z]=physicalCenter(terrain,0,2),g=new T.BufferGeometry();
 g.setAttribute('position',new T.Float32BufferAttribute([x,0,z,X,0,Z,0,0,0],3));
 const m=new T.Mesh(g),r=fitRigidStock(m,terrain,mask);assert.equal(r.ok,false);assert.equal(r.failedPieceCount,1);
});
test('vertical_degenerate_outside_rejected',()=>{
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute([4,0,4,4,1,4,4,2,4],3));
 assert.equal(fitRigidStock(new T.Mesh(g),terrain,mask).ok,false);
});
test('transformed_piece_exact_world_bounds',()=>{const p=new T.Group(),c=piece(0,0);p.add(c);p.position.set(1.7,0,0);p.rotation.y=Math.PI/3;p.scale.set(1.2,2,.7);assert.equal(fitRigidStock(p,terrain,mask).ok,true);p.position.set(3.5,0,4);assert.equal(fitRigidStock(p,terrain,mask).ok,false);});
const outside=new T.Group();outside.add(piece(4,4));const cache=createSixStockFitCache({limit:2}),arg={session:1,id:'stock:1',kind:2,sourceSha:'a'.repeat(64),world:[0,0,0],yaw:0,nativeYawAbsent:true,terrain,mask};
test('negative_cache_prevents_repeat_evaluation',()=>{let q=cache.lookup(arg);assert.equal(q.hit,false);assert.equal(cache.evaluate(q,outside,terrain,mask).ok,false);q=cache.lookup(arg);assert.equal(q.hit,true);assert.equal(q.result.ok,false);assert.equal(cache.read().tests,1);assert.equal(cache.read().negativeHits,1)});
test('cache_requires_current_full_mask_even_when_negative_cached',()=>{let i=cellIndex(terrain,...mask[1]);terrain.current[i]=0;let q=cache.lookup(arg);assert.equal(q.admissible,false);assert.equal(q.result.classification,'CURRENT_NATIVE_MASK_INELIGIBLE');terrain.current[i]=1;assert.equal(cache.lookup(arg).hit,true)});
test('cache_exact_mask_set_order_independent',()=>{assert.equal(cache.lookup({...arg,mask:mask.slice().reverse()}).hit,true);assert.equal(cache.lookup({...arg,mask:mask.slice(0,-1)}).hit,false)});
test('cache_session_pose_and_source_changes_miss',()=>{assert.equal(cache.lookup({...arg,world:[1,0,0]}).hit,false);assert.equal(cache.lookup({...arg,session:2}).hit,false);assert.equal(cache.lookup({...arg,sourceSha:'b'.repeat(64)}).hit,false);assert.equal(cache.lookup({...arg,yaw:1}).hit,false)});
test('cache_bounded_and_clear',()=>{for(let i=2;i<5;i++){let q=cache.lookup({...arg,id:'stock:'+i});assert.equal(cache.evaluate(q,root,terrain,mask).ok,true);}assert.equal(cache.read().size,2);assert(cache.read().evictions>=2);cache.clear();assert.equal(cache.read().size,0)});
test('unsupported_dynamic_is_withheld',()=>{let inst=new T.InstancedMesh(new T.BoxGeometry(.1,.1,.1),new T.MeshBasicMaterial(),1);assert.equal(fitRigidStock(inst,terrain,mask).classification,'UNSUPPORTED_RIGID_SOURCE')});
test('fixed_local_wood_yaw_only_exact_pinned_source_absent_native_yaw',()=>{
 const p=stockArtPlacement({kind:1,sourceSha:WOOD_SOURCE_SHA});
 assert.equal(p.nativeYawAbsent,true);assert.equal(p.nativeYaw,null);assert.equal(p.artLocalYaw,WOOD_LOCAL_ART_YAW);assert.equal(p.renderedYaw,WOOD_LOCAL_ART_YAW);
 assert.equal(stockArtPlacement({kind:1,sourceSha:WOOD_SOURCE_SHA,nativeYaw:0}).artLocalYaw,0);
 assert.equal(stockArtPlacement({kind:1,sourceSha:'b'.repeat(64)}).artLocalYaw,0);
 assert.equal(stockArtPlacement({kind:2,sourceSha:WOOD_SOURCE_SHA}).artLocalYaw,0);
 assert.throws(()=>stockArtPlacement({kind:1,sourceSha:WOOD_SOURCE_SHA,nativeYaw:NaN}));
});
test('cache_binds_actual_rendered_root_pose_and_native_yaw_absence',()=>{
 let p=cache.lookup({...arg,kind:1,sourceSha:WOOD_SOURCE_SHA,nativeYawAbsent:true});
 assert.throws(()=>cache.evaluate(p,root,terrain,mask),/root pose/);
 const rotated=root.clone(true);rotated.rotation.y=WOOD_LOCAL_ART_YAW;
 const fit=cache.evaluate(p,rotated,terrain,mask);assert.equal(fit.placement.renderedYaw,WOOD_LOCAL_ART_YAW);
 assert.equal(cache.lookup({...arg,kind:1,sourceSha:WOOD_SOURCE_SHA,nativeYawAbsent:true}).hit,true);
 assert.equal(cache.lookup({...arg,kind:1,sourceSha:WOOD_SOURCE_SHA,nativeYawAbsent:false}).hit,false);
});
// Pinned stock GLBs are straightforward exact binary position + index
// primitives. Reconstruct their actual static geometry/TRS tree here only;
// this fixture does NOT decode/display textures, browser loader or rendering.
const catBytes=fs.readFileSync(path.join(base,'assets/assembled-catalog.json'));
assert.equal(sha(catBytes),'766c125e6e9556399f575bb2c96a98ae4920805e838bbc37acba3875df8ac381');
const catalog=JSON.parse(catBytes),source=new Map();
function decodeGeometry(row){
 const bytes=fs.readFileSync(path.join(base,'assets',row.file));assert.equal(bytes.length,row.bytes);assert.equal(sha(bytes),row.sha256);
 assert.equal(bytes.readUInt32LE(0),0x46546c67);assert.equal(bytes.readUInt32LE(4),2);
 const jsonLen=bytes.readUInt32LE(12);assert.equal(bytes.readUInt32LE(16),0x4e4f534a);const g=JSON.parse(bytes.subarray(20,20+jsonLen));
 const binAt=20+jsonLen;assert.equal(bytes.readUInt32LE(binAt+4),0x004e4942);const bin=bytes.subarray(binAt+8);
 function accessor(i){
  const a=g.accessors[i],v=g.bufferViews[a.bufferView];assert.equal(v.buffer,0);assert(!a.sparse&&!a.normalized);
  const n=a.type==='VEC3'?3:1,size={5121:1,5123:2,5125:4,5126:4}[a.componentType],read={5121:'readUInt8',5123:'readUInt16LE',5125:'readUInt32LE',5126:'readFloatLE'}[a.componentType];
  assert(size&&read);const out=a.componentType===5126?new Float32Array(a.count*n):new Uint32Array(a.count*n);
  for(let i=0;i<a.count;i++)for(let j=0;j<n;j++)out[i*n+j]=bin[read]((v.byteOffset??0)+(a.byteOffset??0)+i*(v.byteStride??n*size)+j*size);
  return new T.BufferAttribute(out,n);
 }
 let triangles=0;
 function walk(n){
  const node=g.nodes[n],group=new T.Group();
  assert(!node.skin&&!node.weights&&!node.matrix);
  if(node.translation)group.position.fromArray(node.translation);
  if(node.rotation)group.quaternion.fromArray(node.rotation);
  if(node.scale)group.scale.fromArray(node.scale);
  if(node.mesh!==undefined)for(const prim of g.meshes[node.mesh].primitives){
   assert.equal(prim.mode??4,4);assert(!prim.targets&&!prim.extensions);
   const geo=new T.BufferGeometry();geo.setAttribute('position',accessor(prim.attributes.POSITION));if(prim.indices!==undefined)geo.setIndex(accessor(prim.indices));
   triangles+=(geo.index?.count??geo.attributes.position.count)/3;group.add(new T.Mesh(geo));
  }
  for(const c of node.children??[])group.add(walk(c));return group;
 }
 const group=new T.Group();for(const n of g.scenes[g.scene??0].nodes)group.add(walk(n));assert.equal(triangles,row.triangles);
 return {group,row,triangles};
}
for(const r of catalog.statics.filter(r=>/^stock:[012]$/.test(r.key)))source.set(r.key,decodeGeometry(r));
assert.equal(source.size,3);
const packetBytes=fs.readFileSync(packetFile);assert.equal(sha(packetBytes),'9f59e47da49fe636f460ee922427a606f72e733ae857e64df3a2c9de74a5b875');
const a=createSixAuthority().validate(JSON.parse(packetBytes));assert.equal(a.rows.stocks.length,30);
const observed=[];
const fitStart=performance.now();
for(const native of a.rows.stocks){
 const id='stock:'+native.id,mask=a.masks.get(id);if(!mask)continue;
 const {group,row,triangles}=source.get('stock:'+native.kind);
 const n=group.clone(true);n.position.fromArray(native.world);n.rotation.y=native.yaw??0;
 const result=fitRigidStock(n,a.terrain,mask);
 observed.push({id,kind:native.kind,sourceSha:row.sha256,triangles,pose:{world:native.world,yaw:native.yaw??0},maskCells:mask.length,maskSignature:mask.map(c=>c.join(',')).sort().join(';'),...result});
}
const yawTrials=[];
const wood=a.rows.stocks.find(r=>r.id===1);
const {group}=source.get('stock:1');
for(const deg of [-30,-25,-20,-15,-10,-5,0,5,10,15,20,25,30]){
 const node=group.clone(true);node.position.fromArray(wood.world);node.rotation.y=deg*Math.PI/180;
 const fit=fitRigidStock(node,a.terrain,a.masks.get('stock:1'));
 yawTrials.push({deg,ok:fit.ok,classification:fit.classification,componentBoundsRejectedCount:fit.componentBoundsRejectedCount,triangleFallbackChecks:fit.triangleFallbackChecks,failedPieceCount:fit.failedPieceCount,triangleFallbackFailed:fit.triangleFallbackFailed});
}
console.log('detached purely local art yaw trials',JSON.stringify(yawTrials,null,2));
const rotatedWood=[];
for(const native of a.rows.stocks.filter(r=>r.kind===1)){
 assert.equal(native.yaw,undefined,'no authoritative stock yaw in native packet');
 const n=group.clone(true);n.position.fromArray(native.world);const sourceSha=source.get('stock:1').row.sha256,placement=stockArtPlacement({kind:native.kind,sourceSha,nativeYaw:native.yaw});n.rotation.y=placement.renderedYaw;
 const mask=a.masks.get('stock:'+native.id),cache=createSixStockFitCache(),token=cache.lookup({session:a.session,id:'stock:'+native.id,kind:native.kind,sourceSha,world:native.world,yaw:native.yaw??0,nativeYawAbsent:true,terrain:a.terrain,mask});
 const r=cache.evaluate(token,n,a.terrain,mask);
 rotatedWood.push({id:'stock:'+native.id,nativeWorld:native.world,nativeYawAbsent:true,artLocalYawDegrees:-20,sourceSha,triangles:source.get('stock:1').triangles,maskSignature:mask.map(c=>c.join(',')).sort().join(';'),...r});
}
test('all_18_pinned_wood_baseline_genuine_triangle_overflow',()=>{const old=observed.filter(r=>r.kind===1);assert.equal(old.length,18);assert(old.every(r=>!r.ok&&r.componentBoundsRejectedCount===6&&r.triangleFallbackFailed===1&&r.triangleFallbackRescuedPieces===5));});
test('single_canonical_wood_yaw_all_18_exact_opening_masks',()=>{assert.equal(rotatedWood.length,18);assert(rotatedWood.every(r=>r.ok&&r.triangles===2562&&r.placement.artLocalYaw===WOOD_LOCAL_ART_YAW&&r.placement.nativeYaw===null&&r.triangleFallbackChecks===152&&r.triangleFallbackFailed===0));});
console.log('rotated wood detached passes',rotatedWood.map(r=>({id:r.id,ok:r.ok,pieces:r.pieceCount,fallbackChecks:r.triangleFallbackChecks,failed:r.triangleFallbackFailed})));
const elapsedMs=performance.now()-fitStart;assert.equal(observed.length,30);
test('exact_opening_packet_source_masks_and_triangles',()=>{assert(observed.every(r=>r.pieceCount>0&&r.maskCells>0&&typeof r.wholeBoundsFits==='boolean'));assert.equal(observed.filter(r=>r.kind===1).length,18)});
const summary={admitted:observed.filter(r=>r.ok).map(r=>r.id),wholeGapAdmitted:observed.filter(r=>r.ok&&!r.wholeBoundsFits).map(r=>r.id),withheld:observed.filter(r=>!r.ok).map(r=>r.id)};
const report={scope:'R42 candidate, detached exact native R39 opening packet (not R41 late actual browser state), pinned GLB positions/index/TRS only, native yaw absent for woods, fixed local art yaw -20 degrees; no texture or browser rendering proof',nativePacketSha:sha(packetBytes),catalogSha:sha(catBytes),checks,passCount:Object.keys(checks).length,pass:Object.values(checks).every(Boolean),comparison:summary,yawTrials,rotatedWood,detachedGeometryAndExactMaskMs:elapsedMs,observed};
fs.writeFileSync(out,JSON.stringify(report,null,2)+'\n');
console.log(JSON.stringify({checks,summary,elapsedMs,perStock:observed.slice(0,10).map(r=>({id:r.id,pieces:r.pieceCount,whole:r.wholeBoundsFits,ok:r.ok,failed:r.failedPieceCount}))},null,2));
