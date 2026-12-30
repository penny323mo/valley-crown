/** Actual pinned Tevy geometry CPU finish tests. No browser, screenshots, or
 * image decode; exact binary geometry, normalized source AO and current hex
 * authority proven against the existing native opening proof. */
import assert from 'node:assert/strict';
import fs from 'node:fs';
import crypto from 'node:crypto';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import {decode} from './decode_geometry.mjs';
import {gradeSixKeepFinish,keepPigment,KEEP_SHA,SIX_KEEP_FINISH_PROFILE} from './compatibility-six-keep-finish-r43.mjs';
const base=process.argv[2],packetFile=process.argv[3];assert(base&&packetFile);
const {T,wrapper,triangles,sha,sourceBytes,decodeScope}=await decode(base);assert.equal(sha,KEEP_SHA);
const imp=x=>import(pathToFileURL(path.join(base,'runtime',x)).href),{gradeSixSource}=await imp('compatibility-six-art-r41.mjs'),{createSixAuthority,fullStaticBounds}=await imp('compatibility-six-authority-r39.mjs');
const checks={},test=(k,f)=>{f();checks[k]=true},source=new Map();
const hash=b=>crypto.createHash('sha256').update(b).digest('hex');
function attrHash(a){return hash(Buffer.from(a.array.buffer,a.array.byteOffset,a.array.byteLength));}
wrapper.traverse(n=>{if(!n.isMesh)return;
 // No texture decode in this CPU lane. Attach distinct real Three texture
 // objects as sentinel maps; browser uses unchanged real source maps.
 if(n.material.name!=='dark_l1')for(const k of ['map','normalMap','roughnessMap','metalnessMap','aoMap'])n.material[k]=new T.Texture();
});
gradeSixSource(wrapper,'settlement:town_center');
wrapper.traverse(n=>{if(n.isMesh){const g=n.geometry;source.set(n.name,{position:g.attributes.position,normal:g.attributes.normal,uv:g.attributes.uv,index:g.index,oldColor:g.attributes.color,positionSHA:attrHash(g.attributes.position),normalSHA:attrHash(g.attributes.normal),uvSHA:g.attributes.uv?attrHash(g.attributes.uv):null,indexSHA:attrHash(g.index),maps:['map','normalMap','roughnessMap','metalnessMap','aoMap'].map(k=>n.material[k]),matrix:n.matrix.clone(),materialColor:n.material.color.toArray()});}});
const box=new T.Box3().setFromObject(wrapper,true),sourceScale=wrapper.scale.toArray(),result={actual_source_sha:sha,actual_source_triangles:triangles,wrapper};
let report;
test('wrong_source_fails_closed_without_modification',()=>{const r=gradeSixKeepFinish(T,{...result,actual_source_sha:'a'.repeat(64)});assert(!r.applied);assert.equal(wrapper.getObjectByName('body_stone').geometry.attributes.color,source.get('body_stone').oldColor);});
test('missing_pbr_guard_is_atomic',()=>{const node=wrapper.getObjectByName('body_lead'),m=node.material,v=m.normalMap;m.normalMap=null;const r=gradeSixKeepFinish(T,result);m.normalMap=v;assert(!r.applied);for(const [name,b] of source)assert.equal(wrapper.getObjectByName(name).geometry.attributes.color,b.oldColor);});
test('exact_three_source_groups_graded',()=>{report=gradeSixKeepFinish(T,result);assert(report.applied,report.reason);assert.equal(report.actualSourceTriangles,15600);assert.equal(report.actualGradedVertexCount,20114);assert(report.actualChangedVertices>18000);assert.equal(report.materialGrades.length,3);assert.equal(report.addedTriangles,0);assert.equal(report.addedDrawCalls,0);assert.equal(report.addedSamplers,0);assert.equal(report.addedVertexAttributes,0);});
test('original_positions_normals_uv_indices_and_scale_unchanged',()=>{for(const [name,b] of source){const n=wrapper.getObjectByName(name),g=n.geometry;assert.equal(g.attributes.position,b.position);assert.equal(g.attributes.normal,b.normal);assert.equal(g.attributes.uv,b.uv);assert.equal(g.index,b.index);assert.equal(attrHash(g.attributes.position),b.positionSHA);assert.equal(attrHash(g.attributes.normal),b.normalSHA);if(b.uvSHA)assert.equal(attrHash(g.attributes.uv),b.uvSHA);assert.equal(attrHash(g.index),b.indexSHA);assert.deepEqual(n.matrix,b.matrix);}
 assert.deepEqual(wrapper.scale.toArray(),sourceScale);assert.deepEqual(new T.Box3().setFromObject(wrapper,true).min.toArray(),box.min.toArray());assert.deepEqual(new T.Box3().setFromObject(wrapper,true).max.toArray(),box.max.toArray());});
test('retains_exact_pbr_map_objects_and_other_material_groups',()=>{const graded=new Set(['body_stone','body_dressed','body_lead']);for(const [name,b] of source){const n=wrapper.getObjectByName(name),g=n.geometry;assert.deepEqual(['map','normalMap','roughnessMap','metalnessMap','aoMap'].map(k=>n.material[k]),b.maps);if(!graded.has(name)){assert.equal(g.attributes.color,b.oldColor);assert.deepEqual(n.material.color.toArray(),b.materialColor);}else{assert.equal(g.attributes.color.count,b.oldColor.count);assert.equal(g.attributes.color.itemSize,3);assert(g.attributes.color.normalized);assert(g.attributes.color.array instanceof Uint8Array);assert.equal(g.attributes.color.array.byteLength,b.oldColor.count*3);}}});
test('material_contrast_depth_and_damp_footing',()=>{const s=report.materialGrades.find(x=>x.mesh==='body_stone'),d=report.materialGrades.find(x=>x.mesh==='body_dressed'),r=report.materialGrades.find(x=>x.mesh==='body_lead');assert(s.footingGreenGain<s.upperGreenGain*.90);assert(d.footingGreenGain<d.upperGreenGain);assert(d.gradedMean[0]/d.sourceMean[0]>s.gradedMean[0]/s.sourceMean[0]);assert(r.gradedMaterialLinear[2]/r.gradedMaterialLinear[0]>r.previousMaterialLinear[2]/r.previousMaterialLinear[0]*1.4);assert(keepPigment('stone',[1,.3,2],.2,[.15,.15,.15])[0]<.17);});
const packetBytes=fs.readFileSync(packetFile),packet=JSON.parse(packetBytes),a=createSixAuthority().validate(packet),fits=[];
test('exact_native_opening_keep_masks_preserve_full_static_support',()=>{for(const r of a.rows.keeps){const mask=a.masks.get('keep:'+r.id);if(!mask)continue;const node=wrapper.clone(true);node.position.fromArray(r.world);node.rotation.y=r.yaw;node.updateMatrixWorld(true);const b=new T.Box3().setFromObject(node,true),fit=fullStaticBounds(a.terrain,mask,[b.min.x,b.min.z,b.max.x,b.max.z]);assert(fit);fits.push({id:r.id,maskCells:mask.length,world:r.world,yaw:r.yaw,actualBounds:[b.min.toArray(),b.max.toArray()],fit});}assert.equal(fits.length,3);});
const receipt={schema:'vc-r43-six-pinned-keep-finish-detached/1',scope:decodeScope,textureScope:'CPU sentinel texture references, exact source PBR image bytes are not decoded here; existing actual browser material maps retained by source transform',sourceBytes,packetSHA:hash(packetBytes),checks,passCount:Object.keys(checks).length,pass:true,profile:SIX_KEEP_FINISH_PROFILE,report,actualNativeOpeningKeepFits:fits};
fs.writeFileSync(new URL('./fixture-result.json',import.meta.url),JSON.stringify(receipt,null,2)+'\n');console.log(JSON.stringify(receipt,null,2));
