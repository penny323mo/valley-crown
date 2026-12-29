/** Software WebGL2 view-only compaction of the existing current-cell foliage
 * batches. Authority, complete admitted source arrays and upstream evidence
 * remain intact; only instances proven wholly outside the camera clip volume
 * are omitted from the GPU draw. No shadows/LOD/synthetic frames.
 */
export function createR36CurrentVegetationCull(T,meshes,enabled){
 const rows=new Map();let attempts=0,reclassifications=0,reusedClassifications=0,culledTriangles=0;
 const frustum=new T.Frustum(),projection=new T.Matrix4(),matrix=new T.Matrix4(),world=new T.Matrix4(),box=new T.Box3();
 const finite=a=>a.every(Number.isFinite);
 const key=mat=>mat.elements.join(',');
 const materialOK=mesh=>mesh?.isInstancedMesh===true&&mesh.castShadow===false&&mesh.frustumCulled===false&&mesh.material?.isMeshStandardMaterial===true&&!mesh.material.displacementMap&&!mesh.instanceColor&&!mesh.morphTexture;
 const countTriangles=mesh=>(mesh.geometry?.index?.count??0)/3;
 const usable=enabled?meshes.filter(materialOK):[];
 for(const m of usable){if(!m.geometry.boundingBox)m.geometry.computeBoundingBox();rows.set(m,null);}
 function beforeUpdate(){
  // Restore the complete native-current source before calling the existing
  // cache/update. It may reuse its own source without rewriting matrices.
  for(const [mesh,state] of rows)if(state){
   mesh.instanceMatrix.array.set(state.source,0);mesh.count=state.sourceCount;
  }
 }
 function classify(camera,mesh,source){
  mesh.updateWorldMatrix(true,false);
  projection.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse);
  frustum.setFromProjectionMatrix(projection,camera.coordinateSystem,camera.reversedDepth===true);
  const compact=new Float32Array(source.length);let n=0;
  const bounds=mesh.geometry.boundingBox;
  const boundValid=bounds&&!bounds.isEmpty()&&finite(bounds.min.toArray())&&finite(bounds.max.toArray());
  for(let i=0;i<source.length;i+=16){
   matrix.fromArray(source,i);const affine=matrix.elements[3]===0&&matrix.elements[7]===0&&matrix.elements[11]===0&&matrix.elements[15]===1;
   let keep=true;
   if(boundValid&&affine&&finite(matrix.elements)&&finite(mesh.matrixWorld.elements)&&finite(projection.elements)){
    world.multiplyMatrices(mesh.matrixWorld,matrix);box.copy(bounds).applyMatrix4(world).expandByScalar(.12);
    // The margin encloses float/geometry-bound precision. Bad matrices or
    // any non-finite derived bound conservatively keep the instance.
    if(finite(box.min.toArray())&&finite(box.max.toArray()))keep=frustum.intersectsBox(box);
   }
   if(keep){compact.set(source.subarray(i,i+16),n*16);n++;}
  }
  return {compact:compact.subarray(0,n*16),visibleCount:n};
 }
 function afterUpdate(camera,evidence){
  attempts++;let fullTriangles=0,drawTriangles=0,fullInstances=0,drawInstances=0,reused=0,classified=0;
  const valid=evidence?.status==='PRIVATE_ACTUAL_CURRENT_TUFTS';
  for(const [mesh,old] of rows){
   if(!valid||!materialOK(mesh)){
    // Caller has already applied the real hide or updated source.
    rows.set(mesh,null);continue;
   }
   const attr=mesh.instanceMatrix,sourceCount=mesh.count;
   if(!Number.isSafeInteger(sourceCount)||sourceCount<0||16*sourceCount>attr.array.length){rows.set(mesh,null);continue;}
   mesh.updateWorldMatrix(true,false);
   const cameraKey=key(camera.projectionMatrix)+'|'+key(camera.matrixWorldInverse)+'|'+key(mesh.matrixWorld);
   const same=evidence.reused===true&&old&&old.sourceCount===sourceCount&&old.submittedVersion===attr.version;
   const source=same?old.source:attr.array.slice(0,sourceCount*16);
   let result;
   if(same&&cameraKey===old.cameraKey){result={compact:old.compact,visibleCount:old.visibleCount};reused++;reusedClassifications++;}
   else{result=classify(camera,mesh,source);classified++;reclassifications++;}
   attr.array.set(result.compact,0);mesh.count=result.visibleCount;
   // If source version/camera/compaction unchanged the GPU already has
   // exactly this prefix. Restoring CPU bytes above requires no upload.
   if(!(same&&cameraKey===old.cameraKey)&&
      (result.visibleCount!==sourceCount||old?.visibleCount!==old?.sourceCount))attr.needsUpdate=true;
   rows.set(mesh,{source,sourceCount,compact:result.compact,visibleCount:result.visibleCount,cameraKey,submittedVersion:attr.version});
   const tris=countTriangles(mesh);fullTriangles+=tris*sourceCount;drawTriangles+=tris*mesh.count;fullInstances+=sourceCount;drawInstances+=mesh.count;
  }
  culledTriangles+=fullTriangles-drawTriangles;
  return {schema:'vc-r36-current-vegetation-view-cull/1',enabled:!!enabled,eligibleBatches:rows.size,actualFullSourceInstances:fullInstances,actualDrawInstances:drawInstances,actualOffFrustumInstances:fullInstances-drawInstances,actualFullSourceTriangles:fullTriangles,actualDrawTriangles:drawTriangles,actualOffFrustumTriangles:fullTriangles-drawTriangles,actualClassificationBatches:classified,actualReusedClassificationBatches:reused,cumulativeClassifications:reclassifications,cumulativeReusedClassifications:reusedClassifications,cumulativeOffFrustumTriangles:culledTriangles,actualSnapshotPasses:attempts,onlyCompletelyOutsidePaddedClipBox:true,sourceCurrentAuthorityUnchanged:true,wholeCameraVolumePreserved:true,noCameraOrNativeMutation:true,noResolutionOrMaterialChange:true,noShadowCastersCulled:true};
 }
 function clear(){for(const m of rows.keys())rows.set(m,null);}
 return {beforeUpdate,afterUpdate,clear};
}
