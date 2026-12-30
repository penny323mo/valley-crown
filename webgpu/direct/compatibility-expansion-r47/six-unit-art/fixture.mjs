import assert from 'node:assert/strict';import fs from 'node:fs';import crypto from 'node:crypto';import path from 'node:path';import {pathToFileURL} from 'node:url';
import {HELM_PROFILE,HELM_PIN,SPEAR_PIN,inspectHelm,extractAuthoredHelm,prepareStoneSpearTemplate,eligibleNativeStoneSpear,nativeHelmWitness} from './compatibility-six-stone-helm-r47.mjs';
const [base,donorFile,packetFile]=process.argv.slice(2),imp=x=>import(pathToFileURL(path.join(base,x)).href);
const T=await imp('vendor/three/build/three.module.js'),{GLTFLoader}=await imp('vendor/three/examples/jsm/loaders/GLTFLoader.js'),{clone:cloneSkeleton}=await imp('vendor/three/examples/jsm/utils/SkeletonUtils.js'),{createSixAuthority}=await imp('runtime/compatibility-six-authority-r39.mjs');
const ab=b=>b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),hash=b=>crypto.createHash('sha256').update(b).digest('hex'),arr=a=>Buffer.from(a.array.buffer,a.array.byteOffset,a.array.byteLength);
async function parse(s){
 const n=s.readUInt32LE(12),at=20+n,j=JSON.parse(s.subarray(20,at));
 for(const m of j.materials){delete m.normalTexture;delete m.occlusionTexture;delete m.emissiveTexture;delete m.pbrMetallicRoughness.baseColorTexture;delete m.pbrMetallicRoughness.metallicRoughnessTexture;}delete j.images;delete j.textures;delete j.samplers;
 let js=Buffer.from(JSON.stringify(j));if(js.length%4)js=Buffer.concat([js,Buffer.alloc(4-js.length%4,0x20)]);
 const bin=s.subarray(at),h=Buffer.alloc(20);h.writeUInt32LE(0x46546c67);h.writeUInt32LE(2,4);h.writeUInt32LE(h.length+js.length+bin.length,8);h.writeUInt32LE(js.length,12);h.writeUInt32LE(0x4e4f534a,16);
 return new GLTFLoader().parseAsync(ab(Buffer.concat([h,js,bin])),'');
}
const source=fs.readFileSync(donorFile),old=fs.readFileSync(path.join(base,'assets/roles/spear-team0.glb')),packet=fs.readFileSync(packetFile),checks={},test=(k,f)=>{f();checks[k]=true;};
assert.equal(hash(source),HELM_PIN.sha256);assert.equal(hash(old),SPEAR_PIN.sha256);
const doc=inspectHelm(ab(source)),g=await parse(source),s=await parse(old);let donorMesh;g.scene.traverse(n=>{if(n.isSkinnedMesh)donorMesh=n;});
const attrHashes=g=>Object.fromEntries([...Object.entries(g.attributes),['index',g.index]].map(([k,v])=>[k,hash(arr(v))]));
const initialDonorHashes=attrHashes(donorMesh.geometry),d=extractAuthoredHelm(T,g.scene,doc);
d.proof={profile:HELM_PROFILE,donorSha:HELM_PIN.sha256,sourceTriangles:1840}; // fixture only, original texture refs stripped
test('source_document_and_exact_exclusive_head_helmet_islands',()=>{assert.equal(doc.sourceTriangles,6199);assert.deepEqual(d.sourceComponentTriangles,[1120,432,288]);assert.equal(d.geometry.index.count/3,1840);assert.deepEqual(attrHashes(donorMesh.geometry),initialDonorHashes);assert.equal(new Set(d.geometry.attributes.uv.array).size,2);assert.equal(doc.sourceAtlasImageNames.length,3);});
const baseTemplate={source:s.scene,animations:s.animations,row:{key:'actor:spear:0',sha256:SPEAR_PIN.sha256},triangles:SPEAR_PIN.triangles};
const baselineNodes={};s.scene.traverse(n=>{if(n.isMesh)baselineNodes[n.name]=n;});
const v=prepareStoneSpearTemplate({T,base:baseTemplate,donor:d,cloneSkeleton});
test('original_native_body_and_every_other_mesh_and_material_retained',()=>{
 assert.equal(v.triangles,10069);assert(s.scene.getObjectByName('_MeshInstance3D_7'));assert(!v.source.getObjectByName('_MeshInstance3D_7'));const newHelm=v.source.getObjectByName('r47:authored-kettle-helmet');assert.equal(newHelm.parent.name,'Head');assert.equal(newHelm.geometry.index.count/3,1840);assert.equal(newHelm.material,d.material);
 for(const [name,n] of Object.entries(baselineNodes))if(name!=='_MeshInstance3D_7'){const q=v.source.getObjectByName(name);assert(q,name);assert.equal(q.geometry,n.geometry,name);assert.equal(q.material,n.material,name);}
 assert.equal(v.animations,s.animations);assert(v.source.getObjectByName('prop_spear'));assert(v.source.getObjectByName('prop_shield'));
});
test('authored_wider_helmet_ground_scale_native_and_upper_scalp_rays',()=>{const p=v.proof;assert.deepEqual(p.coverage.upperScalpVertices,130);assert.equal(p.coverage.aboveScalpTopRays,130);assert(p.coverage.minimumTopRayClearanceBodyUnits>.07);assert(p.newHelmetSourceWorldSize[0]>p.oldHelmetSourceWorldSize[0]*1.65);assert(p.nativeRenderScaleUnchanged);});
const a=createSixAuthority().validate(JSON.parse(packet)),native=a.rows.actors.find(x=>x.id===8),samples=[];
test('historical_real_native_actor_eligibility_and_exact_original_idle_phase_sample',()=>{assert(eligibleNativeStoneSpear(a,native,v));const node=cloneSkeleton(v.source),mixer=new T.AnimationMixer(node);node.position.fromArray(native.world);node.rotation.y=native.yaw;const clip=v.animations.find(c=>c.name===native.visual.clip);mixer.clipAction(clip).play();mixer.setTime(native.visual.phase);const proof=nativeHelmWitness(node,mixer,native,v,true,clip.name);assert(proof?.exactNativeClipAndPhase,JSON.stringify(proof));assert.equal(proof.nativeActorId,8);samples.push({kind:'actual_historical_native_idle_row_detached_pose_only',clip:proof.nativeClip,phase:proof.nativePhase,actualHeadWorldMatrix:proof.actualHeadWorldMatrix,headSocket:proof.actualHeadAttachment});});
test('all_five_original_clips_sampled_at_start_mid_and_end_socket_follows',()=>{
 const baseline=cloneSkeleton(baseTemplate.source),variant=cloneSkeleton(v.source),bm=new T.AnimationMixer(baseline),vm=new T.AnimationMixer(variant);
 baseline.position.fromArray(native.world);baseline.rotation.y=native.yaw;variant.position.fromArray(native.world);variant.rotation.y=native.yaw;
 for(const c of v.animations){
  bm.stopAllAction();vm.stopAllAction();bm.clipAction(c).play();vm.clipAction(c).play();
  const heads=[];
  for(const phase of [0,c.duration/2,c.duration]){
   bm.setTime(phase);vm.setTime(phase);baseline.updateMatrixWorld(true);
   const row={...native,visual:{...native.visual,clip:c.name,phase}},proof=nativeHelmWitness(variant,vm,row,v,true,c.name);assert(proof?.exactNativeClipAndPhase,`clip ${c.name} phase ${phase}`);
   // The actual original head and new head transforms are exactly the same
   // at every detached sample, including death/hit where donor had no clips.
   assert.deepEqual(proof.actualHeadWorldMatrix,baseline.getObjectByName('Head').matrixWorld.elements);
   assert.deepEqual(proof.actualHeadWorldMatrix,proof.actualHelmWorldMatrix);
   heads.push(proof.actualHeadWorldMatrix);samples.push({kind:'synthetic_phase_sample_original_clip_only',clip:c.name,phase,actualHeadMatrix:proof.actualHeadWorldMatrix,actionTime:proof.actualActionTime,wrapped:proof.clipEndpointWrapped});
  }
  assert.notDeepEqual(heads[0],heads[1],c.name+' unexpected static sample');
 }
});
test('not_other_actor_team_or_clip_and_no_guessed_phase',()=>{for(const row of [{...native,team:1},{...native,kind:'worker'},{...native,visual:{...native.visual,clip:'Run'}},{...native,visual:{...native.visual,phase:999}}]){assert(!eligibleNativeStoneSpear({...a,rows:{...a.rows,actors:[row]}},row,v));}assert(!eligibleNativeStoneSpear(a,{...native},v));assert.throws(()=>prepareStoneSpearTemplate({T,base:{...baseTemplate,row:{...baseTemplate.row,sha256:'bad'}},donor:d,cloneSkeleton}));});
const out={schema:'vc-r47-six-stone-helm-detached/1',scope:'Exact repo donor and staged native spear source GLBs CPU decoded with image references stripped ONLY for fixture; one historical native actor idle row and synthetic original-clip samples. No browser/render/image or actual live movement claim.',sourceSha:hash(source),baselineSourceSha:hash(old),packetSha:hash(packet),sourceDocument:doc,sourceBounds:d.sourceBounds,sourceComponentTriangles:d.sourceComponentTriangles,sourceVertexCount:d.sourceVertexCount,fit:v.proof,samples,checks,passes:Object.keys(checks).length,pass:true};
fs.writeFileSync(new URL('./fixture-result.json',import.meta.url),JSON.stringify(out,null,2)+'\n');console.log(JSON.stringify({passes:out.passes,fit:v.proof,sampleCount:samples.length},null,2));
