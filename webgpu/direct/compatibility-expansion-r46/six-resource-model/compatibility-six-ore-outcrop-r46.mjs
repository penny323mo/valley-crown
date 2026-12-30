/** Existing licensed CC0 photogrammetric donor, not new resource authority.
 * One or two authored clusters, assembled into one indexed mesh/material.
 * Two fixed native-mask-specific variants, immutable after source validation. */
export const ORE_OUTCROP_PROFILE='r46-photo-ore-native-mask-outcrop/1';
export const ORE_PIN=Object.freeze({file:'landscape/photo-ore-cluster.glb',bytes:250652,sha256:'26c8a07cc5ff2f9d9bbb9776df04a0324a8dde9a4fa6f53f25a768f1135a0d74',triangles:2040});
export const ORE_PRIOR_SHA='d8a8d0cfab717611fa55bed458432b75c632cc4915461fd1e5e03d39a3f564db';
export const ORE_CREDITS=Object.freeze({creator:'Rico Cilliers / Poly Haven',asset:'Boulder 01',license:'CC0 1.0',sourceURL:'https://polyhaven.com/a/boulder_01',licenseURL:'https://polyhaven.com/license',notice:'assets/ash/notices/art__LANDSCAPE-CREDITS.md',changes:'Existing Valley Crown three-rock 680-triangle-per-rock photogrammetric cluster; R46 fixed scale/yaw composition in one material and cool natural-stock tint (not geological iron identification).'});
const plans=Object.freeze({
  7:Object.freeze([Object.freeze({scale:1.48,yaw:.56,x:0,z:0})]),
  19:Object.freeze([Object.freeze({scale:1.72,yaw:.56,x:-.66,z:.10}),Object.freeze({scale:1.28,yaw:-.73,x:.77,z:-.12})])
});
const need=(ok,m)=>{if(!ok)throw Error('R46 ore '+m);},finite=Number.isFinite,eq=(a,b)=>Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((v,i)=>finite(v)&&Math.abs(v-b[i])<1e-5);
export function inspectOre(bytes){
 const b=new DataView(bytes);need(b.byteLength===ORE_PIN.bytes&&b.getUint32(0,true)===0x46546c67&&b.getUint32(4,true)===2&&b.getUint32(8,true)===b.byteLength&&b.getUint32(16,true)===0x4e4f534a,'GLB pinned header');
 const j=JSON.parse(new TextDecoder().decode(new Uint8Array(bytes,20,b.getUint32(12,true))));
 need(j.nodes.length===1&&j.nodes[0].name==='ActualPhotogrammetryOre'&&j.meshes.length===1&&j.meshes[0].primitives.length===1&&j.materials.length===1,'one exact indexed photogrammetric donor');
 const p=j.meshes[0].primitives[0],m=j.materials[p.material],a=p.attributes;
 need(j.accessors[p.indices].count===ORE_PIN.triangles*3&&Object.keys(a).sort().join(',')==='NORMAL,POSITION,TEXCOORD_0','exact source triangle/attribute contract');
 need(j.images.length===3&&j.images.every(v=>Number.isSafeInteger(v.bufferView)&&v.mimeType==='image/jpeg'&&!v.uri)&&j.buffers.length===1&&!j.buffers[0].uri,'embedded original JPEG maps');
 need(m.name==='boulder_01'&&m.normalTexture&&m.pbrMetallicRoughness.baseColorTexture&&m.pbrMetallicRoughness.metallicRoughnessTexture&&m.pbrMetallicRoughness.metallicFactor===0&&!m.occlusionTexture,'exact source PBR material (no invented AO)');
 return {sourceBounds:[j.accessors[a.POSITION].min,j.accessors[a.POSITION].max],sourceImages:j.images.map(v=>v.name),sourceMaps:['map','normalMap','roughnessMap','metalnessMap'],sourceMaterial:m.name,sourceMetallicFactor:0};
}
export function composeOreVariants(T,root,doc,mergeGeometries){
 const meshes=[];root.traverse(m=>{if(m.isMesh)meshes.push(m);});need(meshes.length===1,'one decoded source mesh');
 const m=meshes[0],g=m.geometry,mat=m.material;
 need(g.index?.count===ORE_PIN.triangles*3&&Object.keys(g.attributes).sort().join(',')==='normal,position,uv'&&!m.isSkinnedMesh&&!Array.isArray(mat)&&mat?.isMeshStandardMaterial&&mat.name===doc.sourceMaterial,'exact indexed static mesh/material');
 root.updateMatrixWorld(true);
 const box=new T.Box3().setFromObject(root,true);need(eq(box.min.toArray(),doc.sourceBounds[0])&&eq(box.max.toArray(),doc.sourceBounds[1]),'exact source local bound');
 need(m.matrixWorld.elements.every((x,i)=>Math.abs(x-(i%5===0?1:0))<1e-5),'source transform unchanged');
 const variants=new Map();
 for(const [n,plan] of Object.entries(plans)){
  const pieces=[];
  for(const p of plan){
   const b=g.clone(),transform=new T.Matrix4().compose(new T.Vector3(p.x,0,p.z),new T.Quaternion().setFromAxisAngle(new T.Vector3(0,1,0),p.yaw),new T.Vector3(p.scale,p.scale,p.scale));b.applyMatrix4(transform);pieces.push(b);
  }
  const combined=mergeGeometries(pieces,false);for(const piece of pieces)piece.dispose();
  need(combined?.index?.count===ORE_PIN.triangles*3*plan.length&&!combined.groups.length,'one merged material indexed output');
  const mesh=new T.Mesh(combined,mat);mesh.name='r46:photo-ore-outcrop:'+n;const wrapper=new T.Group();wrapper.add(mesh);wrapper.updateMatrixWorld(true);
  const bound=new T.Box3().setFromObject(wrapper,true),size=bound.getSize(new T.Vector3()).toArray();
  need(Math.abs(bound.min.y)<1e-5,'no floating/buried root offset');
  variants.set(Number(n),{wrapper,triangles:combined.index.count/3,maskCells:Number(n),physicalSize:size,bounds:[bound.min.toArray(),bound.max.toArray()],plan,sourceGeometry:g});
 }
 return {variants,material:mat,source:root};
}
export async function loadSixOreOutcrop({T,GLTFLoader,assetBase,pinned,mergeGeometries}){
 const b=await pinned(assetBase,ORE_PIN),doc=inspectOre(b);const source=(await new GLTFLoader().parseAsync(b,new URL('.',new URL(ORE_PIN.file,assetBase)).href)).scene;
 let t;
 try{
   t=composeOreVariants(T,source,doc,mergeGeometries);
   const mat=t.material;need(doc.sourceMaps.every(k=>mat[k]?.isTexture)&&!mat.aoMap&&mat.metalness===0,'actual original texture maps and source metalness');
   const before=mat.color.toArray();mat.color.multiply(new T.Color(.78,.87,.98));
   t.proof={profile:ORE_OUTCROP_PROFILE,sourceSha:ORE_PIN.sha256,sourceBytes:ORE_PIN.bytes,sourceTriangles:ORE_PIN.triangles,sourceEmbeddedImages:doc.sourceImages,actualOriginalMapsRetained:true,actualSourceMapKeys:doc.sourceMaps,sourceMetallicFactor:mat.metalness,existingPhotogrammetricGeometry:true,sourceGeometryUnaltered:true,newResourceEntities:0,sourceCredit:ORE_CREDITS,oreTint:{before,after:mat.color.toArray()},priorTriangles:2040,sourceMaterialDrawGroups:1,actualDrawCallsNotMeasured:true};
   return t;
 }catch(e){disposeSixOreOutcrop(t??{source});throw e;}
}
export function disposeSixOreOutcrop(t){
 const geom=new Set(),mats=new Set(),textures=new Set(),images=new Set();
 const scan=n=>{if(n.isMesh){geom.add(n.geometry);for(const m of Array.isArray(n.material)?n.material:[n.material])if(m)mats.add(m);}};
 t?.source?.traverse(scan);for(const v of t?.variants?.values()??[])v.wrapper.traverse(scan);
 for(const g of geom)g?.dispose();
 for(const m of mats){for(const k in m){const tex=m[k];if(tex?.isTexture)textures.add(tex);}m.dispose();}
 for(const tex of textures){if(tex.image?.close)images.add(tex.image);tex.dispose();}for(const im of images)im.close();
}
export function qualifySixOreOutcrop({a,r,id,mask,t,stockFitCache,current}){
 const native=a.rows?.stocks?.find(q=>'stock:'+q.id===id),v=t?.variants?.get(mask?.length);
 if(!(a.active&&native===r&&r.kind===2&&r.left>0&&v&&mask===a.masks.get(id)&&mask.length===v.maskCells&&new Set(mask.map(c=>c.join(','))).size===mask.length&&mask.every(c=>current(a.terrain,c))&&t.proof?.sourceSha===ORE_PIN.sha256&&v.triangles===ORE_PIN.triangles*v.plan.length))return {ok:false,status:'R46_NATIVE_CURRENT_ORE_MASK_UNQUALIFIED'};
 const token=stockFitCache.lookup({session:a.session,id,sourceSha:ORE_PIN.sha256,world:r.world,yaw:r.yaw??0,kind:2,nativeYawAbsent:r.yaw===undefined,terrain:a.terrain,mask});
 if(!token.admissible)return {ok:false,status:'R46_EXACT_ORE_CACHE_UNQUALIFIED'};
 let f=token.result;if(!f){const n=v.wrapper.clone(true);n.position.fromArray(r.world);n.rotation.y=token.identity.placement.renderedYaw;n.updateMatrixWorld(true);f=stockFitCache.evaluate(token,n,a.terrain,mask);}
 if(!f.ok)return {ok:false,status:f.classification,fit:f};
 return {ok:true,status:f.classification,fit:f,value:{wrapper:v.wrapper,actual_source_sha:ORE_PIN.sha256,actual_source_triangles:v.triangles,proof:{...t.proof,assembledWholeDonorClusters:v.plan.length,actualSourceTriangles:v.triangles,physicalSize:v.physicalSize,localBounds:v.bounds,plan:v.plan,exactCurrentNativeMask:true,exactNativeWorld:r.world.slice(),exactNativeYaw:r.yaw??0,maskCells:v.maskCells,addedTriangles:v.triangles-ORE_PIN.triangles}}};
}
export function exactOreGroundSource(row,native,mask,session){
 const proof=row?.actualR46SixOreOutcrop,fit=row?.stockFit;
 return Boolean(row?.key==='stock:2'&&row.assetSha===ORE_PIN.sha256&&native?.kind===2&&native.left>0&&Array.isArray(mask)&&proof&&mask.length===proof.maskCells&&[7,19].includes(mask.length)&&proof.profile===ORE_OUTCROP_PROFILE&&proof.sourceSha===ORE_PIN.sha256&&proof.actualSourceTriangles===row.triangles&&row.triangles===ORE_PIN.triangles*plans[mask.length].length&&proof.exactCurrentNativeMask===true&&proof.newResourceEntities===0&&eq(native.world,proof.exactNativeWorld)&&proof.exactNativeYaw===(native.yaw??0)&&fit?.ok===true&&fit.sourceSha===ORE_PIN.sha256&&fit.id===row.id&&fit.session===session&&fit.maskCells===mask.length&&fit.maskSignature===mask.map(c=>c.join(',')).sort().join(';')&&fit.failedPieceCount===0&&fit.pose?.yaw===(native.yaw??0)&&eq(fit.pose?.world,native.world));
}
