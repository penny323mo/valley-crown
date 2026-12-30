import assert from 'node:assert/strict';
import fs from 'node:fs';
import crypto from 'node:crypto';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import {COMPOUND_PIN,COMPOUND_SCALE,SIX_KEEP_COURT_PROFILE,inspectCompoundDocument,wrapExactCompoundGeometry,createSixKeepCourtAdmission} from './compatibility-six-keep-court-r45.mjs';
const [base,file,packetFile]=process.argv.slice(2);assert(base&&file&&packetFile);
const imp=x=>import(pathToFileURL(path.join(base,x)).href);
const T=await imp('vendor/three/build/three.module.js'),{GLTFLoader}=await imp('vendor/three/examples/jsm/loaders/GLTFLoader.js'),{createSixAuthority,current}=await imp('runtime/compatibility-six-authority-r39.mjs'),{fitRigidStock}=await imp('runtime/compatibility-six-stock-fit-r42.mjs');
const hash=b=>crypto.createHash('sha256').update(b).digest('hex');
const source=fs.readFileSync(file),packet=fs.readFileSync(packetFile),checks={},test=(k,f)=>{f();checks[k]=true;};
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
test('pinned_authored_gatehouse_tower_curtain_geometry_and_original_attributes',()=>{assert.equal(t.actual_source_triangles,8570);assert.equal(t.sourceRows.length,23);assert.equal(doc.embeddedImages,22);assert.equal(t.uniformScale,1.6);for(const p of original){const m=p.mesh;assert.equal(m.geometry.attributes.position,p.position);assert.equal(m.geometry.attributes.normal,p.normal);assert.equal(m.geometry.attributes.uv,p.uv);assert.equal(m.geometry.index,p.index);assert.deepEqual([p.position,p.normal,p.uv,p.index].map(arrHash),p.hashes);}});
const a=createSixAuthority().validate(JSON.parse(packet)),admission=createSixKeepCourtAdmission({current,fitRigidStock}),fits=[];
test('exact_three_native_opening_keep_masks_and_padded_triangle_support',()=>{for(const r of a.rows.keeps){const id='keep:'+r.id,f=admission.qualify(a,r,id,a.masks.get(id),t);assert(f.ok);assert.equal(f.maskCells,60);assert.equal(f.pieceCount,929);assert.equal(f.failedPieceCount,0);assert.equal(f.triangleFallbackFailed,0);assert.deepEqual(f.nativeWorld,r.world);assert.equal(f.nativeYaw,r.yaw);assert(f.triangleFallbackChecks>=200);fits.push({id,...f});}assert.equal(fits.length,3);});
test('source_scale_not_arbitrarily_inflated_1_7_rejected_all_actual_native_masks',()=>{for(const r of a.rows.keeps){const c=t.wrapper.clone(true);c.scale.setScalar(1.7/1.6);c.position.fromArray(r.world);c.rotation.y=r.yaw;const f=fitRigidStock(c,a.terrain,a.masks.get('keep:'+r.id));assert(!f.ok&&f.triangleFallbackFailed>0);}});
const r=a.rows.keeps[0],id='keep:'+r.id,mask=a.masks.get(id);
test('fallback_wrong_source_and_faction_and_missing_mask',()=>{assert(!admission.qualify(a,r,id,mask,{...t,actual_source_sha:'0'.repeat(64)}).ok);const red={...r,team:1},b={...a,rows:{...a.rows,keeps:[red]}};assert(!admission.qualify(b,red,id,mask,t).ok);assert(!admission.qualify(a,r,id,undefined,t).ok);});
test('cache_only_exact_current_mask_and_current_pose',()=>{const first=admission.read();assert(admission.qualify(a,r,id,mask,t).ok);assert.equal(admission.read().hits,first.hits+1);const c=a.terrain.current.slice(),[q,z]=mask[0];c[(z+a.terrain.radius)*a.terrain.width+q+a.terrain.radius]=0;assert(!admission.qualify({...a,terrain:{...a.terrain,current:c}},r,id,mask,t).ok);assert.equal(admission.read().hits,first.hits+1);});
test('source_exact_material_contract_from_real_glb_document_separate_from_browser_decode',()=>{assert.equal(doc.sourceRows.length,23);assert.equal(doc.sourceRows.filter(r=>r.name==='Banner_Red').length,1);assert(doc.sourceRows.filter(r=>r.map&&r.normalMap).length>0);assert(!doc.sourceRows.some(r=>r.aoMap));assert(doc.sourceRows.some(r=>r.name==='Castle_Stone'&&r.map&&r.normalMap));assert(doc.sourceRows.some(r=>r.name==='Stone'&&r.map&&!r.normalMap));});
test('local_mature_compound_larger_than_prior_exact_5_2_by_3_916_by_4_47_keep_envelope',()=>{assert(t.physicalSize[0]>5.9);assert(t.physicalSize[1]>5.2);assert(t.physicalSize[2]>5.1);assert(t.sourceBounds[0][1]===0);assert(t.localScaledBounds[0][1]===0);});
const out={schema:'vc-r45-six-keep-compound-detached/1',profile:SIX_KEEP_COURT_PROFILE,scope:'exact repository-tracked GLB bytes and native historic actual opening packet; CPU GLTFLoader geometry decode with source image references stripped only for Node. Source embedded material document checked, not actual browser image decode or screenshot.',sourceSHA:hash(source),sourceBytes:source.length,packetSHA:hash(packet),sourceTriangles:t.actual_source_triangles,sourcePrimitiveCount:t.sourceRows.length,sourceBounds:t.sourceBounds,physicalSize:t.physicalSize,uniformScale:t.uniformScale,sourceEmbeddedImages:doc.embeddedImages,sourceMaterialRows:doc.sourceRows,actualNativeOpeningFits:fits,negativeUniformScale1_7RejectedAll:true,checks,passes:Object.keys(checks).length,pass:true};
fs.writeFileSync(new URL('./fixture-result.json',import.meta.url),JSON.stringify(out,null,2)+'\n');console.log(JSON.stringify({passes:out.passes,size:out.physicalSize,fit:fits.map(x=>({id:x.id,pieces:x.pieceCount,triangleFallbackChecks:x.triangleFallbackChecks,classification:x.classification}))},null,2));
