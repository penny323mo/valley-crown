/** Exact source-part view culling for software WebGL2 only. Grove authority
 * and evidence are still produced by the unchanged full woodland pilot.
 * The original meshes cast shadows on hardware, so never compact while
 * shadow rendering is enabled. No material, LOD, camera or fog changes.
 */
export function createR37WoodlandViewCull(T,meshes,enabled,shadowMap){
 const candidates=enabled?meshes.filter(m=>m?.isInstancedMesh===true&&/^actual-stock-(pine|spruce|beech)-\d+$/.test(m.name)):[],rows=new Map(candidates.map(m=>[m,null]));
 const f=new T.Frustum(),p=new T.Matrix4(),m=new T.Matrix4(),w=new T.Matrix4(),b=new T.Box3();
 let passes=0,classifications=0,cacheHits=0,sourceRestorations=0;
 const finite=a=>a.every(Number.isFinite),signature=(...matrices)=>matrices.map(x=>x.elements.join(',')).join('|');
 const safeMaterial=m=>m?.isMeshStandardMaterial===true&&!m.transparent&&!m.displacementMap&&!m.positionNode&&!m.vertexNode;
 const safeMesh=o=>o.frustumCulled===false&&o.isInstancedMesh===true&&!o.instanceColor&&!o.morphTexture&&!o.geometry?.morphAttributes?.position?.length&&(Array.isArray(o.material)?o.material:[o.material]).every(safeMaterial);
 function beforeUpdate(){
  // Restore the *entire* admitted native source whether the next upstream
  // sync uploads new matrices or reuses its exact previous cached batch.
  for(const [o,r] of rows)if(r){o.instanceMatrix.array.set(r.source,0);o.count=r.n;}
 }
 function clear(){
  for(const [o,r] of rows){if(r){
   // clear() is only called after the caller restores and upstream hides.
   // Re-arm full upload for any next source, even an unexpectedly cached one.
   if(r.visible!==r.n)o.instanceMatrix.needsUpdate=true;
  }rows.set(o,null);}
 }
 function afterUpdate(camera,receipt){
  passes++;
  const canCull=enabled&&shadowMap?.enabled===false&&receipt?.status==='PRIVATE_CURRENT_WOODS'&&receipt.held?.length===0&&receipt.canopyBudgetFallback?.length===0;
  let full=0,draw=0,fullTris=0,drawTris=0,classified=0,reused=0,skippedBatches=0,uploads=0;
  p.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse);let projectionValid=finite(p.elements);
  if(projectionValid)f.setFromProjectionMatrix(p,camera.coordinateSystem,camera.reversedDepth===true);
  for(const [o,old] of rows){
   const a=o.instanceMatrix,n=o.count;
   const tris=(o.geometry?.index?.count??o.geometry?.attributes?.position?.count??0)/3;
   if(!Number.isSafeInteger(n)||n<0||n*16>a.array.length||!Number.isSafeInteger(tris)){
    if(old?.visible!==old?.n){a.needsUpdate=true;uploads++;sourceRestorations++;}
    rows.set(o,null);skippedBatches++;continue;
   }
   full+=n;fullTris+=n*tris;
   // Only exact source G-buffer domain; never use prior source from a HOLD
   // or graphics-configuration transition. Restored bytes must be uploaded
   // on a bypass if prior draw was compact (otherwise GPU has stale prefix).
   if(!canCull||!safeMesh(o)||!projectionValid){
    if(old&&old.visible!==old.n){a.needsUpdate=true;uploads++;sourceRestorations++;}
    draw+=n;drawTris+=n*tris;rows.set(o,null);skippedBatches++;continue;
   }
   o.updateWorldMatrix(true,false);
   if(!o.geometry.boundingBox)o.geometry.computeBoundingBox();
   const bounds=o.geometry.boundingBox;
   const boundSafe=bounds&&!bounds.isEmpty()&&finite(bounds.min.toArray())&&finite(bounds.max.toArray())&&finite(o.matrixWorld.elements);
   if(!boundSafe){
    if(old&&old.visible!==old.n){a.needsUpdate=true;uploads++;sourceRestorations++;}
    draw+=n;drawTris+=n*tris;rows.set(o,null);skippedBatches++;continue;
   }
   const cameraKey=signature(p,o.matrixWorld);
   // A real upstream upload increments BufferAttribute.version. Reuse
   // requires explicit no-upload receipt AND same admitted source count,
   // object, array, geometry and transform; detect any changed source
   // bytes too even if an upstream implementation forgot its version.
   const sourceSame=!!old&&receipt.actualR11StaticWoodsCache?.actualMatrixUpload===false&&old.n===n&&old.attr===a&&old.array===a.array&&old.geo===o.geometry&&old.uploadVersion===a.version&&old.source.every((v,i)=>Object.is(v,a.array[i]));
   const source=sourceSame?old.source:a.array.slice(0,n*16);
   let compact,visible;
   if(sourceSame&&cameraKey===old.cameraKey){({compact,visible}=old);reused++;cacheHits++;}
   else{
    const out=new Float32Array(source.length);visible=0;
    for(let i=0;i<source.length;i+=16){
     m.fromArray(source,i);
     const q=m.elements,affine=q[3]===0&&q[7]===0&&q[11]===0&&q[15]===1;
     let keep=true;
     if(affine&&finite(q)){
      w.multiplyMatrices(o.matrixWorld,m);b.copy(bounds).applyMatrix4(w).expandByScalar(.15);
      if(finite(b.min.toArray())&&finite(b.max.toArray()))keep=f.intersectsBox(b);
     }
     if(keep){out.set(source.subarray(i,i+16),visible*16);visible++;}
    }
    compact=out.subarray(0,visible*16);classified++;classifications++;
   }
   a.array.set(compact,0);o.count=visible;
   if(!(sourceSame&&cameraKey===old.cameraKey)&&(visible!==n||old&&old.visible!==old.n)){a.needsUpdate=true;uploads++;}
   rows.set(o,{source,n,compact,visible,cameraKey,attr:a,array:a.array,geo:o.geometry,uploadVersion:a.version});
   draw+=visible;drawTris+=visible*tris;
  }
  return {schema:'vc-r37-woodland-source-piece-view-cull/1',enabled:!!enabled,shadowMapEnabled:shadowMap?.enabled??null,actualViewOnlyActive:canCull,eligibleSourceBatches:rows.size,actualFullSourcePartInstances:full,actualSubmittedSourcePartInstances:draw,actualOffClipPartInstances:full-draw,actualFullSourceTriangles:fullTris,actualSubmittedSourceTriangles:drawTris,actualOffClipTriangles:fullTris-drawTris,actualClassificationBatches:classified,actualReusedClassificationBatches:reused,actualSkippedBatches:skippedBatches,actualAdditionalMatrixUploads:uploads,cumulativeRestoredFullSourceUploads:sourceRestorations,cumulativeClassificationBatches:classifications,cumulativeCacheHits:cacheHits,actualSnapshotPasses:passes,actualSourceGroveAuthorityUnchanged:true,actualOnlyCompletelyOutsidePaddedClipBounds:true,actualMaterialAlphaAndLodUnchanged:true,actualHardwareShadowPathUnchanged:true,actualNoCameraOrNativeMutation:true};
 }
 return {beforeUpdate,afterUpdate,clear};
}
