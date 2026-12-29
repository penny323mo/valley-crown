// Exact admitted role GLBs are read directly. Reconstruct the actual node
// transforms and real glTF track samples to check reparenting is neutral;
// authored cargo and actor motion are tested detached, not a live render.
import * as T from 'three/webgpu';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {pathToFileURL} from 'node:url';
const pkg=process.argv[2],r35=await import(pathToFileURL(process.argv[3]+'/runtime/compatibility-native-worker-cargo-motion-r35.mjs').href);
const r17=await import(pathToFileURL(pkg+'/runtime/compatibility-field-gear-r17.mjs').href);
const r22=await import(pathToFileURL(pkg+'/runtime/compatibility-native-worker-kit-r22.mjs').href);
const kinds=['worker','spear','bow'];
const pins=[
 ['0d25c89517bcfdf80aeb561b5a64a3a3f31cc3e4480d4cb2c474cf9d4ed0a7c7','bf2948299c0248160a45cddf0e5e4ef70170e5b8cceda262a321cd9cc6c91f66'],
 ['10dcae42c6db954836e04a70c06eaee579ff099d918fb42ed0cfa629f2eeb293','738b6ca113d568d7e7212f382b0fc00dbc575e3ec280445aaaa2de65c91954b1'],
 ['4d73e8ddb4518c1b74ee39f389bd2481ddc43eb5bbe4c907a6bfa88998353075','886e9369c5a5adc71f3098fad2f17ad78218d3469c3707e4e7177b10f41c941f']];
const read=(file,hash,team)=>{
 const b=readFileSync(file);assert.equal(createHash('sha256').update(b).digest('hex'),hash);assert.equal(b.readUInt32LE(0),0x46546c67);
 const n=b.readUInt32LE(12),j=JSON.parse(b.subarray(20,20+n).toString()),off=20+n+8;
 const joints=new Set(j.skins.flatMap(q=>q.joints));
 const nodes=j.nodes.map((q,i)=>{
  const x=joints.has(i)?new T.Bone():q.name==='RoundedWovenWorkPack'?new T.Mesh():new T.Group();
  if(x.isMesh){
   const g=r17.workerPannierGeometry(team).geometry,p=r22.packWorkroll(g,team);g.dispose();x.geometry=p.geometry;x.material=new T.MeshStandardMaterial({name:'VC_R17_WOVEN_NATIVE_PACK',vertexColors:true});
  }
  x.name=q.name??('n_'+i);if(q.translation)x.position.fromArray(q.translation);if(q.rotation)x.quaternion.fromArray(q.rotation);if(q.scale)x.scale.fromArray(q.scale);if(q.matrix){x.matrix.fromArray(q.matrix);x.matrix.decompose(x.position,x.quaternion,x.scale);}
  return x;
 });
 j.nodes.forEach((q,i)=>{for(const c of q.children??[])nodes[i].add(nodes[c]);});
 const root=new T.Group();for(const i of j.scenes[j.scene??0].nodes)root.add(nodes[i]);
 const attr=i=>{const a=j.accessors[i],v=j.bufferViews[a.bufferView],sz={SCALAR:1,VEC3:3,VEC4:4}[a.type];assert.equal(a.componentType,5126);assert.ok(sz);
  const result=new Float32Array(a.count*sz),dv=new DataView(b.buffer,b.byteOffset,b.byteLength),offset=off+(v.byteOffset??0)+(a.byteOffset??0),stride=v.byteStride??4*sz;
  for(let k=0;k<a.count;k++)for(let z=0;z<sz;z++)result[k*sz+z]=dv.getFloat32(offset+k*stride+4*z,true);return result;
 };
 const anims=j.animations.map(a=>new T.AnimationClip(a.name,-1,a.channels.map(c=>{
  const target=nodes[c.target.node],sample=a.samplers[c.sampler],times=attr(sample.input),values=attr(sample.output),track=c.target.path==='rotation'?'quaternion':c.target.path==='translation'?'position':c.target.path==='scale'?'scale':null;assert.ok(track);
  return track==='quaternion'?new T.QuaternionKeyframeTrack(target.uuid+'.quaternion',times,values):new T.VectorKeyframeTrack(target.uuid+'.'+track,times,values);
 })));
 return {root,nodes,anims};
};
const near=(a,b,e=2e-6)=>a.length===b.length&&a.every((v,i)=>Math.abs(v-b[i])<e);
const allBones=nodes=>nodes.filter(n=>n.isBone).map(n=>n.matrixWorld.toArray());
const terrain={hex:false,radius:8,width:17,cell_m:.85,current:new Uint8Array(289).fill(1),explored:new Uint8Array(289).fill(1),known:new Uint8Array(289).fill(1)};
const mkSnap=(tick,seq,delta={})=>({active:true,lineage:3,session:4,tick,sequence:seq,seat:0,paused:false,terrain,...delta});
const actor=(kind,team,world=[0,0,0],visual={},cargo={})=>({id:1,team,seat:team===0?0:1,kind,world,cell:[Math.round(world[0]/.85),Math.round(world[2]/.85)],yaw:.65,hp:60,visual:{clip:kind==='worker'?'Walk':'walk',phase:.1,speed:1,playing:true,...visual},has_cargo:false,cargo_amount:0,cargo_material:-1,...cargo});
let checks=0;const ok=(x,label)=>{assert.ok(x,label);checks++};
const cases=[];
ok(r35.prepareR35Body(new T.Group(),undefined,undefined)===null,'absent source key rejected');
ok(r35.prepareR35Body(new T.Group(),'actor:unknown:0',undefined)===null,'unknown source key rejected');
ok(r35.prepareR35Body(new T.Group(),'__proto__',Object.prototype)===null,'prototype key rejected');
for(const [i,kind]of kinds.entries())for(const team of [0,1]){
 const {root,nodes,anims}=read(pkg+'/assets/roles/'+kind+'-team'+team+'.glb',pins[i][team],team);
 const clip=anims.find(c=>c.name===(kind==='worker'?'Walk':'walk')),mixer=new T.AnimationMixer(root),a=mixer.clipAction(clip);
 a.play();a.paused=true;a.time=Math.min(.21,clip.duration*.55);mixer.update(0);root.updateMatrixWorld(true);
 const before=allBones(nodes),hash=pins[i][team],key='actor:'+kind+':'+team,presentation=r35.prepareR35Body(root,key,hash);ok(!!presentation,'exact admitted role');
 const row={node:root,template:{key,sha256:hash},r35Body:presentation};root.updateMatrixWorld(true);ok(allBones(nodes).every((v,i)=>near(v,before[i])),'bind/actual clip unchanged at zero');
 // Existing native clip mixer applies a different genuine phase against
 // original target bindings after neutral grouping too.
 a.time=Math.min(.37,clip.duration*.8);mixer.update(0);root.updateMatrixWorld(true);const later=allBones(nodes);
 ok(later.some((v,i)=>!near(v,before[i])),'native motion continues');
 const call=(act,snap,at,on=true,exact=true)=>{root.position.fromArray(act.world);root.rotation.y=act.yaw;return r35.observeR35Body(row,act,snap,at,on,exact);};
 const q=actor(kind,team),w=actor(kind,team,[.85,0,0]);ok(call(q,mkSnap(10,10),100).mode==='exact-current-anchor','first sample exact');
 const r=call(w,mkSnap(11,11),156);ok(r.mode==='adjacent-current-land-native-step','native adjacent walk admitted');
 ok(near(root.position.toArray(),w.world),'native root exact');ok(Math.abs(presentation.body.position.length()-.28)<1e-6,'body lag bounded');
 root.updateMatrixWorld(true);
 const worldShift=presentation.body.getWorldPosition(new T.Vector3()).sub(root.getWorldPosition(new T.Vector3()));
 ok(worldShift.x<0&&Math.abs(worldShift.z)<1e-5&&Math.abs(worldShift.length()-.28)<1e-5,'body moves only behind actual root');
 ok(r35.advanceR35Body(row,166)&&r35.confirmR35Body(row),'intermediate frame diagnostic counter detached');ok(r.actual_intermediate_rendered_frames===1,'counter only after confirm');
 ok(!r35.advanceR35Body(row,300)&&presentation.body.position.length()===0,'converges exact');
 const rejects=[
  {label:'paused',act:w,snap:mkSnap(11,11,{paused:true}),at:156},
  {label:'nonwalk attack',act:actor(kind,team,[.85,0,0],{clip:'attack'}),snap:mkSnap(11,11),at:156},
  {label:'nonwalk gather',act:actor(kind,team,[.85,0,0],{clip:'gather_wood'}),snap:mkSnap(11,11),at:156},
  {label:'same-native-tick',act:w,snap:mkSnap(10,11),at:156},
  {label:'stale-seq',act:w,snap:mkSnap(11,10),at:156},
  {label:'new-session',act:w,snap:mkSnap(11,11,{session:5}),at:156},
  {label:'jump',act:actor(kind,team,[2.55,0,0]),snap:mkSnap(11,11),at:156},
  {label:'off-camera',act:w,snap:mkSnap(11,11),at:156,on:false},
  {label:'unproven pose',act:w,snap:mkSnap(11,11),at:156,exact:false},
  {label:'slow gap',act:w,snap:mkSnap(11,11),at:290},
  {label:'fog hides prior',act:w,snap:mkSnap(11,11,{terrain:{...terrain,current:Uint8Array.from(terrain.current,(v,i)=>i===144?0:v)}}),at:156}
 ];
 for(const z of rejects){r35.resetR35Body(row);call(q,mkSnap(10,10),100);const e=call(z.act,z.snap,z.at,z.on??true,z.exact??true);ok(e.mode==='exact-current-anchor'&&presentation.body.position.length()===0,z.label);}
 let cargoResults=[];
 if(kind==='worker'){
  const pack=root.getObjectByName('RoundedWovenWorkPack'),oldPack=pack.geometry,oldMat=pack.material,support=r35.createR35CargoSupport(),s=mkSnap(20,20,{seat:team});
  for(const k of [0,1,2]){
   const w=actor(kind,team,[.85,0,0],{clip:'carry_walk'},{has_cargo:true,cargo_amount:8,cargo_material:k});const e=support.sync(row,w,s,true,true);
   ok(e!==null&&e.amount===8&&e.material===k&&e.triangle_count>100,'own exact actual material');
   ok(row.r35Cargo.visible&&row.r35Cargo.parent===pack&&row.r35Cargo.parent.parent.isBone,'real Chest-bound pack attachment');
   ok(pack.geometry===oldPack&&pack.material===oldMat,'original pack preserved');
   cargoResults.push({material:k,triangles:e.triangle_count,geometryBounds:row.r35Cargo.geometry.boundingBox.toJSON()});
  }
  const invalid=[
   [actor(kind,team),s,true,true],
   [actor(kind,team,[0,0,0],{}, {has_cargo:true,cargo_amount:0,cargo_material:1}),s,true,true],
   [actor(kind,team,[0,0,0],{}, {has_cargo:true,cargo_amount:8,cargo_material:7}),s,true,true],
   [actor(kind,team,[0,0,0],{}, {has_cargo:true,cargo_amount:8,cargo_material:1}),{...s,seat:1-team},true,true],
   [actor(kind,team,[0,0,0],{}, {has_cargo:true,cargo_amount:8,cargo_material:1}),s,false,true],
   [actor(kind,team,[0,0,0],{}, {has_cargo:true,cargo_amount:8,cargo_material:1}),s,true,false],
   [actor(kind,team,[0,0,0],{}, {has_cargo:true,cargo_amount:8,cargo_material:1}),{...s,terrain:{...terrain,current:new Uint8Array(289)}},true,true],
  ];
  for(const a of invalid)ok(support.sync(row,...a)===null&&!row.r35Cargo.visible,'fail-closed cargo');
  support.dispose();
 }
 cases.push({kind,team,actualSourceJointCount:before.length,actualNativeWalkingClip:clip.name,actualNativeClipDuration:clip.duration,actualNeutralHierarchyTransformsExact:true,actualRejectionCount:rejects.length,cargoResults});
 mixer.stopAllAction();mixer.uncacheRoot(root);
}
for(const mat of [0,1,2]){
 const {geometry,triangles}=r35.buildR35Cargo(mat);ok(triangles<1100,'bounded geometry');ok(geometry.getAttribute('position').array.every(Number.isFinite)&&geometry.getAttribute('normal').array.every(Number.isFinite),'finite geometry/normals');geometry.dispose();
}
console.log(JSON.stringify({scope:'Detached exact admitted six authored glTF role trees and real animation channels, shape checks and synthetic native snapshots for negative/adjacent gating; no claim live actor motion/cargo or iPhone',checks,cases},null,2));
