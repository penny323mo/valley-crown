/** R55 exact native-current woodland visuals, not separate gameplay trees.
 * Authenticated whole Tevy CC0 originals, mature LOD1 hero + two original
 * LOD2 secondary trees. Distinct local composition IDs and exact native fit.
 * No native map/movement/resource/fog changes, no baked synthetic texture. */
import {applyR56LeafGrade,readR56LeafGrade,R56_LEAF_PROFILE} from './parallel-woodland-leaf-grade-r56.mjs';
import {WOODLAND_PINS as P} from './woodland-pins-r55.mjs';
export const WOODLAND_PROFILE='r55-original-tevy-multispecies-current-woodlot/1';
export const MAX_WOOD_TRIANGLES=120000,MAX_WOOD_DRAW_GROUPS=54;
const need=(v,m)=>{if(!v)throw Error('R55 woodland '+m)},finite=Number.isFinite;
const eq=(a,b)=>Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((n,i)=>finite(n)&&Math.abs(n-b[i])<1e-5);
const dims=t=>[t?.image?.width??t?.mipmaps?.[0]?.width,t?.image?.height??t?.mipmaps?.[0]?.height];
const hash=async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),v=>v.toString(16).padStart(2,'0')).join('');
export function inspectWoodlandGLB(bytes,pin){
 const b=new DataView(bytes);need(b.byteLength===pin.bytes&&b.getUint32(0,true)===0x46546c67&&b.getUint32(4,true)===2&&b.getUint32(8,true)===b.byteLength&&b.getUint32(16,true)===0x4e4f534a,'authentic GLB header');
 const n=b.getUint32(12,true),j=JSON.parse(new TextDecoder().decode(new Uint8Array(bytes,20,n)));const bin0=20+n+8;
 need(j.nodes.every(x=>!x.skin&&!x.weights)&&!j.skins?.length&&!j.animations?.length&&j.extensionsRequired.includes('KHR_texture_basisu')&&j.extensionsRequired.includes('EXT_meshopt_compression'),'original rigid Tevy source shape');
 const ps=j.meshes.flatMap(m=>m.primitives);need(ps.length===pin.primitiveCount&&ps.every(p=>p.attributes.POSITION>=0&&p.attributes.NORMAL>=0&&p.attributes.TEXCOORD_0>=0&&p.attributes.COLOR_0>=0&&p.indices>=0&&p.material>=0)&&ps.reduce((n,p)=>n+j.accessors[p.indices].count/3,0)===pin.triangles,'unchanged authored position/index/normal/UV/vertex-color');
 need(j.images.length===pin.images.length&&j.materials.length===pin.materials.length,'PBR source image/material count');
 for(let i=0;i<j.images.length;i++){const im=j.images[i],v=j.bufferViews[im.bufferView],o=bin0+(v.byteOffset??0),p=pin.images[i];need(im.name===p.name&&im.mimeType==='image/ktx2'&&!im.uri&&v.byteLength===p.bytes&&b.getUint32(o+20,true)===p.dimensions[0]&&b.getUint32(o+24,true)===p.dimensions[1],'exact embedded original KTX2 dimensions');}
 for(let i=0;i<j.materials.length;i++){const m=j.materials[i],p=pin.materials[i],image=x=>j.images[j.textures[x].extensions.KHR_texture_basisu.source].name;need(m.name===p.name&&(m.alphaMode??'OPAQUE')===p.alphaMode&&(m.doubleSided??false)===p.doubleSided&&image(m.pbrMetallicRoughness.baseColorTexture.index)===p.colorImage&&image(m.normalTexture.index)===p.normalImage,'exact material and alpha map family');}
 return j;
}
function validateModel(T,root,pin){
 let tris=0,primitiveCount=0;const materialProof=new Map();root.updateMatrixWorld(true);
 root.traverse(n=>{if(!n.isMesh)return;const g=n.geometry,m=n.material;need(!n.isSkinnedMesh&&!n.isInstancedMesh&&!n.morphTargetInfluences?.length&&!Array.isArray(m)&&g.index&&g.getAttribute('position')&&g.getAttribute('normal')&&g.getAttribute('uv')&&g.getAttribute('color'),'actual rigid indexed source primitive');
  const family=pin.materials.find(q=>q.name===m.name);need(family&&m.isMeshStandardMaterial&&m.map?.isTexture&&m.normalMap?.isTexture&&eq(dims(m.map),family.colorDimensions)&&eq(dims(m.normalMap),family.normalDimensions)&&m.map.colorSpace===T.SRGBColorSpace&&m.normalMap.colorSpace===T.NoColorSpace&&m.vertexColors===true&&m.transparent===false&&Math.abs(m.metalness)<1e-6,'actual original authored color and normal map identity');
  if(family.alphaMode==='MASK'){if(!readR56LeafGrade(m))need(Math.abs(m.alphaTest-family.alphaCutoff)<1e-6&&(!family.doubleSided||m.side===T.DoubleSide),'original alpha leaf silhouette before correction');}else need(m.alphaTest===0,'original bark material');
  const correction=applyR56LeafGrade(T,m,pin,family);if(family.alphaMode==='MASK')need(correction?.actualCorrectionVerified===true,'R56 actual leaf material correction required or old green fallback');
  materialProof.set(family.name,{family:family.name,actualAlbedoDimensions:dims(m.map),actualNormalDimensions:dims(m.normalMap),alphaMask:family.alphaMode==='MASK',alphaCutoff:m.alphaTest,actualOriginalSourceMaps:true,actualVertexColors:true,originalSourceAlphaCutoff:family.alphaCutoff,...(correction?{actualR56LeafCorrection:correction}:{})});tris+=g.index.count/3;primitiveCount++;
 });
 need(tris===pin.triangles&&primitiveCount===pin.primitiveCount&&materialProof.size===pin.materials.length,'actual authored source geometry counts');
 const bound=new T.Box3().setFromObject(root,true);need(!bound.isEmpty()&&[...bound.min.toArray(),...bound.max.toArray()].every(finite)&&bound.max.y>bound.min.y,'actual source local bounds');
 return {root,pin,bound,materialProof:[...materialProof.values()]};
}
// Parent translation + uniform scale normalizes the authored source local
// whole-tree bbox center XZ and min Y; no geometry vertices or UV alteration.
export function composeWoodlandVariants(T,models){
 const variants=new Map();for(const [name,p] of Object.entries(P.recipes)){
  const wrapper=new T.Group();const trees=[];
  for(const row of p.placements){const t=models.get(row.source);need(t?.root&&t.bound&&t.pin.sha256===P.sources[row.source].sha256,'exact whole donor root');
   const c=t.bound.getCenter(new T.Vector3()),centered=new T.Group(),placed=new T.Group();const source=t.root.clone(true);
   centered.position.set(-c.x,-t.bound.min.y,-c.z);centered.add(source);placed.position.set(row.x,0,row.z);placed.rotation.y=row.yaw;placed.scale.setScalar(row.scale);placed.add(centered);wrapper.add(placed);
   trees.push({species:t.pin.slug,sourceLOD:t.pin.lod,sourceSha:t.pin.sha256,sourceTriangles:t.pin.triangles,stylePlacement:{x:row.x,z:row.z,yaw:row.yaw,uniformScale:row.scale},physicalHeight:(t.bound.max.y-t.bound.min.y)*row.scale,sourceBounds:[t.bound.min.toArray(),t.bound.max.toArray()],sourceMaterialProof:t.materialProof??null});
  }
  wrapper.updateMatrixWorld(true);const b=new T.Box3().setFromObject(wrapper,true);need(Math.abs(b.min.y)<1e-5&&b.max.y>0,'actual ground-root composition');
  variants.set(name,{wrapper,recipe:p,trees,physicalSize:b.getSize(new T.Vector3()).toArray(),localBounds:[b.min.toArray(),b.max.toArray()]});
 }return variants;
}
export function disposeSixWoodlandHQ(t){
 const geos=new Set(),mats=new Set(),textures=new Set(),images=new Set();
 for(const r of t?.models?.values()??[])r.root?.traverse(n=>{if(n.isMesh){geos.add(n.geometry);for(const m of Array.isArray(n.material)?n.material:[n.material])if(m)mats.add(m);}});
 for(const g of geos)g?.dispose();for(const m of mats){for(const k of Object.keys(m))if(m[k]?.isTexture)textures.add(m[k]);m.dispose();}for(const t of textures){if(t.image?.close)images.add(t.image);t.dispose();}for(const im of images)im.close();
}
export async function loadSixWoodlandHQ({T,GLTFLoader,MeshoptDecoder,createVerifiedKTX2,renderer,assetBase,pinned}){
 const models=new Map();let ktx;
 try{
  ktx=await createVerifiedKTX2(renderer,new URL('tevy-decoders/',assetBase).href);ktx.setWorkerLimit(2);
  const items=await Promise.allSettled(Object.entries(P.sources).map(async([id,pin])=>{
   const b=await pinned(assetBase,pin);need(await hash(b)===pin.sha256,'exact verified original donor bytes');inspectWoodlandGLB(b,pin);
   const loader=new GLTFLoader().setKTX2Loader(ktx).setMeshoptDecoder(MeshoptDecoder);const root=(await loader.parseAsync(b,new URL('.',new URL(pin.file,assetBase)).href)).scene;
   // Register for cleanup before strict actual runtime proof may hold.
   models.set(id,{root,pin});models.set(id,validateModel(T,root,pin));
  }));need(items.every(x=>x.status==='fulfilled'),'one or more authentic originals/actual bindings rejected: '+items.filter(x=>x.status==='rejected').map(x=>String(x.reason)).join(';'));
  for(const p of Object.values(P.recipes))need(await hash(new TextEncoder().encode(p.canonicalIdentity))===p.sha256,'composition source+placement identity');
  const variants=composeWoodlandVariants(T,models);return {models,variants,sourceCredit:P.credits};
 }catch(e){disposeSixWoodlandHQ({models});throw e;}finally{ktx?.dispose();}
}
export function readWoodlandBindings(T,node,qualified){
 const expected=qualified.trees.flatMap(x=>x.sourceMaterialProof??[]),rows=[];
 node.traverse(n=>{if(n.isMesh){const m=n.material;rows.push({family:m.name,actualAlbedoDimensions:dims(m.map),actualNormalDimensions:dims(m.normalMap),alphaMask:m.alphaTest>0,alphaCutoff:m.alphaTest,actualOriginalSourceMaps:m.map?.isTexture===true&&m.normalMap?.isTexture===true,actualVertexColors:m.vertexColors===true,...(readR56LeafGrade(m)?{actualR56LeafCorrection:readR56LeafGrade(m)}:{})});}});
 // Compare live mesh references to authored source template (identity, not only dimensions).
 const template=[],live=[];qualified.wrapper.traverse(n=>{if(n.isMesh)template.push(n);});node.traverse(n=>{if(n.isMesh)live.push(n);});
 const identities=live.length===template.length&&live.every((n,i)=>n.geometry===template[i].geometry&&n.material===template[i].material&&n.material.map===template[i].material.map&&n.material.normalMap===template[i].material.normalMap);
 const leafRows=rows.filter(r=>r.alphaMask),corrected=leafRows.length===qualified.trees.length&&leafRows.every(r=>r.actualR56LeafCorrection?.actualCorrectionVerified===true&&r.actualR56LeafCorrection.actualOriginalColorMapRetained&&r.actualR56LeafCorrection.actualOriginalNormalMapRetained&&r.actualR56LeafCorrection.actualOriginalAlphaMapRetained&&r.actualR56LeafCorrection.actualSourceColoredEmissionMapIdentity&&r.actualR56LeafCorrection.actualOriginalVertexColorsRetained);
 const exact=identities&&corrected&&rows.every(r=>expected.some(q=>q.family===r.family&&eq(q.actualAlbedoDimensions,r.actualAlbedoDimensions)&&eq(q.actualNormalDimensions,r.actualNormalDimensions)&&q.alphaMask===r.alphaMask&&q.alphaCutoff===r.alphaCutoff)&&r.actualOriginalSourceMaps&&r.actualVertexColors);
 return {actualLiveGeometryMaterialIdentity:identities,actualLiveOriginalPBRBindingsExact:exact,actualLiveMaterials:rows,actualR56WoodlandCorrection:{profile:R56_LEAF_PROFILE,actualLeafFamilies:leafRows.map(r=>({family:r.family,...r.actualR56LeafCorrection})),actualAllLeafMaterialCorrectionsExact:corrected,originalGeometryAndSourceMapsRetained:identities,actualRenderedImprovementUnverified:true,nativeMutation:false}};
}
export function qualifySixWoodlandHQ({a,r,id,mask,t,stockFitCache,current,budget}){
 const native=a.rows?.stocks?.find(q=>'stock:'+q.id===id);
 const leader=r.id%2===0?'spruce-led':'pine-led',view=a.view,focus=view?.focus,ortho=view?.orthographic_size;
 const distance=Array.isArray(focus)&&focus.length===3&&focus.every(finite)?Math.hypot(r.world[0]-focus[0],r.world[2]-focus[2]):Infinity;
 const near=finite(ortho)&&ortho<=34&&distance<=22;let name=near?leader:leader+'-low',v=t?.variants?.get(name);
 if(near&&v&&(budget.triangles+v.recipe.triangles>MAX_WOOD_TRIANGLES||budget.drawGroups+v.recipe.sourcePrimitiveCount>MAX_WOOD_DRAW_GROUPS)){name=leader+'-low';v=t?.variants?.get(name);}
 if(!(a.active&&native===r&&r.kind===1&&r.left>0&&v&&mask===a.masks.get(id)&&mask?.length===19&&new Set(mask.map(c=>c.join(','))).size===19&&mask.every(c=>current(a.terrain,c))))return {ok:false,status:'R55_NATIVE_FULL_CURRENT_19_WOOD_MASK_UNQUALIFIED'};
 const p=v.recipe;
 if(budget.triangles+p.triangles>MAX_WOOD_TRIANGLES||budget.drawGroups+p.sourcePrimitiveCount>MAX_WOOD_DRAW_GROUPS)return {ok:false,status:'R55_AUTHORED_WOODLAND_VISUAL_BUDGET_FALLBACK'};
 const token=stockFitCache.lookup({session:a.session,id,sourceSha:p.sha256,world:r.world,yaw:r.yaw??0,kind:1,nativeYawAbsent:r.yaw===undefined,terrain:a.terrain,mask});
 if(!token.admissible)return{ok:false,status:'R55_NATIVE_EXACT_WOOD_CACHE_UNQUALIFIED'};
 let f=token.result;if(!f){const n=v.wrapper.clone(true);n.position.fromArray(r.world);n.rotation.y=token.identity.placement.renderedYaw;n.updateMatrixWorld(true);f=stockFitCache.evaluate(token,n,a.terrain,mask);}
 if(!f.ok||f.failedPieceCount!==0)return {ok:false,status:f.classification,fit:f};
 budget.triangles+=p.triangles;budget.drawGroups+=p.sourcePrimitiveCount;
 return {ok:true,status:f.classification,fit:f,value:{wrapper:v.wrapper,actual_source_sha:p.sha256,actual_source_triangles:p.triangles,woodlandVariant:v,proof:{profile:WOODLAND_PROFILE,recipeName:name,actualRequestedDetailTier:near?'near-original-LOD1':'distant-original-LOD2',actualAdmittedDetailTier:name.endsWith('-low')?'original-LOD2':'original-LOD1-leader',actualNativeHorizontalFocusDistance:finite(distance)?distance:null,nativeOrthographicSize:finite(ortho)?ortho:null,compositionIdentity:p.sha256,canonicalIdentity:p.canonicalIdentity,actualWholeSourceTrees:3,trees:v.trees,physicalSize:v.physicalSize,localBounds:v.localBounds,sourceCredit:t.sourceCredit,exactCurrentNativeMask:true,maskCells:19,exactNativeWorld:r.world.slice(),exactNativeYaw:r.yaw??0,actualSourceTriangles:p.triangles,sourcePrimitiveDrawGroups:p.sourcePrimitiveCount,priorTriangles:2562,addedTriangles:p.triangles-2562,newResourceEntities:0,actualNativeModelMutation:false,actualOriginalEmbeddedPBRRetained:true,actualR56MaterialFactorsAndAlphaThresholdIntentionallyAltered:true,actualDrawCallsNotMeasured:true}}};
}
export function exactWoodlandGroundSource(row,native,mask,session){
 const proof=row?.actualR55Woodland,fit=row?.stockFit,p=proof&&P.recipes[proof.recipeName];
 return Boolean(row?.key==='stock:1'&&native?.kind===1&&native.left>0&&p&&row.assetSha===p.sha256&&proof.compositionIdentity===p.sha256&&proof.profile===WOODLAND_PROFILE&&proof.actualWholeSourceTrees===3&&proof.actualSourceTriangles===p.triangles&&proof.actualSourceTriangles===row.triangles&&proof.newResourceEntities===0&&proof.actualNativeModelMutation===false&&proof.actualLiveOriginalPBRBindingsExact===true&&proof.actualLiveGeometryMaterialIdentity===true&&proof.exactCurrentNativeMask===true&&proof.maskCells===19&&mask?.length===19&&fit?.ok===true&&fit.failedPieceCount===0&&fit.id===row.id&&fit.session===session&&fit.sourceSha===p.sha256&&fit.maskCells===19&&fit.maskSignature===mask.map(c=>c.join(',')).sort().join(';')&&eq(native.world,fit.pose?.world)&&eq(native.world,proof.exactNativeWorld)&&(native.yaw??0)===fit.pose?.yaw&&fit.pose.yaw===proof.exactNativeYaw&&proof.trees?.length===3&&proof.trees.every((x,i)=>x.sourceSha===P.sources[p.placements[i].source].sha256&&x.sourceTriangles===P.sources[p.placements[i].source].triangles));
}
