import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import * as T from '/tmp/vc-r48-parallel-private/vendor/three/build/three.webgpu.js';
import {SOURCE,ROLE_PINS,MAP_PINS,TINT_ENTRIES} from './worker-tunic-pins-r55.mjs';
import {splitExactTunicGeometry,prepareWorkerLinenTemplate,createR55WorkerLinen} from './compatibility-parallel-worker-linen-r55.mjs';
const BASE='/tmp/vc-r48-parallel-private/assets/roles';
const types={5126:Float32Array,5125:Uint32Array,5123:Uint16Array,5121:Uint8Array},counts={SCALAR:1,VEC2:2,VEC3:3,VEC4:4,MAT4:16};
function parse(team){
 const b=readFileSync(BASE+'/worker-team'+team+'.glb'),n=b.readUInt32LE(12),j=JSON.parse(b.subarray(20,20+n).toString()),bin=b.subarray(28+n);
 const row={key:'actor:worker:'+team,sha256:createHash('sha256').update(b).digest('hex'),bytes:b.length};
 const a=k=>{const x=j.accessors[k],v=j.bufferViews[x.bufferView],C=types[x.componentType],num=counts[x.type],lo=(v.byteOffset||0)+(x.byteOffset||0);assert.ok(!v.byteStride||v.byteStride===C.BYTES_PER_ELEMENT*num);const bytes=bin.subarray(lo,lo+x.count*num*C.BYTES_PER_ELEMENT);return new T.BufferAttribute(new C(bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength)),num,x.normalized===true);};
 const p=j.meshes[0].primitives[0],attrs={POSITION:'position',NORMAL:'normal',TEXCOORD_0:'uv',JOINTS_0:'skinIndex',WEIGHTS_0:'skinWeight',TANGENT:'tangent'},g=new T.BufferGeometry();
 for(const [key,id]of Object.entries(p.attributes))g.setAttribute(attrs[key],a(id));g.setIndex(a(p.indices));
 const material=new T.MeshStandardMaterial();material.name='Mobile single PBR atlas';for(const k of ['map','normalMap','roughnessMap','metalnessMap'])material[k]=new T.Texture({width:512,height:512});
 const body=new T.SkinnedMesh(g,material);body.skeleton={bones:j.skins[0].joints.map(i=>({name:j.nodes[i].name}))};const root=new T.Group();root.add(body);
 const anim=j.animations.map(x=>({name:x.name,duration:Math.max(...x.samplers.map(s=>j.accessors[s.input].max[0]))}));
 return {row,gltf:{scene:root,animations:anim},body,geo:g,material,anim};
}
const maps=MAP_PINS.map(p=>new T.Texture({width:p.width,height:p.height}));
const triple=a=>{const out=[];for(let i=0;i<a.length;i+=3)out.push(a.slice(i,i+3).join(','));return out.sort();};
let checks=0;const test=(label,cb)=>{cb();checks++;};
for(const team of [0,1]){
 const d=parse(team),{body,geo,material,anim}=d;
 const prepared=prepareWorkerLinenTemplate({T,g:d.gltf,row:d.row,maps});
 test('exact role source material, two real groups',()=>{assert.equal(prepared.proof.actualNativeGarmentTriangles,1045);assert.equal(body.material[0],material);assert.equal(body.material[1].map,maps[0]);assert.equal(body.material[1].normalMap,maps[1]);assert.equal(body.material[1].vertexColors,true);assert.equal(body.material[0].vertexColors,false);assert.deepEqual(body.geometry.groups,[{start:0,count:12315,materialIndex:0},{start:12315,count:3135,materialIndex:1}]);});
 test('preserve exact oriented triangles and index cardinality',()=>{assert.equal(body.geometry.index.count,geo.index.count);assert.deepEqual(triple(body.geometry.index.array),triple(geo.index.array));});
 test('original attributes, bones and clips preserved',()=>{for(const k of Object.keys(geo.attributes))assert.deepEqual(body.geometry.attributes[k].array,geo.attributes[k].array);assert.equal(body.skeleton.bones.length,20);assert.equal(d.gltf.animations,anim);});
 test('color tint only exact garment chart',()=>{const colors=body.geometry.attributes.color.array;const ids=new Set(TINT_ENTRIES.map(x=>x[0]));for(let i=0;i<9240;i++)if(!ids.has(i))assert.deepEqual(Array.from(colors.slice(i*3,i*3+3)),[1,1,1]);});
 test('actual cloned native witness and bad pose rejection',()=>{const manager=createR55WorkerLinen({T,assetBase:new URL('http://127.0.0.1/assets/'),pinned:()=>{throw Error('not allowed in fixture')}});const r={id:9,team,kind:'worker',world:[1,0,2],yaw:.2,visual:{clip:'Walk',phase:.25}};d.gltf.scene.position.fromArray(r.world);d.gltf.scene.rotation.y=r.yaw;
 assert.equal(manager.witness(prepared,d.gltf.scene,{time:.25},r,true,'Walk').actualCurrentMaterialBound,true);assert.equal(manager.witness(prepared,d.gltf.scene,{time:.5},r,true,'Walk'),null);assert.equal(manager.witness(prepared,d.gltf.scene,{time:.25},r,false,'Walk'),null);});
}
test('wrong digest refuses before geometry mutate',()=>{const d=parse(0);assert.throws(()=>prepareWorkerLinenTemplate({T,g:d.gltf,row:{...d.row,sha256:'bad'},maps}));assert.equal(d.body.geometry,d.geo);assert.equal(d.body.material,d.material);});
test('wrong image dimensions refuses before geometry mutate',()=>{const d=parse(0);assert.throws(()=>prepareWorkerLinenTemplate({T,g:d.gltf,row:d.row,maps:[new T.Texture({width:512,height:512}),maps[1]]}));assert.equal(d.body.geometry,d.geo);});
test('mixed exact UV region rejected',()=>{const d=parse(0),g=d.geo.clone();const maskid=TINT_ENTRIES[0][0];g.attributes.uv.setXY(maskid,.1,.1);assert.throws(()=>splitExactTunicGeometry(T,g));});
test('source dimensions and distinct official/licensed derivative normal pins',()=>{assert.equal(MAP_PINS[0].width,2048);assert.equal(MAP_PINS[0].height,2052);assert.equal(MAP_PINS[0].derived,true);assert.equal(MAP_PINS[1].derived,false);assert.equal(SOURCE.originals[1].sha256,MAP_PINS[1].sha256);});
test('source atlas exact chart pin identity and transfer bound',()=>{assert.equal(TINT_ENTRIES.length,768);assert.ok(MAP_PINS.reduce((a,b)=>a+b.bytes,0)<7_000_000);assert.equal(ROLE_PINS['actor:worker:0'].bodyTriangles,5150);});
console.log(JSON.stringify({pass:true,checks,scope:'real exact source GLB raw arrays + detached Three geometry/material logic; no GLTFLoader runtime texture decode, browser, rendered pixels, game or phone performance',roles:Object.keys(ROLE_PINS),actualSourceGeometryTriangles:5150,shirtTriangles:1045,addedGroups:1,sourcePhotoDimensions:[2048,2052]},null,2));
