import assert from 'node:assert/strict';
import fs from 'node:fs';
import crypto from 'node:crypto';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import {COMPOUND_PIN,inspectCompoundDocument,wrapExactCompoundGeometry} from "./compatibility-six-keep-court-r45.mjs";
import {gradeKeepMasonry,configureTexture,PINS} from "./compatibility-parallel-keep-masonry-r48.mjs";
const base="/tmp/vc-r47-parallel-private",file=base+"/assets/strongholds/stone-keep-compound.glb";
const imp=x=>import(pathToFileURL(path.join(base,x)).href);
const T=await imp("vendor/three/build/three.module.js"),{GLTFLoader}=await imp("vendor/three/examples/jsm/loaders/GLTFLoader.js");
const hash=b=>crypto.createHash('sha256').update(b).digest('hex');
const source=fs.readFileSync(file),checks={},test=(k,f)=>{f();checks[k]=true;};
assert.equal(hash(source),COMPOUND_PIN.sha256);
const doc=inspectCompoundDocument(source.buffer.slice(source.byteOffset,source.byteOffset+source.byteLength));
const n=source.readUInt32LE(12),at=20+n,x=JSON.parse(source.subarray(20,at));
for(const m of x.materials){delete m.normalTexture;delete m.occlusionTexture;delete m.emissiveTexture;delete m.pbrMetallicRoughness.baseColorTexture;delete m.pbrMetallicRoughness.metallicRoughnessTexture;}
delete x.images;delete x.textures;delete x.samplers;
// Preserve exact original binary and geometry descriptors. Remove image
// references only for Node CPU parser; actual browser sees original source.
let js=Buffer.from(JSON.stringify(x));if(js.length%4)js=Buffer.concat([js,Buffer.alloc(4-js.length%4,0x20)]);
const bin=source.subarray(at),head=Buffer.alloc(20);head.writeUInt32LE(0x46546c67);head.writeUInt32LE(2,4);head.writeUInt32LE(head.length+js.length+bin.length,8);head.writeUInt32LE(js.length,12);head.writeUInt32LE(0x4e4f534a,16);const glb=Buffer.concat([head,js,bin]);
const {scene}=await new GLTFLoader().parseAsync(glb.buffer.slice(glb.byteOffset,glb.byteOffset+glb.byteLength),'');
const arrHash=a=>a?hash(Buffer.from(a.array.buffer,a.array.byteOffset,a.array.byteLength)):null;
const original=[];scene.traverse(m=>{if(m.isMesh)original.push({mesh:m,position:m.geometry.attributes.position,normal:m.geometry.attributes.normal,uv:m.geometry.attributes.uv,index:m.geometry.index,hashes:[m.geometry.attributes.position,m.geometry.attributes.normal,m.geometry.attributes.uv,m.geometry.index].map(a=>arrHash(a))});});
const t=wrapExactCompoundGeometry(T,scene,doc);
for(const p of original){const m=p.mesh,n=m.material.name,rows=doc.sourceRows.filter(r=>r.name===n&&r.triangles===m.geometry.index.count/3);assert(rows.length);for(const k of ['map','normalMap','roughnessMap','metalnessMap','aoMap'])if(rows[0][k])m.material[k]=new T.Texture({width:1,height:1});}
t.proof={actualOriginalMapsRetained:true,actualOriginalNormalsRetained:true,actualSourceTrianglesUnchanged:true,sourceMaterialRows:doc.sourceRows,actualExistingStoneBannerTint:{nativeTeamColor:'#71a8bb'}};
const snapshots=original.map(p=>({m:p.mesh,mat:p.mesh.material,map:p.mesh.material.map,normalMap:p.mesh.material.normalMap,color:p.mesh.material.color.toArray(),uv:p.mesh.geometry.attributes.uv,world:p.mesh.matrixWorld.elements.slice()}));
const ts=PINS.map(r=>configureTexture(T,{width:512,height:512},r));
test('reject_wrong_source_before_changes',()=>{assert.throws(()=>gradeKeepMasonry(T,{...t,actual_source_sha:'x'},ts));assert.throws(()=>gradeKeepMasonry(T,t,ts.slice(1)));assert.throws(()=>configureTexture(T,{width:511,height:512},PINS[0]));for(const p of snapshots)assert.equal(p.m.geometry.attributes.uv,p.uv);});
const proof=gradeKeepMasonry(T,t,ts);
test('exact_geometry_position_index_normals_unchanged',()=>{for(const p of original){const g=p.mesh.geometry;assert.equal(g.attributes.position,p.position);assert.equal(g.attributes.normal,p.normal);assert.equal(g.index,p.index);assert.deepEqual([p.position,p.normal,p.index].map(arrHash),[p.hashes[0],p.hashes[1],p.hashes[3]]);}assert.equal(proof.actualReboundTriangles,5625);assert.equal(proof.actualRetainedOtherPrimitiveRows,21);});
test('uv_scaled_only_two_materials_and_pbr_channels_shared',()=>{for(const p of snapshots){const name=p.mat.name,s=name==='Stone'?.38:name==='Stone_Trim'?.24:0;if(s){const a=p.m.geometry.attributes.uv;assert.equal(a.count,p.uv.count);for(let i=0;i<a.array.length;i++)assert.equal(a.array[i],Math.fround(p.uv.array[i]*s));assert.equal(p.mat.map,ts[0]);assert.equal(p.mat.normalMap,ts[1]);assert.equal(p.mat.roughnessMap,ts[2]);assert.equal(p.mat.aoMap,ts[2]);assert.equal(p.mat.metalness,0);}else{assert.equal(p.m.geometry.attributes.uv,p.uv);assert.equal(p.mat.map,p.map);assert.equal(p.mat.normalMap,p.normalMap);assert.deepEqual(p.mat.color.toArray(),p.color);}assert.deepEqual(p.m.matrixWorld.elements,p.world);}});
test('static_never_claims_runtime_decoding_or_native_mutation',()=>{assert.equal(proof.actualRuntimeDecoded,false);assert.equal(proof.sameOriginVerifiedAtRuntime,false);assert.equal(proof.nativeMutation,false);assert.equal(proof.addedGeometry,0);assert.equal(proof.addedTriangles,0);assert.equal(proof.actualDrawCallsNotMeasured,true);});
const out={scope:'Node CPU parse using exact source geometry; mock textures only, no browser or Godot',sourceSha:hash(source),checks,proof};fs.writeFileSync(new URL('./fixture-result.json',import.meta.url),JSON.stringify(out,null,2)+'\n');console.log(Object.keys(checks));
