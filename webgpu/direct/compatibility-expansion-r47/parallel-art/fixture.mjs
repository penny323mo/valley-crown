import assert from 'node:assert/strict';import fs from 'node:fs';import crypto from 'node:crypto';import path from 'node:path';import os from 'node:os';import {pathToFileURL} from 'node:url';
const [base,layoutFile,oreFile,helmFile,nativeProofFile]=process.argv.slice(2);const root=path.dirname(new URL(import.meta.url).pathname),imp=x=>import(pathToFileURL(path.join(base,x)).href),hash=b=>crypto.createHash('sha256').update(b).digest('hex'),ab=b=>b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength);
const deps=fs.mkdtempSync(path.join(os.tmpdir(),'vc-r47-parallel-art-fixture-'));
try{
 const own=['compatibility-parallel-stock-fit-r47-art.mjs','compatibility-parallel-ore-outcrop-r47-art.mjs','compatibility-parallel-stone-helm-r47-art.mjs','compatibility-parallel-resource-pigment-r47-art.mjs'];
 for(const f of own)fs.copyFileSync(path.join(root,'detached/runtime',f),path.join(deps,f));
 for(const f of ['compatibility-parallel-authority-r46.mjs','actual-topology.mjs'])fs.symlinkSync(path.join(base,'runtime',f),path.join(deps,f));
 const i=f=>import(pathToFileURL(path.join(deps,f)).href);
 const T=await imp('vendor/three/build/three.module.js'),{GLTFLoader}=await imp('vendor/three/examples/jsm/loaders/GLTFLoader.js'),{mergeGeometries}=await imp('vendor/three/examples/jsm/utils/BufferGeometryUtils.js'),{clone:cloneSkeleton}=await imp('vendor/three/examples/jsm/utils/SkeletonUtils.js');
 const {createSixAuthority:parallel,current,SIX_PROFILE,SIX_GEOMETRY,SIX_MODEL,exactPhysicalStockMask}=await imp('runtime/compatibility-parallel-authority-r46.mjs'),{createSixAuthority:legacy}=await imp('runtime/compatibility-six-authority-r39.mjs'),{assertParallelPackAdmission,EXPECTED_PACK_SHA,EXPECTED_MANIFEST_SHA,EXPECTED_NATIVE_PROOF_SHA}=await imp('runtime/parallel-pack-admission-r46.mjs');
 const {createSixStockFitCache,STOCK_FIT_REVISION}=await i(own[0]),ore=await i(own[1]),helm=await i(own[2]),{sixResourcePigments}=await i(own[3]);
 const layout=fs.readFileSync(layoutFile),data=JSON.parse(layout),nativeProof=fs.readFileSync(nativeProofFile),qualification=JSON.parse(nativeProof),checks={},test=(k,f)=>{f();checks[k]=true;},denies=f=>{try{f();return false;}catch{return true;}};
 assert.equal(hash(layout),'f409c27601949bf32303b4f949947f8433d7c911fa90f45a8225add3743b3557');assert.equal(data.model_identity,SIX_MODEL);assert(qualification.pass);
 // Native target proof receipt is independent from synthetic visibility below.
 // The exact verified packed layout supplies positions, not actual fog or
 // current visibility. This synthetic wire never goes to any live browser.
 const manifest=JSON.parse(fs.readFileSync(path.join(base,'parallel-pilot-manifest-r46.json')));
 assert.equal(hash(nativeProof),manifest.targetNativeProofSha256);
 const admission={private:true,public:false,profile:manifest.profile,geometry:manifest.geometry,model:manifest.model,loadedPckSha256:manifest.pack.sha256,manifestPckSha256:manifest.pack.sha256,manifestSha256:EXPECTED_MANIFEST_SHA,priorNativeProofSha256:manifest.priorNativeProofSha256,targetNativeProofSha256:manifest.targetNativeProofSha256,buildReceiptSha256:manifest.buildReceiptSha256,packedResourceProofSha256:manifest.packedResourceProofSha256};
 test('verified_R46_native_pack_admission_unchanged',()=>{assert(assertParallelPackAdmission(admission));assert.equal(manifest.pack.sha256,EXPECTED_PACK_SHA);assert.equal(manifest.priorNativeProofSha256,EXPECTED_NATIVE_PROOF_SHA);assert(denies(()=>assertParallelPackAdmission({...admission,loadedPckSha256:'64faffd16ea5d4c3ea97d3c3db4e61ce1e70eebca3d251a3f63f0c750421c4e1'})));});
 const R=168,W=337,N=R*0+337*337,M=.85,S=Math.sqrt(3)/2,ind=([q,r])=>(r+R)*W+q+R,rad=([q,r])=>Math.max(Math.abs(q),Math.abs(r),Math.abs(q+r)),area=(c,r)=>{let a=[];for(let x=-r;x<=r;x++)for(let y=-r;y<=r;y++)if(rad([x,y])<=r)a.push([c[0]+x,c[1]+y]);return a;},world=([q,r])=>[M*(q+.5*r),0,M*S*r],b64=a=>Buffer.from(a).toString('base64'),reflection=(c,s)=>s<3?c:[-c[0],c[0]+c[1]];
 // Exactly reproduce native geometry candidate seat_local and local resources.
 const stocks=[],sourceRows=[],actors=[],cur=new Uint8Array(N),seen=new Uint8Array(N),known=new Uint8Array(N),roads=new Uint8Array(N);
 for(let r=-R;r<=R;r++)for(let q=-R;q<=R;q++)if(rad([q,r])>=R)known[ind([q,r])]=255;
 const occupy=c=>{assert(rad(c)<R);cur[ind(c)]=1;seen[ind(c)]=1;known[ind(c)]=1;};
 function addStock(id,owner,center,amount,radius){const row={id,kind:2,owner,cell:center,world:world(center),left:amount};const cells=area(center,radius);for(const c of cells){assert(known[ind(c)]===0,'test layout overlap');occupy(c);}stocks.push(row);sourceRows.push({...row,cells});}
 for(const seat of data.seats){for(const [index,s] of data.local_stocks.entries())if(s.kind===2){const p=reflection(s.cell,seat.seat);addStock(seat.seat*10+index,seat.seat,[seat.keep[0]+p[0],seat.keep[1]+p[1]],s.amount,s.radius);}
  if(seat.team===0){const c=seat.roster[7];occupy(c);actors.push({id:seat.seat*9+8,kind:'spear',team:0,seat:seat.seat,cell:c,world:world(c),yaw:0,selected:false,visual:{clip:'idle',phase:0,playing:true,speed:1,faction:'wardens',native_farmer:false}});}
 }
 for(const [index,s] of data.neutral_stocks.entries())if(s.kind===2)addStock(60+index,-1,s.cell,s.amount,s.radius);
 const wire={schema:'vc-crossroads-render/1',active:true,session:1,sequence:1,lineage:46,tick:1,seat:0,paused:false,input_allowed:true,winner:-1,
  six_authority:{profile:SIX_PROFILE,geometry:SIX_GEOMETRY,model:SIX_MODEL,save_mode:'fresh_only_codec_unqualified',native_direct_scene:true,native_current_only_art:true,host_native_draw_lease:false,count:6,coordinate_space:'axial_qr',cell_basis_world_xz:[[M,0],[M*.5,M*S]]},
  view:{logical_rect:[0,0,844,390],position:[10,20,10],focus:[0,0,0],basis:[[1,0,0],[0,1,0],[0,0,1]],orthographic_size:31,keep_aspect:1,near:.1,far:360},
  terrain:{width:W,radius:R,hex:true,cell_m:M,current_b64:b64(cur),explored_b64:b64(seen),known_terrain_b64:b64(known)},
  actors,sites:[],keeps:[],flags:[],stocks,hud:{bank:[115,110,24],selected:[]},
  settlement_authority:{schema:'vc-r183-settlement-authority/1',eligible:true,rows:[],road_current_b64:b64(roads),road_encoding:{none_or_not_current:0,actual_current_reserved_artery:1}},
  stock_art_current:{schema:'vc-r188-current-stock-art/1',rows:[]},nonwood_stock_art_current:{schema:'vc-r210-current-nonwood-stock-art/1',rows:sourceRows}};
 const a=parallel().validate(wire);
 test('explicit_new_profile_model_geometry_and_legacy_refusal',()=>{
  assert.equal(a.proof.profile,SIX_PROFILE);assert.equal(a.proof.model,SIX_MODEL);assert.equal(a.proof.geometry,SIX_GEOMETRY);assert.equal(a.proof.saveMode,'fresh_only_codec_unqualified');assert(denies(()=>legacy().validate(wire)));
  for(const [k,v] of [['profile','vc-r39-food-access-six/1'],['geometry','v35_civic_crossroads_6p_food_access_geometry_v1'],['model','v35_civic_crossroads_food_access_model_6p_v1'],['save_mode','legacy']]){const q=structuredClone(wire);q.six_authority[k]=v;assert(denies(()=>parallel().validate(q)),k);}
  const q=structuredClone(wire);q.lineage=39;assert(denies(()=>parallel().validate(q)));
  assert.equal(STOCK_FIT_REVISION,'r47-parallel-r42-rigid-component-padded-triangles-wood-art-yaw/1');
 });
 async function parse(s){const n=s.readUInt32LE(12),at=20+n,j=JSON.parse(s.subarray(20,at));for(const m of j.materials){delete m.normalTexture;delete m.occlusionTexture;delete m.emissiveTexture;if(m.pbrMetallicRoughness){delete m.pbrMetallicRoughness.baseColorTexture;delete m.pbrMetallicRoughness.metallicRoughnessTexture;}}delete j.images;delete j.textures;delete j.samplers;let js=Buffer.from(JSON.stringify(j));if(js.length%4)js=Buffer.concat([js,Buffer.alloc(4-js.length%4,0x20)]);const bin=s.subarray(at),h=Buffer.alloc(20);h.writeUInt32LE(0x46546c67);h.writeUInt32LE(2,4);h.writeUInt32LE(h.length+js.length+bin.length,8);h.writeUInt32LE(js.length,12);h.writeUInt32LE(0x4e4f534a,16);return new GLTFLoader().parseAsync(ab(Buffer.concat([h,js,bin])),'');}
 const ob=fs.readFileSync(oreFile);assert.equal(hash(ob),ore.ORE_PIN.sha256);const od=ore.inspectOre(ab(ob)),og=await parse(ob),ot=ore.composeOreVariants(T,og.scene,od,mergeGeometries);ot.proof={profile:ore.ORE_OUTCROP_PROFILE,sourceSha:ore.ORE_PIN.sha256,newResourceEntities:0};
 const cache=createSixStockFitCache(),fits=[];
 test('all_32_layout_derived_ore_masks_exact_parallel_authority_and_component_fit',()=>{
  assert.equal(a.rows.stocks.length,32);assert.equal(a.masks.size,32);
  for(const r of a.rows.stocks){const id='stock:'+r.id,mask=a.masks.get(id);assert(exactPhysicalStockMask(a.terrain,mask,r.cell,r.owner));const f=ore.qualifySixOreOutcrop({a,r,id,mask,t:ot,stockFitCache:cache,current});assert(f.ok,JSON.stringify({id,reason:f.status,fit:f.fit}));assert.equal(f.fit.revision,STOCK_FIT_REVISION);assert.equal(f.fit.failedPieceCount,0);assert.equal(f.fit.triangleFallbackFailed,0);
   const row={id,key:'stock:2',assetSha:ore.ORE_PIN.sha256,triangles:f.value.actual_source_triangles,stockFit:f.fit,actualR46SixOreOutcrop:f.value.proof,actualWorld:r.world,fullStaticBounds:f.fit.wholeBoundsFits,fullRigidPieceBounds:f.fit.ok&&!f.fit.componentBoundsRejectedCount,fullPaddedTriangleSupport:f.fit.ok&&f.fit.componentBoundsRejectedCount>0};
   assert(ore.exactOreGroundSource(row,r,mask,a.session));fits.push({id,owner:r.owner,cell:r.cell,maskCells:mask.length,actualTriangles:f.value.actual_source_triangles,physicalSize:f.value.proof.physicalSize,fit:f.fit.classification,componentChecks:f.fit.pieceChecks,failedComponents:f.fit.failedPieceCount});
  }
  assert.equal(fits.filter(x=>x.maskCells===19).length,6);assert.equal(fits.filter(x=>x.maskCells===7).length,26);assert.equal(fits.filter(x=>x.owner===-1&&x.maskCells===7).length,20);
 });
 test('actual_current_mask_required_for_candidate_and_pigment',()=>{
  const r=a.rows.stocks.find(x=>x.owner===-1),id='stock:'+r.id,mask=a.masks.get(id),f=ore.qualifySixOreOutcrop({a,r,id,mask,t:ot,stockFitCache:cache,current});
  const row={id,key:'stock:2',assetSha:ore.ORE_PIN.sha256,triangles:f.value.actual_source_triangles,stockFit:f.fit,actualR46SixOreOutcrop:f.value.proof,actualWorld:r.world,fullStaticBounds:f.fit.wholeBoundsFits,fullRigidPieceBounds:f.fit.ok&&!f.fit.componentBoundsRejectedCount,fullPaddedTriangleSupport:f.fit.ok&&f.fit.componentBoundsRejectedCount>0};
  let q=structuredClone(wire);q.nonwood_stock_art_current.rows.find(x=>x.id===r.id).cells.pop();let rejected=parallel().validate(q);assert(!rejected.masks.has(id));assert(!ore.qualifySixOreOutcrop({a:rejected,r:rejected.rows.stocks.find(x=>x.id===r.id),id,mask:rejected.masks.get(id),t:ot,stockFitCache:cache,current}).ok);
  const c=a.terrain.current.slice();c[ind(mask[0])]=0;assert(!ore.qualifySixOreOutcrop({a:{...a,terrain:{...a.terrain,current:c}},r,id,mask,t:ot,stockFitCache:cache,current}).ok);
  assert(!exactPhysicalStockMask(a.terrain,area(r.cell,2),r.cell,-1));
  const point=world(mask[0]),g=new T.BufferGeometry(),map=new Map([[ind(mask[0]),0]]);g.setAttribute('position',new T.Float32BufferAttribute(Array.from({length:7},()=>point).flat(),3));assert.deepEqual(sixResourcePigments(a,g,[row],map).receipt.actualR46OreOutcropAdmittedIds,[id]);assert.equal(sixResourcePigments({...a,terrain:{...a.terrain,current:c}},g,[row],map).receipt.actualR46OreOutcropAdmittedIds.length,0);
 });
 const hb=fs.readFileSync(helmFile),sb=fs.readFileSync(path.join(base,'assets/roles/spear-team0.glb'));assert.equal(hash(hb),helm.HELM_PIN.sha256);assert.equal(hash(sb),helm.SPEAR_PIN.sha256);
 const hd=helm.inspectHelm(ab(hb)),hg=await parse(hb),sg=await parse(sb),ht=helm.extractAuthoredHelm(T,hg.scene,hd);ht.proof={donorSha:helm.HELM_PIN.sha256,sourceTriangles:1840};const st={source:sg.scene,animations:sg.animations,row:{key:'actor:spear:0',sha256:helm.SPEAR_PIN.sha256},triangles:helm.SPEAR_PIN.triangles},variant=helm.prepareStoneSpearTemplate({T,base:st,donor:ht,cloneSkeleton}),samples=[];
 test('exact_parallel_layout_derived_stone_spear_role_and_native_phase_fixture',()=>{
  assert.equal(a.rows.actors.length,3);
  for(const r of a.rows.actors){assert(helm.eligibleNativeStoneSpear(a,r,variant));const node=cloneSkeleton(variant.source),mixer=new T.AnimationMixer(node),clip=variant.animations.find(c=>c.name===r.visual.clip);node.position.fromArray(r.world);node.rotation.y=r.yaw;mixer.clipAction(clip).play();mixer.setTime(r.visual.phase);const proof=helm.nativeHelmWitness(node,mixer,r,variant,true,clip.name);assert(proof?.exactNativeClipAndPhase);assert.deepEqual(proof.actualHeadWorldMatrix,proof.actualHelmWorldMatrix);samples.push({id:r.id,cell:r.cell,clip:r.visual.clip,phase:r.visual.phase,actualHeadMatrix:proof.actualHeadWorldMatrix,triangles:variant.triangles});
   assert(!helm.eligibleNativeStoneSpear(a,{...r},variant));
  }
  assert.equal(variant.triangles,10069);
 });
 test('parallel_new_art_route_does_not_swap_native_pack_or_authority',()=>{
  const p=path.join(root,'detached'),scene=fs.readFileSync(path.join(p,'runtime/compatibility-parallel-scene-r47-art.mjs'),'utf8'),boot=fs.readFileSync(path.join(p,'runtime/boot_verified_parallel_r47_art.mjs'),'utf8'),host=fs.readFileSync(path.join(p,'runtime/compatibility-parallel-host-r47-art.mjs'),'utf8'),html=fs.readFileSync(path.join(p,'frontier-six-r47-parallel-art-pilot.html'),'utf8'),fit=fs.readFileSync(path.join(p,'runtime/compatibility-parallel-stock-fit-r47-art.mjs'),'utf8');
  assert(scene.includes("a.proof?.geometry===SIX_GEOMETRY")&&scene.includes("a.proof?.saveMode==='fresh_only_codec_unqualified'")&&scene.includes("a.proof?.currentOnlyEntities===true")&&scene.includes('actualR47ParallelArt'));
  assert(fit.includes("./compatibility-parallel-authority-r46.mjs")&&!fit.includes('compatibility-six-authority-r39.mjs'));
  assert(host.includes('./compatibility-parallel-authority-r46.mjs')&&host.includes('compatibility-parallel-scene-r47-art.mjs')&&host.includes('assertParallelPackAdmission(packAdmission)'));
  assert(boot.includes('parallel-pilot-manifest-r46.json')&&boot.includes('parallel-pack-admission-r46.mjs')&&boot.includes('await engine.preloadFile(bytes,m.pack.path)')&&!boot.includes('startGame('));
  assert(html.includes(manifest.pack.path)&&html.includes('boot_verified_parallel_r47_art.mjs'));
  assert(!scene.includes('compatibility-six-authority-r39.mjs'));
 });
 const out={schema:'vc-r47-parallel-art-detached-fixture/1',scope:'Exact new parallel pack manifest and independent target-engine qualification receipt; source-authored layout-derived SYNTHETIC current wire and native source geometry/rig CPU decode with image refs stripped only in fixture. NOT actual current new route native packet, fog, browser, rendering, native export, battle or phone performance.',nativeProfile:SIX_PROFILE,nativeGeometry:SIX_GEOMETRY,nativeModel:SIX_MODEL,targetNativeQualificationSHA:hash(nativeProof),layoutSHA:hash(layout),packSHA:EXPECTED_PACK_SHA,manifestSHA:EXPECTED_MANIFEST_SHA,oreDonorSHA:hash(ob),helmDonorSHA:hash(hb),parallelFitRevision:STOCK_FIT_REVISION,oreFits:fits,syntheticActorSamples:samples,checks,passes:Object.keys(checks).length,pass:true};
 fs.writeFileSync(path.join(root,'fixture-result.json'),JSON.stringify(out,null,2)+'\n');console.log(JSON.stringify({passes:out.passes,oreFits:fits.length,home19:fits.filter(x=>x.maskCells===19).length,radius1:fits.filter(x=>x.maskCells===7).length,syntheticActorSamples:samples.length},null,2));
}finally{fs.rmSync(deps,{recursive:true,force:true});}
